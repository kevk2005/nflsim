"""Per-play extras for the drive templates (option B play redraws).

data/processed/play_extras.parquet has one row per row of drive_plays.parquet,
in the same order: expected completion (cp), air yards and yards after catch.
drive_plays itself is not rebuilt, so the current sim is unchanged; rows are
matched on (drive_uid, kind, yards) and the build fails if they don't line up.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..ingest import PROCESSED, load

EXTRAS = PROCESSED / "play_extras.parquet"


def build(verbose=True) -> pd.DataFrame:
    import polars as pl
    from ..features import read_processed
    from ..players import KNEEL, PASS, PASS_NT, RUN, SACK, SCRAM
    drives = read_processed("drives")
    pbp = load("pbp")
    cols = ["game_id", "play_id", "fixed_drive", "posteam", "play_type", "qb_scramble", "sack",
            "complete_pass", "yards_gained", "receiver_player_id", "two_point_attempt", "qb_kneel", "qb_spike",
            "cp", "air_yards", "yards_after_catch"]
    p = pbp.select(cols).filter(
        pl.col("play_type").is_in(["pass", "run", "qb_kneel", "qb_spike"])
        & (pl.col("two_point_attempt").fill_null(0) == 0)
        & pl.col("posteam").is_not_null()).to_pandas()
    p["kind"] = np.select(
        [p["qb_kneel"] == 1, p["qb_spike"] == 1, p["sack"] == 1, p["qb_scramble"] == 1,
         p["play_type"] == "run", p["receiver_player_id"].notna()],
        [KNEEL, PASS_NT, SACK, SCRAM, RUN, PASS], PASS_NT)
    key = drives[["game_id", "fixed_drive", "drive_uid"]]
    p = p.merge(key, on=["game_id", "fixed_drive"], how="inner").sort_values(["drive_uid", "play_id"])
    dp = pd.read_parquet(PROCESSED / "drive_plays.parquet")
    if len(p) != len(dp) or not (p["drive_uid"].to_numpy() == dp["drive_uid"].to_numpy()).all() \
            or not (p["kind"].to_numpy() == dp["kind"].to_numpy()).all():
        raise RuntimeError(f"play_extras does not line up with drive_plays ({len(p)} vs {len(dp)} rows); "
                           "rebuild drive_plays first")
    ex = pd.DataFrame({"cp": p["cp"].to_numpy(np.float32), "air_yards": p["air_yards"].to_numpy(np.float32),
                       "yac": p["yards_after_catch"].to_numpy(np.float32)})
    ex.to_parquet(EXTRAS, index=False)
    if verbose:
        pas = dp["kind"].to_numpy() == PASS
        print(f"play_extras: {len(ex)} rows; targeted passes with cp {np.isfinite(ex['cp'][pas]).mean():.3f}")
    return ex


if __name__ == "__main__":
    build()
