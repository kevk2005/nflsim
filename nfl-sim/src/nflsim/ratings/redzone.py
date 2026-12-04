"""Phase 2 usage rating: red-zone role (receivers).

Natural unit: share of the team's targets inside the opponent's 20 (red zone)
and inside the 10 (close), while active. Engine inputs per player-game: n = team
red-zone targets, s = player red-zone targets. Prior: the player's overall
target share x the role's red-zone/overall ratio (so a big-bodied TE's prior
isn't the same as a slot WR's).

Use: who scores a receiving touchdown. Evaluation: for each team-game with a
receiving TD, multinomial log loss of which active receiver scored, with
P(i) proportional to a TD propensity:
  current sim  target share x catch rate x TD-per-reception ratio
  red-zone     red-zone target share rating
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import polars as pl

from ..ingest import RAW


def rz_targets(seasons=range(2016, 2027)) -> pd.DataFrame:
    out = []
    for s in seasons:
        f = RAW / "pbp" / f"{s}.parquet"
        if not f.exists():
            continue
        p = pl.read_parquet(f).filter(
            (pl.col("pass_attempt") == 1) & (pl.col("sack") == 0) & pl.col("receiver_player_id").is_not_null()
            & (pl.col("two_point_attempt").fill_null(0) == 0) & (pl.col("yardline_100") <= 20)
        ).select(["game_id", "posteam", "receiver_player_id", "yardline_100"]).to_pandas()
        p["close"] = (p["yardline_100"] <= 10).astype(int)
        g = p.groupby(["game_id", "posteam", "receiver_player_id"]).agg(rz=("close", "size"), rz10=("close", "sum"))
        out.append(g.reset_index())
    r = pd.concat(out).rename(columns={"posteam": "team", "receiver_player_id": "player_id"})
    tot = r.groupby(["game_id", "team"])[["rz", "rz10"]].sum().rename(columns={"rz": "team_rz", "rz10": "team_rz10"})
    return r.merge(tot.reset_index(), on=["game_id", "team"])
