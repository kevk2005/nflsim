"""Stage 2, step 1: walk-forward team strength ratings (offense / defense x pass / run).

Units: EPA per play, as a difference from the league average for that play type (dropbacks or
designed runs), opponent-adjusted. A rating of +0.05 on pass offense means the team gains 0.05 EPA per
dropback more than an average offense would against the same defenses.

How each rating is built (shared rating code, ``nflsim.ratings.engine.run_ctx``):
  - Per team-game observations: n plays and the sum of (EPA - league mean), with the opponent's
    *pregame* rating on the other side of the ball taken out (opponent adjustment).
  - Recency: weight 0.5 ** (games ago / halflife), counted in team games.
  - Season boundary: games from an earlier season keep ``season_carry`` of their weight.
  - Shrinkage toward league average (0) with strength K plays.
  - Garbage time (pre-snap win probability outside 10-90%) counts ``garbage_w`` of a play.
  - Starting-QB changes (user decision, 2026-12-03): the game's starter is the QB on its first dropback;
    the team's regular starter is the QB who started each of its last 3 games, else the most frequent starter of its previous 8
    (ties: most recent). Dropbacks by any
    other QB in a game (relief appearances) are left out of the team's pass offense. Whole games
    started by a QB other than the regular starter count ``backup_w`` of their weight, on offense and,
    for the opposing defense, on defense too (a defense shouldn't get full credit for facing a backup).
    Proper QB ratings come in Stage 3; ``qb_change`` flags these games so results can be reported apart.

Walk-forward: the rating before game t uses that team's games 0..t-1 only (``run_ctx`` targets), and
each past game's opponent adjustment uses the opponent's rating from before that game. The
opponent adjustment is iterated (``N_PASSES``); every pass keeps both properties, so no game on or
after a game's date can reach its rating. ``tests/test_pbp_team_ratings.py`` enforces this by
rebuilding from truncated data.

Settings (K, halflife, season carry, garbage weight, backup weight) are tuned on games in seasons
TUNE_FIRST..TUNE_THROUGH only (the holdout is 2025 and 2026 to date), by predicting each game's
opponent-adjusted EPA per play from the two teams' pregame ratings.
"""
from __future__ import annotations

import datetime as dt
import sys
from dataclasses import asdict, dataclass, replace

import numpy as np
import polars as pl

from nflsim.ratings.engine import RatingConfig, run_ctx

from . import cache
from .data import PROCESSED, RAW

FIRST_SEASON = 2016          # oldest play-by-play on disk (warm-up for the ratings)
TUNE_FIRST, TUNE_THROUGH = 2019, 2024   # settings are tuned on these seasons; 2025+ is holdout

# Walk-forward split (props rule v2.1, user 2026-12-06): NFLSIM_WF_SEASON=<s> moves every tuned / fitted Stage 2
# window to the 3 prior seasons s-3 .. s-1. Unset: the original windows (bit-identical behaviour).
import os as _os
WF_SEASON = int(_os.environ.get("NFLSIM_WF_SEASON", "0")) or None
if WF_SEASON:
    TUNE_FIRST, TUNE_THROUGH = WF_SEASON - 3, WF_SEASON - 1
LEAGUE_WINDOW_DAYS = 380     # league mean EPA: trailing ~1 year of plays strictly before the game date
N_PASSES = 3                 # opponent-adjustment iterations
REGULAR_WINDOW = 8           # regular starter = most frequent starter of the previous 8 team games
STICK = 3                    # ... unless one QB started each of the last 3 (the switch has stuck)
MIN_STARTER_DB = 5           # a game's starter must have this many dropbacks in it
OUT = PROCESSED / "pbp_team_ratings.parquet"


@dataclass(frozen=True)
class SideParams:
    """Settings for one play type (pass or run)."""
    K_off: float = 300.0
    K_def: float = 300.0
    halflife: float = 10.0
    season_carry: float = 0.6
    garbage_w: float = 0.5
    backup_w: float = 0.3     # pass only (run ignores it)


DEFAULT = {"pass": SideParams(), "run": SideParams(K_off=500.0, K_def=500.0)}


# --------------------------------------------------------------------------- data
def _seasons_on_disk(last: int | None = None) -> list[int]:
    out = []
    for s in range(FIRST_SEASON, 2100):
        if not (RAW / "pbp" / f"{s}.parquet").exists():
            break
        out.append(s)
    return [s for s in out if last is None or s <= last]


_COLS = ["game_id", "play_id", "season", "week", "season_type", "game_date", "posteam", "defteam",
         "home_team", "play_type", "qb_dropback", "qb_kneel", "qb_spike", "two_point_attempt", "down",
         "epa", "wp", "passer_player_id", "rusher_player_id"]


def load_team_games(before: dt.date | None = None) -> pl.DataFrame:
    """One row per (game, offense) with pass and run sums, split by garbage time and starter/backup."""
    seasons = _seasons_on_disk()
    files = [RAW / "pbp" / f"{s}.parquet" for s in seasons]
    key = cache.value_key(str(before), seasons, cache.files_key(files),
                          cache.src_key(_team_games, sys.modules[__name__].load_team_games))
    return cache.get_or_make("team_games", key, lambda: _team_games(seasons, before), kind="parquet")


def _team_games(seasons, before) -> pl.DataFrame:
    fr = []
    for s in seasons:
        p = pl.read_parquet(RAW / "pbp" / f"{s}.parquet", columns=_COLS)
        fr.append(p)
    d = pl.concat(fr, how="diagonal_relaxed").filter(pl.col("season_type").is_in(["REG", "POST"]))
    d = d.with_columns(gdate=pl.col("game_date").str.to_date())
    if before is not None:
        d = d.filter(pl.col("gdate") < before)
    d = d.filter(pl.col("posteam").is_not_null() & pl.col("epa").is_not_null() & pl.col("down").is_not_null()
                 & (pl.col("two_point_attempt").fill_null(0) == 0))
    is_db = (pl.col("qb_dropback").fill_null(0) == 1) & (pl.col("qb_spike").fill_null(0) == 0)
    is_run = ((pl.col("play_type") == "run") & (pl.col("qb_dropback").fill_null(0) == 0)
              & (pl.col("qb_kneel").fill_null(0) == 0))
    d = d.with_columns(
        is_db=is_db, is_run=is_run,
        qb=pl.coalesce("passer_player_id", "rusher_player_id"),
        garb=((pl.col("wp") < 0.1) | (pl.col("wp") > 0.9)).fill_null(False),
    ).filter(pl.col("is_db") | pl.col("is_run"))
    # Starter: QB on the offense's first dropback of the game, among QBs with MIN_STARTER_DB+ dropbacks
    # in it (a trick-play pass or one-snap cameo isn't a start); if none has that many, the first one.
    dbs = d.filter(pl.col("is_db") & pl.col("qb").is_not_null()).sort("play_id")
    dbs = dbs.with_columns(n_qb=pl.len().over(["game_id", "posteam", "qb"]))
    starter = dbs.group_by(["game_id", "posteam"], maintain_order=True).agg(
        starter=pl.coalesce(pl.col("qb").filter(pl.col("n_qb") >= MIN_STARTER_DB).first(), pl.col("qb").first()))
    d = d.join(starter, on=["game_id", "posteam"], how="left")
    d = d.with_columns(by_starter=(pl.col("qb") == pl.col("starter")).fill_null(True))

    def sums(mask, tag):
        e = pl.col("epa")
        out = []
        for g, gname in ((False, "0"), (True, "1")):
            m = mask & (pl.col("garb") == g)
            out += [m.cast(pl.Float64).sum().alias(f"{tag}_n{gname}"),
                    pl.when(m).then(e).otherwise(0.0).sum().alias(f"{tag}_s{gname}"),
                    pl.when(m).then(e * e).otherwise(0.0).sum().alias(f"{tag}_q{gname}")]
        return out

    agg = d.group_by(["game_id", "posteam"]).agg(
        pl.col("season").first(), pl.col("week").first(), pl.col("season_type").first(),
        pl.col("gdate").first(), pl.col("defteam").first(), pl.col("home_team").first(),
        pl.col("starter").first(),
        *sums(pl.col("is_db") & pl.col("by_starter"), "db"),
        *sums(pl.col("is_db") & ~pl.col("by_starter"), "bk"),
        *sums(pl.col("is_run"), "run"),
    )
    return agg.sort(["gdate", "game_id", "posteam"])


def add_qb_flags(tg: pl.DataFrame) -> pl.DataFrame:
    """regular_qb: the QB who started each of the team's last STICK games if there is one, else the
    most frequent starter of its previous REGULAR_WINDOW games (ties: most recent); qb_change: the
    game's starter differs from it. Uses earlier games only."""
    tg = tg.sort(["posteam", "gdate", "game_id"])
    reg, chg = [], []
    for _, grp in tg.group_by("posteam", maintain_order=True):
        hist: list = []
        for s in grp["starter"].to_list():
            prev = [x for x in hist[-REGULAR_WINDOW:] if x is not None]
            last = [x for x in hist[-STICK:]]
            if len(last) == STICK and last[0] is not None and all(x == last[0] for x in last):
                r = last[0]        # a switch that has stuck for STICK straight games
            elif prev:
                counts = {}
                for i, x in enumerate(prev):
                    counts[x] = (counts.get(x, (0, 0))[0] + 1, i)
                r = max(counts.items(), key=lambda kv: kv[1])[0]
            else:
                r = None
            reg.append(r)
            chg.append(bool(r is not None and s is not None and s != r))
            hist.append(s)
    return tg.with_columns(regular_qb=pl.Series(reg, dtype=pl.Utf8), qb_change=pl.Series(chg)).sort(
        ["gdate", "game_id", "posteam"])


def league_means(tg: pl.DataFrame) -> dict:
    """date -> (pass mean EPA per dropback, run mean EPA per designed run), trailing window before date."""
    by_day = tg.group_by("gdate").agg(
        dbn=(pl.col("db_n0") + pl.col("db_n1") + pl.col("bk_n0") + pl.col("bk_n1")).sum(),
        dbs=(pl.col("db_s0") + pl.col("db_s1") + pl.col("bk_s0") + pl.col("bk_s1")).sum(),
        rn=(pl.col("run_n0") + pl.col("run_n1")).sum(), rs=(pl.col("run_s0") + pl.col("run_s1")).sum(),
    ).sort("gdate")
    days = by_day["gdate"].to_list()
    arr = by_day.select("dbn", "dbs", "rn", "rs").to_numpy()
    cum = np.vstack([np.zeros(4), np.cumsum(arr, axis=0)])
    ords = np.array([x.toordinal() for x in days])
    out = {}
    for x in sorted(set(days) | set(tg["gdate"].to_list())):
        o = x.toordinal()
        hi = np.searchsorted(ords, o, side="left")
        lo = np.searchsorted(ords, o - LEAGUE_WINDOW_DAYS, side="left")
        tot = cum[hi] - cum[lo]
        out[x] = (tot[1] / tot[0] if tot[0] else 0.0, tot[3] / tot[2] if tot[2] else -0.08)
    return out


# --------------------------------------------------------------------------- ratings
class _Prep:
    """Arrays for the rating passes, built once per data set."""

    def __init__(self, tg: pl.DataFrame):
        tg = add_qb_flags(tg)
        lg = league_means(tg)
        self.tg = tg
        self.lg_pass = np.array([lg[x][0] for x in tg["gdate"].to_list()])
        self.lg_run = np.array([lg[x][1] for x in tg["gdate"].to_list()])
        self.N = tg.height
        g = {c: tg[c].to_numpy().astype(float) for c in tg.columns if c[:3] in ("db_", "bk_", "run")}
        self.g = g
        self.qb_change = tg["qb_change"].to_numpy()
        self.season = tg["season"].to_numpy()
        teams = sorted(set(tg["posteam"].to_list()) | set(tg["defteam"].to_list()))
        self.teams = teams
        off = tg["posteam"].to_list()
        de = tg["defteam"].to_list()
        # row index of the opponent's offensive row in the same game (its defense faces our offense)
        idx = {(gid, t): i for i, (gid, t) in enumerate(zip(tg["game_id"].to_list(), off))}
        self.opp_row = np.array([idx.get((gid, d), -1) for gid, d in zip(tg["game_id"].to_list(), de)])
        # each team's games in date order: rows where it is the offense (one per game it played)
        self.series = {t: np.array([i for i, x in enumerate(off) if x == t]) for t in teams}
        self.off_team = np.array(off)
        self.def_team = np.array(de)

    def obs(self, side: str, p: SideParams):
        """Per offensive row: offense (n, s, v) and the matching defense (n, s, v) as deviations
        from the league mean, before opponent adjustment."""
        g = self.g
        gw = p.garbage_w
        if side == "pass":
            lg = self.lg_pass
            m = np.where(self.qb_change, p.backup_w, 1.0)
            n_st0, n_st1 = g["db_n0"], g["db_n1"]
            d_st = (g["db_s0"] - lg * n_st0) + gw * (g["db_s1"] - lg * n_st1)
            n_st = n_st0 + gw * n_st1
            v_st = g["db_q0"] + gw * g["db_q1"]
            n_bk = g["bk_n0"] + gw * g["bk_n1"]
            d_bk = (g["bk_s0"] - lg * g["bk_n0"]) + gw * (g["bk_s1"] - lg * g["bk_n1"])
            v_bk = g["bk_q0"] + gw * g["bk_q1"]
            off = (m * n_st, m * d_st, m * v_st)
            de = (m * n_st + p.backup_w * n_bk, m * d_st + p.backup_w * d_bk, m * v_st + p.backup_w * v_bk)
        else:
            lg = self.lg_run
            n = g["run_n0"] + gw * g["run_n1"]
            s = (g["run_s0"] - lg * g["run_n0"]) + gw * (g["run_s1"] - lg * g["run_n1"])
            v = g["run_q0"] + gw * g["run_q1"]
            off = (n, s, v)
            de = (n, s, v)
        return off, de


def _rate_series(rows, n, s, v, season, p_K, p: SideParams, target_seasons=None):
    """Pregame estimate for each row in ``rows`` (one team's games in order) and after the last."""
    G = len(rows)
    sk = season[rows]
    tk = np.concatenate([sk, [sk[-1] if G else 0]]) if target_seasons is None else target_seasons
    cfg = RatingConfig(K=p_K, halflife=p.halflife)
    r = run_ctx(n[rows], s[rows], v[rows], [(sk, tk, p.season_carry)], cfg, 0.0)
    return r["est"], r["n_eff"]


def ratings(prep: _Prep, side: str, p: SideParams, n_passes: int = N_PASSES):
    """Pregame offense and defense ratings per offensive row (offense = posteam, defense = defteam).

    Returns off_pre[N], def_pre[N] (the defending team's pregame rating), off_neff, def_neff, and
    the per-team 'after last game' estimates (for unplayed games)."""
    (on, os_, ov), (dn, ds, dv) = prep.obs(side, p)
    N = prep.N
    off_pre = np.zeros(N)
    def_pre = np.zeros(N)
    for _ in range(n_passes):
        # opponent adjustment with the previous pass's pregame ratings
        adj_off = os_ - on * def_pre                       # offense obs minus the defense it faced
        adj_def = ds - dn * off_pre                        # defense obs minus the offense it faced
        new_off = np.zeros(N)
        new_def = np.zeros(N)
        off_neff = np.zeros(N)
        def_neff = np.zeros(N)
        last = {}
        for t, rows in prep.series.items():
            if len(rows):
                est, ne = _rate_series(rows, on, adj_off, ov, prep.season, p.K_off, p)
                new_off[rows] = est[:-1]
                off_neff[rows] = ne[:-1]
                last[(t, "off")] = (est[-1], ne[-1])
            # defense series: rows where t is the defense (opponent's offensive rows), in date order
            drows = np.where(prep.def_team == t)[0]
            if len(drows):
                est, ne = _rate_series(drows, dn, adj_def, dv, prep.season, p.K_def, p)
                new_def[drows] = est[:-1]
                def_neff[drows] = ne[:-1]
                last[(t, "def")] = (est[-1], ne[-1])
        off_pre, def_pre = new_off, new_def
    return off_pre, def_pre, off_neff, def_neff, last


def _future_estimate(prep: _Prep, side: str, p: SideParams, team: str, unit: str, season_target: int,
                     off_pre, def_pre):
    """Rating for an unplayed game in ``season_target``: all the team's played games count."""
    (on, os_, ov), (dn, ds, dv) = prep.obs(side, p)
    if unit == "off":
        rows = prep.series.get(team, np.array([], int))
        n, s, v, K = on, os_ - on * def_pre, ov, p.K_off
    else:
        rows = np.where(prep.def_team == team)[0]
        n, s, v, K = dn, ds - dn * off_pre, dv, p.K_def
    if not len(rows):
        return 0.0, 0.0
    tk = np.concatenate([prep.season[rows], [season_target]])
    est, ne = _rate_series(rows, n, s, v, prep.season, K, p, target_seasons=tk)
    return float(est[-1]), float(ne[-1])


# --------------------------------------------------------------------------- tuning
def score(prep: _Prep, side: str, p: SideParams, seasons=(TUNE_FIRST, TUNE_THROUGH)) -> tuple[float, float, int]:
    """Weighted squared error predicting each game's EPA per play (minus the league mean) from
    off_pre + def_pre, on games in ``seasons``. Fixed target (independent of the settings): all of
    the starter's dropbacks (pass, regular-starter games only) or all designed runs (run).
    Returns (loss, loss of the league-average prediction, n games)."""
    off_pre, def_pre, *_ = ratings(prep, side, p)
    g = prep.g
    if side == "pass":
        n = g["db_n0"] + g["db_n1"]
        y = (g["db_s0"] + g["db_s1"]) / np.maximum(n, 1) - prep.lg_pass
        keep = ~prep.qb_change
    else:
        n = g["run_n0"] + g["run_n1"]
        y = (g["run_s0"] + g["run_s1"]) / np.maximum(n, 1) - prep.lg_run
        keep = np.ones(prep.N, bool)
    keep &= (prep.season >= seasons[0]) & (prep.season <= seasons[1]) & (n > 0)
    pred = off_pre + def_pre
    loss = float((n[keep] * (y[keep] - pred[keep]) ** 2).sum())
    loss0 = float((n[keep] * y[keep] ** 2).sum())
    return loss, loss0, int(keep.sum())


GRID = {
    "K_off": [100, 150, 200, 300, 450, 700, 1000],
    "K_def": [100, 150, 200, 300, 450, 700, 1000],
    "halflife": [4, 6, 8, 10, 14, 20, 30],
    "season_carry": [0.3, 0.45, 0.6, 0.75, 0.9, 1.0],
    "garbage_w": [0.1, 0.25, 0.5, 0.75, 1.0],
    "backup_w": [0.0, 0.15, 0.3, 0.5, 0.75, 1.0],
}


def tune(prep: _Prep, side: str, start: SideParams, rounds: int = 3, log=print) -> tuple[SideParams, dict]:
    """Coordinate descent over GRID (each setting in turn, best grid value, repeat)."""
    names = [k for k in GRID if not (side == "run" and k == "backup_w")]
    best = start
    best_loss, loss0, n = score(prep, side, best)
    for r in range(rounds):
        changed = False
        for k in names:
            for val in GRID[k]:
                if getattr(best, k) == val:
                    continue
                cand = replace(best, **{k: float(val)})
                loss, _, _ = score(prep, side, cand)
                if loss < best_loss - 1e-9:
                    best, best_loss, changed = cand, loss, True
            log(f"  [{side}] round {r + 1} {k}={getattr(best, k)} skill={1 - best_loss / loss0:.4f}")
        if not changed:
            break
    return best, {"loss": best_loss, "loss_league_avg": loss0, "skill": 1 - best_loss / loss0, "n_games": n}


def tune_all(before: dt.date, log=print) -> dict:
    """Tuned settings for pass and run. Uses only games before ``before`` and in the tuning seasons."""
    key = cache.value_key(str(before), TUNE_FIRST, TUNE_THROUGH, GRID, asdict(DEFAULT["pass"]), asdict(DEFAULT["run"]),
                          cache.src_key(sys.modules[__name__]))

    def make():
        prep = _Prep(load_team_games(before))
        out = {}
        for side in ("pass", "run"):
            p, info = tune(prep, side, DEFAULT[side], log=log)
            out[side] = {"params": asdict(p), **info}
        return out

    return cache.get_or_make("team_ratings_tuned", key, make)


# --------------------------------------------------------------------------- the table
def build_table(params: dict[str, SideParams], before: dt.date | None = None,
                schedule_through: dt.date | None = None) -> pl.DataFrame:
    """Pregame ratings for every (game, team) in the schedules: played games from the walk-forward
    passes, unplayed games (or games without play-by-play) from all played games before them.

    ``before``: only play-by-play from games before this date is used (walk-forward tests).
    Rows: game_id, team, opp, home (1/0/neutral -> 0.5 not used here), season, week, gameday, and
    off_pass, def_pass, off_run, def_run (+ n_eff), starter_qb, regular_qb, qb_change, asof_last_game."""
    tg = load_team_games(before)
    prep = _Prep(tg)
    res = {side: ratings(prep, side, params[side]) for side in ("pass", "run")}
    t = prep.tg
    key_off = {(gid, tm): i for i, (gid, tm) in enumerate(zip(t["game_id"].to_list(), t["posteam"].to_list()))}
    # last played game date per team, in order (for asof and for unplayed games)
    sched = pl.concat([pl.read_parquet(RAW / "schedules" / f"{s}.parquet",
                                       columns=["game_id", "season", "week", "game_type", "gameday",
                                                "home_team", "away_team", "location"])
                       for s in _seasons_on_disk()], how="diagonal_relaxed")
    sched = sched.with_columns(gday=pl.col("gameday").str.to_date())
    if schedule_through is not None:
        sched = sched.filter(pl.col("gday") < schedule_through)
    team_dates = {tm: prep.tg["gdate"].to_numpy()[rows] for tm, rows in prep.series.items()}
    rows_out = []
    fut_cache = {}
    for r in sched.iter_rows(named=True):
        for tm, opp, home in ((r["home_team"], r["away_team"], 1), (r["away_team"], r["home_team"], 0)):
            rec = {"game_id": r["game_id"], "season": r["season"], "week": r["week"], "game_type": r["game_type"],
                   "gameday": r["gday"], "team": tm, "opp": opp, "home": home,
                   "neutral": int(r["location"] == "Neutral")}
            i_off = key_off.get((r["game_id"], tm))     # this team's offense row
            i_def = key_off.get((r["game_id"], opp))    # the opponent's offense row (this team defends)
            played = i_off is not None and i_def is not None
            for side in ("pass", "run"):
                off_pre, def_pre, off_ne, def_ne, _ = res[side]
                if played:
                    rec[f"off_{side}"] = off_pre[i_off]
                    rec[f"off_{side}_neff"] = off_ne[i_off]
                    rec[f"def_{side}"] = def_pre[i_def]
                    rec[f"def_{side}_neff"] = def_ne[i_def]
                else:
                    for unit in ("off", "def"):
                        k = (side, tm, unit, r["season"])
                        if k not in fut_cache:
                            fut_cache[k] = _future_estimate(prep, side, params[side], tm, unit, r["season"],
                                                            off_pre, def_pre)
                        rec[f"{unit}_{side}"], rec[f"{unit}_{side}_neff"] = fut_cache[k]
            dates = team_dates.get(tm, np.array([], dtype="datetime64[D]"))
            prev = dates[dates < np.datetime64(r["gday"])] if len(dates) else dates
            rec["asof_last_game"] = prev.max().astype(object) if len(prev) else None
            if played:
                rec["starter_qb"] = t["starter"][i_off]
                rec["regular_qb"] = t["regular_qb"][i_off]
                rec["qb_change"] = bool(t["qb_change"][i_off])
                rec["played"] = True
            else:
                rec["starter_qb"] = None
                rec["regular_qb"] = None
                rec["qb_change"] = None
                rec["played"] = False
            rows_out.append(rec)
    return pl.DataFrame(rows_out, infer_schema_length=None).sort(["gameday", "game_id", "team"])


def params_from(tuned: dict) -> dict[str, SideParams]:
    return {s: SideParams(**tuned[s]["params"]) for s in ("pass", "run")}


def config_section(tuned: dict, before: dt.date) -> dict:
    """[team_ratings] section for config/pbp_engine.toml."""
    out = {"fit_date": dt.date.today().isoformat(), "data_before": before.isoformat(),
           "tune_seasons": [TUNE_FIRST, TUNE_THROUGH], "unit": "EPA per play vs league average, opponent-adjusted",
           "league_window_days": LEAGUE_WINDOW_DAYS, "regular_qb_window": REGULAR_WINDOW, "passes": N_PASSES}
    for s in ("pass", "run"):
        p = {k: round(float(v), 4) for k, v in tuned[s]["params"].items() if not (s == "run" and k == "backup_w")}
        out[s] = {**p, "skill": round(tuned[s]["skill"], 5), "n_games": tuned[s]["n_games"]}
    return out


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Tune and build the walk-forward team ratings table")
    ap.add_argument("--as-of", default=dt.date.today().isoformat())
    a = ap.parse_args(argv)
    as_of = dt.date.fromisoformat(a.as_of)
    with cache.step("team ratings tune"):
        tuned = tune_all(as_of)
    for s in ("pass", "run"):
        print(s, tuned[s])
    with cache.step("team ratings table"):
        tab = build_table(params_from(tuned), before=as_of)
    tab.write_parquet(OUT)
    print("wrote", OUT, tab.height, "rows")


if __name__ == "__main__":
    main()
