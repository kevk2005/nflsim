"""Shared rating engine: one pipeline for every rating (spec: "The shared rating engine").

A rating is a player's (or unit's) estimated true value of one stat, as a
difference from league average in the stat's natural unit. Inputs are
per-game summaries for one player, oldest first:

    n   effective sample in the rating's unit (garbage-time plays count less)
    s   weighted sum of the per-play value (already context-adjusted, e.g.
        complete - cp - opponent's coverage rating)
    v   sum of per-play variances (for the change-detection standard error)
    team, age (years at that game)

Layers (each switchable in RatingConfig):
  recency      game weight 0.5 ** (games_ago / halflife), counting only games
               the player played (byes, injuries and offseasons don't age data)
  team reset   games for another team keep `team_carry` of their weight
  change       compare the last `change_window` games with the older ones; if
               the gap is beyond `change_z` standard errors, older games are
               discounted by exp(-change_strength * (|z| - change_z)).
               mode "symmetric" (both directions) or "decline" (only drops)
  age          each past game's value is moved along the fitted aging curve
               from the age it was played at to the target age
  shrinkage    estimate = (sum w*s + K*prior) / (sum w*n + K), i.e.
               trust w = n_eff / (n_eff + K) in the player's own number

`run` returns the estimate before every game and after the last one (targets
t = 0..G): estimate t uses games 0..t-1 only, so nothing from game t or later
can leak into it.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class RatingConfig:
    K: float = 400.0
    halflife: float | None = None       # games; None = no decay
    team_carry: float = 1.0             # 1 = no reset on a team change
    change: str = "none"                # none | symmetric | decline
    change_window: int = 8
    change_z: float = 2.0
    change_strength: float = 0.5
    age: bool = False

    def with_(self, **kw) -> "RatingConfig":
        return replace(self, **kw)


def trust(n_eff: float, K: float) -> float:
    """Weight on the player's own number: n_eff / (n_eff + K)."""
    return n_eff / (n_eff + K) if n_eff + K > 0 else 0.0


def shrink(mean: float, n_eff: float, prior: float, K: float) -> float:
    w = trust(n_eff, K)
    return w * mean + (1 - w) * prior


def run(n, s, v, team, age_c, cfg: RatingConfig, prior: float, target_age_c=None):
    """n, s, v: [G] per-game sums (oldest first); team: [G] codes; age_c: [G]
    aging-curve value C(age) at each game (zeros if unused); target_age_c: [G+1]
    C(age) at each target (default: the next game's, then the last game's).

    Returns dict of [G+1] arrays: est (same-team context), est_new (player is
    with a new team: every past game carried), n_eff, trust, z (change score)."""
    n, s, v = (np.asarray(a, float) for a in (n, s, v))
    team = np.asarray(team)
    G = len(n)
    T = G + 1
    t = np.arange(T)[:, None]
    j = np.arange(G)[None, :]
    past = j < t
    ago = np.where(past, t - 1 - j, 0)
    D = np.where(past, 1.0 if cfg.halflife is None else 0.5 ** (ago / cfg.halflife), 0.0)
    # age: value of game j moved to the target's age
    if cfg.age:
        age_c = np.asarray(age_c, float)
        tc = (np.asarray(target_age_c, float) if target_age_c is not None
              else np.concatenate([age_c, age_c[-1:]]) if G else np.zeros(1))
        S = s[None, :] + n[None, :] * (tc[:, None] - age_c[None, :])
    else:
        S = np.broadcast_to(s[None, :], (T, G))
    # change detection on decayed sums (before team carry)
    z = np.zeros(T)
    if cfg.change != "none" and G:
        R = past & (ago < cfg.change_window)
        O = past & ~R
        nr, no = (R * n).sum(1), (D * O * n).sum(1)
        ok = (nr > 0) & (no > 0)
        mr = np.where(ok, (R * S).sum(1) / np.maximum(nr, 1e-9), 0)
        mo = np.where(ok, (D * O * S).sum(1) / np.maximum(no, 1e-9), 0)
        se = np.sqrt((R * v).sum(1) / np.maximum(nr, 1e-9) ** 2
                     + (D ** 2 * O * v).sum(1) / np.maximum(no, 1e-9) ** 2)
        z = np.where(ok & (se > 0), (mr - mo) / np.maximum(se, 1e-12), 0.0)
        hit = np.abs(z) > cfg.change_z if cfg.change == "symmetric" else z < -cfg.change_z
        disc = np.where(hit, np.exp(-cfg.change_strength * (np.abs(z) - cfg.change_z)), 1.0)
        D = np.where(O, D * disc[:, None], D)
    out = {"z": z}
    last_team = np.concatenate([[None], team]) if G else np.array([None])
    for key, newteam in (("est", False), ("est_new", True)):
        if newteam:
            C = np.where(past, cfg.team_carry, 0.0)
        else:
            same = team[None, :] == last_team[:, None]
            C = np.where(past, np.where(same, 1.0, cfg.team_carry), 0.0)
        W = D * C
        ne = (W * n[None, :]).sum(1)
        sw = (W * S).sum(1)
        out[key] = (sw + cfg.K * prior) / (ne + cfg.K)
        if not newteam:
            out["n_eff"], out["trust"] = ne, ne / (ne + cfg.K)
    return out


def run_ctx(n, s, v, contexts, cfg: RatingConfig, prior):
    """Like `run`, for usage ratings: event resets on any context and a prior
    that can differ by target.

    contexts: list of (game_keys [G], target_keys [G+1], carry). A past game whose
        key differs from the target's key keeps `carry` of its weight (e.g. team,
        starting QB, play-caller). Several contexts multiply.
    prior: scalar or [G+1] (e.g. the role average for the player's current
        depth-chart slot).
    Returns est, n_eff, trust, z: [G+1] (target t uses games 0..t-1 only)."""
    n, s, v = (np.asarray(a, float) for a in (n, s, v))
    G = len(n)
    T = G + 1
    t = np.arange(T)[:, None]
    j = np.arange(G)[None, :]
    past = j < t
    ago = np.where(past, t - 1 - j, 0)
    D = np.where(past, 1.0 if cfg.halflife is None else 0.5 ** (ago / cfg.halflife), 0.0)
    S = np.broadcast_to(s[None, :], (T, G))
    z = np.zeros(T)
    if cfg.change != "none" and G:
        R = past & (ago < cfg.change_window)
        O = past & ~R
        nr, no = (R * n).sum(1), (D * O * n).sum(1)
        ok = (nr > 0) & (no > 0)
        mr = np.where(ok, (R * S).sum(1) / np.maximum(nr, 1e-9), 0)
        mo = np.where(ok, (D * O * S).sum(1) / np.maximum(no, 1e-9), 0)
        se = np.sqrt((R * v).sum(1) / np.maximum(nr, 1e-9) ** 2
                     + (D ** 2 * O * v).sum(1) / np.maximum(no, 1e-9) ** 2)
        z = np.where(ok & (se > 0), (mr - mo) / np.maximum(se, 1e-12), 0.0)
        hit = np.abs(z) > cfg.change_z if cfg.change == "symmetric" else z < -cfg.change_z
        disc = np.where(hit, np.exp(-cfg.change_strength * (np.abs(z) - cfg.change_z)), 1.0)
        D = np.where(O, D * disc[:, None], D)
    W = D.copy()
    for keys, tkeys, carry in contexts:
        if carry >= 1.0:
            continue
        keys = np.asarray(keys, dtype=object)
        tkeys = np.asarray(tkeys, dtype=object)
        W = W * np.where(keys[None, :] == tkeys[:, None], 1.0, carry)
    pr = np.broadcast_to(np.asarray(prior, float), (T,))
    ne = (W * n[None, :]).sum(1)
    est = ((W * S).sum(1) + cfg.K * pr) / (ne + cfg.K)
    return {"est": est, "n_eff": ne, "trust": ne / (ne + cfg.K) if cfg.K > 0 else np.ones(T), "z": z}
