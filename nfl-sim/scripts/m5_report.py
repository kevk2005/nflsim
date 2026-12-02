"""Milestone 5 keep test: candidate vs baseline game walk-forward (paired).

Usage (from nfl-sim/):
    python scripts/m5_report.py <baseline_suffix> <candidate_suffix> [subset]
      suffixes name data/processed/wf_predictions<suffix>.parquet, e.g.
      _m5-none  _m5-qb_split  _m5-qb_split_f-draft
    subset: qb | qb_avail | key_injuries | travel | none   (see SPEC.md keep rule)

Writes data/processed/m5/<candidate_suffix>.json and prints the table.
Keep rule (SPEC.md, written before any candidate was run):
  (a) Brier and log loss both improve on all games;
  (b) margin MAE and total MAE not worse by more than 0.02;
  (c) Brier on the candidate's subset not worse.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
EPS = 1e-4
N_BOOT = 2000


def per_game(pr: pd.DataFrame) -> pd.DataFrame:
    y = np.where(pr["home_score"] > pr["away_score"], 1.0,
                 np.where(pr["home_score"] < pr["away_score"], 0.0, np.nan))
    p = pr["sim_wp"].clip(EPS, 1 - EPS)
    return pd.DataFrame({
        "game_id": pr["game_id"].to_numpy(),
        "brier": (p - y) ** 2,
        "log_loss": -(y * np.log(p) + (1 - y) * np.log(1 - p)),
        "margin_ae": (pr["sim_margin"] - (pr["home_score"] - pr["away_score"])).abs(),
        "total_ae": (pr["sim_total"] - (pr["home_score"] + pr["away_score"])).abs(),
    })


def subset_ids(name: str, games: list) -> set:
    gf = pd.read_parquet(PROCESSED / "game_features.parquet").set_index("game_id").loc[games]
    if name in ("none", "", None):
        return set()
    if name == "qb":
        m = np.zeros(len(gf), bool)
        for s in ("home", "away"):
            m |= gf[f"{s}_qb_changed"].fillna(False).astype(bool).to_numpy()
            m |= (gf[f"{s}_qb_n_obs"] < 8).to_numpy()
            m |= (gf[f"{s}_qb_mix_share"].fillna(1.0) < 0.5).to_numpy()
    elif name == "qb_avail":
        m = ((gf["home_qb_start_prob"] < 1) | (gf["away_qb_start_prob"] < 1)).to_numpy()
    elif name == "key_injuries":
        m = np.zeros(len(gf), bool)
        for s in ("home", "away"):
            m |= ((gf[f"{s}_inj_skill"] >= 0.10) | (gf[f"{s}_inj_ol"] >= 1)
                  | (gf[f"{s}_inj_rush"] >= 1)).to_numpy()
    elif name == "travel":
        m = (((gf["home_travel_mi"] - gf["away_travel_mi"]).abs() >= 1000)
             | ((gf["home_tz_shift"].abs() - gf["away_tz_shift"].abs()).abs() >= 2)).to_numpy()
    else:
        raise SystemExit(f"unknown subset {name}")
    return set(gf.index[m])


def compare(a: pd.DataFrame, b: pd.DataFrame, rng) -> dict:
    """Paired deltas b - a with bootstrap CIs over games (NaN brier/log = ties)."""
    out = {"n": int(len(a))}
    idx = rng.integers(0, len(a), (N_BOOT, len(a)))
    for k in ("brier", "log_loss", "margin_ae", "total_ae"):
        va, vb = a[k].to_numpy(float), b[k].to_numpy(float)
        ok = np.isfinite(va) & np.isfinite(vb)
        d = np.where(ok, vb - va, 0.0)
        w = ok.astype(float)
        boot = (d[idx].sum(1) / np.maximum(w[idx].sum(1), 1))
        out[k] = {"base": float(np.nanmean(va[ok])), "cand": float(np.nanmean(vb[ok])),
                  "delta": float(d.sum() / max(w.sum(), 1)),
                  "ci95": [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))]}
    return out


def main(argv=None):
    argv = argv or sys.argv[1:]
    base_sfx, cand_sfx = argv[0], argv[1]
    subset = argv[2] if len(argv) > 2 else "none"
    a = pd.read_parquet(PROCESSED / f"wf_predictions{base_sfx}.parquet")
    b = pd.read_parquet(PROCESSED / f"wf_predictions{cand_sfx}.parquet")
    a = a.set_index("game_id").loc[b["game_id"]].reset_index()
    assert (a["game_id"].to_numpy() == b["game_id"].to_numpy()).all()
    ga, gb = per_game(a), per_game(b)
    rng = np.random.default_rng(0)
    res = {"baseline": base_sfx, "candidate": cand_sfx, "subset": subset,
           "all": compare(ga, gb, rng)}
    ids = subset_ids(subset, list(b["game_id"]))
    if ids:
        m = ga["game_id"].isin(ids).to_numpy()
        res["subset_games"] = compare(ga[m].reset_index(drop=True), gb[m].reset_index(drop=True), rng)
    A = res["all"]
    rule_a = A["brier"]["delta"] < 0 and A["log_loss"]["delta"] < 0
    rule_b = A["margin_ae"]["delta"] <= 0.02 and A["total_ae"]["delta"] <= 0.02
    rule_c = (res["subset_games"]["brier"]["delta"] <= 0) if ids else True
    res["rule"] = {"a_brier_and_logloss_improve": bool(rule_a),
                   "b_mae_not_worse_0.02": bool(rule_b),
                   "c_subset_brier_not_worse": bool(rule_c),
                   "KEEP": bool(rule_a and rule_b and rule_c)}
    (PROCESSED / "m5").mkdir(exist_ok=True)
    (PROCESSED / "m5" / f"{cand_sfx.strip('_')}.json").write_text(json.dumps(res, indent=2))
    print(f"{cand_sfx} vs {base_sfx}")
    for part in ("all", "subset_games"):
        if part not in res:
            continue
        r = res[part]
        print(f"  {part:13s} n={r['n']}")
        for k in ("brier", "log_loss", "margin_ae", "total_ae"):
            x = r[k]
            print(f"    {k:9s} {x['base']:.4f} -> {x['cand']:.4f}  delta {x['delta']:+.4f} "
                  f"(95% CI {x['ci95'][0]:+.4f} to {x['ci95'][1]:+.4f})")
    print("  rule:", res["rule"])
    return res


if __name__ == "__main__":
    main()
