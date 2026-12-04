"""Stage 3 report item 5b (diagnostic only): receiving yards per target and air yards by player vs the sim.
python -m nflsim.pbp_stage3.airyards_diag [--variant bucketed]

The engine has no player-specific efficiency: yards per target depend on the slot, the situation and the team's
pass rating. Per player-season (re-measure games, control + QB-change, both sides): residual = actual receiving
yards minus the sim mean of yards per target x actual targets, over actual targets. A per-player aDOT adjustment
is worth planning only if the residual (a) persists from one season to the next, and (b) lines up with the
player's air yards (walk-forward: previous season's aDOT minus his slot's average aDOT).
"""
from __future__ import annotations

import argparse
import datetime as dt

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.data import ROOT

from . import backtest as B
from . import usage as U

MD = ROOT / "diagnostics" / "pbp_stage3_airyards.md"
SLOTS_ = ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1"]


def adot() -> pl.DataFrame:
    fr = []
    for s in range(2018, 2025):
        d = D.load_pbp(dt.date(s + 1, 3, 1), seasons=[s]).filter(
            (pl.col("season_type") == "REG") & pl.col("receiver_player_id").is_not_null() & pl.col("air_yards").is_not_null())
        fr.append(d.group_by("receiver_player_id").agg(ay=pl.col("air_yards").sum(), n=pl.len()).with_columns(season=pl.lit(s)))
    return pl.concat(fr).rename({"receiver_player_id": "player_id"})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="bucketed")
    a = ap.parse_args(argv)
    rows = []
    for g in ("ctl", "chg"):
        d = pl.read_parquet(B.OUT / "screen" / f"usage_{g}_{a.variant}.parquet")
        for s in SLOTS_:
            ypt = d.filter(pl.col("stat") == f"{s}_yds_per_target").select("game_id", "team", "season", pl.col("mean").alias("ypt"))
            tg = d.filter(pl.col("stat") == f"{s}_targets").select("game_id", "team", pl.col("actual").alias("tgt"))
            yd = d.filter(pl.col("stat") == f"{s}_rec_yds").select("game_id", "team", pl.col("actual").alias("yds"))
            rows.append(ypt.join(tg, on=["game_id", "team"]).join(yd, on=["game_id", "team"]).with_columns(slot=pl.lit(s)))
    x = pl.concat(rows).unique(["game_id", "team", "slot"]).filter((pl.col("tgt") > 0) & pl.col("ypt").is_not_nan())
    sl = U.snap_slot_table(x["game_id"].unique().to_list())
    x = x.join(sl, on=["game_id", "team", "slot"], how="inner")
    ps = x.group_by("player_id", "season").agg(tgt=pl.col("tgt").sum(), yds=pl.col("yds").sum(),
                                               exp=(pl.col("ypt") * pl.col("tgt")).sum(), slot=pl.col("slot").mode().first())
    ps = ps.with_columns(res=(pl.col("yds") - pl.col("exp")) / pl.col("tgt"))
    ad = adot()
    slot_ad = ad.join(ps.select("player_id", "season", "slot"), on=["player_id", "season"]).group_by("slot").agg(
        sa=pl.col("ay").sum() / pl.col("n").sum())
    prev = ad.with_columns(season=pl.col("season") + 1, adot_prev=pl.col("ay") / pl.col("n"), n_prev=pl.col("n")).select(
        "player_id", "season", "adot_prev", "n_prev")
    ps = ps.join(prev, on=["player_id", "season"], how="left").join(slot_ad, on="slot", how="left").with_columns(
        adot_dev=pl.col("adot_prev") - pl.col("sa"))
    md = [f"# Stage 3 report item 5b: yards per target by player vs the sim ({dt.date.today().isoformat()})", "",
          __doc__.split("\n\n", 1)[1].strip(), "", f"Sim variant: {a.variant} (screen re-measure games).", "",
          "| check | player-seasons | value | SE |", "|---|---:|---:|---:|"]
    # spread: residual SD vs what target-level noise alone would give
    q = ps.filter(pl.col("tgt") >= 20)
    md.append(f"| residual SD, player-seasons with 20+ targets (yards / target) | {q.height} | {q['res'].std():.2f} | |")
    # persistence: residual in season s vs s+1, same player, 20+ targets both
    nx = ps.select("player_id", pl.col("season") - 1, pl.col("res").alias("res_next"), pl.col("tgt").alias("tgt_next"))
    pp = ps.join(nx, on=["player_id", "season"]).filter((pl.col("tgt") >= 20) & (pl.col("tgt_next") >= 20))
    if pp.height > 10:
        r = np.corrcoef(pp["res"], pp["res_next"])[0, 1]
        md.append(f"| year-to-year correlation of the residual | {pp.height} | {r:+.2f} | {1 / np.sqrt(pp.height - 3):.2f} |")
    # alignment with previous-season aDOT
    qa = q.filter(pl.col("adot_dev").is_not_null() & (pl.col("n_prev") >= 20))
    if qa.height > 10:
        w = qa["tgt"].to_numpy()
        xx, yy = qa["adot_dev"].to_numpy(), qa["res"].to_numpy()
        b = np.sum(w * (xx - np.average(xx, weights=w)) * (yy - np.average(yy, weights=w))) / np.sum(
            w * (xx - np.average(xx, weights=w)) ** 2)
        r = np.corrcoef(xx, yy)[0, 1]
        md.append(f"| correlation of residual with previous-season aDOT minus slot average | {qa.height} | {r:+.2f} | "
                  f"{1 / np.sqrt(qa.height - 3):.2f} |")
        md.append(f"| slope: yards per target per yard of aDOT above the slot average | {qa.height} | {b:+.3f} | |")
    md += ["", "By slot (20+ targets):", "", "| slot | player-seasons | mean residual | residual SD |", "|---|---:|---:|---:|"]
    for s in SLOTS_:
        z = q.filter(pl.col("slot") == s)
        if z.height:
            md.append(f"| {s} | {z.height} | {z['res'].mean():+.2f} | {z['res'].std():.2f} |")
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
