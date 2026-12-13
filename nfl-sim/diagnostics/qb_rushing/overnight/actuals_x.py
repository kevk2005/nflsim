"""Real QB rushing per QB-game 2023-26 from nflverse pbp + player_stats: official carries / rushing yards, and pbp
counts of designed runs (sneaks separately), scrambles, kneels; sacks (never rushes). QB type from his previous
10 games (walk-forward): non-kneel rushes per game."""
import sys

import numpy as np
import polars as pl

RAW = sys.argv[1]
out = sys.argv[2]
fr = []
for s in (2021, 2022, 2023, 2024, 2025, 2026):
    p = pl.read_parquet(f"{RAW}/pbp/{s}.parquet", columns=[
        "game_id", "season", "season_type", "posteam", "play_type", "rush", "qb_scramble", "qb_kneel", "sack",
        "rusher_player_id", "passer_player_id", "yards_gained", "ydstogo", "two_point_attempt", "down"])
    p = p.filter(pl.col("two_point_attempt").fill_null(0) == 0)
    kneel = p.filter(pl.col("qb_kneel") == 1).select("game_id", pl.col("rusher_player_id").alias("pid"),
                                                     kind=pl.lit("kneel"), y=pl.col("yards_gained"))
    scr = p.filter((pl.col("qb_scramble") == 1) & pl.col("rusher_player_id").is_not_null()).select(
        "game_id", pl.col("rusher_player_id").alias("pid"), kind=pl.lit("scramble"), y=pl.col("yards_gained"))
    des = p.filter((pl.col("play_type") == "run") & (pl.col("qb_scramble").fill_null(0) == 0)
                   & (pl.col("qb_kneel").fill_null(0) == 0) & pl.col("rusher_player_id").is_not_null()).select(
        "game_id", pl.col("rusher_player_id").alias("pid"),
        kind=pl.when(pl.col("ydstogo") <= 1).then(pl.lit("sneak_or_short")).otherwise(pl.lit("designed")),
        y=pl.col("yards_gained"))
    sk = p.filter(pl.col("sack") == 1).select("game_id", pl.col("passer_player_id").alias("pid"), kind=pl.lit("sack"),
                                              y=pl.col("yards_gained"))
    fr.append(pl.concat([kneel, scr, des, sk]))
e = pl.concat(fr).with_columns(pl.col("y").fill_null(0))
agg = e.group_by("game_id", "pid").agg(
    *[(pl.col("kind") == k).sum().alias(f"n_{k}") for k in ("designed", "sneak_or_short", "scramble", "kneel", "sack")],
    *[pl.col("y").filter(pl.col("kind") == k).sum().alias(f"y_{k}") for k in ("designed", "sneak_or_short", "scramble", "kneel")])
ps = pl.concat([pl.read_parquet(f"{RAW}/player_stats/{s}.parquet").select(
    pl.col("player_id").alias("pid"), "season", "week", "team", "position", "carries", "rushing_yards", "attempts",
    "completions", "passing_yards", "sacks_suffered" if "sacks_suffered" in pl.read_parquet_schema(f"{RAW}/player_stats/{s}.parquet") else pl.lit(None).alias("sacks_suffered"))
    for s in (2021, 2022, 2023, 2024, 2025, 2026)], how="diagonal_relaxed").filter(pl.col("position") == "QB")
g = pl.concat([pl.read_parquet(f"{RAW}/schedules/{s}.parquet").select("game_id", "season", "week", "home_team", "away_team")
               for s in (2021, 2022, 2023, 2024, 2025, 2026)], how="diagonal_relaxed")
gl = pl.concat([g.select("game_id", "season", "week", team=pl.col("home_team")),
                g.select("game_id", "season", "week", team=pl.col("away_team"))])
x = ps.join(gl, on=["season", "week", "team"], how="inner")
x = x.join(agg, on=["game_id", "pid"], how="left").fill_null(0)
x = x.with_columns(nonkneel=pl.col("n_designed") + pl.col("n_sneak_or_short") + pl.col("n_scramble"),
                   pbp_rushes=pl.col("n_designed") + pl.col("n_sneak_or_short") + pl.col("n_scramble") + pl.col("n_kneel"))
x = x.sort("pid", "season", "week").with_columns(
    prior_nonkneel=pl.col("nonkneel").rolling_mean(10, min_samples=4).shift(1).over("pid"),
    prior_scr=pl.col("n_scramble").rolling_mean(10, min_samples=4).shift(1).over("pid"),
    prior_des=(pl.col("n_designed") + pl.col("n_sneak_or_short")).rolling_mean(10, min_samples=4).shift(1).over("pid"))
x.write_parquet(out)
print(x.height, "QB-games;", "carries == pbp rushes (designed+scramble+kneel):",
      round(float((x["carries"] == x["pbp_rushes"]).mean()), 3),
      "| carries == pbp rushes + sacks:", round(float((x["carries"] == x["pbp_rushes"] + x["n_sack"]).mean()), 3))
