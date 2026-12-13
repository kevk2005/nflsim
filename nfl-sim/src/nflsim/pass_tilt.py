"""Per-team fixed pass-share tilt (overnight plan 2026-12-13, P2), off by default (simulate_game(pass_tilt=False)).

The drive templates come from all teams, so every offense gets a league-average pass share within each template
cell. For a team, each of its drives in its last 16 games before the cutoff is placed in its template cell's
pass-share order (mid-rank) of the cutoff's PaceTable, giving a percentile; p = their mean. The team's tilt is
sqrt(2) * Phi^-1(p): with u' = Phi(Phi^-1(u) + t) for u ~ U(0, 1), E[u'] = Phi(t / sqrt(2)), so this tilt makes
the mean percentile of the team's sampled templates equal to its own. It uses the same lookup as the per-game
passing shock (PaceTable.sorted_cells). No fitted constant.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

N_GAMES = 16
_cache: dict = {}


def _sorted_shares(pace) -> dict:
    key = id(pace)
    if key not in _cache:
        share = pace.arr[:, 3] / np.maximum(pace.arr[:, 2], 1)
        _cache.clear()
        _cache[key] = {k: np.sort(share[m]) for k, m in pace.cells.items()}
    return _cache[key]


def team_percentiles(drives: pd.DataFrame, pace, team: str, cutoff) -> np.ndarray:
    from .team_model import OUT_IDX, start_bucket, state_index
    d = drives[(drives["posteam"] == team) & (pd.to_datetime(drives["game_date"]) < pd.Timestamp(cutoff))]
    d = d.dropna(subset=["plays", "duration"])
    games = d.drop_duplicates("game_id").sort_values("game_date")["game_id"].tail(N_GAMES)
    d = d[d["game_id"].isin(games) & d["result"].isin(list(OUT_IDX))]
    if d.empty:
        return np.zeros(0)
    st = state_index(d["half"].to_numpy(), d["half_seconds_remaining"].to_numpy(), d["score_differential"].to_numpy())
    oi = d["result"].map(OUT_IDX).to_numpy()
    b = start_bucket(d["yardline_100"].to_numpy())
    x = d["n_pass_pr"].to_numpy(float) / np.maximum(d["n_plays_pr"].to_numpy(float), 1)
    ss = _sorted_shares(pace)
    out = np.full(len(d), np.nan)
    for i, k in enumerate(zip(oi, st, b)):
        s = ss.get(tuple(int(v) for v in k))
        if s is None or len(s) == 0:
            continue
        lo, hi = np.searchsorted(s, x[i], "left"), np.searchsorted(s, x[i], "right")
        out[i] = (lo + 0.5 * (hi - lo)) / len(s)
    return out[~np.isnan(out)]


def team_tilt(drives: pd.DataFrame, pace, team: str, cutoff) -> float:
    from scipy.special import ndtri
    p = team_percentiles(drives, pace, team, cutoff)
    if p.size == 0:
        return 0.0
    m = float(np.clip(p.mean(), 0.01, 0.99))
    return float(np.sqrt(2.0) * ndtri(m))
