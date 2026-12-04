"""Do coverage / scheme splits persist? (rating spec, Phase 5 pre-check)

For each split (man vs zone, single-high vs two-high, Cover 3 vs other, blitz vs
no blitz, play action vs not, pressure vs not, out of pocket vs in) and each
metric, every player-season gets a split difference d = mean(A) - mean(B).
Two persistence checks:
  year-to-year   corr(d in season t, d in season t+1), same player
  split-half     corr(d in odd games, d in even games), same season
                 (Spearman-Brown corrected to a full season)
A placebo split (plays assigned to A/B at random) shows what pure noise gives.
Slope of d(t+1) on d(t) = how much of last season's split carries forward.

  python diagnostics/coverage_splits.py      -> diagnostics/out/coverage_splits.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "diagnostics" / "out"
MAN = {"COVER_0", "COVER_1", "2_MAN"}
ZONE = {"COVER_2", "COVER_3", "COVER_4", "COVER_6", "COVER_9", "PREVENT"}
SINGLE = {"COVER_1", "COVER_3"}
TWO = {"COVER_2", "2_MAN", "COVER_4", "COVER_6"}
MIN_QB, MIN_REC = 40, 12      # per arm per player-season (dropbacks / targets)


def plays() -> pd.DataFrame:
    out = []
    for s in range(2016, 2026):
        p = pl.read_parquet(RAW / "pbp" / f"{s}.parquet").filter(
            (pl.col("qb_dropback") == 1) & (pl.col("season_type") == "REG")).select(
            ["game_id", "play_id", "season", "week", "posteam", "passer_player_id", "receiver_player_id",
             "pass_attempt", "sack", "complete_pass", "cp", "epa", "yards_gained", "wp", "qb_scramble"]).to_pandas()
        pa = pl.read_parquet(RAW / "participation" / f"{s}.parquet").select(
            ["nflverse_game_id", "play_id", "defense_coverage_type", "defense_man_zone_type", "was_pressure"]
        ).to_pandas().rename(columns={"nflverse_game_id": "game_id"})
        p = p.merge(pa, on=["game_id", "play_id"], how="left")
        f = RAW / "ftn" / f"{s}.parquet"
        if f.exists():
            ft = pl.read_parquet(f).select(["nflverse_game_id", "nflverse_play_id", "n_blitzers", "is_play_action",
                                            "is_qb_out_of_pocket"]).to_pandas()
            ft.columns = ["game_id", "play_id", "n_blitzers", "is_play_action", "is_qb_out_of_pocket"]
            p = p.merge(ft, on=["game_id", "play_id"], how="left")
        out.append(p)
    d = pd.concat(out, ignore_index=True)
    cov = d["defense_coverage_type"].fillna("")
    mz = d["defense_man_zone_type"].fillna("")
    d["man"] = np.where(mz == "MAN_COVERAGE", 1., np.where(mz == "ZONE_COVERAGE", 0.,
               np.where(cov.isin(MAN), 1., np.where(cov.isin(ZONE), 0., np.nan))))
    d["single_high"] = np.where(cov.isin(SINGLE), 1., np.where(cov.isin(TWO), 0., np.nan))
    d["cover3"] = np.where(cov == "COVER_3", 1., np.where(cov.isin(MAN | ZONE), 0., np.nan))
    d["blitz"] = np.where(d.get("n_blitzers").notna(), (d.get("n_blitzers") > 0).astype(float), np.nan) \
        if "n_blitzers" in d else np.nan
    d["play_action"] = d["is_play_action"].astype(float) if "is_play_action" in d else np.nan
    d["out_pocket"] = d["is_qb_out_of_pocket"].astype(float) if "is_qb_out_of_pocket" in d else np.nan
    d["pressure"] = d["was_pressure"].map({True: 1., False: 0.})
    rng = np.random.default_rng(0)
    d["placebo"] = (rng.random(len(d)) < .5).astype(float)
    d["gt"] = np.where((d["wp"] > .9) | (d["wp"] < .1), .25, 1.)   # garbage time down-weight
    d["cpoe_v"] = np.where(d["pass_attempt"] == 1, d["complete_pass"] - d["cp"], np.nan)
    d["ypt"] = np.where(d["receiver_player_id"].notna(), d["yards_gained"], np.nan)
    d["odd"] = (d["week"] % 2).astype(int)
    return d


def _wcorr(x, y, w):
    m = np.isfinite(x) & np.isfinite(y) & np.isfinite(w)
    x, y, w = x[m], y[m], w[m]
    if len(x) < 10:
        return np.nan, len(x)
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)), len(x)


def split_diffs(d, who, split, metric, by, min_n):
    x = d[d[split].notna() & d[metric].notna() & d[who].notna()]
    g = x.groupby([who] + by + [split]).apply(
        lambda t: pd.Series({"m": np.average(t[metric], weights=t["gt"]), "n": len(t)}), include_groups=False)
    g = g.unstack(split)
    g = g[(g[("n", 0.0)] >= min_n) & (g[("n", 1.0)] >= min_n)]
    r = pd.DataFrame({"d": g[("m", 1.0)] - g[("m", 0.0)],
                      "w": 1 / (1 / g[("n", 1.0)] + 1 / g[("n", 0.0)])})   # effective n of the difference
    return r.reset_index()


def persistence(d, who, split, metric, min_n):
    out = {"who": who.replace("_player_id", ""), "split": split, "metric": metric}
    s = split_diffs(d, who, split, metric, ["season"], min_n)
    out["league_diff"] = float(np.average(s["d"], weights=s["w"])) if len(s) else np.nan
    out["player_seasons"] = len(s)
    nx = s.assign(season=s["season"] - 1).rename(columns={"d": "d1", "w": "w1"})
    j = s.merge(nx, on=[who, "season"])
    w = 1 / (1 / j["w"] + 1 / j["w1"])
    r, n = _wcorr(j["d"].to_numpy(), j["d1"].to_numpy(), w.to_numpy())
    out["yoy_r"], out["yoy_pairs"] = r, n
    if n >= 10:
        z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
        out["yoy_lo"], out["yoy_hi"] = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
        X = j["d"] - np.average(j["d"], weights=w)
        out["yoy_slope"] = float(np.sum(w * X * (j["d1"] - np.average(j["d1"], weights=w))) / np.sum(w * X * X))
    h = split_diffs(d, who, split, metric, ["season", "odd"], min_n // 2)
    hh = h.pivot_table(index=[who, "season"], columns="odd", values="d").dropna()
    if len(hh) >= 10:
        r2 = np.corrcoef(hh[0], hh[1])[0, 1]
        out["half_r"], out["half_n"] = r2, len(hh)
        out["season_reliability"] = 2 * r2 / (1 + r2) if r2 > -1 else np.nan
    out["mean_n_per_arm"] = float(s["w"].mean() * 2) if len(s) else np.nan
    return out


def main():
    d = plays()
    rows = []
    qb_splits = ["man", "single_high", "cover3", "blitz", "play_action", "pressure", "out_pocket", "placebo"]
    for sp in qb_splits:
        for m in ("epa", "cpoe_v"):
            rows.append(persistence(d, "passer_player_id", sp, m, MIN_QB))
    for sp in ["man", "single_high", "cover3", "blitz", "play_action", "placebo"]:
        for m in ("cpoe_v", "ypt", "epa"):
            rows.append(persistence(d, "receiver_player_id", sp, m, MIN_REC))
    # receiver target share by coverage: share of team targets in A minus share in B
    t = d[d["receiver_player_id"].notna()]
    for sp in ["man", "single_high", "cover3", "blitz", "placebo"]:
        x = t[t[sp].notna()]
        tot = x.groupby(["posteam", "season", sp]).size().rename("tot")
        pl_ = x.groupby(["receiver_player_id", "posteam", "season", sp]).size().rename("k").reset_index()
        pl_ = pl_.merge(tot.reset_index(), on=["posteam", "season", sp])
        pl_["share"] = pl_["k"] / pl_["tot"]
        pv = pl_.pivot_table(index=["receiver_player_id", "posteam", "season"], columns=sp,
                             values=["share", "k"]).dropna()
        pv = pv[(pv[("k", 0.0)] + pv[("k", 1.0)]) >= 40]
        s = pd.DataFrame({"d": pv[("share", 1.0)] - pv[("share", 0.0)]}).reset_index()
        nx = s.assign(season=s["season"] - 1).rename(columns={"d": "d1"})
        j = s.merge(nx, on=["receiver_player_id", "posteam", "season"])   # same team both years
        r, n = _wcorr(j["d"].to_numpy(), j["d1"].to_numpy(), np.ones(len(j)))
        rows.append({"who": "receiver", "split": sp, "metric": "target_share", "player_seasons": len(s),
                     "league_diff": float(s["d"].mean()), "yoy_r": r, "yoy_pairs": n})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "coverage_splits.csv", index=False)
    pd.set_option("display.width", 250)
    print(res.round(3).to_string(index=False))
    cov = d.groupby("season")[["man", "single_high", "blitz", "pressure"]].apply(lambda x: x.notna().mean())
    print("\nshare of dropbacks with each field:\n", cov.round(2).to_string())


if __name__ == "__main__":
    main()
