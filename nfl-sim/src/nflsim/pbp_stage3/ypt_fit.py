"""Stage 3: slot-level YAC shift fit (2026-12-05).  python -m nflsim.pbp_stage3.ypt_fit [--live]

Per slot group: shift = (actual receiving yards - sim yards per target x actual targets) / actual receptions, over
the plain0 screen re-measure team-games (plain shares, no shift; control + QB-change). Backtests use the 2019-22 fit
([ypt_calibration]); --live writes a 2019-24 refit for the live v2 config only ([ypt_calibration_live], user
2026-12-05; 2023-24 then no longer a clean check for it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib

import numpy as np
import polars as pl

from .backtest import OUT, S3_CFG

GROUPS = {0: ["WR1"], 1: ["WR2"], 2: ["WR3"], 3: ["TE1"], 5: ["RB1", "RB2"]}     # slot group -> stat prefixes


def fit(seasons) -> np.ndarray:
    d = pl.concat([pl.read_parquet(OUT / "screen" / f"usage_{g}_plain0.parquet") for g in ("ctl", "chg")])
    d = d.filter(pl.col("season").is_in(list(seasons)) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
    out = np.zeros(6)
    for k, sls in GROUPS.items():
        num = den = 0.0
        for sl in sls:
            w = d.filter(pl.col("stat").is_in([f"{sl}_targets", f"{sl}_rec", f"{sl}_rec_yds"])).pivot(
                on="stat", index=["group", "game_id", "team"], values=["mean", "actual"]).drop_nulls()
            ypt = w[f"mean_{sl}_rec_yds"] / w[f"mean_{sl}_targets"]
            ok = w[f"mean_{sl}_targets"] > 0
            num += float((w[f"actual_{sl}_rec_yds"] - ypt * w[f"actual_{sl}_targets"]).filter(ok).sum())
            den += float(w[f"actual_{sl}_rec"].filter(ok).sum())
        out[k] = num / den
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    from . import walkforward as _W
    if _W.SEASON:        # walk-forward split: [ypt_calibration] on F from the split's plain0 fit screens (wf/<s>/fit)
        F_ = _W.prior(_W.SEASON)
        f = fit(F_)
        raw, NL = S3_CFG.read_text(), chr(10)
        if NL + "[ypt_calibration]" in raw:
            pre, post = raw.split(NL + "[ypt_calibration]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        raw = raw.rstrip(NL) + NL + NL.join([
            "", "[ypt_calibration]",
            f"# Slot YAC shift, walk-forward split {_W.SEASON} (stage3/ypt_fit.py): same fit as the 2019-22 backtest section,",
            "# on the split's plain0 fit screens (control + QB-change games of F). TE2+ not calibrated.",
            f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(F_)}",
            "yac_shift = [" + ", ".join(f"{v:.2f}" for v in f) + "]"]) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print(f"split {_W.SEASON}: wrote [ypt_calibration] {np.round(f, 2)} (fit {list(F_)})")
        return 0
    f22, f24 = fit(range(2019, 2023)), fit(range(2019, 2025))
    print("2019-22:", np.round(f22, 2), " config:", tomllib.loads(S3_CFG.read_text())["ypt_calibration"]["yac_shift"])
    print("2019-24:", np.round(f24, 2), " 2023-24 alone:", np.round(fit(range(2023, 2025)), 2))
    if a.live:
        raw, NL = S3_CFG.read_text(), chr(10)
        if NL + "[ypt_calibration_live]" in raw:
            pre, post = raw.split(NL + "[ypt_calibration_live]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        raw = raw.rstrip(NL) + NL + NL.join([
            "", "[ypt_calibration_live]",
            "# Slot YAC shift for the LIVE v2 config only (stage3/ypt_fit.py, user 2026-12-05): same fit as",
            "# [ypt_calibration] on 2019-24 plain0 screen re-measure games. 2023-24 are no longer a clean check for it;",
            "# backtests keep the 2019-22 [ypt_calibration]. TE2+ not calibrated.",
            f'fit_date = "{dt.date.today().isoformat()}"', "fit_seasons = [2019, 2020, 2021, 2022, 2023, 2024]",
            "yac_shift = [" + ", ".join(f"{v:.2f}" for v in f24) + "]"]) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print("wrote [ypt_calibration_live]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
