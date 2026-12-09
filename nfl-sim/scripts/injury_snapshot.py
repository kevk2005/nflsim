"""Weekly injury-report snapshots (collection only; user 2026-12-09, decision 5; plan: docs/questionable_model_plan.md).

The nflverse injury table keeps one row per player-week (the latest practice and game status), so Wednesday /
Thursday / Friday practice patterns are lost unless we save the table each day. This script saves it, unchanged, with
a snapshot_utc column. No model, no repo import, no API key, no .env.

Server (kevin): ~/injury_snapshots/snap.py, run with ~/nflsim/nfl-sim/.venv/bin/python (has nflreadpy / polars).
    30 23 * * 3,4,5,6  (Wed-Sat 23:30 UTC, after the day's report)
Writes ~/injury_snapshots/<season>_<YYYY-MM-DD>_<Day>.parquet and appends one JSON line to snapshots.jsonl:
rows, max week, practice-status counts for the latest week, sha256 of the content, and whether it changed since the
last snapshot (answers the plan's open check: does the release update every day?).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import nflreadpy as nfl
import polars as pl

OUT = Path.home() / "injury_snapshots"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    now = dt.datetime.now(dt.timezone.utc)
    season = int(argv[0]) if argv else (now.year if now.month >= 8 else now.year - 1)
    OUT.mkdir(exist_ok=True)
    df = nfl.load_injuries([season])
    if df.height == 0 or "week" not in df.columns:
        raise SystemExit(f"injuries {season}: empty result")
    content = hashlib.sha256(df.sort(df.columns).write_csv().encode()).hexdigest()[:16]
    wk = int(df["week"].max())
    last = df.filter(pl.col("week") == wk)
    pcol = "report_status" if "report_status" in df.columns else None
    prac = "practice_status" if "practice_status" in df.columns else None
    f = OUT / f"{season}_{now:%Y-%m-%d}_{now:%a}.parquet"
    df.with_columns(pl.lit(now.isoformat(timespec="seconds")).alias("snapshot_utc")).write_parquet(f)
    log = OUT / "snapshots.jsonl"
    prev = None
    if log.exists():
        lines = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
        prev = lines[-1]["content_sha256"] if lines else None
    rec = {"snapshot_utc": now.isoformat(timespec="seconds"), "file": f.name, "rows": df.height, "max_week": wk,
           "rows_latest_week": last.height, "content_sha256": content, "changed_since_last": prev is None or prev != content,
           "practice_status": dict(last.group_by(prac).len().iter_rows()) if prac else None,
           "report_status": dict(last.group_by(pcol).len().iter_rows()) if pcol else None}
    with log.open("a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    print(json.dumps(rec, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
