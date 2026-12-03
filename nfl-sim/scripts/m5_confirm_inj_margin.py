"""Milestone 5 retest 2b confirmation (pre-registered in SPEC.md): `inj_margin`
on games it was never tested on, i.e. completed games after 2026 week 12.

Report only, not a keep criterion. Runs once at least MIN_GAMES such games are
completed (run `python -m nflsim.refresh` first so results are loaded); before
that it prints how many there are and exits. Same settings as the keep test:
independent mode, QB exits on, pass shock off, 4,000 sims, seed 0, common
random numbers between baseline (qb_split) and candidate.

Usage (from nfl-sim/):  python scripts/m5_confirm_inj_margin.py [--sims 4000] [--force]
Writes data/processed/m5/confirm_inj_margin.json and prints the table.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
AFTER = (2026, 12)
MIN_GAMES = 100


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--force", action="store_true", help="run even with fewer than MIN_GAMES games")
    a = ap.parse_args(argv)
    from nflsim.backtest import walk_forward
    from nflsim.features import read_processed
    from nflsim.team_model import M5Options
    g = read_processed("games")
    new = g[g["label_home_score"].notna() & ((g["season"] > AFTER[0])
                                             | ((g["season"] == AFTER[0]) & (g["week"] > AFTER[1])))]
    print(f"completed games after {AFTER[0]} week {AFTER[1]}: {len(new)} (need {MIN_GAMES})")
    if len(new) < MIN_GAMES and not a.force:
        return 0
    runs = {}
    for name, spec in (("baseline", "qb_split"), ("candidate", "qb_split,key_injuries,inj_margin")):
        print(f"walk-forward: {name} ({spec}) ...", flush=True)
        runs[name], _ = walk_forward(AFTER[0], a.sims, verbose=False, save=False,
                                     m5=M5Options.parse(spec), after=AFTER)
    sys.path.insert(0, str(ROOT / "scripts"))
    import m5_report as R
    ga, gb = R.per_game(runs["baseline"]), R.per_game(runs["candidate"])
    rng = np.random.default_rng(0)
    res = {"run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "after": list(AFTER), "forced": bool(len(new) < MIN_GAMES), "all": R.compare(ga, gb, rng)}
    ids = R.subset_ids("key_injuries", list(runs["candidate"]["game_id"]))
    if ids:
        m = ga["game_id"].isin(ids).to_numpy()
        res["subset_games"] = R.compare(ga[m].reset_index(drop=True), gb[m].reset_index(drop=True), rng)
    out = PROCESSED / "m5" / "confirm_inj_margin.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=2))
    for part in ("all", "subset_games"):
        if part in res:
            r = res[part]
            print(f"  {part:13s} n={r['n']}")
            for k in ("brier", "log_loss", "margin_ae", "total_ae"):
                x = r[k]
                print(f"    {k:9s} {x['base']:.4f} -> {x['cand']:.4f}  delta {x['delta']:+.4f} "
                      f"(95% CI {x['ci95'][0]:+.4f} to {x['ci95'][1]:+.4f})")
    print(f"wrote {out}  (report only: whatever it shows goes in the README)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
