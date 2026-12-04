"""Stage 3 report item 4: the backtest with only information known by Tuesday.  python -m nflsim.pbp_stage3.tuesday

The current backtest removes players listed Out or Doubtful on the FINAL injury report (published Friday, with
game-day inactives later still). Tuesday information = the week's depth chart and each player's history, no
injury report: nobody is removed for this week's injury status. Built the same way as processed/roles.parquet
(players.build_roles with the Out/Doubtful set empty), then snap slots (slots.build) on it. QB1 stays the
actual starter in both versions (the QB item models starter changes separately).
Writes data/processed/stage3_roles_tuesday_base.parquet and stage3_roles_tuesday.parquet.
"""
from __future__ import annotations

import pandas as pd

from nflsim import players as PLY
from nflsim.pbp_engine import data as D

from . import slots as SL

BASE = D.PROCESSED / "stage3_roles_tuesday_base.parquet"
OUT = D.PROCESSED / "stage3_roles_tuesday.parquet"


def build(log=print):
    from nflsim.features import read_processed
    games = read_processed("games")
    pg = pd.read_parquet(D.PROCESSED / "player_games.parquet")
    keep = PLY._status_out
    PLY._status_out = lambda seasons: set()
    try:
        roles = PLY.build_roles(games, pg)
    finally:
        PLY._status_out = keep
    roles.to_parquet(BASE, index=False)
    cur = pd.read_parquet(D.PROCESSED / "roles.parquet")
    log(f"Tuesday roles {len(roles)} rows vs {len(cur)} with ruled-out players removed (+{len(roles) - len(cur)})")
    SL.build(roles_path=BASE, out=OUT, log=log)


if __name__ == "__main__":
    build()
