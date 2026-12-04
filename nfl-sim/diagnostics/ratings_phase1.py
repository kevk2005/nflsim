"""Phase 1: QB accuracy rating, variant table (rating-level backtest).

Each variant's settings are fit on 2019-2023 (tuning) and scored on 2024-2025
(holdout); 2026 is reported separately. Score: log loss of every pass attempt's
completion, p = sigmoid(logit(cp) + scale * rating / (cbar(1-cbar))), rating as
of before the game. Baseline (a) = rating 0 = league-average completion given
cp, which is what the current sim's borrowed plays give on average.

  python diagnostics/ratings_phase1.py   -> diagnostics/out/ratings_phase1.json
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "diagnostics" / "out"

from nflsim.ratings.engine import RatingConfig  # noqa: E402
from nflsim.ratings import qb_accuracy as Q  # noqa: E402

TUNE = range(2019, 2024)
HOLD = (2024, 2025)
KS = [10, 25, 50, 100, 200, 400, 800, 1600]
HLS = [4, 8, 17, 34, 51, None]


def main():
    t0 = time.time()
    a = Q.attempts()
    g = Q.game_summaries(a, opp_adjust=True)
    g_noopp = Q.game_summaries(a, opp_adjust=False)
    prior = Q.fit_prior(g, 2023)
    age_tab = Q.fit_age_curve(2023)
    curve = Q.age_curve_fn(age_tab)
    ev = Q.Evaluator(a, g)
    ev0 = Q.Evaluator(a, g_noopp)
    tune = np.isin(ev.season, list(TUNE))
    hold = np.isin(ev.season, HOLD)
    m26 = ev.season == 2026
    print(f"inputs ready {time.time() - t0:.0f}s; attempts {len(a)}; prior {prior}")
    res, cache = {}, {}

    def R_of(cfg, gg=g, e=ev, source="cpoe"):
        k = (cfg, id(gg), source)
        if k not in cache:
            cache[k] = e.ratings_per_attempt(Q.rate_all(gg, cfg, prior, curve, source))
        return cache[k]

    def best(cfgs, gg=g, e=ev):
        sc = []
        for c in cfgs:
            R = R_of(c, gg, e)
            s = e.score(R, tune, hold)
            sc.append((s["tune_ll"], c, s))
        sc.sort(key=lambda x: x[0])
        return sc[0][1], sc[0][2]

    def record(name, cfg, s, e=ev, extra=None):
        R = np.nan_to_num(R_of(cfg, g if e is ev else g_noopp, e))
        s26 = e.score(R, tune, m26, scale=s["scale"])
        res[name] = {"cfg": cfg.__dict__ if cfg else None, **s, "y2026_gain_x1000": s26["hold_gain_x1000"],
                     **(extra or {})}
        print(f"{name:42s} hold gain {s['hold_gain_x1000']:+.3f}  tune {s['tune_gain_x1000']:+.3f}  "
              f"2026 {s26['hold_gain_x1000']:+.3f}  scale {s['scale']:.2f}  {cfg}", flush=True)

    zero = np.zeros(len(a))
    b0 = ev.score(zero, tune, hold, scale=0.0)
    res["a_baseline"] = {**b0, "base_hold_ll": b0["hold_ll"], "base_tune_ll": b0["tune_ll"]}
    print(f"a baseline: tune ll {b0['tune_ll']:.5f} hold ll {b0['hold_ll']:.5f}")

    # b: shrinkage only (context layers on: opponent adj + garbage weight), no decay
    cb, sb = best([RatingConfig(K=k) for k in KS])
    record("b_shrink_only", cb, sb)
    cb0, sb0 = best([RatingConfig(K=k) for k in KS], g_noopp, ev0)
    record("b_shrink_only_no_opp_adjust", cb0, sb0, ev0)
    # c: + recency (K and half-life jointly)
    cc, sc = best([RatingConfig(K=k, halflife=h) for k, h in itertools.product(KS, HLS)])
    record("c_plus_recency", cc, sc)
    hl_table = {}
    for h in HLS:
        c_, s_ = best([RatingConfig(K=k, halflife=h) for k in KS])
        hl_table[str(h)] = {"K": c_.K, "tune_gain": s_["tune_gain_x1000"], "hold_gain": s_["hold_gain_x1000"]}
    res["halflife_scan"] = hl_table
    # d / e: change detection
    grid = list(itertools.product([1.5, 2.0, 2.5], [0.25, 0.5, 1.0]))
    cd, sd = best([cc.with_(change="decline", change_z=z, change_strength=l) for z, l in grid])
    record("d_plus_decline_only_change", cd, sd)
    ce, se = best([cc.with_(change="symmetric", change_z=z, change_strength=l) for z, l in grid])
    record("e_plus_symmetric_change", ce, se)
    # f: + age (on top of the better of c/d/e)
    base_f = min([(sc, cc), (sd, cd), (se, ce)], key=lambda x: x[0]["tune_ll"])[1]
    cf, sf = best([base_f.with_(age=True, K=k) for k in KS])
    record("f_plus_age", cf, sf)
    # event reset: team change carry-over
    best_core = min([(sf, cf), (sc, cc), (sd, cd), (se, ce)], key=lambda x: x[0]["tune_ll"])[1]
    ct, st = best([best_core.with_(team_carry=c) for c in (1.0, 0.75, 0.5, 0.25)])
    record("plus_team_change_reset", ct, st)
    core = min([(st, ct), (sf, cf), (sc, cc), (sd, cd), (se, ce)], key=lambda x: x[0]["tune_ll"])[1]

    # blend: cpoe + PFR bad throws + FTN catchable, weights fit on tuning
    from scipy.optimize import minimize
    Rc = np.nan_to_num(R_of(core))
    src = {}
    for name in ("bad", "ftn"):
        bestv = None
        for k, h in itertools.product([100, 400, 1600], [17, 51, None]):
            c = RatingConfig(K=k, halflife=h)
            R = np.nan_to_num(ev.ratings_per_attempt(Q.rate_all(g, c, prior, None, name)))
            cor = np.corrcoef(R[tune], (ev.c - ev.a["cp"].to_numpy())[tune])[0, 1]
            if bestv is None or cor > bestv[0]:
                bestv = (cor, c, R)
        src[name] = bestv
    X = np.column_stack([Rc, src["bad"][2], src["ftn"][2]]) / (ev.cbar * (1 - ev.cbar))

    def ll(w, m):
        return ev.loss(X @ w, m)
    fit = minimize(lambda w: ll(w, tune), x0=[1, 0, 0], method="Nelder-Mead")
    w = fit.x
    base_h, base_t = ev.loss(zero, hold), ev.loss(zero, tune)
    res["g_full_blend"] = {"cfg": core.__dict__, "weights_cpoe_bad_ftn": w.tolist(),
                           "bad_cfg": src["bad"][1].__dict__, "ftn_cfg": src["ftn"][1].__dict__,
                           "tune_gain_x1000": 1000 * (base_t - ll(w, tune)),
                           "hold_gain_x1000": 1000 * (base_h - ll(w, hold)),
                           "y2026_gain_x1000": 1000 * (ev.loss(zero, m26) - ll(w, m26))}
    print("g full blend", res["g_full_blend"])
    s_core = ev.score(Rc, tune, hold)
    record("g_core_no_blend", core, s_core)

    # by-attempt-volume and calibration of QB-game completion %, holdout
    x = Rc / (ev.cbar * (1 - ev.cbar)) * s_core["scale"]
    p = 1 / (1 + np.exp(-(ev.lcp + x)))
    d = pd.DataFrame({"pid": ev.a["passer_player_id"], "gid": ev.a["game_id"], "season": ev.season,
                      "c": ev.c, "cp": ev.a["cp"], "p": p})
    qg = d[np.isin(d["season"], HOLD)].groupby(["pid", "gid"]).agg(att=("c", "size"), c=("c", "sum"),
                                                                     cp=("cp", "sum"), p=("p", "sum"))
    qg = qg[qg["att"] >= 15]
    res["qb_game_holdout"] = {
        "n": int(len(qg)),
        "corr_pred_cpoe_vs_actual_cpoe": float(np.corrcoef((qg.p - qg.cp) / qg.att, (qg.c - qg.cp) / qg.att)[0, 1]),
        "rmse_completions_baseline": float(np.sqrt(((qg.c - qg.cp) ** 2).mean())),
        "rmse_completions_rating": float(np.sqrt(((qg.c - qg.p) ** 2).mean()))}
    res["prior"] = prior
    res["age_curve"] = {"deltas_by_age": age_tab.reset_index().to_dict("records"),
                        "smoothed_delta": curve.deltas.round(4).to_dict()}
    res["defense_cfg"] = Q.DEF_CFG.__dict__
    (OUT / "ratings_phase1.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: res[k] for k in ("qb_game_holdout", "halflife_scan")}, indent=1))
    print(f"done {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
