"""Refit the QB-change gap model (lam, c) on 2019-24 pooled, keeping the rating settings and prior from the
2019-22 fit (user decision 2026-12-04): python -m nflsim.pbp_stage3.refit_gap

Rewrites lam / c in config/pbp_stage3.toml (the 2019-22 values are kept as lam_2019_22 / c_2019_22) and notes
that 2023-24 is no longer a clean check for these two settings."""
from __future__ import annotations

import datetime as dt
import tomllib

import numpy as np

from nflsim.pbp_engine import stage2 as S

from . import qb_ratings as Q
from .backtest import CFG, S3_CFG

SEASONS = (2019, 2020, 2021, 2022, 2023, 2024)


def params(q: dict) -> Q.QBParams:
    return Q.QBParams(K=q["K"], halflife=None if q["halflife_none"] else q["halflife"],
                      season_carry=q["season_carry"], garbage_w=q["garbage_w"], prior=q["prior"])


def main() -> int:
    raw = S3_CFG.read_text()
    q = tomllib.loads(raw)["qb_ratings"]
    if "lam_2019_22" in q:
        print("already refit on 2019-24 (lam_2019_22 present); nothing to do")
        return 0
    cfg = tomllib.load(open(CFG, "rb"))
    ctx = Q.team_context(S._side_params(cfg)["pass"])
    prep = Q.Prep(Q.load_qb_games(), ctx)
    ch = Q.change_rows(prep, ctx, params(q), np.array(q["prior_coef"]), SEASONS)
    lam, lam_se, c, c_se = Q.fit_lambda(ch, intercept=True)
    g, y, n = Q._gap_arrays(ch)
    print(f"{len(g)} QB-change team-games, {n.sum():.0f} dropbacks")
    print(f"lam {q['lam']:.3f} -> {lam:.3f} (SE {lam_se:.3f});  c {q['c']:+.4f} -> {c:+.4f} (SE {c_se:.4f})")
    for lab, ss in (("2019-22", Q.FIT_SEASONS), ("2023-24", Q.CHECK_SEASONS)):
        m = np.isin(ch.filter(pl_ok(ch))["season"].to_numpy(), ss)
        print(f"  {lab}: mean y {np.average(y[m], weights=n[m]):+.4f}, mean prediction old "
              f"{np.average(q['c'] + q['lam'] * g[m], weights=n[m]):+.4f}, new {np.average(c + lam * g[m], weights=n[m]):+.4f}")
    head, tail = raw.split("lam = ", 1)
    tail = tail.split("\n", 4)[4] if tail.count("\n") >= 4 else ""
    new = (f"{head}# lam and c refit on 2019-24 pooled on {dt.date.today().isoformat()} (user decision); the rating\n"
           f"# settings and prior above are still the 2019-22 fit. 2023-24 is no longer a clean check for lam and c.\n"
           f"lam = {lam:.6g}\nlam_se = {lam_se:.6g}\nc = {c:.6g}\nc_se = {c_se:.6g}\n"
           f"lam_c_fit_seasons = [{', '.join(map(str, SEASONS))}]\nlam_c_fit_date = \"{dt.date.today().isoformat()}\"\n"
           f"lam_2019_22 = {q['lam']:.6g}\nlam_se_2019_22 = {q['lam_se']:.6g}\nc_2019_22 = {q['c']:.6g}\n"
           f"c_se_2019_22 = {q['c_se']:.6g}\n{tail}")
    tomllib.loads(new)
    S3_CFG.write_text(new)
    return 0


def pl_ok(ch):
    import polars as pl
    return (pl.col("n") > 0) & pl.col("y").is_finite()


if __name__ == "__main__":
    raise SystemExit(main())
