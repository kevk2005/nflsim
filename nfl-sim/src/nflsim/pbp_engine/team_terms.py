"""Stage 2, step 2: how team strength enters the engine.

Each snap gets two matchup numbers from the walk-forward ratings (team_ratings.py):
  pass matchup  rp = offense pass rating + defense pass rating   (EPA per dropback vs average)
  run matchup   rr = offense run rating  + defense run rating    (EPA per designed run vs average)
and a home term hm = +1 (offense at home), -1 (offense away), 0 (neutral site). Pass-play models get
[rp, rr, hm] and run yards [rr, rp, hm]: in real games each rating also predicts the other kind of play
(a team's run efficiency says something about its passing game and vice versa), so both are fitted jointly.

They enter these outcomes, each conditional on what the engine has already drawn for the play, so
every channel counts once (e.g. the sack model already sees whether there was pressure, so its rating
term is only the part of sack rate that pressure doesn't explain):
  yes/no and category models   pressure, dropback outcome (sack/scramble/throwaway), throw result
                               (incomplete/interception): logit += beta . F
  yardage tables               air yards, YAC, run yards: the drawn quantile u is tilted,
                               u' = Phi(Phi^-1(u) + gamma . F); the whole distribution moves,
                               tails included, and the table's shape is kept.

Fitting: the Stage 1 model's prediction for every training play is held fixed as an offset and only
beta / gamma are fitted (maximum likelihood; for tables, least squares of the normal score of each
play's position in its table cell). So with all ratings 0 the engine is exactly Stage 1.
"""
from __future__ import annotations

import numpy as np
import polars as pl
from scipy.optimize import minimize
from scipy.special import ndtr, ndtri

from .qtable import PROBS

FEATS = ["pass_matchup", "run_matchup", "home"]          # pass-play models
FEATS_RUN = ["run_matchup", "pass_matchup", "home"]      # run yards


# --------------------------------------------------------------------------- data
def attach(frame: pl.DataFrame, table: pl.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """rp, rr, hm, ok (rating found) for each play in ``frame`` (needs game_id, posteam, defteam)."""
    t = table.select("game_id", "team", "off_pass", "def_pass", "off_run", "def_run", "home", "neutral")
    o = t.select("game_id", pl.col("team").alias("posteam"), "off_pass", "off_run",
                 pl.col("home").alias("_home"), pl.col("neutral").alias("_neutral"))
    d = t.select("game_id", pl.col("team").alias("defteam"), "def_pass", "def_run")
    f = (frame.select("game_id", "posteam", "defteam").with_row_index("_r")
         .join(o, on=["game_id", "posteam"], how="left").join(d, on=["game_id", "defteam"], how="left")
         .sort("_r"))
    ok = (f["off_pass"].is_not_null() & f["def_pass"].is_not_null()).to_numpy()
    rp = (f["off_pass"] + f["def_pass"]).fill_null(0.0).to_numpy()
    rr = (f["off_run"] + f["def_run"]).fill_null(0.0).to_numpy()
    hm = ((2 * f["_home"].fill_null(0) - 1) * (1 - f["_neutral"].fill_null(1))).to_numpy().astype(float)
    return rp, rr, hm, ok


# --------------------------------------------------------------------------- fitting
def _base_logits(X: np.ndarray, coef: np.ndarray) -> np.ndarray:
    coef = np.asarray(coef, float)
    if coef.shape[0] == 1:                      # binary model stored as class-1 row
        z = X @ coef[0]
        return np.column_stack([np.zeros(len(z)), z])
    return X @ coef.T


def fit_logit_offset(X: np.ndarray, coef, y: np.ndarray, F: np.ndarray, l2: float = 1e-3, names=None) -> dict:
    """beta[k, f] added to class k (k >= 1; class 0 is the reference) on top of the fixed base logits."""
    keep = np.isfinite(X).all(1) & np.isfinite(F).all(1)
    Z0 = _base_logits(X[keep], coef)
    F = F[keep]
    y = np.asarray(y, int)[keep]
    K, m = Z0.shape[1], F.shape[1]

    def nll(b):
        B = np.vstack([np.zeros(m), b.reshape(K - 1, m)])
        Z = Z0 + F @ B.T
        Z = Z - Z.max(1, keepdims=True)
        lse = np.log(np.exp(Z).sum(1))
        P = np.exp(Z - lse[:, None])
        ll = Z[np.arange(len(y)), y] - lse
        Y = np.zeros_like(P)
        Y[np.arange(len(y)), y] = 1
        g = (F.T @ (P - Y)).T[1:]               # (K-1, m)
        return -ll.sum() + l2 * (b ** 2).sum(), g.ravel() + 2 * l2 * b

    r = minimize(nll, np.zeros((K - 1) * m), jac=True, method="L-BFGS-B")
    B = np.vstack([np.zeros(m), r.x.reshape(K - 1, m)])
    # standard errors from the observed information (diagonal blocks are enough for reporting)
    se = _se_logit(Z0, F, B)
    return {"features": names or FEATS, "beta": np.round(B, 5).tolist(), "se": np.round(se, 5).tolist(), "n": int(len(y))}


def _se_logit(Z0, F, B):
    Z = Z0 + F @ B.T
    Z = Z - Z.max(1, keepdims=True)
    P = np.exp(Z)
    P /= P.sum(1, keepdims=True)
    K, m = B.shape
    H = np.zeros(((K - 1) * m, (K - 1) * m))
    for a in range(1, K):
        for b in range(1, K):
            w = P[:, a] * ((a == b) - P[:, b])
            H[(a - 1) * m:a * m, (b - 1) * m:b * m] = (F * w[:, None]).T @ F
    try:
        cov = np.linalg.inv(H)
        se = np.sqrt(np.clip(np.diag(cov), 0, None)).reshape(K - 1, m)
    except np.linalg.LinAlgError:
        se = np.full((K - 1, m), np.nan)
    return np.vstack([np.zeros(m), se])


def table_pit(spec: dict, keys: np.ndarray, y: np.ndarray, censored: np.ndarray | None,
              rng: np.random.Generator) -> np.ndarray:
    """Randomized position (0-1) of each value inside its table cell's distribution. Whole-yard values
    take a uniform spot in the cell's probability mass for that yard; censored values (gains stopped by
    the goal line: 'at least y') a uniform spot anywhere at or above y."""
    q = np.asarray(spec["q"], float)
    dims = tuple(spec["dims"])
    c = np.ravel_multi_index(tuple(np.asarray(keys, int).T), dims) if dims else np.zeros(len(y), int)
    Q = q[c]                                      # (n, len(PROBS)) quantile function rows

    def cdf(v):                                   # F(v) by linear interpolation of the quantile function
        out = np.empty(len(v))
        for k in range(len(v)):
            row = Q[k]
            if v[k] < row[0]:
                out[k] = 0.0
            elif v[k] >= row[-1]:
                out[k] = 1.0
            else:
                j = np.searchsorted(row, v[k], side="right") - 1
                j = min(max(j, 0), len(PROBS) - 2)
                dq = row[j + 1] - row[j]
                out[k] = PROBS[j] + (PROBS[j + 1] - PROBS[j]) * ((v[k] - row[j]) / dq if dq > 0 else 1.0)
        return out

    y = np.asarray(y, float)
    lo = cdf(y - 0.5)
    hi = cdf(y + 0.5)
    if censored is not None:
        hi = np.where(censored, 1.0, hi)
    u = lo + (hi - lo) * rng.uniform(size=len(y))
    return np.clip(u, 1e-6, 1 - 1e-6)


def fit_tilt(spec: dict, keys: np.ndarray, y: np.ndarray, F: np.ndarray, censored=None, seed: int = 7, names=None) -> dict:
    """gamma: least-squares slope of the normal score of each play's in-cell position on F (with an
    intercept, reported but not used: the table itself is the Stage 1 fit)."""
    keep = np.isfinite(F).all(1) & np.isfinite(y)
    rng = np.random.default_rng(seed)
    u = table_pit(spec, keys[keep], y[keep], None if censored is None else np.asarray(censored)[keep], rng)
    z = ndtri(u)
    A = np.column_stack([np.ones(keep.sum()), F[keep]])
    coef, *_ = np.linalg.lstsq(A, z, rcond=None)
    resid = z - A @ coef
    s2 = resid.var()
    cov = s2 * np.linalg.inv(A.T @ A)
    return {"features": names or FEATS, "gamma": np.round(coef[1:], 5).tolist(), "se": np.round(np.sqrt(np.diag(cov))[1:], 5).tolist(),
            "intercept_info": round(float(coef[0]), 4), "n": int(keep.sum())}


# --------------------------------------------------------------------------- engine side
def tilt(u: np.ndarray, shift: np.ndarray) -> np.ndarray:
    """Quantile tilt used by the engine: u' = Phi(Phi^-1(u) + shift); u unchanged where shift == 0."""
    out = u.copy()
    m = shift != 0
    if m.any():
        uu = np.clip(u[m], 1e-9, 1 - 1e-9)
        out[m] = ndtr(ndtri(uu) + shift[m])
    return out


class TeamTerms:
    """Fitted beta / gamma from config [team_terms] (zeros when the section is missing)."""

    def __init__(self, c: dict | None):
        c = c or {}
        self.beta = {k: np.asarray(c[k]["beta"], float) for k in ("pressure", "dropback", "throw", "call_pass",
                                                                   "fourth_down") if k in c}
        self.gamma = {k: np.asarray(c[k]["gamma"], float) for k in ("air_yards", "yac", "run_yards", "runoff") if k in c}

    def logit_add(self, name: str, F: np.ndarray, n_classes: int) -> np.ndarray:
        B = self.beta.get(name)
        if B is None:
            return np.zeros((len(F), n_classes))
        return F @ B.T

    def shift(self, name: str, F: np.ndarray) -> np.ndarray:
        g = self.gamma.get(name)
        return np.zeros(len(F)) if g is None else F @ g
