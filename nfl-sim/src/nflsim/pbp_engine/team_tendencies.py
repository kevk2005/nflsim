"""Stage 2, step 3: walk-forward team tendencies with head-coach resets.

Three tendencies, each measured against the Stage 1 league-average model for the exact situation:
  proe     pass rate over expected, in log-odds: how much more often the offense drops back than the
           call_pass model predicts (per game: sum(y - p) / sum(p(1 - p)), a one-step logit estimate)
  fourth   4th-down aggressiveness, in log-odds of going for it vs the fourth_down model
  pace     time between snaps on a running clock: the normal score of each runoff's position in its
           Stage 1 runoff-table cell (negative = faster than average in that situation)

Each is the shared rating engine's estimate (run_ctx): recency (halflife in team games), last season's
games keep ``season_carry``, games under a different head coach keep ``coach_carry`` (user decision
2026-12-03: reset on head-coach changes, mid-season included; coaches from nflverse schedules), shrunk
toward 0 with K. League-wide drift is taken out with the trailing ~1-year league mean (as in
team_ratings). Walk-forward: a game's value uses that team's earlier games only. Settings are tuned on
2019-2024 games (holdout 2025+).
"""
from __future__ import annotations

import datetime as dt
import sys
from dataclasses import asdict, dataclass, replace

import numpy as np
import polars as pl
from scipy.special import ndtri

from nflsim.ratings.engine import RatingConfig, run_ctx

from . import cache
from . import data as D
from .team_ratings import LEAGUE_WINDOW_DAYS, TUNE_FIRST, TUNE_THROUGH, _seasons_on_disk

FIRST = 2018                     # tendencies need a warm-up season before the 2019 tuning window
KINDS = ("proe", "fourth", "pace")
OUT = D.PROCESSED / "pbp_team_tendencies.parquet"


@dataclass(frozen=True)
class TendParams:
    K: float = 50.0
    halflife: float = 12.0
    season_carry: float = 0.6
    coach_carry: float = 0.3


DEFAULT = {"proe": TendParams(K=40.0), "fourth": TendParams(K=6.0), "pace": TendParams(K=200.0)}
GRID = {
    "proe": {"K": [5, 10, 15, 20, 30, 40, 80, 160], "halflife": [1.5, 2, 3, 4, 6, 8, 12, 20, 34], "season_carry": [0.2, 0.4, 0.6, 0.8, 1.0],
             "coach_carry": [0.0, 0.15, 0.3, 0.5, 0.75, 1.0]},
    "fourth": {"K": [1, 2, 3, 4, 6, 10, 16, 25], "halflife": [8, 12, 20, 34, 60, 100], "season_carry": [0.2, 0.4, 0.6, 0.8, 1.0],
               "coach_carry": [0.0, 0.15, 0.3, 0.5, 0.75, 1.0]},
    "pace": {"K": [5, 10, 20, 35, 50, 100, 200, 400, 800], "halflife": [1.5, 2, 3, 4, 6, 8, 12, 20, 34], "season_carry": [0.2, 0.4, 0.6, 0.8, 1.0],
             "coach_carry": [0.0, 0.15, 0.3, 0.5, 0.75, 1.0]},
}


# --------------------------------------------------------------------------- per-play observations
def _sig(z):
    return 1.0 / (1.0 + np.exp(-z))


def _softmax(Z):
    Z = Z - Z.max(1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(1, keepdims=True)


def calls_frame(d: pl.DataFrame) -> pl.DataFrame:
    return d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                    & (pl.col("aborted_play").fill_null(0) == 0))


def proe_xy(calls: pl.DataFrame):
    from .features import urgency
    from .fit import _np, situ_of
    y = np.where(calls["kind"].is_in(["np_pass"]).to_numpy(), 1,
                 np.where(calls["kind"].is_in(["np_run"]).to_numpy(), 0, _np(calls, "qb_dropback")))
    X = np.column_stack([situ_of(calls), urgency(_np(calls, "sd"), _np(calls, "qtr"), _np(calls, "clock"),
                                                 _np(calls, "down"))])
    return X, y.astype(int)


def fourth_frame(d: pl.DataFrame) -> pl.DataFrame:
    return d.filter((pl.col("down") == 4) & pl.col("kind").is_in(
        ["pass", "run", "np_pass", "np_run", "punt", "np_punt", "fg", "np_fg"]))


def fourth_xy(f4: pl.DataFrame):
    from .fit import _np, situ_of
    k4 = f4["kind"].to_numpy()
    y4 = np.where(np.isin(k4, ["punt", "np_punt"]), 1, np.where(np.isin(k4, ["fg", "np_fg"]), 2, 0))
    fg_dist = _np(f4, "yl") + 18
    X4 = np.column_stack([situ_of(f4), np.clip(fg_dist - 50, 0, None) / 10, fg_dist >= 60])
    return X4, y4


def pace_frame(d: pl.DataFrame, cfg: dict):
    """Running-clock snaps with the runoff, its runoff-table keys and its normal score in the table cell
    (same definitions as fit._fit_clock)."""
    from .features import N_SB, N_TB  # noqa: F401
    from .fit import _np, _snaps_with_next, stops_clock, tempo
    from .team_terms import table_pit
    s = _snaps_with_next(d.sort(["game_id", "play_id"])).filter(pl.col("next_clock").is_not_null())
    dt_ = _np(s, "clock") - _np(s, "next_clock")
    kind = s["kind"].to_numpy()
    qtr, cl, clock_now = _np(s, "qtr"), _np(s, "next_clock"), _np(s, "clock")
    inc, oob, td, pen = _np(s, "incomplete_pass"), _np(s, "out_of_bounds"), _np(s, "touchdown"), _np(s, "penalty")
    tov = ((_np(s, "interception") == 1) | (_np(s, "fumble_lost") == 1)).astype(float)
    sack, scr, comp = _np(s, "sack"), _np(s, "qb_scramble"), _np(s, "complete_pass")
    has_to = s["to_any"].to_numpy() > 0
    cross2 = (((qtr == 2) | (qtr >= 4)) & (clock_now > 120) & (cl <= 120))
    clean = ~cross2 & (dt_ >= 0) & (dt_ < 100) & ~has_to
    stops = stops_clock(kind, inc, oob, qtr, cl, td, tov, pen)
    md = {k: v["mean"] for k, v in cfg["clock"]["duration"].items() if isinstance(v, dict) and "mean" in v}
    grp = np.where(kind == "kneel", 3, np.where(sack == 1, 2, np.where((kind == "pass") & (comp == 1), 1, 0)))
    kd = np.where(kind == "kneel", 1.0, np.where(sack == 1, md["complete"],
                  np.where((kind == "pass") & (comp == 1), md["complete"],
                           np.where(scr == 1, md["scramble"], md["run"]))))
    runoff = np.clip(dt_ - kd, 0, None)
    tband, sband = tempo(qtr, np.maximum(clock_now - kd, 0), _np(s, "sd"))
    # normal tempo only: no kneels, not in the end-of-half windows the engine handles separately
    m = clean & ~stops & np.isin(kind, ["run", "pass"]) & (oob == 0) & ~(((qtr == 2) | (qtr >= 4)) & (cl <= 35))
    keys = np.column_stack([tband, sband, grp])[m]
    u = table_pit(cfg["clock"]["runoff"], keys, runoff[m], None, np.random.default_rng(11))
    z = ndtri(u)
    f = s.filter(pl.Series(m)).select("game_id", "posteam", "gdate", "season").with_columns(z=pl.Series(z))
    return f, keys, runoff[m]


def observations(d: pl.DataFrame, cfg: dict) -> pl.DataFrame:
    """Per (game, team): n and s for each tendency (s - n * league mean is taken later)."""
    calls = calls_frame(d)
    X, y = proe_xy(calls)
    p = _sig(X @ np.asarray(cfg["call_pass"]["coef"], float)[0])
    a = calls.select("game_id", "posteam", "gdate", "season").with_columns(
        proe_n=pl.Series(p * (1 - p)), proe_s=pl.Series(y - p))
    f4 = fourth_frame(d)
    X4, y4 = fourth_xy(f4)
    P4 = _softmax(X4 @ np.asarray(cfg["fourth_down"]["coef"], float).T)
    pg = P4[:, 0]
    b = f4.select("game_id", "posteam", "gdate", "season").with_columns(
        fourth_n=pl.Series(pg * (1 - pg)), fourth_s=pl.Series((y4 == 0) - pg))
    c, _, _ = pace_frame(d, cfg)
    c = c.with_columns(pace_n=pl.lit(1.0), pace_s=pl.col("z")).drop("z")
    keys = ["game_id", "posteam", "gdate", "season"]
    out = None
    for fr, cols in ((a, ["proe_n", "proe_s"]), (b, ["fourth_n", "fourth_s"]), (c, ["pace_n", "pace_s"])):
        g = fr.group_by(keys).agg([pl.col(x).sum() for x in cols])
        out = g if out is None else out.join(g, on=keys, how="full", coalesce=True)
    return out.fill_null(0.0).sort(["gdate", "game_id", "posteam"])


def load_observations(as_of: dt.date, cfg: dict) -> pl.DataFrame:
    seasons = [s for s in _seasons_on_disk() if s >= FIRST]
    files = [D.RAW / "pbp" / f"{s}.parquet" for s in seasons]
    base = [cfg["call_pass"]["coef"], cfg["fourth_down"]["coef"], cfg["clock"]["runoff"]["q"],
            {k: v.get("mean") for k, v in cfg["clock"]["duration"].items() if isinstance(v, dict)}]
    key = cache.value_key(str(as_of), seasons, cache.files_key(files), repr(base), cache.src_key(sys.modules[__name__]))

    def make():
        # one season at a time (memory); every observation is within one game, league means come later
        parts = []
        for s_ in seasons:
            d = D.load_pbp(as_of, seasons=[s_])
            if d.height:
                parts.append(observations(d, cfg))
            del d
        return pl.concat(parts, how="diagonal_relaxed").sort(["gdate", "game_id", "posteam"])

    return cache.get_or_make("tendency_obs", key, make, kind="parquet")


def coaches() -> dict:
    """(game_id, team) -> head coach (nflverse schedules)."""
    out = {}
    for s in _seasons_on_disk():
        sc = pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet", columns=["game_id", "home_team", "away_team",
                                                                           "home_coach", "away_coach"])
        for r in sc.iter_rows(named=True):
            out[(r["game_id"], r["home_team"])] = r["home_coach"]
            out[(r["game_id"], r["away_team"])] = r["away_coach"]
    return out


# --------------------------------------------------------------------------- ratings
class _Prep:
    def __init__(self, obs: pl.DataFrame, coach: dict):
        self.obs = obs
        self.N = obs.height
        days = obs["gdate"].to_list()
        self.season = obs["season"].to_numpy()
        self.team = np.array(obs["posteam"].to_list())
        self.coach = np.array([coach.get((g, t)) or f"?{t}" for g, t in zip(obs["game_id"].to_list(), self.team)],
                              dtype=object)
        self.series = {t: np.where(self.team == t)[0] for t in sorted(set(self.team))}
        self.n = {k: obs[f"{k}_n"].to_numpy().astype(float) for k in KINDS}
        s_raw = {k: obs[f"{k}_s"].to_numpy().astype(float) for k in KINDS}
        # league mean per play (s / n) over the trailing window before each game date
        by_day = obs.group_by("gdate").agg([pl.col(f"{k}_{x}").sum() for k in KINDS for x in "ns"]).sort("gdate")
        ords = np.array([x.toordinal() for x in by_day["gdate"].to_list()])
        cum = {c: np.concatenate([[0.0], np.cumsum(by_day[c].to_numpy())]) for c in by_day.columns if c != "gdate"}
        o = np.array([x.toordinal() for x in days])
        hi = np.searchsorted(ords, o, side="left")
        lo = np.searchsorted(ords, o - LEAGUE_WINDOW_DAYS, side="left")
        self.lg = {}
        self.s = {}
        for k in KINDS:
            nn = cum[f"{k}_n"][hi] - cum[f"{k}_n"][lo]
            ss = cum[f"{k}_s"][hi] - cum[f"{k}_s"][lo]
            self.lg[k] = np.where(nn > 0, ss / np.maximum(nn, 1e-9), 0.0)
            self.s[k] = s_raw[k] - self.n[k] * self.lg[k]


def _series_est(prep: _Prep, kind: str, p: TendParams, rows, target_season=None, target_coach=None):
    n, s = prep.n[kind][rows], prep.s[kind][rows]
    sk, ck = prep.season[rows], prep.coach[rows]
    if target_season is None:
        tks = np.concatenate([sk, [sk[-1]]])
        tkc = np.concatenate([ck, [ck[-1]]])
    else:
        tks = np.concatenate([sk, [target_season]])
        tkc = np.concatenate([ck, [target_coach]])
    r = run_ctx(n, s, np.zeros(len(rows)), [(sk, tks, p.season_carry), (ck, tkc, p.coach_carry)],
                RatingConfig(K=p.K, halflife=p.halflife), 0.0)
    return r["est"], r["n_eff"]


def tendency(prep: _Prep, kind: str, p: TendParams) -> np.ndarray:
    out = np.zeros(prep.N)
    for t, rows in prep.series.items():
        est, _ = _series_est(prep, kind, p, rows)
        out[rows] = est[:-1]
    return out


def score(prep: _Prep, kind: str, p: TendParams, seasons=(TUNE_FIRST, TUNE_THROUGH)):
    pred = tendency(prep, kind, p)
    n, s = prep.n[kind], prep.s[kind]
    keep = (prep.season >= seasons[0]) & (prep.season <= seasons[1]) & (n > 0)
    y = s[keep] / n[keep]
    loss = float((n[keep] * (y - pred[keep]) ** 2).sum())
    loss0 = float((n[keep] * y ** 2).sum())
    return loss, loss0, int(keep.sum())


def tune(prep: _Prep, kind: str, rounds: int = 3, log=print):
    best = DEFAULT[kind]
    best_loss, loss0, n = score(prep, kind, best)
    for r in range(rounds):
        changed = False
        for k, vals in GRID[kind].items():
            for v in vals:
                if getattr(best, k) == v:
                    continue
                cand = replace(best, **{k: float(v)})
                loss, _, _ = score(prep, kind, cand)
                if loss < best_loss - 1e-9:
                    best, best_loss, changed = cand, loss, True
        log(f"  [{kind}] round {r + 1} {best} skill={1 - best_loss / loss0:.4f}")
        if not changed:
            break
    return best, {"skill": 1 - best_loss / loss0, "n_games": n}


def tune_all(obs: pl.DataFrame, log=print) -> dict:
    key = cache.value_key(obs.hash_rows().sum(), obs.height, GRID, {k: asdict(v) for k, v in DEFAULT.items()},
                          cache.src_key(sys.modules[__name__]))

    def make():
        prep = _Prep(obs, coaches())
        out = {}
        for k in KINDS:
            p, info = tune(prep, k, log=log)
            out[k] = {"params": asdict(p), **info}
        return out

    return cache.get_or_make("tendency_tuned", key, make)


def build_table(obs: pl.DataFrame, tuned: dict, schedule_through: dt.date | None = None) -> pl.DataFrame:
    """Pregame tendencies for every scheduled (game, team). Played games: walk-forward values; unplayed
    games: all earlier games, with that game's season and head coach as the target context."""
    coach = coaches()
    prep = _Prep(obs, coach)
    params = {k: TendParams(**tuned[k]["params"]) for k in KINDS}
    pre = {k: tendency(prep, k, params[k]) for k in KINDS}
    idx = {(g, t): i for i, (g, t) in enumerate(zip(obs["game_id"].to_list(), obs["posteam"].to_list()))}
    dates = obs["gdate"].to_numpy()
    rows = []
    for s in _seasons_on_disk():
        if s < FIRST:
            continue
        sc = pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet",
                             columns=["game_id", "season", "gameday", "home_team", "away_team"])
        for r in sc.iter_rows(named=True):
            gday = dt.date.fromisoformat(r["gameday"])
            if schedule_through is not None and gday >= schedule_through:
                continue
            for tm in (r["home_team"], r["away_team"]):
                rec = {"game_id": r["game_id"], "team": tm, "season": r["season"], "gameday": gday,
                       "coach": coach.get((r["game_id"], tm))}
                i = idx.get((r["game_id"], tm))
                for k in KINDS:
                    if i is not None:
                        rec[k] = float(pre[k][i])
                    else:
                        rows_t = prep.series.get(tm, np.array([], int))
                        rows_t = rows_t[dates[rows_t] < np.datetime64(gday)] if len(rows_t) else rows_t
                        if len(rows_t):
                            est, _ = _series_est(prep, k, params[k], rows_t, r["season"], rec["coach"] or f"?{tm}")
                            rec[k] = float(est[-1])
                        else:
                            rec[k] = 0.0
                rows.append(rec)
    return pl.DataFrame(rows, infer_schema_length=None).sort(["gameday", "game_id", "team"])


def attach(frame: pl.DataFrame, table: pl.DataFrame) -> tuple[dict, np.ndarray]:
    """Offense tendencies for each play in ``frame`` (game_id, posteam)."""
    f = frame.select("game_id", "posteam").with_row_index("_r").join(
        table.select("game_id", pl.col("team").alias("posteam"), *KINDS), on=["game_id", "posteam"], how="left").sort("_r")
    ok = f["proe"].is_not_null().to_numpy()
    return {k: f[k].fill_null(0.0).to_numpy() for k in KINDS}, ok


def config_section(tuned: dict) -> dict:
    out = {"fit_date": dt.date.today().isoformat(), "tune_seasons": [TUNE_FIRST, TUNE_THROUGH], "first_season": FIRST,
           "note": "proe / fourth: log-odds vs the Stage 1 model; pace: normal score in the runoff table cell. "
                   "coach_carry: weight kept by games under a different head coach."}
    for k in KINDS:
        out[k] = {**{a: round(float(b), 4) for a, b in tuned[k]["params"].items()},
                  "skill": round(tuned[k]["skill"], 5), "n_games": tuned[k]["n_games"]}
    return out


# --------------------------------------------------------------------------- league pace level
# Team pace values are relative to the league's trailing ~1-year mean, so a league-wide change in tempo (2025
# was slower than the runoff tables) never reaches the engine. The league level is added back walk-forward:
# this season's league running-clock snaps before the game, shrunk toward PRIOR x last season's league mean
# with K pseudo-snaps. K and PRIOR are tuned on 2020-2024 (next-game league pace error).
LP_GRID = {"K": [250, 500, 1000, 2000, 4000, 8000, 16000, 32000], "prior": [0.0, 0.5, 1.0]}
LP_TUNE = (2020, 2024)
from . import team_ratings as _TR
if _TR.WF_SEASON:          # walk-forward split (see team_ratings.WF_SEASON)
    LP_TUNE = (_TR.WF_SEASON - 3, _TR.WF_SEASON - 1)


def _lp_parts(obs: pl.DataFrame):
    by = (obs.group_by("season", "gdate").agg(n=pl.col("pace_n").sum(), s=pl.col("pace_s").sum())
          .sort("season", "gdate"))
    full = by.group_by("season").agg(pl.col("n").sum(), pl.col("s").sum())
    prev_mean = {int(r["season"]) + 1: (r["s"] / r["n"] if r["n"] else 0.0) for r in full.iter_rows(named=True)}
    per = {}
    for s_ in by["season"].unique().to_list():
        b = by.filter(pl.col("season") == s_)
        per[int(s_)] = (np.array([x.toordinal() for x in b["gdate"].to_list()]),
                        np.concatenate([[0.0], np.cumsum(b["n"].to_numpy())]),
                        np.concatenate([[0.0], np.cumsum(b["s"].to_numpy())]))
    return per, prev_mean


def league_pace_level(obs: pl.DataFrame, dates, seasons, K: float, prior: float, parts=None) -> np.ndarray:
    """League pace (mean normal score vs the runoff tables) known before each (date, season): only league
    games of that season played before the date, plus K pseudo-snaps at prior x last season's mean."""
    per, prev_mean = parts or _lp_parts(obs)
    out = np.zeros(len(dates))
    for j, (d_, s_) in enumerate(zip(dates, seasons)):
        m0 = prior * prev_mean.get(int(s_), 0.0)
        if int(s_) in per:
            o, cn, cs = per[int(s_)]
            k = np.searchsorted(o, d_.toordinal(), side="left")
            n, s = cn[k], cs[k]
        else:
            n = s = 0.0
        out[j] = (s + K * m0) / (n + K)
    return out


def tune_league_pace(obs: pl.DataFrame, seasons=LP_TUNE) -> dict:
    """Grid search over K and prior on each team-game's mean pace score in ``seasons`` (snap-weighted)."""
    o = obs.filter((pl.col("season") >= seasons[0]) & (pl.col("season") <= seasons[1]) & (pl.col("pace_n") > 0))
    y, w = (o["pace_s"] / o["pace_n"]).to_numpy(), o["pace_n"].to_numpy()
    parts = _lp_parts(obs)
    dates, ss = o["gdate"].to_list(), o["season"].to_numpy()
    base = float((w * y ** 2).sum())
    best = None
    for K in LP_GRID["K"]:
        for pr in LP_GRID["prior"]:
            L = league_pace_level(obs, dates, ss, K, pr, parts)
            e = float((w * (y - L) ** 2).sum())
            if best is None or e < best[0]:
                best = (e, K, pr)
    return {"K": float(best[1]), "prior": float(best[2]), "skill_vs_tables": round(1 - best[0] / base, 6),
            "tune_seasons": list(seasons), "fit_date": dt.date.today().isoformat(),
            "note": "league pace level (normal score vs the runoff tables) added walk-forward to every team's pace: "
                    "this season's league snaps before the game + K pseudo-snaps at prior x last season's mean"}


def add_league_pace(table: pl.DataFrame, obs: pl.DataFrame, lp: dict | None) -> pl.DataFrame:
    """Tendency table with the league pace level added to the pace column (no-op without ``lp``)."""
    if not lp:
        return table
    L = league_pace_level(obs, table["gameday"].to_list(), table["season"].to_numpy(), lp["K"], lp["prior"])
    return table.with_columns(pace=pl.col("pace") + pl.Series(L), league_pace=pl.Series(L))
