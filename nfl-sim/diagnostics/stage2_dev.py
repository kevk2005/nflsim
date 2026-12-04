"""Stage 2 development check (2022-2024 games only; the 2025-26 holdout is not touched).

    python diagnostics/stage2_dev.py [--config config/holdout/pbp_engine_2025.toml] [--per 30] [--tag name]

Simulates every 2022-2024 regular-season game with both teams' walk-forward ratings and tendencies under a
config whose Stage 1 models were fit before 2025 (default: the 2025 holdout config), then compares with the
real games:
  - transmission: each team-game stat regressed on [own pass matchup, own run matchup, home], real vs sim
  - margin slope: real margin regressed on the sim mean margin (market slope on the same games for reference)
Results are appended to diagnostics/out/stage2_dev.jsonl under --tag.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine.engine import RCOLS, TS, Params

SEASONS = [2022, 2023, 2024]
BEFORE = dt.date(2025, 3, 1)
OUT = D.ROOT / "diagnostics" / "out" / "stage2_dev.jsonl"
KEYS = ("pass_yds", "dropbacks", "sacks", "pass_att", "ints", "pass_cmp", "rush_yds", "rush_att", "plays")


def real_team_games(g: pl.DataFrame) -> dict:
    d = D.load_pbp(BEFORE, seasons=SEASONS)
    f = d.filter(pl.col("game_id").is_in(g["game_id"].to_list()) & pl.col("kind").is_in(["pass", "run"]) & ~pl.col("two_pt")
                 & pl.col("down").is_not_null())
    nos = (pl.col("sack").fill_null(0) == 0) & (pl.col("qb_scramble").fill_null(0) == 0)
    agg = f.group_by(["game_id", "posteam"]).agg(
        dropbacks=(pl.col("qb_dropback").fill_null(0) == 1).sum(), sacks=(pl.col("sack").fill_null(0) == 1).sum(),
        pass_att=((pl.col("kind") == "pass") & nos).sum(),
        pass_cmp=(pl.col("complete_pass").fill_null(0) == 1).sum(), ints=(pl.col("interception").fill_null(0) == 1).sum(),
        pass_yds=pl.col("passing_yards").fill_null(0).sum(), rush_yds=pl.col("rushing_yards").fill_null(0).sum(),
        rush_att=(pl.col("kind") == "run").sum(),
        plays=pl.len(),
        cmp20=((pl.col("complete_pass").fill_null(0) == 1) & (pl.col("passing_yards").fill_null(0) >= 20)).sum(),
        run10=((pl.col("kind") == "run") & (pl.col("qb_scramble").fill_null(0) == 0) & (pl.col("rushing_yards").fill_null(0) >= 10)).sum())
    out = {k: np.zeros((g.height, 2)) for k in KEYS + ("cmp20", "run10")}
    for s_, col in ((0, "home_team"), (1, "away_team")):
        j = g.select("game_id", pl.col(col).alias("posteam")).join(agg, on=["game_id", "posteam"], how="left")
        for k in out:
            out[k][:, s_] = j[k].fill_null(0).to_numpy()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(S.HOLDOUT_CFG[2025]))
    ap.add_argument("--per", type=int, default=30)
    ap.add_argument("--tag", default="dev")
    ap.add_argument("--seed", type=int, default=99)
    a = ap.parse_args(argv)
    P = Params(a.config)
    g = S.schedule(SEASONS, before=BEFORE)
    R, info = S.game_inputs(g, P.c, BEFORE)
    t0 = time.time()
    r, gidx, summ = S.run_games(P, R, a.per, a.seed, keep=True)
    G, per = len(R), a.per
    sim = {k: np.stack([np.bincount(gidx, r.team[:, s, TS[k]].astype(float), minlength=G) / per for s in (0, 1)], 1)
           for k in KEYS}
    pts = np.stack([np.bincount(gidx, r.score[:, s].astype(float), minlength=G) / per for s in (0, 1)], 1)
    real = real_team_games(g)
    rpts = np.stack([g["home_score"].to_numpy(), g["away_score"].to_numpy()], 1).astype(float)
    o = RCOLS.index
    rp = np.stack([R[:, 0, o("off_pass")] + R[:, 1, o("def_pass")], R[:, 1, o("off_pass")] + R[:, 0, o("def_pass")]], 1)
    rr = np.stack([R[:, 0, o("off_run")] + R[:, 1, o("def_run")], R[:, 1, o("off_run")] + R[:, 0, o("def_run")]], 1)
    hm = np.stack([R[:, 0, o("home")], np.zeros(G)], 1)
    X = np.column_stack([np.ones(rp.size), rp.ravel(), rr.ravel(), hm.ravel()])

    def coef(y):
        return np.linalg.lstsq(X, np.asarray(y, float).ravel(), rcond=None)[0][1:]

    q = lambda a_, b_: a_ / np.maximum(b_, 1)  # noqa: E731
    rows = {"points": (rpts, pts),
            "yards_per_att": (q(real["pass_yds"], real["pass_att"]), q(sim["pass_yds"], sim["pass_att"])),
            "completion": (q(real["pass_cmp"], real["pass_att"]), q(sim["pass_cmp"], sim["pass_att"])),
            "sack_rate": (q(real["sacks"], real["dropbacks"]), q(sim["sacks"], sim["dropbacks"])),
            "int_rate": (q(real["ints"], real["pass_att"]), q(sim["ints"], sim["pass_att"])),
            "yards_per_carry": (q(real["rush_yds"], real["rush_att"]), q(sim["rush_yds"], sim["rush_att"])),
            "pass_yds": (real["pass_yds"], sim["pass_yds"]), "rush_yds": (real["rush_yds"], sim["rush_yds"]),
            "dropbacks": (real["dropbacks"], sim["dropbacks"]), "plays": (real["plays"], sim["plays"])}
    res = {"tag": a.tag, "config": a.config, "per": per, "games": G, "secs": round(time.time() - t0)}
    XtXi = np.linalg.inv(X.T @ X)

    def se_real(y):
        y = np.asarray(y, float).ravel()
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        return np.sqrt(np.diag(XtXi) * np.var(y - X @ b))[1:]

    print(f"{'team-game stat':18s} {'pass: real (se)':>17s} {'sim':>8s} {'run: real (se)':>17s} {'sim':>8s} {'home: real':>10s} {'sim':>8s}")
    tr = {}
    for nm, (ra, sa) in rows.items():
        ca, cb, se = coef(ra), coef(sa), se_real(ra)
        tr[nm] = {"real": ca.round(4).tolist(), "real_se": se.round(4).tolist(), "sim": cb.round(4).tolist()}
        print(f"{nm:18s} {ca[0]:9.3f} ({se[0]:5.3f}) {cb[0]:8.3f} {ca[1]:9.3f} ({se[1]:5.3f}) {cb[1]:8.3f} {ca[2]:10.3f} {cb[2]:8.3f}")
    res["transmission"] = tr
    # levels
    lv = {"points_per_team": (rpts.mean(), pts.mean()), "dropbacks": (real["dropbacks"].mean(), sim["dropbacks"].mean()),
          "yards_per_att": (real["pass_yds"].sum() / real["pass_att"].sum(), sim["pass_yds"].sum() / sim["pass_att"].sum()),
          "yards_per_carry": (real["rush_yds"].sum() / real["rush_att"].sum(), sim["rush_yds"].sum() / sim["rush_att"].sum()),
          "plays": (real["plays"].mean(), sim["plays"].mean())}
    res["levels"] = {k: [round(float(x), 3) for x in v] for k, v in lv.items()}
    print("levels real/sim:", res["levels"])
    # margins
    ym = rpts[:, 0] - rpts[:, 1]
    sm = summ["margin"]
    spread = g["spread_line"].cast(pl.Float64).to_numpy()
    ok = np.isfinite(spread)
    slope = lambda x, y: float(np.polyfit(x, y, 1)[0])  # noqa: E731
    # the sim mean margin has sampling noise (within-game variance / per): remove it from var(sm)
    noise = float(np.mean(summ["margin_sd"] ** 2) / per)
    c = np.cov(sm, ym)
    slope_c = c[0, 1] / (c[0, 0] - noise)
    corr_c = c[0, 1] / np.sqrt((c[0, 0] - noise) * c[1, 1])
    res["margin"] = {"slope_sim_corrected": round(float(slope_c), 3), "corr_sim_corrected": round(float(corr_c), 4),
                     "slope_sim": round(slope(sm, ym), 3), "slope_market": round(slope(spread[ok], ym[ok]), 3),
                     "corr_sim": round(float(np.corrcoef(sm, ym)[0, 1]), 4),
                     "corr_market": round(float(np.corrcoef(spread[ok], ym[ok])[0, 1]), 4),
                     "sd_sim_mean_margin": round(float(sm.std()), 3), "sd_spread": round(float(spread[ok].std()), 3),
                     "home_margin_real": round(float(ym[g["neutral"].to_numpy() == 0].mean()), 3),
                     "home_margin_sim": round(float(sm[g["neutral"].to_numpy() == 0].mean()), 3)}
    print("margin:", res["margin"])
    # game margin on rating differences (home minus away) + home: real vs sim mean margin
    Xm = np.column_stack([np.ones(G), rp[:, 0] - rp[:, 1], rr[:, 0] - rr[:, 1], hm[:, 0]])
    bm_r = np.linalg.lstsq(Xm, ym, rcond=None)[0]
    bm_s = np.linalg.lstsq(Xm, sm, rcond=None)[0]
    se_m = np.sqrt(np.diag(np.linalg.inv(Xm.T @ Xm)) * np.var(ym - Xm @ bm_r))
    lin_s = Xm[:, 1:3] @ bm_s[1:3]
    res["margin_on_ratings"] = {"real": bm_r.round(3).tolist(), "real_se": se_m.round(3).tolist(), "sim": bm_s.round(3).tolist(),
                                "slope_real_on_sim_rating_part": round(float(np.polyfit(lin_s, ym - bm_r[3] * hm[:, 0], 1)[0]), 3),
                                "resid_sd_sim_beyond_ratings": round(float(np.sqrt(max(np.var(sm - Xm @ bm_s) - noise, 0))), 3)}
    print("margin on [const, pass diff, run diff, home]:", res["margin_on_ratings"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "a") as f:
        f.write(json.dumps(res) + "\n")


if __name__ == "__main__":
    sys.exit(main())
