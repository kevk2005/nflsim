"""Milestone 5 item 1c: tune the QB rating's prior strength and recency.

Grid: qb_prior_dropbacks x qb_halflife_games, each scored by a 2018-2020
game walk-forward (the tuning window; 2021+ is never touched here). Each grid
point's features go to data/processed/variants/ (the default tables are left
alone). The chosen point must then pass the keep rule on 2021+ (SPEC.md).

Usage (from nfl-sim/):
    python scripts/tune_m5_qb.py [--m5 qb_split] [--qb-prior fixed|draft] [--sims 4000] [--workers 5]
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DROPBACKS = [125.0, 250.0, 500.0]
HALFLIFE = [8.0, 12.0, 20.0]
PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"


def run_point(args):
    db, hl, prior, m5spec, sims = args
    from nflsim.backtest import evaluate, walk_forward
    from nflsim.features import RatingParams, build_all
    from nflsim.team_model import M5Options
    tag = f"tune_{prior}_db{int(db)}_hl{int(hl)}"
    build_all(params=RatingParams(qb_prior_mode=prior, qb_prior_dropbacks=db, qb_halflife_games=hl),
              tag=tag, verbose=False)
    pr, _ = walk_forward(2018, sims, verbose=False, end_season=2020, save=False,
                         m5=M5Options.parse(m5spec), features_tag=tag)
    e = evaluate(pr)
    return {"qb_prior_dropbacks": db, "qb_halflife_games": hl, "qb_prior_mode": prior,
            "m5": m5spec, "n": e["n_games"],
            "brier": e["wp"]["model_sim"]["brier"], "log_loss": e["wp"]["model_sim"]["log_loss"],
            "margin_mae": e["score"]["model_sim"]["margin_mae"],
            "total_mae": e["score"]["model_sim"]["total_mae"]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--m5", default="none")
    ap.add_argument("--qb-prior", default="fixed", choices=["fixed", "draft"])
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    pts = [(db, hl, a.qb_prior, a.m5, a.sims) for db in DROPBACKS for hl in HALFLIFE]
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(run_point, pts))
    res.sort(key=lambda r: r["log_loss"])
    out = PROCESSED / "m5" / f"tune_qb_{a.qb_prior}_{a.m5.replace(',', '+')}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=2))
    print(f"2018-2020 walk-forward, {a.sims} sims, prior={a.qb_prior}, m5={a.m5} (sorted by log loss)")
    for r in res:
        print(f"  dropbacks {r['qb_prior_dropbacks']:5.0f}  half-life {r['qb_halflife_games']:4.0f}  "
              f"Brier {r['brier']:.4f}  log loss {r['log_loss']:.4f}  "
              f"margin MAE {r['margin_mae']:.3f}  total MAE {r['total_mae']:.3f}  (n={r['n']})")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
