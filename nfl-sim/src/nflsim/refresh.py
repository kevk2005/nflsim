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
    log["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    LOG.write_text(json.dumps(log, indent=2))
    if verbose:
        print(f"[refresh] done: {', '.join(f'{s['step']} {s['seconds']}s' for s in log['steps'])}")
    return log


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
