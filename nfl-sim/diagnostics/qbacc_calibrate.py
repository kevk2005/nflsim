"""Fix the QB-accuracy double count: compare sim modes on tuning seasons.

  python diagnostics/qbacc_calibrate.py t_base t_add t_tgt        (tuning, 2022-23)
  python diagnostics/qbacc_calibrate.py base qbacc_tgt            (holdout check)

For each variant vs the baseline (same seeds): QB1 completions bias, how well the
variant's shift explains the baseline's misses (slope 1 = right size, < 1 =
overshoot), and paired prop log loss (game-clustered SE) on the affected stats.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_eval import line_rows, load  # noqa: E402

STATS = ["completions", "pass_yards", "receptions", "rec_yards"]


def ll(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def compare(base_tag, tag, seasons=None):
    b, v = load(base_tag), load(tag)
    if seasons:
        b, v = b[b["season"].isin(seasons)], v[v["season"].isin(seasons)]
    qb = b[b["is_qb1"] & (b["stat"] == "completions")].merge(
        v[["key", "mean"]], on="key", suffixes=("", "_v"))
    shift = qb["mean_v"] - qb["mean"]
    miss = qb["actual"] - qb["mean"]
    out = {"tag": tag, "qb_games": len(qb), "bias_base": float(miss.mean()),
           "bias_variant": float((qb["actual"] - qb["mean_v"]).mean()),
           "shift_sd": float(shift.std()), "corr_shift_miss": float(shift.corr(miss)),
           "slope": float(np.polyfit(shift, miss, 1)[0]) if shift.std() > 0 else np.nan,
           "corr_base": float(qb["mean"].corr(qb["actual"])), "corr_variant": float(qb["mean_v"].corr(qb["actual"]))}
    B, V = line_rows(b), line_rows(v)
    j = B.merge(V[["key", "p_under"]], on="key", suffixes=("", "_v"))
    for s in STATS:
        z = j[j["stat"] == s]
        d = ll(z["p_under_v"], z["y"]) - ll(z["p_under"], z["y"])
        g = d.groupby(z["game_id"]).sum()
        out[f"{s}_dLL"] = 1000 * float(d.mean())
        out[f"{s}_se"] = 1000 * float(g.std() * np.sqrt(len(g)) / len(d))
    return out


def main(tags, seasons=None):
    rows = [compare(tags[0], t, seasons) for t in tags[1:]]
    r = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(r.round(3).T.to_string())
    return r


if __name__ == "__main__":
    main(sys.argv[1:])
