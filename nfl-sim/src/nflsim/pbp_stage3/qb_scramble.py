"""Stage 3: walk-forward per-QB scramble rate (user 2026-12-05).  python -m nflsim.pbp_stage3.qb_scramble [--write]

Per QB and game: scrambles / dropbacks from his earlier games (regular season and playoffs, 2016 on), weight
0.5^(games back / halflife) (last season x carry), shrunk to the league rate of the previous seasons with K
dropbacks. The engine (engine3, usage["scr"]) adds log(rate / league rate) to the scramble logit of the dropback
outcome while the starter is in the game. K, halflife and carry fit on 2019-22 starters by the binomial
log-likelihood of each game's scrambles (leave one season out, one SE: the most shrinkage within one SE of the
best); 2023-24 is the check. Designed runs are already per-QB walk-forward touch shares (usage.py).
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

from . import usage as U
from .backtest import S3_CFG

from . import walkforward as _WF
FIT = _WF.fit((2019, 2020, 2021, 2022))
K_GRID = [25, 50, 100, 200, 400, 800]
H_GRID = [4, 8, 16, 32, None]
C_GRID = [0.25, 0.5, 1.0]


def table() -> pl.DataFrame:
    fr = []
    for s in range(2016, U.LAST):
        d = D.load_pbp(dt.date(s + 1, 3, 1), seasons=[s]).filter(
            (pl.col("qb_dropback") == 1) & (pl.col("play_type") != "no_play"))
        d = d.with_columns(qb=pl.coalesce("passer_player_id", "rusher_player_id")).drop_nulls("qb")
        fr.append(d.group_by("game_id", pl.col("posteam").alias("team"), "qb").agg(
            n=pl.len(), x=(pl.col("qb_scramble").fill_null(0) == 1).sum()))
    t = pl.concat(fr).with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32))
    gd = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet").select("game_id", "gameday")
                    for s in range(2016, U.LAST)]).with_columns(day=pl.col("gameday").str.to_date())
    return t.join(gd.select("game_id", "day"), on="game_id").sort("qb", "day")


def league(t: pl.DataFrame) -> dict:
    s = t.group_by("season").agg(pl.col("x").sum(), pl.col("n").sum()).sort("season")
    xs, ns = dict(zip(s["season"], s["x"])), dict(zip(s["season"], s["n"]))
    return {y: sum(xs[a] for a in xs if a < y) / sum(ns[a] for a in ns if a < y) for y in range(2017, U.LAST + 1)}


class Hist:
    def __init__(self, t: pl.DataFrame):
        self.h = {}
        for (qb,), g in t.group_by(["qb"], maintain_order=True):
            self.h[qb] = (np.array([d.toordinal() for d in g["day"]]), g["season"].to_numpy(), g["x"].to_numpy(),
                          g["n"].to_numpy())

    def sums(self, qb, day, season, h, c):
        hh = self.h.get(qb)
        if hh is None:
            return 0.0, 0.0
        d, se, x, n = hh
        k = np.searchsorted(d, day)
        if k == 0:
            return 0.0, 0.0
        se_, x_, n_ = se[:k][::-1], x[:k][::-1], n[:k][::-1]
        keep = (season - se_) <= 1
        se_, x_, n_ = se_[keep], x_[keep], n_[keep]
        age = np.arange(len(x_))
        w = (0.5 ** (age / h) if h else 1.0) * np.where(se_ == season, 1.0, c)
        return float(np.sum(w * x_)), float(np.sum(w * n_))


def starters(t: pl.DataFrame) -> pl.DataFrame:
    tg = TR.add_qb_flags(TR.load_team_games()).select("game_id", pl.col("posteam").alias("team"), pl.col("starter").alias("qb"))
    return t.join(tg, on=["game_id", "team", "qb"], how="inner")


def rates(ev: pl.DataFrame, hist: Hist, lg: dict, K, h, c) -> np.ndarray:
    out = np.zeros(ev.height)
    for k, (qb, day, s) in enumerate(zip(ev["qb"], ev["day"], ev["season"])):
        sx, sn = hist.sums(qb, day.toordinal(), s, h, c)
        out[k] = (sx + K * lg[s]) / (sn + K)
    return out


def loglik(r, x, n):
    return x * np.log(r) + (n - x) * np.log1p(-r)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    t = table()
    lg = league(t)
    hist = Hist(t)
    ev = starters(t).filter(pl.col("season") >= 2019)
    x, n, se = ev["x"].to_numpy(), ev["n"].to_numpy(), ev["season"].to_numpy()
    grid = list(itertools.product(K_GRID, H_GRID, C_GRID))
    cache = {}
    for (K, h, c) in grid:
        cache[(K, h, c)] = loglik(rates(ev, hist, lg, K, h, c), x, n)
    fit = np.isin(se, FIT)
    _WF.record("qb_scramble", se[fit])   # data coverage (split only)
    # leave one season out over 2019-22: pick by the other three, score on the held-out one
    cv = np.zeros(len(x))
    for hold in FIT:
        tr = fit & (se != hold)
        best = max(grid, key=lambda g: cache[g][tr].sum())
        cv[se == hold] = cache[best][se == hold]
    best = max(grid, key=lambda g: cache[g][fit].sum())
    base = loglik(np.array([lg[s] for s in se]), x, n)
    cands = []
    for g in grid:
        d = cache[best][fit] - cache[g][fit]
        if d.sum() <= d.std(ddof=1) * np.sqrt(fit.sum()):
            cands.append(g)
    pick = sorted(cands, key=lambda g: (-g[0], -(g[1] or 1e9)))[0]      # most shrinkage, longest memory
    chk = se >= 2023
    print(f"starter games {fit.sum()} (2019-22), {chk.sum()} (2023-24); league rate 2019 {lg[2019]:.4f}, 2023 {lg[2023]:.4f}")
    print(f"best on 2019-22 {best}; chosen (one SE, most shrinkage) K={pick[0]}, halflife={pick[1]}, carry={pick[2]}")
    print(f"log-lik gain over league rate per game: CV 2019-22 {(cv[fit] - base[fit]).mean():+.3f}; chosen 2019-22 "
          f"{(cache[pick][fit] - base[fit]).mean():+.3f}, 2023-24 check {(cache[pick][chk] - base[chk]).mean():+.3f} "
          f"(SE {(cache[pick][chk] - base[chk]).std(ddof=1) / np.sqrt(chk.sum()):.3f})")
    r = rates(ev, hist, lg, *pick)
    for lab, m in (("2019-22", fit), ("2023-24", chk)):
        print(f"{lab}: scrambles per starter game actual {x[m].mean():.3f}, league-rate pred {(np.array([lg[s] for s in se[m]]) * n[m]).mean():.3f}, "
              f"per-QB pred {(r[m] * n[m]).mean():.3f}; corr(pred rate, actual rate) {np.corrcoef(r[m], x[m] / n[m])[0, 1]:.2f}")
    if a.write:
        raw = S3_CFG.read_text()
        NL = chr(10)
        if NL + "[qb_scramble]" in raw:
            pre, post = raw.split(NL + "[qb_scramble]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        raw = raw.rstrip(NL) + NL + NL.join([
            "", "[qb_scramble]",
            "# Walk-forward per-QB scramble rate (stage3/qb_scramble.py): shrunk to the previous seasons' league rate",
            "# with K dropbacks; engine3 adds log(rate / league) to the scramble logit while the starter plays.",
            "# Fit 2019-22 starters, binomial log-likelihood, one SE (most shrinkage, longest memory).",
            f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(FIT)}",
            f"K = {pick[0]}", f"halflife = {pick[1] or 0}", f"halflife_none = {str(pick[1] is None).lower()}",
            f"carry = {pick[2]}", "enabled = true"]) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print("wrote [qb_scramble]")
    return 0


def game_shift(games: pl.DataFrame) -> dict:
    """(game_id, team) -> log(starter's walk-forward scramble rate / league rate), from the config."""
    q = tomllib.loads(S3_CFG.read_text()).get("qb_scramble")
    if not q or not q.get("enabled"):
        return {}
    t = table()
    lg = league(t)
    hist = Hist(t)
    from .usage import starters
    tg = starters(games["game_id"].to_list())          # actual starter, else depth-chart QB1 (unplayed games)
    gd = games.select("game_id", day=pl.col("gameday").str.to_date(), season=pl.col("season").cast(pl.Int32))
    ev = tg.join(gd, on="game_id")
    r = rates(ev, hist, lg, q["K"], None if q["halflife_none"] else q["halflife"], q["carry"])
    l_ = np.array([lg[s] for s in ev["season"]])
    off = q.get("engine_offset", 0.0)
    return {(g, tm): float(np.log(a / b)) + off for g, tm, a, b in zip(ev["game_id"], ev["team"], r, l_)}


if __name__ == "__main__":
    raise SystemExit(main())
