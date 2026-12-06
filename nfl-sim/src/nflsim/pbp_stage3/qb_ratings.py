"""Stage 3, item 1: walk-forward QB ratings, for games where the starting QB isn't the team's regular starter.

Unit: opponent-adjusted EPA per dropback (passes, sacks, scrambles) minus the league mean: the same unit as
the team's ``off_pass`` rating (``nflsim.pbp_engine.team_ratings``), so a gap between two QBs moves the
team's pass offense directly.

How a rating is built (shared rating code ``nflsim.ratings.engine.run_ctx``):
  - Observations: one per (game, QB) with at least one dropback, on any team (the rating follows the QB).
    Dropback EPA minus the trailing league mean, minus the defending team's pregame pass-defense rating
    (opponent adjustment, Stage 2 team ratings). Garbage-time dropbacks (pre-snap WP outside 10-90%) count
    ``garbage_w`` of a play.
  - Recency: weight 0.5 ** (games ago / halflife), counted in the QB's own games; an earlier season keeps
    ``season_carry`` of its weight.
  - Shrinkage with strength K dropbacks toward a prior: a mean per draft group (round 1, rounds 2-3,
    rounds 4-7, undrafted) plus a slope per year in the league (capped at EXP_CAP). A QB with no draft
    record (or no rookie season) gets the mean of the group priors.
  - Every rating uses games before the target date only (walk-forward; ``tests/test_pbp_stage3_qb.py``).

QB-change game: the team's pass offense moves by lam x (starter's rating - regular starter's rating), both
as of the game date. The regular starter is Stage 2's ``regular_qb`` (team_ratings.add_qb_flags).

Fitting (``fit``): K, halflife, season_carry and garbage_w by coordinate descent on a grid, predicting each
QB-game's opponent-adjusted EPA per dropback (all of the QB's dropbacks in the game, weighted by their
number); the prior's coefficients are solved exactly (weighted least squares; the rating is linear in the
prior); lam by weighted least squares on QB-change team-games: the starter's EPA per dropback minus the
team's pregame off_pass, against the gap. Fit seasons and check seasons never overlap (stage plan).
"""
from __future__ import annotations

import datetime as dt
import sys
from dataclasses import dataclass, replace

import numpy as np
import polars as pl

from nflsim.pbp_engine import cache
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.data import RAW
from nflsim.ratings.engine import RatingConfig, run_ctx

GROUPS = ["round1", "round2_3", "round4_7", "undrafted"]
EXP_CAP = 4                  # years in the league beyond this add nothing to the prior
from . import walkforward as _WF
FIT_SEASONS = _WF.fit((2019, 2020, 2021, 2022))
CHECK_SEASONS = _WF.check((2023, 2024))


@dataclass(frozen=True)
class QBParams:
    K: float = 300.0
    halflife: float | None = 20.0
    season_carry: float = 0.7
    garbage_w: float = 0.5
    prior: str = "group_exp"      # group_exp | group | one


PRIOR_COLS = {"group_exp": GROUPS + ["exp"], "group": GROUPS, "one": ["one"]}
GRID = {"K": [50, 100, 200, 300, 450, 700, 1000, 1500],
        "halflife": [5, 10, 20, 40, 80, None],
        "season_carry": [0.3, 0.5, 0.7, 0.85, 1.0],
        "garbage_w": [0.1, 0.25, 0.5, 0.75, 1.0]}


# --------------------------------------------------------------------------- data
_COLS = ["game_id", "play_id", "season", "season_type", "game_date", "posteam", "defteam", "qb_dropback",
         "qb_spike", "two_point_attempt", "down", "epa", "wp", "passer_player_id", "rusher_player_id"]


def load_qb_games(before: dt.date | None = None) -> pl.DataFrame:
    seasons = TR._seasons_on_disk()
    files = [RAW / "pbp" / f"{s}.parquet" for s in seasons]
    key = cache.value_key(str(before), seasons, cache.files_key(files), cache.src_key(_qb_games))
    return cache.get_or_make("s3_qb_games", key, lambda: _qb_games(seasons, before), kind="parquet")


def _qb_games(seasons, before) -> pl.DataFrame:
    """One row per (game, offense, QB): dropback count, EPA sum and sum of squares, split by garbage time."""
    d = pl.concat([pl.read_parquet(RAW / "pbp" / f"{s}.parquet", columns=_COLS) for s in seasons],
                  how="diagonal_relaxed").filter(pl.col("season_type").is_in(["REG", "POST"]))
    d = d.with_columns(gdate=pl.col("game_date").str.to_date())
    if before is not None:
        d = d.filter(pl.col("gdate") < before)
    d = d.filter(pl.col("posteam").is_not_null() & pl.col("epa").is_not_null() & pl.col("down").is_not_null()
                 & (pl.col("two_point_attempt").fill_null(0) == 0)
                 & (pl.col("qb_dropback").fill_null(0) == 1) & (pl.col("qb_spike").fill_null(0) == 0))
    d = d.with_columns(qb=pl.coalesce("passer_player_id", "rusher_player_id"),
                       garb=((pl.col("wp") < 0.1) | (pl.col("wp") > 0.9)).fill_null(False)).filter(pl.col("qb").is_not_null())
    e = pl.col("epa")
    out = []
    for g, k in ((False, "0"), (True, "1")):
        m = pl.col("garb") == g
        out += [m.cast(pl.Float64).sum().alias(f"n{k}"), pl.when(m).then(e).otherwise(0.0).sum().alias(f"s{k}"),
                pl.when(m).then(e * e).otherwise(0.0).sum().alias(f"q{k}")]
    return (d.group_by(["game_id", "posteam", "qb"]).agg(pl.col("season").first(), pl.col("gdate").first(),
                                                          pl.col("defteam").first(), *out)
            .sort(["gdate", "game_id", "posteam", "qb"]))


def team_context(pass_params: TR.SideParams, before: dt.date | None = None) -> pl.DataFrame:
    """Per (game, offense): the team's pregame off_pass, the defense's pregame def_pass, the league mean EPA
    per dropback, the starter, the regular starter and the QB-change flag (Stage 2 definitions)."""
    tg = TR.load_team_games(before)
    prep = TR._Prep(tg)
    off_pre, def_pre, *_ = TR.ratings(prep, "pass", pass_params)
    t = prep.tg
    return t.select("game_id", "posteam", "defteam", "season", "gdate", "starter", "regular_qb", "qb_change").with_columns(
        off_pass=pl.Series(off_pre), opp_def_pass=pl.Series(def_pre), lg_pass=pl.Series(prep.lg_pass),
        db_n=pl.Series(prep.g["db_n0"] + prep.g["db_n1"]), db_s=pl.Series(prep.g["db_s0"] + prep.g["db_s1"]))


def qb_meta() -> dict:
    """gsis id -> (draft group, rookie season or None)."""
    p = pl.read_parquet(RAW / "players" / "players.parquet",
                        columns=["gsis_id", "draft_round", "draft_year", "rookie_season"])
    out = {}
    for gid, rnd, dy, rk in p.iter_rows():
        if gid is None:
            continue
        g = ("undrafted" if rnd is None else "round1" if rnd == 1 else "round2_3" if rnd <= 3 else "round4_7")
        if rnd is None and dy is None and rk is None:
            g = None
        out[gid] = (g, rk if rk is not None else dy)
    return out


# --------------------------------------------------------------------------- ratings
class Prep:
    def __init__(self, qg: pl.DataFrame, ctx: pl.DataFrame):
        j = qg.join(ctx.select("game_id", "posteam", "opp_def_pass", "lg_pass"), on=["game_id", "posteam"], how="inner")
        j = j.sort(["gdate", "game_id", "posteam", "qb"])
        self.df = j
        self.n0, self.n1 = j["n0"].to_numpy(), j["n1"].to_numpy()
        lg, dp = j["lg_pass"].to_numpy(), j["opp_def_pass"].to_numpy()
        # deviation sums, opponent-adjusted: EPA - league mean - defense rating, per dropback
        self.d0 = j["s0"].to_numpy() - (lg + dp) * self.n0
        self.d1 = j["s1"].to_numpy() - (lg + dp) * self.n1
        self.v0, self.v1 = j["q0"].to_numpy(), j["q1"].to_numpy()
        self.season = j["season"].to_numpy()
        self.ord = np.array([x.toordinal() for x in j["gdate"].to_list()])
        self.qb = j["qb"].to_numpy()
        self.rows = {}
        for i, q in enumerate(self.qb):
            self.rows.setdefault(q, []).append(i)
        self.rows = {q: np.array(r) for q, r in self.rows.items()}
        self.meta = qb_meta()

    def prior_x(self, qb: str, season: int, kind: str) -> np.ndarray:
        g, rk = self.meta.get(qb, (None, None))
        exp = min(max(season - rk, 0), EXP_CAP) if rk is not None else None
        if kind == "one":
            return np.array([1.0])
        x = np.zeros(len(GROUPS)) if g is not None else np.full(len(GROUPS), 1.0 / len(GROUPS))
        if g is not None:
            x[GROUPS.index(g)] = 1.0
        if kind == "group":
            return x
        return np.concatenate([x, [exp if exp is not None else EXP_CAP / 2]])

    def rate(self, qb: str, before_ord: int, season: int, p: QBParams) -> tuple[float, float]:
        """(rating with prior 0, prior coefficient K / (n_eff + K)) for ``qb`` from games before the date."""
        r = self.rows.get(qb)
        r = r[self.ord[r] < before_ord] if r is not None else np.array([], int)
        if not len(r):
            return 0.0, 1.0
        gw = p.garbage_w
        n = self.n0[r] + gw * self.n1[r]
        s = self.d0[r] + gw * self.d1[r]
        v = self.v0[r] + gw * self.v1[r]
        sk = self.season[r]
        res = run_ctx(n, s, v, [(sk, np.concatenate([sk, [season]]), p.season_carry)],
                      RatingConfig(K=p.K, halflife=p.halflife), 0.0)
        return float(res["est"][-1]), float(p.K / (res["n_eff"][-1] + p.K))

    def rate_rows(self, p: QBParams) -> tuple[np.ndarray, np.ndarray]:
        """Pregame (prior-0 rating, prior coefficient) for every row, each QB's series in one pass."""
        gw = p.garbage_w
        est0 = np.zeros(len(self.qb))
        B = np.ones(len(self.qb))
        cfg = RatingConfig(K=p.K, halflife=p.halflife)
        for q, r in self.rows.items():
            n = self.n0[r] + gw * self.n1[r]
            s = self.d0[r] + gw * self.d1[r]
            v = self.v0[r] + gw * self.v1[r]
            sk = self.season[r]
            res = run_ctx(n, s, v, [(sk, np.concatenate([sk, sk[-1:]]), p.season_carry)], cfg, 0.0)
            est0[r] = res["est"][:-1]
            B[r] = p.K / (res["n_eff"][:-1] + p.K)
        return est0, B


def _wls(X, y, w, ridge=1e-9):
    A = (X * w[:, None]).T @ X + ridge * np.eye(X.shape[1])
    return np.linalg.solve(A, (X * w[:, None]).T @ y)


def qb_game_loss(prep: Prep, p: QBParams, seasons) -> tuple[float, np.ndarray, int]:
    """Weighted squared error predicting each QB-game's opponent-adjusted EPA per dropback in ``seasons``;
    the prior's coefficients are solved exactly. Returns (loss per dropback, prior coefficients, n rows)."""
    est0, B = prep.rate_rows(p)
    n = prep.n0 + prep.n1
    y = np.where(n > 0, (prep.d0 + prep.d1) / np.maximum(n, 1), 0.0)
    keep = np.isin(prep.season, list(seasons)) & (n > 0)
    X = np.array([prep.prior_x(q, s, p.prior) for q, s in zip(prep.qb[keep], prep.season[keep])])
    theta = _wls(B[keep][:, None] * X, y[keep] - est0[keep], n[keep])
    res = y[keep] - est0[keep] - B[keep] * (X @ theta)
    return float((n[keep] * res ** 2).sum() / n[keep].sum()), theta, int(keep.sum())


def tune(prep: Prep, seasons, start: QBParams, rounds: int = 3, fixed=(), log=print) -> tuple[QBParams, np.ndarray]:
    best = start
    best_loss, theta, _ = qb_game_loss(prep, best, seasons)
    for _ in range(rounds):
        improved = False
        for name, vals in GRID.items():
            if name in fixed:
                continue
            for v in vals:
                cand = replace(best, **{name: v})
                if cand == best:
                    continue
                loss, th, _ = qb_game_loss(prep, cand, seasons)
                if loss < best_loss - 1e-12:
                    best, best_loss, theta, improved = cand, loss, th, True
        log(f"    tune {seasons}: {best} loss {best_loss:.5f}")
        if not improved:
            break
    return best, theta


# --------------------------------------------------------------------------- QB-change games
def change_rows(prep: Prep, ctx: pl.DataFrame, p: QBParams, theta: np.ndarray, seasons=None) -> pl.DataFrame:
    """Per QB-change team-game: starter and regular-starter ratings as of the game date, the gap, and the
    target (starter's opponent-adjusted EPA per dropback minus the team's pregame off_pass)."""
    c = ctx.filter(pl.col("qb_change") & pl.col("regular_qb").is_not_null() & pl.col("starter").is_not_null())
    if seasons is not None:
        c = c.filter(pl.col("season").is_in(list(seasons)))
    qg = prep.df.select("game_id", "posteam", "qb", "n0", "n1", "s0", "s1")
    c = c.join(qg, left_on=["game_id", "posteam", "starter"], right_on=["game_id", "posteam", "qb"], how="left")
    out = []
    for r in c.iter_rows(named=True):
        o = r["gdate"].toordinal()
        rs = []
        for q in (r["starter"], r["regular_qb"]):
            e0, b = prep.rate(q, o, r["season"], p)
            rs.append(e0 + b * float(prep.prior_x(q, r["season"], p.prior) @ theta))
        n = (r["n0"] or 0) + (r["n1"] or 0)
        y = ((r["s0"] or 0) + (r["s1"] or 0)) / n - r["lg_pass"] - r["opp_def_pass"] - r["off_pass"] if n else np.nan
        out.append({"game_id": r["game_id"], "team": r["posteam"], "season": r["season"], "starter": r["starter"],
                    "regular_qb": r["regular_qb"], "r_starter": rs[0], "r_regular": rs[1], "gap": rs[0] - rs[1],
                    "y": y, "n": n})
    return pl.DataFrame(out, infer_schema_length=None)


def _gap_arrays(ch: pl.DataFrame):
    d = ch.filter((pl.col("n") > 0) & pl.col("y").is_finite())
    return d["gap"].to_numpy(), d["y"].to_numpy(), d["n"].to_numpy()


def fit_lambda(ch: pl.DataFrame, intercept: bool = False) -> tuple[float, float, float, float]:
    """(lam, se, c, se_c): y = c + lam x gap by dropback-weighted least squares (c = 0 unless ``intercept``);
    sandwich standard errors."""
    g, y, n = _gap_arrays(ch)
    X = np.column_stack([g, np.ones_like(g)]) if intercept else g[:, None]
    b = _wls(X, y, n, ridge=0.0)
    res = y - X @ b
    A = np.linalg.inv((X * n[:, None]).T @ X)
    M = (X * (n * res)[:, None]).T @ (X * (n * res)[:, None])
    se = np.sqrt(np.diag(A @ M @ A))
    return float(b[0]), float(se[0]), float(b[1]) if intercept else 0.0, float(se[1]) if intercept else 0.0


def gap_loss(ch: pl.DataFrame, lam: float, c: float = 0.0) -> np.ndarray:
    """Per row: dropbacks x (y - c - lam x gap)^2 (sum / total dropbacks = loss per dropback)."""
    g, y, n = _gap_arrays(ch)
    return n * (y - c - lam * g) ** 2
