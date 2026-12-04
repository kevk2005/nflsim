"""Fit the engine config on 2023-24 only into diagnostics/overfit/pbp_engine_2023_24.toml (live config untouched).

Kickoffs: the 2025 rule change means 2023-24 has no new-rule kickoffs. The kickoff table and kickoff
duration are taken from the 2025 games (the only data under the rules the 2025 games are played with);
everything else uses only games before 2025-08-01.
"""
import datetime as dt
from pathlib import Path

from nflsim.pbp_engine import data as D, fit as F
from nflsim.pbp_engine.tomlw import dumps

OUT = Path(__file__).with_name("pbp_engine_2023_24.toml")
AS_OF = dt.date(2025, 8, 1)
_orig = D.load_pbp


def patched(as_of, n_seasons=3, include_current=False, seasons=None):
    if seasons is not None and list(seasons) == [2025]:      # kickoff section only
        return _orig(dt.date(2026, 3, 1), seasons=[2025])
    return _orig(as_of, n_seasons, include_current, seasons)


D.load_pbp = patched
F.D.load_pbp = patched
cfg = F.build(AS_OF, 2, verbose=False)
# kickoff duration (2025 rules) from 2025 games, fitted the same way fit.py does it
import numpy as np, polars as pl  # noqa: E402
k25 = _orig(dt.date(2026, 3, 1), seasons=[2025])
ev = k25.filter(pl.col("kind").is_in(F.SNAP_KINDS + ["kickoff"])).sort(["game_id", "play_id"]).with_columns(
    nclock=pl.col("clock").shift(-1).over(["game_id", "qtr"])).filter(pl.col("nclock").is_not_null())
gap = ev["clock"].to_numpy() - ev["nclock"].to_numpy()
m = (gap >= 0) & (gap < 60) & (ev["kind"] == "kickoff").to_numpy()
cfg["clock"]["duration"]["kickoff"] = F.fit_table(gap[m], np.zeros((m.sum(), 0)), [], 30)
cfg["clock"]["duration"]["kickoff"]["note"] = "2025 kickoffs (rule change; only non-2023-24 input)"
OUT.write_text(dumps(cfg))
print("wrote", OUT, cfg["meta"])
