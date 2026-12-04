"""Phase 2 report checks: shrinkage of small samples, spot checks.

1. Kyle McCord's QB-accuracy rating taken apart: raw value, sample, prior, trust.
2. Is shrinkage strong enough for small samples? For QB accuracy and receiver
   catch skill: by trust bucket, regress the next game's actual residual on the
   rating (slope 1 = right size; < 1 = small-sample ratings too extreme).
3. Current (as of 2026-12-04) extreme ratings with small samples.
4. Target-share spot checks: team changes, new QBs, rookies, injury fill-ins.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nflsim.ratings import catch_skill as C  # noqa: E402
from nflsim.ratings import qb_accuracy as Q  # noqa: E402
from nflsim.ratings import settings  # noqa: E402
from nflsim.ratings import target_share as T  # noqa: E402
from nflsim.ratings.engine import RatingConfig, run  # noqa: E402

NOW = pd.Timestamp("2026-12-04")
OUT = ROOT / "diagnostics" / "out"


def names():
    return pd.read_parquet(ROOT / "data" / "raw" / "players" / "players.parquet").set_index("gsis_id")


def qb_cfg():
    s = settings()["qb_accuracy"]
    return RatingConfig(**s["engine"]), s


def mccord():
    pl_ = names()
    pid = pl_.index[(pl_["display_name"] == "Kyle McCord") & (pl_["position"] == "QB")][0]
    cfg, s = qb_cfg()
    a = Q.attempts()
    g = Q.game_summaries(a, opp_adjust=False)
    x = g[(g["player_id"] == pid) & (g["gameday"] < NOW)].reset_index(drop=True)
    curve = Q.age_curve_fn(Q.fit_age_curve(2023))
    ac = curve(x["age"].to_numpy())
    age_now = (NOW - pd.Timestamp(pl_.loc[pid, "birth_date"])).days / 365.25
    prior = s["prior"][x["group"].iloc[0]]
    r = run(x["n"], x["s"], x["v"], x["team"].to_numpy(), ac, cfg, prior, np.concatenate([ac, [curve(age_now)]]))
    raw_att = int(x["att"].sum())
    xa = a[(a["passer_player_id"] == pid) & (a["gameday"] < NOW)]
    out = {"player": "Kyle McCord", "draft": f"round {pl_.loc[pid, 'draft_round']}, pick {pl_.loc[pid, 'draft_pick']}",
           "draft_group": x["group"].iloc[0], "games": len(x), "attempts": raw_att,
           "raw_cpoe_all_attempts_pts": 100 * float((xa["c"] - xa["cp"]).mean()),
           "raw_cpoe_garbage_weighted_pts": 100 * float(x["s"].sum() / x["n"].sum()),
           "n_eff_after_decay_and_garbage": float(r["n_eff"][-1]), "K": cfg.K,
           "trust_in_own_data": float(r["trust"][-1]), "prior_pts": 100 * prior,
           "change_detection_z": float(r["z"][-1]),
           "rating_pts": 100 * float(r["est"][-1]),
           "scaled_rating_used_pts": 100 * float(r["est"][-1]) * s["scale"],
           "log_odds_shift": float(r["est"][-1]) * s["scale"] / (s["cbar"] * (1 - s["cbar"])),
           "by_game": x.assign(cpoe_pts=100 * x["s"] / x["n"])[["game_id", "att", "cpoe_pts"]].round(1).to_dict("records")}
    return out


def slope_by_trust(est, trust, resid_sum, n, label):
    """Regress the next game's residual (per unit) on the rating, by trust bucket."""
    d = pd.DataFrame({"est": est, "trust": trust, "y": resid_sum / np.maximum(n, 1e-9), "w": n}).dropna()
    d = d[d["w"] > 0]
    d["bucket"] = pd.cut(d["trust"], [0, .1, .25, .5, .75, 1.0001], labels=["<.10", ".10-.25", ".25-.50", ".50-.75", ">.75"])
    rows = []
    for b, z in d.groupby("bucket", observed=True):
        if len(z) < 30 or z["est"].std() == 0:
            continue
        X = z["est"] - np.average(z["est"], weights=z["w"])
        Y = z["y"] - np.average(z["y"], weights=z["w"])
        sl = float(np.sum(z["w"] * X * Y) / np.sum(z["w"] * X * X))
        se = float(np.sqrt(np.sum(z["w"] * (Y - sl * X) ** 2) / np.sum(z["w"]) / np.sum(z["w"] * X * X) * z["w"].mean()))
        rows.append({"rating": label, "trust": str(b), "player_games": len(z), "rating_sd_pts": 100 * z["est"].std(),
                     "slope": sl, "slope_se": se})
    return rows


def shrink_checks():
    rows = []
    cfg, s = qb_cfg()
    a = Q.attempts()
    g = Q.game_summaries(a, opp_adjust=False)
    curve = Q.age_curve_fn(Q.fit_age_curve(2023))
    rt = Q.rate_all(g, cfg, s["prior"], curve).dropna(subset=["game_id"])
    j = rt.merge(g[["player_id", "game_id", "n", "s", "season"]], on=["player_id", "game_id"])
    j = j[j["season"] >= 2019]
    rows += slope_by_trust(j["est"].to_numpy() * s["scale"], j["trust"].to_numpy(), j["s"].to_numpy(), j["n"].to_numpy(),
                           "QB accuracy (scaled)")
    cs = settings()["catch_skill"]
    ccfg = RatingConfig(**cs["engine"])
    cg = C.game_summaries(C.targets())
    est, tr = [], []
    for pid, x in cg.groupby("player_id", sort=False):
        r = run(x["n"], x["s"], x["v"], x["team"].to_numpy(), np.zeros(len(x)), ccfg,
                cs["prior"].get(x["position"].iloc[0], 0.0))
        est.append(r["est"][:-1])
        tr.append(r["trust"][:-1])
    cg["est"], cg["trust"] = np.concatenate(est), np.concatenate(tr)
    h = cg[cg["season"] >= 2019]
    rows += slope_by_trust(h["est"].to_numpy() * cs["scale"], h["trust"].to_numpy(), h["s"].to_numpy(), h["n"].to_numpy(),
                           "Receiver catch skill (scaled)")
    return pd.DataFrame(rows), cg


def current_extremes(cg):
    pl_ = names()
    cfg, s = qb_cfg()
    t = pd.read_parquet(Q.TABLE)
    t = t[t["after"] < NOW].sort_values("after").groupby("player_id").tail(1)
    t = t[t["after"] >= "2026-08-01"]
    q = t.assign(player=t["player_id"].map(pl_["display_name"]), rating_pts=100 * t["est"],
                 trust=t["trust"].round(2), n_eff=t["n_eff"].round(0))[["player", "rating_pts", "n_eff", "trust"]]
    q = q.sort_values("rating_pts")
    last = cg[cg["gameday"] < NOW].groupby("player_id").tail(1)
    last = last[last["season"] == 2026]
    tot = cg[cg["gameday"] < NOW].groupby("player_id").agg(targets=("tg", "sum"), raw=("s", "sum"), n_tot=("n", "sum"))
    last = last.join(tot, on="player_id")
    cs = settings()["catch_skill"]
    ccfg = RatingConfig(**cs["engine"])
    cur = []
    for pid in last["player_id"]:
        x = cg[(cg["player_id"] == pid) & (cg["gameday"] < NOW)]
        r = run(x["n"], x["s"], x["v"], x["team"].to_numpy(), np.zeros(len(x)), ccfg,
                cs["prior"].get(x["position"].iloc[0], 0.0))
        cur.append((r["est"][-1], r["trust"][-1]))
    last["rating_pts"] = [100 * c[0] for c in cur]
    last["trust"] = [c[1] for c in cur]
    last["raw_pts"] = 100 * last["raw"] / last["n_tot"]
    last["player"] = last["player_id"].map(pl_["display_name"])
    last["bucket"] = pd.cut(last["targets"], [0, 30, 100, 300, 10_000], labels=["<30", "30-100", "100-300", "300+"])
    summ = last.groupby("bucket", observed=True).agg(receivers=("player", "size"), raw_sd_pts=("raw_pts", "std"),
                                                     rating_sd_pts=("rating_pts", "std"),
                                                     max_abs_rating_pts=("rating_pts", lambda v: v.abs().max()))
    ext = last.reindex(last["rating_pts"].abs().sort_values(ascending=False).index).head(8)[
        ["player", "position", "targets", "raw_pts", "trust", "rating_pts"]]
    return q, summ, ext


def target_share_checks():
    pl_ = names()
    pg = T.inputs()
    s = settings()["target_share"]
    cfg = RatingConfig(**s["engine"])
    pg["rating"] = T.rate_all(pg, cfg, qb_carry=s["qb_carry"], team_carry=s["team_carry"], adjust=s["adjust"])
    pg["current"] = T.current_method(pg)
    pg["player"] = pg["player_id"].map(pl_["display_name"])
    # small samples now: players with <= 3 games for their team in 2026 and a big rating
    now = pg[pg["season"] == 2026].copy()
    ngames = now.groupby("player_id").size()
    # rating for the next game: run on all games so far
    rows = []
    for pid in ngames.index:
        x = pg[pg["player_id"] == pid]
        if not len(x):
            continue
        lk = T.TargetShareLookup(x, cfg, s["adjust"], s["qb_carry"], s["team_carry"])
        r = lk.get(pid, NOW, x["team"].iloc[-1], x["qb"].iloc[-1], x["prior"].iloc[-1])
        rows.append({"player": x["player"].iloc[-1], "pos": x["position"].iloc[-1], "games_2026": int(ngames[pid]),
                     "career_games": len(x), "last_game_share": float(x["share"].iloc[-1]),
                     "rating_next": r, "role_prior": float(x["prior"].iloc[-1])})
    cur = pd.DataFrame(rows)
    small = cur[cur["career_games"] <= 4].sort_values("rating_next", ascending=False).head(8)
    # accuracy by sample size (holdout): mean abs error of share, rating vs current, by career games
    h = pg[pg["season"].isin([2024, 2025, 2026])].copy()
    h["career_n"] = h.groupby("player_id").cumcount()
    h["bucket"] = pd.cut(h["career_n"], [-1, 0, 3, 8, 1000], labels=["first game", "1-3 games", "4-8", "9+"])
    acc = h.groupby("bucket", observed=True).apply(lambda z: pd.Series({
        "player_games": len(z), "mae_rating": (z["rating"] - z["share"]).abs().mean(),
        "mae_current": (z["current"] - z["share"]).abs().mean(),
        "bias_rating": (z["share"] - z["rating"]).mean(), "bias_current": (z["share"] - z["current"]).mean()}),
        include_groups=False)
    # named spot checks: first 4 games with a new team / new QB / as a rookie
    cases = [("DK Metcalf", 2025, "team change SEA->PIT"), ("Davante Adams", 2025, "team change NYJ->LA"),
             ("Stefon Diggs", 2025, "team change HOU->NE, off ACL"), ("Garrett Wilson", 2025, "new QB (Fields)"),
             ("Tee Higgins", 2025, "same QB (control)"), ("Tetairoa McMillan", 2025, "rookie, #8 pick"),
             ("Travis Hunter", 2025, "rookie, two-way"), ("Brock Bowers", 2024, "rookie TE"),
             ("Calvin Ridley", 2024, "team change JAX->TEN"), ("Keenan Allen", 2024, "team change LAC->CHI")]
    sc = []
    for nm_, season, note in cases:
        x = pg[(pg["player"] == nm_) & (pg["season"] == season)].head(4)
        if x.empty:
            continue
        sc.append({"player": nm_, "season": season, "note": note, "games": len(x),
                   "rating_before_g1": round(float(x["rating"].iloc[0]), 3),
                   "current_before_g1": round(float(x["current"].iloc[0]), 3),
                   "actual_share_g1_4": round(float(x["targets"].sum() / x["team_targets"].sum()), 3),
                   "mean_rating_g1_4": round(float(x["rating"].mean()), 3),
                   "mean_current_g1_4": round(float(x["current"].mean()), 3)})
    # injury fill-ins: games where usual teammates were out (vacated >= .15)
    fi = h[h["missing"] >= .15]
    fill = {"player_games": len(fi), "actual_mean_share": fi["share"].mean(),
            "rating_mean": fi["rating"].mean(), "current_mean": fi["current"].mean(),
            "note": "raw ratings before renormalizing over active players (the sim renormalizes)"}
    return small, acc, pd.DataFrame(sc), fill


def main():
    pd.set_option("display.width", 250)
    m = mccord()
    print("== McCord ==")
    for k, v in m.items():
        if k != "by_game":
            print(f"  {k}: {v}")
    print(pd.DataFrame(m["by_game"]).to_string(index=False))
    sl, cg = shrink_checks()
    print("\n== Shrinkage check (slope of next game's actual on the rating; 1 = right size) ==")
    print(sl.round(3).to_string(index=False))
    q, summ, ext = current_extremes(cg)
    print("\n== QB accuracy, QBs who played in 2026: most extreme ==")
    print(pd.concat([q.head(6), q.tail(4)]).round(2).to_string(index=False))
    print("\n== Receiver catch skill now, by career targets ==")
    print(summ.round(2).to_string())
    print(ext.round(2).to_string(index=False))
    small, acc, sc, fill = target_share_checks()
    print("\n== Target share: small-sample players (<=4 career games), highest ratings now ==")
    print(small.round(3).to_string(index=False))
    print("\n== Target share accuracy by career games (2024-26) ==")
    print(acc.round(4).to_string())
    print("\n== Target share spot checks ==")
    print(sc.to_string(index=False))
    print("\n== Injury fill-in games ==", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in fill.items()})
    import json
    (OUT / "ratings_phase2_checks.json").write_text(json.dumps(
        {"mccord": m, "shrink": sl.to_dict("records"), "qb_extremes": q.to_dict("records"),
         "catch_by_targets": summ.reset_index().astype({"bucket": str}).to_dict("records"),
         "catch_extremes": ext.to_dict("records"), "ts_small": small.to_dict("records"),
         "ts_accuracy": acc.reset_index().astype({"bucket": str}).to_dict("records"),
         "ts_spot": sc.to_dict("records"), "fill_in": fill}, indent=1, default=str))


if __name__ == "__main__":
    main()
