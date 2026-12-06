"""Import the October 2026 odds backfill (weeks 1-8) into the pipeline's saved-price files.

    python -m nflsim.odds_import            # dry run: counts, duplicate check, nothing written
    python -m nflsim.odds_import --write    # back up the processed parquets, then import

Source (never modified): data/raw/odds/backfill_2026_w01-08/odds_api_{player_props,game_lines}.csv (git-ignored).
Target: data/processed/prop_snapshots.parquet and odds_snapshots.parquet (+ odds_consensus.parquet), through
odds_feed.store_props / store_lines (dedup keys odds_feed.PROP_KEY / LINE_KEY, so a re-run adds nothing).
Every row gets pull_kind: "closing" for historical snapshots (4-9 min before kickoff), "early" for live pulls
(week 8 and one week-7 game in the backfill; also the existing week-13 live pulls). season / week are dropped (they
follow from game_id). A manifest with the source files' SHA-256 goes to data/processed/odds_import_manifest.json.
This module counts rows and keys only; it never prints prices or lines.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys

import pandas as pd

from nflsim import odds_feed as O

SRC = O.ODDS_DIR / "backfill_2026_w01-08"
FILES = {"props": SRC / "odds_api_player_props.csv", "lines": SRC / "odds_api_game_lines.csv"}
TARGET = {"props": O.PROPS_PQ, "lines": O.LINES_PQ}
KEY = {"props": O.PROP_KEY, "lines": O.LINE_KEY}
MANIFEST = O.PROPS_PQ.parent / "odds_import_manifest.json"


def kind(source: pd.Series) -> pd.Series:
    return source.map({"historical": "closing", "live": "early"})


def load(which: str) -> pd.DataFrame:
    df = pd.read_csv(FILES[which], low_memory=False).drop(columns=["season", "week"], errors="ignore")
    for c in ("snapshot_ts", "pulled_at", "commence_time", "book_last_update"):
        if c in df:
            df[c] = pd.to_datetime(df[c], utc=True)
    return df.assign(pull_kind=kind(df["source"]))


def sha(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    rep = {}
    for which in ("props", "lines"):
        new = load(which)
        old = pd.read_parquet(TARGET[which]) if TARGET[which].exists() else pd.DataFrame(columns=new.columns)
        k = KEY[which]
        dup_in = int(new.duplicated(k).sum())
        both = new.merge(old[k].drop_duplicates(), on=k, how="inner")
        g_old, g_new = set(old["game_id"].dropna()), set(new["game_id"].dropna())
        rep[which] = {"rows": len(new), "dup_rows_within_backfill": dup_in, "rows_already_saved": len(both),
                      "games_in_both": sorted(g_old & g_new), "rows_by_kind": new["pull_kind"].value_counts().to_dict(),
                      "existing_rows": len(old)}
        if a.write:
            bak = TARGET[which].with_name(TARGET[which].stem + f".before_import_{pd.Timestamp.now('UTC'):%Y%m%dT%H%M%SZ}.parquet")
            if TARGET[which].exists():
                shutil.copy2(TARGET[which], bak)
                old = old.assign(pull_kind=old.get("pull_kind", pd.Series(index=old.index, dtype=object)).fillna(kind(old["source"])))
                old.to_parquet(TARGET[which], index=False)
            (O.store_props if which == "props" else O.store_lines)(new)
            after = pd.read_parquet(TARGET[which])
            rep[which] |= {"backup": bak.name, "rows_after": len(after),
                           "rows_after_by_kind": after["pull_kind"].value_counts().to_dict()}
    if a.write:
        MANIFEST.write_text(json.dumps({"imported_at": pd.Timestamp.now("UTC").isoformat(),
                                        "files": {k: {"path": str(v.relative_to(O.ODDS_DIR.parent.parent.parent)), "sha256": sha(v)}
                                                  for k, v in FILES.items()}, "report": rep}, indent=1, default=str))
    print(json.dumps(rep, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
