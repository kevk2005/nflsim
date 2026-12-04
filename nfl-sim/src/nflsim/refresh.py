"""One-command data refresh: new injury reports (and everything else for the
current season) into the model inputs.

    python -m nflsim.refresh            # ~1-3 min: download + rebuild
    python -m nflsim.refresh --no-download   # rebuild only (data already downloaded)

Steps, in order:
  1. ingest      re-download the current season of every nflverse dataset
                 (injury reports, depth charts, rosters, snaps, pbp, ...).
                 nflverse rebuilds its files nightly.
  2. features    team/QB ratings, P(plays) from the injury report, injury features
  3. players     play templates, player usage, pregame rosters (Out/Doubtful off)
  4. features    again: the injury features use player usage from step 3
                 (features needs players' tables and players needs features').
  5. snapshot    a dated copy of the current season's injury report in
                 data/raw/injury_snapshots/ (nflverse keeps only each week's final
                 report, so midweek Wednesday/Thursday practice status is lost
                 unless saved here; one file per UTC day, the last refresh of
                 the day wins). Used later to estimate and backtest midweek
                 practice effects.

Writes data/processed/refresh_log.json (UTC times, per-step seconds). The
Streamlit app's "Refresh injuries & data" button runs this in a subprocess,
then clears its cached models so the new inputs are used.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone

from .ingest import PROCESSED

LOG = PROCESSED / "refresh_log.json"


def refresh(download: bool = True, verbose: bool = True) -> dict:
    from . import features, players
    from .ingest import current_season, ingest
    log = {"started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "steps": []}

    def step(name, fn):
        t = time.time()
        if verbose:
            print(f"[refresh] {name} ...", flush=True)
        fn()
        log["steps"].append({"step": name, "seconds": round(time.time() - t, 1)})

    if download:
        cur = current_season()
        log["season"] = cur
        step(f"ingest {cur}", lambda: ingest([cur], verbose=verbose))
    step("features", lambda: features.build_all(verbose=verbose))
    step("players", lambda: players.build_all(verbose=verbose))
    step("features (injury usage)", lambda: features.build_all(verbose=verbose))
    step("injury snapshot", lambda: log.update(snapshot_injuries()))
    log["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    LOG.write_text(json.dumps(log, indent=2))
    if verbose:
        print(f"[refresh] done: {', '.join(f'{s['step']} {s['seconds']}s' for s in log['steps'])}")
    return log


SNAPSHOTS = PROCESSED.parent / "raw" / "injury_snapshots"


def snapshot_injuries(season: int | None = None, now: datetime | None = None) -> dict:
    """Copy the current season's injury report to injury_snapshots/
    {season}_{YYYY-MM-DD}_{weekday}.parquet, with a `snapshot_utc` column."""
    import pandas as pd
    from .ingest import RAW, current_season
    season = season or current_season()
    src = RAW / "injuries" / f"{season}.parquet"
    if not src.exists():
        return {"injury_snapshot": None}
    now = now or datetime.now(timezone.utc)
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    dst = SNAPSHOTS / f"{season}_{now:%Y-%m-%d}_{now:%a}.parquet"
    pd.read_parquet(src).assign(snapshot_utc=now.isoformat(timespec="seconds")).to_parquet(dst, index=False)
    return {"injury_snapshot": dst.name}


def last_refresh() -> dict | None:
    try:
        return json.loads(LOG.read_text())
    except (FileNotFoundError, ValueError):
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Download new nflverse data and rebuild model inputs")
    ap.add_argument("--no-download", action="store_true", help="rebuild from data already on disk")
    a = ap.parse_args(argv)
    refresh(download=not a.no_download)
    return 0


if __name__ == "__main__":
    sys.exit(main())
