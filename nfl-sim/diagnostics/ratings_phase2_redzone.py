"""Phase 2: red-zone role vs the sim's current TD assignment (rating level).

For each team-game with receiving TDs: which active receivers scored them?
P(i) proportional to a TD propensity, normalized over the receivers who played.
Score = log loss per receiving TD. Fit on 2019-2023, holdout 2024-25, 2026.

Propensities compared:
  current   target share (current formula) x catch x TD-per-reception ratio
            (players.fit_team_players: k_catch 40, k_td 30, half-life 6, season carry .5)
  ts        target-share rating only (Phase 2 usage rating)
  rz        red-zone target-share rating (engine, K / half-life fit)
  rz10      inside-10 target-share rating
  blend     ts^a * rz^b * rz10^c (exponents fit on tuning)
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nflsim.ratings import target_share as T  # noqa: E402
from nflsim.ratings.engine import RatingConfig, run_ctx  # noqa: E402
from nflsim.ratings.redzone import rz_targets  # noqa: E402


def engine_share(pg, n_col, s_col, prior, cfg, team_carry=0.75, qb_carry=0.75):
    est = np.full(len(pg), np.nan)
    for pid, x in pg.groupby("player_id", sort=False):
        n, s = x[n_col].to_numpy(float), x[s_col].to_numpy(float)
        pr = prior.loc[x.index].to_numpy()
        p0 = np.maximum(pr, .05)
        team, qb = x["team"].to_numpy(), x["qb"].to_numpy()
        ctx = [(team, np.concatenate([team, team[-1:]]), team_carry), (qb, np.concatenate([qb, qb[-1:]]), qb_carry)]
        r = run_ctx(n, s, n * p0 * (1 - p0), ctx, cfg, np.concatenate([pr, pr[-1:]]))
        est[x.index.to_numpy()] = r["est"][:-1]
    return est


def current_td(pg, hl=6.0, sc=0.5, k_share=60., k_catch=40., k_td=30., max_games=24):
    """Current sim: share x catch x td ratio (relative to the position rate)."""
    pos_c = (pg.groupby("position")["receptions"].sum() / pg.groupby("position")["targets"].sum()).to_dict()
    pos_t = ((pg.groupby("position")["rec_td"].sum() + 1) / (pg.groupby("position")["receptions"].sum() + 20)).to_dict()
    out = np.full(len(pg), np.nan)
    for pid, x in pg.groupby("player_id", sort=False):
        tg, tt, rc, td, se = (x[c].to_numpy(float) for c in ("targets", "team_targets", "receptions", "rec_td", "season"))
        pr, ps = x["prior"].to_numpy(), x["position"].iloc[0]
        for t in range(len(x)):
            k_ = np.arange(max(0, t - max_games), t)
            w = 0.5 ** ((t - 1 - k_) / hl) * sc ** (se[t] - se[k_])
            share = (np.sum(w * tg[k_]) + k_share * pr[t]) / (np.sum(w * tt[k_]) + k_share)
            catch = (np.sum(w * rc[k_]) + k_catch * pos_c.get(ps, .62)) / (np.sum(w * tg[k_]) + k_catch)
            tdr = (np.sum(w * td[k_]) + k_td * pos_t.get(ps, .06)) / (np.sum(w * rc[k_]) + k_td) / pos_t.get(ps, .06)
            out[x.index[t]] = share * catch * tdr * pos_t.get(ps, .06)
    return out


def td_loss(pg, prop, mask):
    d = pd.DataFrame({"g": pg["game_id"], "t": pg["team"], "td": pg["rec_td"], "e": np.clip(prop, 1e-5, None)})[mask]
    d["p"] = d["e"] / d.groupby(["g", "t"])["e"].transform("sum")
    m = d["td"] > 0
    return float(-(d.loc[m, "td"] * np.log(d.loc[m, "p"])).sum() / d["td"].sum())


def main():
    pg = T.inputs()
    rz = rz_targets()
    pg = pg.merge(rz, on=["game_id", "team", "player_id"], how="left")
    team_rz = rz.drop_duplicates(["game_id", "team"])[["game_id", "team", "team_rz", "team_rz10"]]
    pg = pg.drop(columns=["team_rz", "team_rz10"]).merge(team_rz, on=["game_id", "team"], how="left")
    for c in ("rz", "rz10", "team_rz", "team_rz10"):
        pg[c] = pg[c].fillna(0)
    pg = pg.sort_values(["gameday", "game_id"]).reset_index(drop=True)
    # role red-zone / overall ratio (two previous seasons) -> prior
    pg["rz_share"] = pg["rz"] / pg["team_rz"].clip(lower=1)
    pg["rz10_share"] = pg["rz10"] / pg["team_rz10"].clip(lower=1)
    ratio, ratio10 = {}, {}
    for s in sorted(pg["season"].unique()):
        h = pg[(pg["season"] < s) & (pg["season"] >= s - 2) & (pg["team_rz"] > 0)]
        ratio[s] = (h.groupby("role")["rz_share"].mean() / h.groupby("role")["share"].mean()).to_dict() if len(h) else {}
        h10 = h[h["team_rz10"] > 0]
        ratio10[s] = (h10.groupby("role")["rz10_share"].mean() / h10.groupby("role")["share"].mean()).to_dict() if len(h10) else {}
    tune = pg["season"].between(2019, 2023).to_numpy()
    hold = pg["season"].isin([2024, 2025]).to_numpy()
    m26 = (pg["season"] == 2026).to_numpy()
    res = {}

    def sc(prop):
        return {"tune": td_loss(pg, prop, tune), "hold": td_loss(pg, prop, hold), "y2026": td_loss(pg, prop, m26)}

    cur = current_td(pg)
    res["current"] = sc(cur)
    ts = T.rate_all(pg, RatingConfig(K=20, halflife=4), qb_carry=.75, team_carry=.75, adjust=True)
    res["ts_only"] = sc(ts)
    print("current", res["current"], "\nts only", res["ts_only"], flush=True)
    best = {}
    for name, n_col, s_col, rat in (("rz", "team_rz", "rz", ratio), ("rz10", "team_rz10", "rz10", ratio10)):
        prior = pd.Series([max(r_.get(s, {}).get(role, 1.0), .05) * pr for s, role, pr, r_ in
                           zip(pg["season"], pg["role"], pg["prior"], [rat] * len(pg))], index=pg.index)
        cand = []
        for k, h in itertools.product([2, 5, 10, 20, 40], [4, 8, 17, 34, None]):
            e = engine_share(pg, n_col, s_col, prior, RatingConfig(K=k, halflife=h))
            cand.append((td_loss(pg, e, tune), k, h, e))
        cand.sort(key=lambda x: x[0])
        _, k, h, e = cand[0]
        best[name] = e
        res[name] = {"K": k, "halflife": h, **sc(e)}
        print(name, res[name], flush=True)
    X = np.log(np.clip(np.column_stack([ts, best["rz"], best["rz10"], cur]), 1e-5, None))

    def f(w, m):
        return td_loss(pg, np.exp(X[:, :3] @ w), m)
    w = minimize(lambda w: f(w, tune), x0=[1, 0, 0], method="Nelder-Mead").x
    res["blend_ts_rz_rz10"] = {"exponents": w.tolist(), "tune": f(w, tune), "hold": f(w, hold), "y2026": f(w, m26)}
    print("blend", res["blend_ts_rz_rz10"])
    (ROOT / "diagnostics" / "out" / "ratings_phase2_redzone.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
