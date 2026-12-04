"""Phase 2: receiver catch skill, variant table (rating level).

Score: log loss of each target's completion. Baseline (a): p = cp (no receiver
effect). Current-method reference: the sim's raw shrunk catch rate used as a
receiver effect, logit(cp) + logit(catch_i) - logit(position rate). Engine
variants use logit(cp) + scale * r_i / (cbar(1-cbar)), scale fit on tuning.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nflsim.ratings import catch_skill as C  # noqa: E402
from nflsim.ratings.engine import RatingConfig  # noqa: E402


def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def main():
    a = C.targets()
    g = C.game_summaries(a)
    prior = C.fit_prior(g, 2023)
    key = list(zip(a["player_id"], a["game_id"]))
    lcp, c, season = logit(a["cp"].to_numpy()), a["c"].to_numpy(), a["season"].to_numpy()
    cbar = float(a["cp"].mean())
    tune, hold, m26 = (season >= 2019) & (season <= 2023), np.isin(season, [2024, 2025]), season == 2026

    def loss(delta, m):
        p = 1 / (1 + np.exp(-(lcp[m] + delta[m])))
        p = np.clip(p, 1e-6, 1 - 1e-6)
        return float(-(c[m] * np.log(p) + (1 - c[m]) * np.log(1 - p)).mean())

    zero = np.zeros(len(a))
    base = {k: loss(zero, m) for k, m in (("tune", tune), ("hold", hold), ("y2026", m26))}
    res = {"a_cp_only": base}

    def score(delta_unit, name, settings):
        b = minimize_scalar(lambda s: loss(s * delta_unit, tune), bounds=(0, 3), method="bounded").x
        d = b * delta_unit
        out = {"settings": settings, "scale": float(b)}
        for k, m in (("tune", tune), ("hold", hold), ("y2026", m26)):
            out[k] = loss(d, m)
            out[f"gain_{k}_x1000"] = 1000 * (base[k] - out[k])
        res[name] = out
        print(f"{name:30s} gain tune {out['gain_tune_x1000']:+.3f} hold {out['gain_hold_x1000']:+.3f} "
              f"2026 {out['gain_y2026_x1000']:+.3f} scale {b:.2f} {settings}", flush=True)
        return out

    cur = C.current_catch(g)
    pos_rate = (g.groupby("position")["rec"].sum() / g.groupby("position")["tg"].sum())
    pr_pos = a["player_id"].map(g.drop_duplicates("player_id").set_index("player_id")["position"]).map(pos_rate)
    cur_d = np.nan_to_num(logit(cur.reindex(key).to_numpy()) - logit(pr_pos.to_numpy()))
    score(cur_d, "current_raw_catch_rate", {"k_catch": 40, "halflife": 6})

    def R(cfg):
        return np.nan_to_num(C.rate_all(g, cfg, prior).reindex(key).to_numpy()) / (cbar * (1 - cbar))

    best = None
    for k, h in itertools.product([50, 100, 200, 400, 800, 1600], [8, 17, 34, 51, None]):
        cfg = RatingConfig(K=k, halflife=h)
        r = R(cfg)
        b = minimize_scalar(lambda s: loss(s * r, tune), bounds=(0, 3), method="bounded")
        if best is None or b.fun < best[0]:
            best = (b.fun, cfg, r)
    score(best[2], "engine_K_halflife", best[1].__dict__)
    cfg = best[1]
    bestc = (np.inf, None, None)
    for z, l in itertools.product([1.5, 2.0, 2.5], [0.25, 0.5, 1.0]):
        c2 = cfg.with_(change="symmetric", change_z=z, change_strength=l)
        r = R(c2)
        f = minimize_scalar(lambda s: loss(s * r, tune), bounds=(0, 3), method="bounded").fun
        if f < bestc[0]:
            bestc = (f, c2, r)
    score(bestc[2], "engine_plus_symmetric_change", bestc[1].__dict__)
    res["prior"] = prior
    (ROOT / "diagnostics" / "out" / "ratings_phase2_catch.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
