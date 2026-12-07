"""Stage 3: goal-line carries and red-zone targets (user 2026-12-05).  python -m nflsim.pbp_stage3.goal_line [--write]

The plain touch shares are the same everywhere on the field, but inside the 10 the starting QB takes about twice
his overall share of designed carries (sneaks, designed runs) and TEs get more red-zone targets. engine3 adjusts
the shares on a play:
- designed run with the ball at the opponent's 10 or closer, starter in: the QB1 slot gets the starter's
  walk-forward share of his team's inside-10 designed carries (`q`, per QB, shrunk toward the league starter rate
  with K carries; weight 0.5^(games back / halflife), last season x carry). The other slots keep their plain
  shares times a class multiplier (RB1, RB2, rest), scaled to 1 - q. With the starter out only the multipliers
  apply.
- pass with the ball at the 20 or closer: target shares times a multiplier per slot group (WR1, WR2, WR3+, TE1,
  TE2+, RB), renormalized.
Fit on 2019-22 (per-QB settings by binomial log-likelihood, leave one season out, one SE toward more shrinkage;
multipliers by matching each class's inside-10 carries / red-zone targets given the calibrated plain shares);
judged by the anytime-TD calibration tables, checked 2023-24.
"""
from __future__ import annotations

import argparse
import datetime as dt
import itertools
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.engine import SLOTS

from . import qb_scramble as QS
from . import usage as U
from .backtest import S3_CFG

from . import walkforward as _WF
FIT = _WF.fit((2019, 2020, 2021, 2022))
GL_YL, RZ_YL = 10, 20
K_GRID = [5, 10, 20, 40, 80, 160]
H_GRID = [8, 16, 32, None]
C_GRID = [0.25, 0.5, 1.0]
CAR_CLS = ["RB1", "RB2", "rest"]                                  # multipliers for non-QB carry slots
TGT_GRP = ["WR1", "WR2", "WR3+", "TE1", "TE2+", "RB"]             # = engine3 SLOT_GROUP 0-5
SLOT_GROUP = [5, 5, 5, 5, 5, 5, 0, 1, 2, 2, 2, 3, 4, 4]
_CLS_GRP = {"WR1": 0, "WR2": 1, "WR3": 2, "WR4+": 2, "TE1": 3, "TE2+": 4, "RB1": 5, "RB2": 5, "RB3+FB": 5}


def qb_table(data: U.Data) -> pl.DataFrame:
    """Per starter game: x = his inside-10 designed carries, n = his team's (all players), with game day."""
    t = data.t.filter((pl.col("kind") == 0) & (pl.col("yardline_100") <= GL_YL))
    n = t.group_by("game_id", "team").len("n")
    st = TR.add_qb_flags(TR.load_team_games()).select("game_id", pl.col("posteam").alias("team"),
                                                       pl.col("starter").alias("qb")).drop_nulls("qb")
    x = t.join(st, on=["game_id", "team"]).filter(pl.col("player_id") == pl.col("qb")).group_by("game_id", "team").len("x")
    g = st.join(n, on=["game_id", "team"], how="left").join(x, on=["game_id", "team"], how="left").fill_null(0)
    g = g.with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32))
    seasons = sorted(set(g["season"].to_list()))
    gd = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet").select("game_id", "gameday")
                    for s in seasons if (D.RAW / "schedules" / f"{s}.parquet").exists()])
    g = g.join(gd.with_columns(day=pl.col("gameday").str.to_date()).select("game_id", "day"), on="game_id")
    return g.sort("qb", "day")


def league(g: pl.DataFrame) -> dict:
    s = g.group_by("season").agg(pl.col("x").sum(), pl.col("n").sum())
    xs, ns = dict(zip(s["season"], s["x"])), dict(zip(s["season"], s["n"]))
    return {y: sum(v for a, v in xs.items() if a < y) / sum(v for a, v in ns.items() if a < y)
            for y in range(min(xs) + 1, max(xs) + 3)}


def rates(ev: pl.DataFrame, hist: QS.Hist, lg: dict, K, h, c) -> np.ndarray:
    return QS.rates(ev, hist, lg, K, h, c)


def fit_qb(g: pl.DataFrame, log=print) -> tuple:
    lg, hist = league(g), QS.Hist(g)
    ev = g.filter((pl.col("season") >= 2019) & (pl.col("season") <= _WF.last()) & (pl.col("n") > 0))
    x, n, se = ev["x"].to_numpy(), ev["n"].to_numpy(), ev["season"].to_numpy()
    grid = list(itertools.product(K_GRID, H_GRID, C_GRID))
    ll = {gr: QS.loglik(np.clip(rates(ev, hist, lg, *gr), 1e-4, 1 - 1e-4), x, n) for gr in grid}
    fit = np.isin(se, FIT)
    _WF.record("goal_line_usage", se[fit])   # data coverage (split only)
    best = max(grid, key=lambda gr: ll[gr][fit].sum())
    cands = [gr for gr in grid if (ll[best][fit] - ll[gr][fit]).sum()
             <= (ll[best][fit] - ll[gr][fit]).std(ddof=1) * np.sqrt(fit.sum())]
    pick = sorted(cands, key=lambda gr: (-gr[0], -(gr[1] or 1e9)))[0]
    base = QS.loglik(np.array([lg[s] for s in se]), x, n)
    chk = se >= 2023
    log(f"QB inside-10 share: league rate 2019 {lg[2019]:.3f}, 2023 {lg[2023]:.3f}; best {best}, chosen {pick}; "
        f"log-lik gain per game over the league rate: 2019-22 {(ll[pick][fit] - base[fit]).mean():+.3f}, "
        f"2023-24 {(ll[pick][chk] - base[chk]).mean():+.3f} (SE {(ll[pick][chk] - base[chk]).std(ddof=1) / np.sqrt(chk.sum()):.3f})")
    return pick, lg


def _rows(data: U.Data, seasons) -> tuple:
    games = data.t.filter(pl.col("season").is_in(list(seasons)))["game_id"].unique().to_list()
    prep = U.Prep(data, games)
    F, other = U.calibration()
    st = U.settings("plain")
    S = {}
    for k, nm in enumerate(U.KINDS):
        prior, h, c, K1, K2 = st[nm]
        raw = U._shares(prep, h, c, K1, K2, False, prior)[:, k, :]
        o = np.array([other[int(s)][k] for s in prep.tg_season])
        S[k] = U.normalize(prep, raw, k, F[:, k], o)[:, 0]
    ev = prep.ev.with_columns(s_car=pl.Series(S[0]), s_tgt=pl.Series(S[1]), grp=pl.Series(prep.grp))
    t = data.t.filter(pl.col("game_id").is_in(games))
    c10 = t.filter((pl.col("kind") == 0) & (pl.col("yardline_100") <= GL_YL))
    trz = t.filter((pl.col("kind") == 1) & (pl.col("yardline_100") <= RZ_YL))
    ev = ev.join(c10.group_by("game_id", "player_id").len("y10"), on=["game_id", "player_id"], how="left").join(
        trz.group_by("game_id", "player_id").len("yrz"), on=["game_id", "player_id"], how="left").fill_null(0)
    T10 = c10.group_by("game_id", pl.col("team")).len("T10")
    return ev, T10


def fit_multipliers(data: U.Data, log=print) -> tuple[np.ndarray, np.ndarray]:
    ev, T10 = _rows(data, FIT)
    _WF.record("goal_line_usage", ev["season"].to_numpy())   # data coverage (split only)
    cls = ev["cls"].to_numpy()
    names = np.array(U.CLS)[cls]
    # carries: per team-game, non-QB inside-10 carries split by (plain share x multiplier) over RB1 / RB2 / rest
    car = ev.with_columns(c=pl.when(pl.col("cls") == U.CLS.index("RB1")).then(0).when(pl.col("cls") == U.CLS.index("RB2"))
                          .then(1).when(pl.col("cls") == 0).then(-1).otherwise(2))
    tg = car.group_by("game_id", "team").agg(
        *[pl.col("s_car").filter(pl.col("c") == j).sum().alias(f"s{j}") for j in range(3)],
        sq=pl.col("s_car").filter(pl.col("c") == -1).sum(),
        *[pl.col("y10").filter(pl.col("c") == j).sum().alias(f"y{j}") for j in range(3)],
        yq=pl.col("y10").filter(pl.col("c") == -1).sum()).join(T10, on=["game_id", "team"], how="inner")
    s = np.column_stack([tg[f"s{j}"].to_numpy() for j in range(2)] + [1 - tg["sq"].to_numpy() - tg["s0"].to_numpy() - tg["s1"].to_numpy()])
    y = np.column_stack([tg[f"y{j}"].to_numpy() for j in range(2)])
    N = tg["T10"].to_numpy() - tg["yq"].to_numpy()
    y = np.column_stack([y, N - y.sum(1)])
    m = np.ones(3)
    for _ in range(200):
        pred = N[:, None] * s * m / np.maximum((s * m).sum(1, keepdims=True), 1e-12)
        m = m * y.sum(0) / pred.sum(0)
        m = m / m[0]
    log("inside-10 carries (2019-22): actual " + ", ".join(f"{c} {v:.0f}" for c, v in zip(CAR_CLS, y.sum(0)))
        + "; multipliers " + ", ".join(f"{c} {v:.3f}" for c, v in zip(CAR_CLS, m)))
    # targets: red-zone targets of tracked rows split by (plain share x group multiplier)
    gi = np.array([_CLS_GRP.get(nm, -1) for nm in names])
    e2 = ev.with_columns(g=pl.Series(gi)).filter(pl.col("g") >= 0)
    w = e2.group_by("game_id", "team").agg(*[pl.col("s_tgt").filter(pl.col("g") == j).sum().alias(f"s{j}") for j in range(6)],
                                           *[pl.col("yrz").filter(pl.col("g") == j).sum().alias(f"y{j}") for j in range(6)])
    s = np.column_stack([w[f"s{j}"].to_numpy() for j in range(6)])
    y = np.column_stack([w[f"y{j}"].to_numpy() for j in range(6)])
    N = y.sum(1)
    r = np.ones(6)
    for _ in range(200):
        pred = N[:, None] * s * r / np.maximum((s * r).sum(1, keepdims=True), 1e-12)
        r = r * y.sum(0) / np.maximum(pred.sum(0), 1e-9)
        r = r / r[0]
    log("red-zone targets (2019-22): actual " + ", ".join(f"{c} {v:.0f}" for c, v in zip(TGT_GRP, y.sum(0)))
        + "; multipliers " + ", ".join(f"{c} {v:.3f}" for c, v in zip(TGT_GRP, r)))
    return m, r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    data = U.Data(U.cutoffs(), log=lambda *x: None)
    g = qb_table(data)
    pick, lg = fit_qb(g)
    m, r = fit_multipliers(data)
    if a.write:
        raw, NL = S3_CFG.read_text(), chr(10)
        if NL + "[goal_line_usage]" in raw:
            pre, post = raw.split(NL + "[goal_line_usage]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        raw = raw.rstrip(NL) + NL + NL.join([
            "", "[goal_line_usage]",
            "# Goal-line carries / red-zone targets (stage3/goal_line.py, user 2026-12-05): per-QB walk-forward share of",
            "# team designed carries at the 10 or closer (shrunk to the league starter rate with K carries), RB1/RB2/rest",
            "# carry multipliers there, red-zone (20 or closer) target multipliers by slot group. Fit 2019-22.",
            f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(FIT)}",
            f"K = {pick[0]}", f"halflife = {pick[1] or 0}", f"halflife_none = {str(pick[1] is None).lower()}",
            f"carry = {pick[2]}",
            "car_mult = [" + ", ".join(f"{v:.4f}" for v in m) + "]    # " + ", ".join(CAR_CLS),
            "tgt_mult = [" + ", ".join(f"{v:.4f}" for v in r) + "]    # " + ", ".join(TGT_GRP),
            "enabled = true"]) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print("wrote [goal_line_usage]")
    return 0


def game_inputs(games: pl.DataFrame, data: U.Data | None = None) -> tuple[dict, np.ndarray, np.ndarray] | None:
    """(game_id, team) -> the starter's inside-10 share q; per-slot carry multipliers (14,); per-slot target
    multipliers (14,). None when disabled."""
    q = tomllib.loads(S3_CFG.read_text()).get("goal_line_usage")
    if not q or not q.get("enabled"):
        return None
    data = data or U.Data(U.cutoffs(), log=lambda *x: None)
    g = qb_table(data)
    lg, hist = league(g), QS.Hist(g)
    st = U.starters(games["game_id"].to_list())         # actual starter, else depth-chart QB1 (unplayed games)
    ev = st.join(games.select("game_id", day=pl.col("gameday").str.to_date(), season=pl.col("season").cast(pl.Int32)),
                 on="game_id")
    r = rates(ev, hist, lg, q["K"], None if q["halflife_none"] else q["halflife"], q["carry"])
    qd = {(gg, t): float(v) for gg, t, v in zip(ev["game_id"], ev["team"], r)}
    cm = np.array(q["car_mult"])
    car = np.array([0.0, cm[2]] + [cm[0] if s == "RB1" else cm[1] if s == "RB2" else cm[2] for s in SLOTS[2:]])
    tgt = np.array(q["tgt_mult"])[np.array(SLOT_GROUP)]
    return qd, car, tgt


if __name__ == "__main__":
    raise SystemExit(main())
