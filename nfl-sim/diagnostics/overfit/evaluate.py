"""Out-of-sample test of thin cells: fit on 2023-24 (cap_2324.pkl), score on 2025 (cap_25.pkl).

For each family, the "fine" cells as fitted vs a simpler alternative, both fitted on 2023-24 only:
  logit models   fine = as fitted; simple = refit without indicator columns that have < 300 training rows
                 (plus, for the run/pass call, without the 1st-down urgency columns / without any urgency columns)
  quantile tables fine = as fitted (own cell if >= min_n rows, else parent); simple = min_n x 4 (more borrowing)
                 and pooled (one distribution); score = pinball loss averaged over the stored quantiles
  smoothed rates fine = (k + a*prior)/(n + a); simple = 4x the prior weight, and the prior alone
  target/carrier situation-specific Luce weights vs the all-situation weights; score = log-likelihood
  on-field       situation-specific inclusion rates vs all-situation; score = squared error on 2025 rates
Scores are on 2025 rows (or cells) that the thin cells govern, and in-sample (2023-24) for contrast.
Positive "gain from simplifying" = the simpler version predicts 2025 better = the fine cells learned noise.
"""
from __future__ import annotations

import pickle
import tomllib
import warnings
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

from nflsim.pbp_engine.qtable import PROBS, fit_table

HERE = Path(__file__).parent
LOGIT_NAMES = {220: "call_pass (run/pass call)", 231: "fourth_down", 248: "personnel", 296: "pass_type", 298: "blitz",
               303: "man", 307: "single_high", 316: "pressure", 327: "dropback outcome", 372: "throw result",
               392: "run_type", 512: "fg make"}
RATE_NAMES = {457: "fumble-return TD rate", 468: "INT-return TD rate", 534: "go-for-two", 552: "punt result category",
              595: "onside attempt", 899: "out of bounds", 930: "timeouts (in-drive)", 945: "timeouts (fresh possession)",
              960: "timeouts (end of half, offense)", 992: "kneel", 1004: "spike"}


def load():
    from cells import index  # noqa: E402
    A, B, C = (pickle.load(open(HERE / f"cap_{w}.pkl", "rb")) for w in ("2324", "25", "2325"))
    return index(A), index(B), index(C)


# ------------------------------------------------------------------ logit
def probs(X, coef):
    z = X @ coef.T
    if coef.shape[0] == 1:
        p1 = 1 / (1 + np.exp(-z[:, 0]))
        return np.column_stack([1 - p1, p1])
    z -= z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def logloss(X, y, coef):
    p = probs(X, coef)
    return -np.log(np.clip(p[np.arange(len(y)), y.astype(int)], 1e-12, 1))


def refit(X, y, C, ncls):
    m = LogisticRegression(C=C, fit_intercept=False, max_iter=4000)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m.fit(X, y)
    co = m.coef_
    return co.reshape(1, -1) if ncls == 2 else co


def eval_logits(A, B) -> list[dict]:
    out = []
    for lb, a in A.items():
        if a["fn"] != "logit" or lb not in B:
            continue
        b = B[lb]
        nm = LOGIT_NAMES.get(a["line"], str(a["line"]))
        names = np.array(a["names"])
        variants = []
        thin = a["binary"] & (a["support"] < 300)
        if thin.any() and (b["X"][:, thin] != 0).any():
            variants.append(("drop indicator columns with < 300 training rows", thin))
        if a["line"] == 220:
            d1 = np.array([n.endswith("_d1") for n in names])
            urg = np.array([n.startswith("urg_") for n in names])
            variants += [("drop the 28 1st-down urgency columns", d1), ("drop all 56 urgency columns", urg)]
        for vname, drop in variants:
            # rows governed: any dropped column active (2025 and training)
            act_b = (b["X"][:, drop] != 0).any(1)
            act_a = (a["X"][:, drop] != 0).any(1)
            co_s = refit(a["X"][:, ~drop].astype(float), a["y"], a["C"], len(a["classes"]))
            full_b = logloss(b["X"].astype(float), b["y"], a["coef"])[act_b]
            simp_b = logloss(b["X"][:, ~drop].astype(float), b["y"], co_s)[act_b]
            full_a = logloss(a["X"].astype(float), a["y"], a["coef"])[act_a]
            simp_a = logloss(a["X"][:, ~drop].astype(float), a["y"], co_s)[act_a]
            out.append({"family": "logit", "table": nm, "variant": vname, "cells": int(drop.sum()),
                        "rows_train": int(act_a.sum()), "rows_2025": int(act_b.sum()),
                        "fine_2025": full_b.mean(), "simple_2025": simp_b.mean(),
                        "fine_train": full_a.mean(), "simple_train": simp_a.mean(),
                        "dropped": [str(x) for x in names[drop]]})
    return out


# ------------------------------------------------------------------ quantile tables
def pinball(q, y):
    """q: (n, len(PROBS)) quantiles, y: (n,) -> mean pinball loss over the quantile grid."""
    e = y[:, None] - q
    return (np.maximum(PROBS[None, :] * e, (PROBS[None, :] - 1) * e)).mean(1)


def table_q(tab, keys):
    dims = tab["dims"]
    q = np.asarray(tab["q"], float)
    if not dims:
        return np.repeat(q[:1], len(keys), 0)
    c = np.ravel_multi_index(tuple(keys[:, j] for j in range(len(dims))), dims)
    return q[c]


def eval_qtables(A, B, names) -> list[dict]:
    out = []
    for lb, a in A.items():
        if a["fn"] != "fit_table" or lb not in B or not a["dims"]:
            continue
        b = B[lb]
        n24 = np.asarray(a["out"]["n"])
        thin_cells = np.where(np.abs(n24) < 300)[0]
        if len(thin_cells) == 0:
            continue

        def cell_of(keys):
            return np.ravel_multi_index(tuple(keys[:, j] for j in range(len(a["dims"]))), a["dims"])
        cens_b = np.zeros(len(b["values"]), bool) if b["censored"] is None else np.asarray(b["censored"], bool)
        cens_a = np.zeros(len(a["values"]), bool) if a["censored"] is None else np.asarray(a["censored"], bool)
        mb = np.isin(cell_of(b["keys"]), thin_cells) & ~cens_b
        ma = np.isin(cell_of(a["keys"]), thin_cells) & ~cens_a
        if mb.sum() < 20:
            continue
        more = fit_table(a["values"], a["keys"], a["dims"], a["min_n"] * 4, censored=a["censored"])
        pooled = fit_table(a["values"], np.zeros((len(a["values"]), 0)), [], 1, censored=a["censored"])
        yb, ya = b["values"][mb], a["values"][ma]
        row = {"family": "quantile table", "table": names.get(lb[:5], f"line {a['line']}"),
               "cells": len(thin_cells), "cells_total": len(n24), "borrowed": int((n24 < 0).sum()),
               "rows_train": int(ma.sum()), "rows_2025": int(mb.sum()),
               "fine_2025": pinball(table_q(a["out"], b["keys"][mb]), yb).mean(),
               "fine_train": pinball(table_q(a["out"], a["keys"][ma]), ya).mean()}
        for vn, t in (("min_n x 4", more), ("pooled", pooled)):
            out.append({**row, "variant": vn, "simple_2025": pinball(table_q(t, b["keys"][mb] if t["dims"] else
                                                                            b["keys"][mb][:, :0]), yb).mean(),
                        "simple_train": pinball(table_q(t, a["keys"][ma] if t["dims"] else a["keys"][ma][:, :0]),
                                                ya).mean()})
    return out


# ------------------------------------------------------------------ smoothed rates
def eval_rates(A, B) -> list[dict]:
    groups = {}
    for lb, a in A.items():
        if a["fn"] != "smooth_rate" or lb not in B:
            continue
        groups.setdefault(a["line"], []).append((a, B[lb]))
    out = []
    for line, pairs in groups.items():
        for vn, mult, pool in (("4x prior weight", 4.0, False), ("prior only (parent cell)", None, True)):
            fb = sb = fa = sa = 0.0
            nb = na = cells = 0
            for a, b in pairs:
                if a["n"] >= 300:
                    continue
                cells += 1
                pf = (a["k"] + a["a"] * a["prior"]) / (a["n"] + a["a"])
                ps = a["prior"] if pool else (a["k"] + mult * a["a"] * a["prior"]) / (a["n"] + mult * a["a"])

                def ll(p, k, n):
                    p = np.clip(p, 1e-6, 1 - 1e-6)
                    return -(k * np.log(p) + (n - k) * np.log(1 - p))
                fb += ll(pf, b["k"], b["n"]); sb += ll(ps, b["k"], b["n"]); nb += b["n"]
                fa += ll(pf, a["k"], a["n"]); sa += ll(ps, a["k"], a["n"]); na += a["n"]
            if cells and nb:
                out.append({"family": "smoothed rate", "table": RATE_NAMES.get(line, str(line)), "variant": vn,
                            "cells": cells, "cells_total": len(pairs), "rows_train": int(na), "rows_2025": int(nb),
                            "fine_2025": fb / nb, "simple_2025": sb / nb, "fine_train": fa / max(na, 1),
                            "simple_train": sa / max(na, 1)})
    return out


# ------------------------------------------------------------------ Luce weights (targets, carriers)
def luce_ll(w, sets, chosen):
    return np.array([np.log(max(w[c], 1e-9) / max(w[s].sum(), 1e-9)) for s, c in zip(sets, chosen)])


def eval_luce(A, B) -> list[dict]:
    out = []
    lu = {lb: a for lb, a in A.items() if a["fn"] == "luce"}
    # targets: per-situation calls vs the pooled call of the same pass group
    pooled = {a["loc"].get("nm"): a for lb, a in lu.items() if a["func"] == "target_w" and a["line2"] == 349}
    pooled_c = {a["loc"]["nm"]: a for a in lu.values() if a["func"] == "build" and a["loc"].get("nm") == "rb"}
    for lb, a in lu.items():
        if lb not in B:
            continue
        b = B[lb]
        if a["func"] == "target_w" and a["line2"] == 352:
            p, tag = pooled.get(a["loc"]["nm"]), f"targets ({a['loc']['nm']}), situation {a['loc']['k']}"
        elif a["func"] == "build" and str(a["loc"].get("nm", "")).startswith("rb_"):
            p, tag = pooled_c.get("rb"), f"RB carrier, situation {a['loc']['nm'][3:]}"
        else:
            continue
        if p is None or len(b["chosen"]) == 0:
            continue
        fb, sb = luce_ll(a["w"], b["sets"], b["chosen"]), luce_ll(p["w"], b["sets"], b["chosen"])
        fa, sa = luce_ll(a["w"], a["sets"], a["chosen"]), luce_ll(p["w"], a["sets"], a["chosen"])
        out.append({"family": "slot weights", "table": tag, "variant": "all-situation weights", "cells": 1,
                    "rows_train": len(a["chosen"]), "rows_2025": len(b["chosen"]),
                    "fine_2025": -fb.mean(), "simple_2025": -sb.mean(), "fine_train": -fa.mean(),
                    "simple_train": -sa.mean()})
    return out


def eval_onfield(A, B) -> list[dict]:
    out = []
    pl_ = {lb: a for lb, a in A.items() if a["fn"] == "_pl_calibrate"}
    pooled = {(a["loc"].get("pos"), a["count"]): a for a in pl_.values() if a["line2"] == 277}
    for lb, a in pl_.items():
        if a["line2"] == 277 or lb not in B:
            continue
        b = B[lb]
        p = pooled.get((a["loc"].get("pos"), a["count"]))
        if p is None or b["rows"] == 0:
            continue
        out.append({"family": "on-field", "table": f"{a['loc'].get('pos')} x{a['count']}, situation {a['loc'].get('k')}",
                    "variant": "all-situation inclusion", "cells": 1, "rows_train": a["rows"], "rows_2025": b["rows"],
                    "fine_2025": float(((a["p"] - b["p"]) ** 2).mean()), "simple_2025": float(((p["p"] - b["p"]) ** 2).mean()),
                    "fine_train": 0.0, "simple_train": float(((p["p"] - a["p"]) ** 2).mean())})
    return out


def qtable_names() -> dict:
    """Map recorder labels of quantile tables to config names by matching the 2023-25 cell counts."""
    c = tomllib.load(open(HERE.parents[1] / "config" / "pbp_engine.toml", "rb"))
    paths = {}

    def walk(x, p):
        if isinstance(x, dict):
            if "dims" in x and "q" in x:
                paths[p] = (tuple(x["dims"]), tuple(np.atleast_1d(x["n"]).tolist()))
                return
            for k, v in x.items():
                walk(v, f"{p}.{k}" if p else k)
    walk(c, "")
    C = pickle.load(open(HERE / "cap_2325.pkl", "rb"))
    from cells import index
    out = {}
    for lb, r in index(C).items():
        if r["fn"] != "fit_table":
            continue
        key = (tuple(r["out"]["dims"]), tuple(np.atleast_1d(r["out"]["n"]).tolist()))
        hits = [p for p, v in paths.items() if v == key]
        if hits:
            out[lb[:5]] = hits[0]
    return out


if __name__ == "__main__":
    import polars as pl
    A, B, _ = load()
    names = qtable_names()
    rows = eval_logits(A, B) + eval_qtables(A, B, names) + eval_rates(A, B) + eval_luce(A, B) + eval_onfield(A, B)
    df = pl.DataFrame(rows, infer_schema_length=None)
    df = df.with_columns(gain_2025=pl.col("fine_2025") - pl.col("simple_2025"),
                         gain_train=pl.col("fine_train") - pl.col("simple_train"))
    df.write_parquet(HERE / "cells_eval.parquet")
    pl.Config.set_tbl_rows(200); pl.Config.set_tbl_width_chars(250); pl.Config.set_fmt_str_lengths(45)
    print(df.drop("dropped", strict=False).sort("family", "table"))
