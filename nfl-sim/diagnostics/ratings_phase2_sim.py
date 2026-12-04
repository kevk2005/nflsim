"""Phase 2 sim-level gate: paired comparison vs the matching baseline (same seeds).

Holdout 2024-25 and 2026 separately. Per stat: change in proxy-line log loss
(x1e-3, negative = better, game-clustered SE), pinball loss, and the
correlation of the simulated mean with the actual result (receivers).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_eval import line_rows, load, scores  # noqa: E402

PAIRS = [("base", "p2_ts"), ("base", "p2_catch"), ("base", "p2_both"), ("comboA", "p2_comboA_both")]
STATS = ["targets", "receptions", "rec_yards", "completions", "pass_yards"]
QS = [5, 10, 25, 50, 75, 90, 95]


def ll(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def pin(z):
    y = z["actual"].to_numpy()
    return float(np.mean([np.mean(np.maximum(q / 100 * (y - z[f"p{q}"]), (q / 100 - 1) * (y - z[f"p{q}"]))) for q in QS]))


def main():
    rows = []
    for a, b in PAIRS:
        A, B = load(a), load(b)
        keys = set(A["key"]) & set(B["key"])
        A, B = A[A["key"].isin(keys)], B[B["key"].isin(keys)]
        for per, ss in (("holdout 2024-25", (2024, 2025)), ("2026", (2026,))):
            a_, b_ = A[A["season"].isin(ss)], B[B["season"].isin(ss)]
            r = {"pair": f"{a} -> {b}", "period": per}
            xa, xb = line_rows(a_), line_rows(b_)
            r["all_ll_base"], r["all_ll_new"] = scores(xa)["logloss"], scores(xb)["logloss"]
            r["all_brier_base"], r["all_brier_new"] = scores(xa)["brier"], scores(xb)["brier"]
            j = xa.merge(xb[["key", "p_under"]], on="key", suffixes=("", "_v"))
            for s in STATS:
                rec = ~a_["position"].eq("QB") if s in ("targets", "receptions", "rec_yards") else a_["is_qb1"]
                za = a_[(a_["stat"] == s) & rec]
                zb = b_[b_["key"].isin(za["key"])].set_index("key").loc[za["key"]].reset_index()
                r[f"{s}_pin"] = pin(zb) - pin(za)
                r[f"{s}_corr"] = f"{za['mean'].corr(za['actual']):.3f}->{zb['mean'].corr(zb['actual']):.3f}"
                z = j[j["stat"] == s]
                if len(z):
                    d = ll(z["p_under_v"], z["y"]) - ll(z["p_under"], z["y"])
                    g = d.groupby(z["game_id"]).sum()
                    r[f"{s}_dLL"] = f"{1000 * d.mean():+.2f}±{1000 * g.std() * np.sqrt(len(g)) / len(d):.2f}"
            rows.append(r)
    out = pd.DataFrame(rows)
    pd.set_option("display.width", 300)
    print(out.T.to_string())
    out.to_csv(Path(__file__).resolve().parent / "out" / "ratings_phase2_sim.csv", index=False)


if __name__ == "__main__":
    main()
