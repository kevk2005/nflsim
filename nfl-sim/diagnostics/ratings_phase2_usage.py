"""Phase 2: target-share rating, variant table (rating-level backtest).

Fit on 2019-2023, holdout 2024-2025, 2026 separately. Score: multinomial log
loss per target (who got the team's targets, among players who played).
Baseline (a) = the sim's current hand-set formula.

  python diagnostics/ratings_phase2_usage.py  -> diagnostics/out/ratings_phase2_usage.json
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nflsim.ratings import target_share as T  # noqa: E402
from nflsim.ratings.engine import RatingConfig  # noqa: E402

KS = [5, 10, 20, 40, 80, 160]
HLS = [2, 4, 8, 17, 34, None]


def main():
    pg = T.inputs()
    tune = pg["season"].between(2019, 2023).to_numpy()
    hold = pg["season"].isin([2024, 2025]).to_numpy()
    m26 = (pg["season"] == 2026).to_numpy()
    res = {}

    def sc(est):
        return {"tune": T.evaluate(pg, est, tune), "hold": T.evaluate(pg, est, hold),
                "y2026": T.evaluate(pg, est, m26)}

    base = sc(T.current_method(pg))
    res["a_current"] = base

    def rec(name, kw, s):
        res[name] = {"settings": {k: (v.__dict__ if hasattr(v, "__dict__") else v) for k, v in kw.items()}, **s,
                     "gain_tune_x1000": 1000 * (base["tune"] - s["tune"]),
                     "gain_hold_x1000": 1000 * (base["hold"] - s["hold"]),
                     "gain_2026_x1000": 1000 * (base["y2026"] - s["y2026"])}
        print(f"{name:34s} tune {s['tune']:.4f} hold {s['hold']:.4f} 2026 {s['y2026']:.4f}  "
              f"gain hold {res[name]['gain_hold_x1000']:+.2f}  {kw}", flush=True)

    def best(cands):
        out = []
        for kw in cands:
            e = T.rate_all(pg, **kw)
            out.append((T.evaluate(pg, e, tune), kw, e))
        out.sort(key=lambda x: x[0])
        return out[0][1], sc(out[0][2])

    print(f"a current: {base}")
    kw, s = best([dict(cfg=RatingConfig(K=k), adjust=False) for k in KS])
    rec("b_shrink_only", kw, s)
    kw, s = best([dict(cfg=RatingConfig(K=k, halflife=h), adjust=False) for k, h in itertools.product(KS, HLS)])
    rec("c_plus_recency", kw, s)
    core = kw["cfg"]
    scan = {}
    for h in HLS:
        k_, s_ = best([dict(cfg=RatingConfig(K=k, halflife=h), adjust=False) for k in KS])
        scan[str(h)] = {"K": k_["cfg"].K, "tune": s_["tune"], "hold": s_["hold"]}
    res["halflife_scan"] = scan
    grid = list(itertools.product([1.5, 2.0, 2.5], [0.25, 0.5, 1.0]))
    kw, s = best([dict(cfg=core.with_(change="decline", change_z=z, change_strength=l), adjust=False)
                  for z, l in grid])
    rec("d_plus_decline_only", kw, s)
    kw_e, s_e = best([dict(cfg=core.with_(change="symmetric", change_z=z, change_strength=l), adjust=False)
                      for z, l in grid])
    rec("e_plus_symmetric", kw_e, s_e)
    core2 = min([(res["c_plus_recency"]["tune"], core), (s_e["tune"], kw_e["cfg"]),
                 (res["d_plus_decline_only"]["tune"], kw["cfg"])], key=lambda x: x[0])[1]
    kw, s = best([dict(cfg=core2.with_(K=k), adjust=True) for k in KS])
    rec("f_plus_vacated_share_adjust", kw, s)
    adj = s["tune"] < min(res[k]["tune"] for k in ("c_plus_recency", "d_plus_decline_only", "e_plus_symmetric"))
    core3 = kw["cfg"] if adj else core2
    kw, s = best([dict(cfg=core3, adjust=adj, qb_carry=q) for q in (1.0, 0.75, 0.5, 0.25)])
    rec("g_plus_new_qb_reset", kw, s)
    q = kw["qb_carry"]
    kw, s = best([dict(cfg=core3, adjust=adj, qb_carry=q, team_carry=c) for c in (1.0, 0.75, 0.5, 0.25)])
    rec("h_plus_team_change_reset", kw, s)
    # final: refit K / half-life around the chosen layers
    kw, s = best([dict(cfg=core3.with_(K=k, halflife=h), adjust=adj, qb_carry=q, team_carry=kw["team_carry"])
                  for k, h in itertools.product(KS, HLS)])
    rec("z_full_best", kw, s)
    (ROOT / "diagnostics" / "out" / "ratings_phase2_usage.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(scan, indent=1))


if __name__ == "__main__":
    main()
