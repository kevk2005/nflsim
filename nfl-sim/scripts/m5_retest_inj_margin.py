"""Milestone 5 retest 2b: `inj_margin` (rule written in SPEC.md before this ran).

Runs the 2021+ game walk-forward with qb_split + key_injuries + inj_margin, one
process per season chunk. Per-game seeds are drawn as in a single run from 2021
(walk_forward's seed_from_season), so every game gets the same seed as the
baseline `_m5-qb_split` run (common random numbers). Then scores it with the
unchanged keep rule (scripts/m5_report.py, key_injuries subset).

Usage (from nfl-sim/):
    python scripts/m5_retest_inj_margin.py [--sims 4000] [--workers 3]
    python scripts/m5_retest_inj_margin.py --check-seeds   # verify CRN: qb_split 2026 == baseline rows
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
SFX = "_m5-qb_split+key_injuries+inj_margin"
CHUNKS = [(2021, 2022), (2023, 2024), (2025, 2026)]


def run_chunk(args):
    lo, hi, spec, sims = args
    from nflsim.backtest import walk_forward
    from nflsim.team_model import M5Options
    pr, sm = walk_forward(lo, sims, verbose=False, end_season=hi, save=False,
                          m5=M5Options.parse(spec), seed_from_season=2021)
    return pr, sm


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--check-seeds", action="store_true")
    a = ap.parse_args(argv)
    if a.check_seeds:
        pr, _ = run_chunk((2026, 2026, "qb_split,player_avail", a.sims))
        base = pd.read_parquet(PROCESSED / "wf_predictions_m5-qb_split.parquet").set_index("game_id")
        d = (pr.set_index("game_id")["sim_wp"] - base.loc[pr["game_id"], "sim_wp"]).abs()
        print(f"2026 games: {len(pr)}, max |sim_wp diff| vs baseline = {d.max():.6f}")
        return 0 if d.max() < 1e-12 else 1
    with ProcessPoolExecutor(a.workers) as ex:
        parts = list(ex.map(run_chunk, [(lo, hi, "qb_split,key_injuries,inj_margin", a.sims)
                                        for lo, hi in CHUNKS]))
    pr = pd.concat([p for p, _ in parts], ignore_index=True)
    sm = pd.concat([s for _, s in parts], ignore_index=True)
    pr.to_parquet(PROCESSED / f"wf_predictions{SFX}.parquet", index=False)
    sm.to_parquet(PROCESSED / f"wf_sim_samples{SFX}.parquet", index=False)
    conv = pr["inj_converged"].astype(bool)
    miss = (pr["sim_total"] - pr["inj_target_total"]).abs()
    print(f"{len(pr)} games; solver converged in {conv.sum()} ({conv.mean():.1%}); "
          f"|total - target| mean {miss.mean():.3f}, max {miss.max():.3f}; "
          f"mean iterations {pr['inj_iterations'].mean():.1f}")
    sys.path.insert(0, str(ROOT / "scripts"))
    import m5_report
    m5_report.main(["_m5-qb_split", SFX, "key_injuries"])


if __name__ == "__main__":
    sys.exit(main())
