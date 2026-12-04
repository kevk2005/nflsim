"""Cell-level overfitting test and cell inventory.

Runs the real fitter (fit.build) three times with recorders on its fitting helpers (logit, fit_table,
smooth_rate, luce, _pl_calibrate) - the fitter code is not changed:
  2023-25  -> inventory of the live config's cells (sample sizes, borrowing)
  2023-24  -> "training" cells
  2025     -> the same cells' data in 2025 (test)
For each thin cell family, compares how well the 2023-24 fine cells predict 2025 against a simpler version
(the broader parent cell / more borrowing / dropping thin indicator columns). Fine worse than simple out of
sample = overfit.

    PYTHONPATH=src python diagnostics/overfit/cells.py
"""
from __future__ import annotations

import datetime as dt
import inspect
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import fit as F
from nflsim.pbp_engine.qtable import PROBS

HERE = Path(__file__).parent
_orig_load = D.load_pbp
CAP: list | None = None
STORE_X = True
LOCS = ("nm", "k", "pos", "n", "b", "t", "a", "h", "r", "c", "i", "j", "f", "g", "zn", "key")


def _record(name, fn):
    def w(*a, **kw):
        out = fn(*a, **kw)
        if CAP is not None:
            f1 = inspect.currentframe().f_back
            f2 = f1.f_back
            loc = {}
            for fr in (f2, f1):
                if fr is None:
                    continue
                for v in LOCS:
                    x = fr.f_locals.get(v)
                    if isinstance(x, (int, str, np.integer)) and not isinstance(x, bool):
                        loc[v] = x if isinstance(x, str) else int(x)
            rec = {"fn": name, "func": f1.f_code.co_name, "line": f1.f_lineno,
                   "line2": f2.f_lineno if f2 is not None else 0, "loc": loc}
            if name == "logit":
                X, y = np.asarray(a[0], float), np.asarray(a[1])
                keep = np.isfinite(X).all(1)
                X, y = X[keep], y[keep]
                binary = np.array([set(np.unique(X[:, j])) <= {0.0, 1.0} for j in range(X.shape[1])])
                rec.update(names=a[2], classes=a[3], C=kw.get("C", a[4] if len(a) > 4 else 4.0),
                           coef=np.asarray(out["coef"]), support=(X != 0).sum(0), binary=binary, n=len(y))
                if STORE_X:
                    rec.update(X=X.astype(np.float32), y=y.astype(np.int16))
            elif name == "fit_table":
                rec.update(values=np.asarray(a[0], float), keys=np.asarray(a[1], int), dims=list(a[2]),
                           min_n=a[3] if len(a) > 3 else kw.get("min_n", 150),
                           censored=kw.get("censored", a[4] if len(a) > 4 else None), out=out)
            elif name == "smooth_rate":
                rec.update(k=float(a[0]), n=float(a[1]), prior=float(a[2]),
                           a=float(a[3]) if len(a) > 3 else float(kw.get("a", 20.0)))
            elif name == "luce":
                rec.update(sets=a[0], chosen=np.asarray(a[1], int), w=np.asarray(out))
            elif name == "_pl_calibrate":
                rows = f1.f_locals.get("rows")
                rec.update(p=np.asarray(a[0]), count=int(a[1]), rows=0 if rows is None else len(rows))
            CAP.append(rec)
        return out
    return w


for _nm in ("logit", "fit_table", "smooth_rate", "luce", "_pl_calibrate"):
    setattr(F, _nm, _record(_nm, getattr(F, _nm)))


def capture(seasons: list[int], store_x=True) -> list:
    global CAP, STORE_X
    CAP, STORE_X = [], store_x
    as_of = dt.date(2026, 3, 1) if seasons == [2025] else (dt.date(2025, 8, 1) if seasons == [2023, 2024]
                                                           else dt.date(2026, 12, 3))

    def patched(a_, n_seasons=3, include_current=False, seasons_=None, **kw):
        s_ = kw.get("seasons", seasons_)
        if s_ is None:
            return _orig_load(a_, seasons=seasons)
        if list(s_) == [2025] or (seasons == [2025] and 2025 in s_):
            return _orig_load(dt.date(2026, 3, 1), seasons=[2025])
        return _orig_load(a_, n_seasons, include_current, s_)
    D.load_pbp = lambda a_, n_seasons=3, include_current=False, seasons=None: patched(a_, n_seasons, include_current,
                                                                                      seasons)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        F.build(as_of, len(seasons), verbose=False)
    D.load_pbp = _orig_load
    out, CAP = CAP, None
    return out


def label(rec) -> tuple:
    """Deterministic helpers are matched by call order at the same line; slot weights (called conditionally
    on sample size) by their loop variables."""
    loc = ()
    if rec["fn"] == "luce":
        loc = tuple((k, rec["loc"][k]) for k in ("nm", "k") if k in rec["loc"] and
                    not (rec["func"] == "target_w" and rec["line2"] == 349 and k == "k"))
    elif rec["fn"] == "_pl_calibrate":
        loc = tuple((k, rec["loc"][k]) for k in ("pos", "n", "k") if k in rec["loc"] and
                    not (rec["line2"] == 277 and k == "k"))
    return (rec["fn"], rec["func"], rec["line"], rec["line2"], loc)


def index(caps) -> dict:
    seen, out = {}, {}
    for r in caps:
        lb = label(r)
        seen[lb] = seen.get(lb, 0) + 1
        out[lb + (seen[lb],)] = r
    return out


if __name__ == "__main__":
    which = sys.argv[1:] or ["2325", "2324", "25"]
    for w_ in which:
        seasons = {"2325": [2023, 2024, 2025], "2324": [2023, 2024], "25": [2025]}[w_]
        caps = capture(seasons, store_x=(w_ != "2325"))
        pickle.dump(caps, open(HERE / f"cap_{w_}.pkl", "wb"))
        print(w_, len(caps), "records")
