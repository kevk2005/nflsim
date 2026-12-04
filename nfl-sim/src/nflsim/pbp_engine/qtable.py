"""Bucketed quantile tables: real yardage shapes (long tails included) by situation bucket.

A table has fixed dimensions (e.g. run type x field zone x short yardage). Each cell stores the
quantile function of the outcome at PROBS. Cells with too little data borrow from their parent
(the same key with the last dimension dropped), recursively. Draws are inverse-CDF with linear
interpolation, rounded for whole-yard outcomes.

Ratings (Stage 3+) shift and stretch these: value = q(u) * stretch + shift, applied to the drawn
quantile, so the shape and tails are kept.
"""
from __future__ import annotations

import itertools

import numpy as np

PROBS = np.array([0.0, 0.001, 0.0025, 0.005, 0.0075] + [round(x, 4) for x in np.arange(0.01, 0.991, 0.01)]
                 + [0.9925, 0.995, 0.9975, 0.999, 1.0])


def km_quantiles(values: np.ndarray, censored: np.ndarray, top: float = 99.0, step: float = 0.5,
                 integer: bool = True) -> np.ndarray:
    """Quantiles at PROBS from a Kaplan-Meier fit where censored values mean 'at least this much'.

    Touchdowns cut a gain off at the goal line: a 30-yard TD run is a run of 30 *or more*. Treating
    those as censored recovers the open-field tail. Mass left beyond the last observed gain goes to ``top``.
    ``step``: a censored value y is treated as "more than y - step" (0.5 for whole yards).
    """
    v = np.asarray(values, float)
    c = np.asarray(censored, bool)
    t = np.where(c, v - step, v)  # 'at least y': still at risk just below y
    order = np.lexsort((c, t))   # events before censorings at equal times
    t, c = t[order], c[order]
    n = len(t)
    at_risk = n - np.arange(n)
    surv = np.cumprod(np.where(c, 1.0, 1.0 - 1.0 / at_risk))
    F = 1.0 - surv
    out = np.empty(len(PROBS))
    for k, p in enumerate(PROBS):
        if p <= 0:
            out[k] = v.min()
            continue
        j = np.searchsorted(F, p - 1e-12, side="left")
        if j >= n or (c[j] if j < n else True) and F[min(j, n - 1)] < p:
            out[k] = top
        else:
            out[k] = (np.rint(t[j]) if integer else t[j]) if not c[j] else top
    return np.maximum.accumulate(out)


def weighted_quantiles(v: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Quantiles at PROBS of values v with weights w (each value sits at the middle of its weight)."""
    o = np.argsort(v, kind="stable")
    v, w = v[o], w[o]
    cw = (np.cumsum(w) - 0.5 * w) / w.sum()
    return np.interp(PROBS, cw, v)


def fit_table(values: np.ndarray, keys: np.ndarray, dims: list[int], min_n: int = 150,
              censored: np.ndarray | None = None, km: dict | None = None, weights: np.ndarray | None = None) -> dict:
    """values: (n,), keys: (n, len(dims)) ints. Returns {'dims', 'n', 'q'} with dense cells.

    ``censored`` marks values that are lower bounds (gains stopped by the goal line).
    ``weights`` (uncensored tables only): per-value weights, e.g. recency by season (Stage 2).
    """
    if weights is not None:
        if censored is not None:
            raise ValueError("weights are only supported for uncensored tables")
        return _fit_table_weighted(values, keys, dims, min_n, np.asarray(weights, float))
    values = np.asarray(values, float)
    keys = np.asarray(keys, int).reshape(len(values), len(dims))
    cens = np.zeros(len(values), bool) if censored is None else np.asarray(censored, bool)
    qfun = (lambda v, cc: km_quantiles(v, cc, **(km or {}))) if censored is not None else (lambda v, cc: np.quantile(v, PROBS))
    cells = list(itertools.product(*[range(k) for k in dims]))
    q = np.zeros((len(cells), len(PROBS)))
    ns = np.zeros(len(cells), int)
    allq = qfun(values, cens) if len(values) else np.zeros(len(PROBS))
    for ci, cell in enumerate(cells):
        for depth in range(len(dims), -1, -1):
            m = np.all(keys[:, :depth] == np.array(cell[:depth])[None, :], axis=1) if depth else np.ones(len(values), bool)
            if m.sum() >= min_n or depth == 0:
                v = values[m]
                q[ci] = qfun(v, cens[m]) if len(v) else allq
                ns[ci] = m.sum() if depth == len(dims) else -int(m.sum())  # negative: borrowed from parent
                break
    return {"dims": list(dims), "n": ns.tolist(), "q": np.round(q, 3).tolist()}


def _fit_table_weighted(values, keys, dims, min_n, weights) -> dict:
    values = np.asarray(values, float)
    keys = np.asarray(keys, int).reshape(len(values), len(dims))
    cells = list(itertools.product(*[range(k) for k in dims]))
    q = np.zeros((len(cells), len(PROBS)))
    ns = np.zeros(len(cells), int)
    allq = weighted_quantiles(values, weights) if len(values) else np.zeros(len(PROBS))
    for ci, cell in enumerate(cells):
        for depth in range(len(dims), -1, -1):
            m = np.all(keys[:, :depth] == np.array(cell[:depth])[None, :], axis=1) if depth else np.ones(len(values), bool)
            if m.sum() >= min_n or depth == 0:
                q[ci] = weighted_quantiles(values[m], weights[m]) if m.any() else allq
                ns[ci] = m.sum() if depth == len(dims) else -int(m.sum())
                break
    return {"dims": list(dims), "n": ns.tolist(), "q": np.round(q, 3).tolist()}


class QTable:
    def __init__(self, spec: dict):
        self.dims = tuple(spec["dims"])
        self.q = np.asarray(spec["q"], float)

    def cell(self, *keys) -> np.ndarray:
        return np.ravel_multi_index(tuple(np.asarray(k, int) for k in keys), self.dims)

    def draw(self, u: np.ndarray, *keys, shift=0.0, stretch=1.0, integer=True) -> np.ndarray:
        c = self.cell(*keys) if self.dims else np.zeros(len(u), int)
        pos = np.searchsorted(PROBS, u, side="right") - 1
        pos = np.clip(pos, 0, len(PROBS) - 2)
        w = (u - PROBS[pos]) / (PROBS[pos + 1] - PROBS[pos])
        v = self.q[c, pos] * (1 - w) + self.q[c, pos + 1] * w
        v = v * stretch + shift
        return np.rint(v) if integer else v

    def mean(self, *keys) -> np.ndarray:
        c = self.cell(*keys)
        qq = self.q[c]
        return ((qq[:, 1:] + qq[:, :-1]) / 2 * np.diff(PROBS)).sum(axis=1)
