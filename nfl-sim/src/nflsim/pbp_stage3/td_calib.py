"""Stage 3: post-hoc anytime-TD calibration for RB1 / RB2 (user 2026-12-05).  python -m nflsim.pbp_stage3.td_calib [--write]

The goal-line usage fix (goal_line.py) moved TE1 and RB2 toward calibration, but RB TD probabilities stay too
high: the engine scores about 9% too many rushing TDs per team-game (frozen v1 red-zone play). Per the user's rule
a post-hoc layer is used only because the model fix did not get there: P' = logistic(a + b logit(P)) per slot, fit
by maximum likelihood on 2019-22 screen re-measure team-games (control + QB-change, plain with the goal-line fix),
checked on 2023-24 by Brier. Applied to forward outputs' P(anytime TD) only; sims are unchanged.
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib

import numpy as np
import polars as pl

from . import remeasure as RM
from .backtest import OUT, S3_CFG
from . import walkforward as _WF
FIT = _WF.fit((2019, 2020, 2021, 2022))   # walk-forward split: s-3..s-1 (walkforward.py)

SLOTS = ("RB1", "RB2")
ADOPT = ("RB2",)          # decided 2026-12-05 on the 2023-24 check


def _logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def fit_ab(p, y) -> tuple[float, float]:
    z = _logit(p)
    X = np.column_stack([np.ones_like(z), z])
    w = np.array([0.0, 1.0])
    for _ in range(50):
        q = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (y - q)
        H = (X * (q * (1 - q))[:, None]).T @ X
        w = w + np.linalg.solve(H, g)
    return float(w[0]), float(w[1])


def apply(p, a, b):
    return 1 / (1 + np.exp(-(a + b * _logit(np.asarray(p, float)))))


def rows(slot: str, seasons):
    d = pl.concat([pl.read_parquet(OUT / "screen" / f"usage_{g}_plain.parquet") for g in ("ctl", "chg")])
    _, p, y = RM.td_table(d, f"{slot}_anytd", seasons)
    return p, y


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a_ = ap.parse_args(argv)
    out = {}
    for sl in SLOTS:
        p, y = rows(sl, FIT)
        a, b = fit_ab(p, y)
        out[sl] = (a, b)
        pc, yc = rows(sl, range(2023, 2025))
        bs = lambda q, yy: float(np.mean((q - yy) ** 2))
        d_chk = (apply(pc, a, b) - yc) ** 2 - (pc - yc) ** 2
        print(f"{sl}: a {a:+.3f}, b {b:.3f}; mean P 2019-22 {p.mean():.3f} -> {apply(p, a, b).mean():.3f} (actual {y.mean():.3f}); "
              f"Brier 2019-22 {bs(p, y):.4f} -> {bs(apply(p, a, b), y):.4f}; 2023-24 {bs(pc, yc):.4f} -> {bs(apply(pc, a, b), yc):.4f} "
              f"(diff {d_chk.mean():+.4f}, SE {d_chk.std(ddof=1) / np.sqrt(len(d_chk)):.4f}); 2023-24 mean P {pc.mean():.3f} -> "
              f"{apply(pc, a, b).mean():.3f} (actual {yc.mean():.3f})")
        for lo, hi in zip(RM.TD_BINS[:-1], RM.TD_BINS[1:]):
            q = apply(pc, a, b)
            m = (q >= lo) & (q < hi)
            if m.sum() >= 5:
                print(f"    2023-24 calibrated {lo:.1f}-{min(hi, 1):.1f}: {q[m].mean():.2f} vs {yc[m].mean():.2f} (n {m.sum()})")
    if a_.write:
        raw, NL = S3_CFG.read_text(), chr(10)
        if NL + "[td_calibration]" in raw:
            pre, post = raw.split(NL + "[td_calibration]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        raw = raw.rstrip(NL) + NL + NL.join([
            "", "[td_calibration]",
            "# Post-hoc anytime-TD calibration (stage3/td_calib.py, user rule 2026-12-05: only because the goal-line usage",
            "# fix did not get RB1/RB2 there): P' = logistic(a + b logit(P)), fit 2019-22 screen re-measure team-games.",
            "# Applied to forward outputs only; sims unchanged.",
            f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(FIT)}"]
            + ["# RB1 not adopted: its layer fit 2019-22 but worsened the 2023-24 Brier (+0.0031, SE 0.0018); RB1s scored",
               "# more in 2023-24 (0.42 vs 0.38) and the uncalibrated sim was right there."]
            + [f"{sl} = [{a:.4f}, {b:.4f}]" for sl, (a, b) in out.items() if sl in ADOPT]) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print("wrote [td_calibration]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
