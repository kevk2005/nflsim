"""Cell inventory of the live config (recorded 2023-25 fit + config)."""
import pickle, tomllib
from pathlib import Path
import numpy as np
from cells import index
from evaluate import LOGIT_NAMES, RATE_NAMES, qtable_names

HERE = Path(__file__).parent
C = index(pickle.load(open(HERE / "cap_2325.pkl", "rb")))
cfg = tomllib.load(open(HERE.parents[1] / "config" / "pbp_engine.toml", "rb"))
names = qtable_names()
fam = {}
thin_list = []


def add(f, cells, thin, borrow):
    a = fam.setdefault(f, [0, 0, 0])
    a[0] += cells; a[1] += thin; a[2] += borrow


for lb, r in C.items():
    if r["fn"] == "logit":
        nm = LOGIT_NAMES.get(r["line"], r["line"])
        coef = np.asarray(r["coef"])
        thin = r["binary"] & (r["support"] < 300)
        add("logit coefficients", coef.size, int(thin.sum()) * coef.shape[0], 0)
        for j in np.where(thin)[0]:
            thin_list.append((f"{nm}: {r['names'][j]}", int(r["support"][j]), "logit indicator"))
    elif r["fn"] == "fit_table":
        n = np.atleast_1d(np.asarray(r["out"]["n"]))
        tn = names.get(lb[:5], f"table line {r['line']}")
        add("quantile-table cells", len(n), int(((n > 0) & (n < 300)).sum() + (n < 0).sum()), int((n < 0).sum()))
        for ci in np.where(np.abs(n) < 300)[0]:
            cell = np.unravel_index(ci, r["out"]["dims"]) if r["out"]["dims"] else ()
            thin_list.append((f"{tn} {tuple(int(x) for x in cell)}", int(n[ci]), "quantile cell (negative n = borrowed)"))
    elif r["fn"] == "smooth_rate":
        w = r["a"] / (r["n"] + r["a"])
        add("smoothed rates", 1, int(r["n"] < 300), int(w >= 0.25))
        if r["n"] < 300:
            thin_list.append((f"{RATE_NAMES.get(r['line'], r['line'])} {r['loc']}", int(r["n"]), f"rate, prior weight {w:.0%}"))
    elif r["fn"] == "luce":
        add("slot weights (target/carrier)", len(r["w"]), int(len(r["chosen"]) < 300) * len(r["w"]), 0)
# target/carrier situations that fell back to pooled weights in the live fit (n = 0 in config)
fb = sum(1 for g in ("screen", "other") for n in cfg["target"][g]["n"] if n == 0)
fb += sum(1 for k in range(6) if cfg["carrier"][f"rb_{k}"]["n"] < 300)
add("slot weights (target/carrier)", 0, 0, fb * 14)
# on-field: 6 situations x 9 (position, count) cells; recorded calls are the ones with their own weights
own = sum(1 for r in C.values() if r["fn"] == "_pl_calibrate" and r["line2"] == 278)
n_cells = 6 * sum(len(v) for v in cfg["on_field"]["odds_weights"].values())
slots = {"RB": 4, "WR": 5, "TE": 3}
tot_w = sum(6 * len(v) * slots[p] for p, v in cfg["on_field"]["odds_weights"].items())
add("on-field weights", tot_w, 0, 0)
fam["on-field weights"][2] = (n_cells - own)
fam["on-field weights"].append(f"{n_cells - own} of {n_cells} situation cells use the all-situation weights")
# custom tables
q = cfg["qb_exit"]
ex = np.concatenate([np.ravel(q["rest"]["exits"]), np.ravel(q["bench"]["exits"]), np.ravel(q["injury"]["exits"])])
add("QB exit hazards", len(ex), int(len(ex)), 0)
fam["QB exit hazards"].append(f"events per cell: median {int(np.median(ex))}, max {int(ex.max())} (all cells < 300 events)")
add("end-of-half kick/spike/play", 24, 24, 0)
add("shot results / scalar rates", 12, 12, 0)


def numbers(x, skip=False):
    if isinstance(x, dict):
        return sum(numbers(v, skip or k in ("meta",) or k.startswith("n") or k.startswith("real_") or k in
                           ("exits", "snaps", "plays", "seasons", "dims", "observed_share", "fitted_share")) for k, v in x.items())
    if isinstance(x, list):
        try:
            return 0 if skip else int(np.asarray(x, float).size)
        except Exception:
            return 0
    return 0 if skip or isinstance(x, (str, bool)) else 1


print("total fitted numbers in config (quantile grids counted per value):", numbers(cfg))
for k, v in fam.items():
    print(k, v)
thin_list.sort(key=lambda x: abs(x[1]))
pickle.dump((fam, thin_list), open(HERE / "inventory.pkl", "wb"))
print(len(thin_list), "thin entries")
for t in thin_list[:40]:
    print(t)
