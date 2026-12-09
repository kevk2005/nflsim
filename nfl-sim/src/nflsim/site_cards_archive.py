"""Archive the site's 'Biggest gaps' cards (pre-registered card hypothesis, docs/card_hypothesis_2026.md).

Reads only the site job's results (NFLSIM_SITE_RESULTS: manifest, per-game summary and priced tables) and recomputes
the cards exactly as the page does with its default filters (both teams, every market, minimum gap 0, the books'
most common line, alternates off): rows with a model number, low-reliability markets left out, player props only for
starters, gap > 1 point, one card per player (or label) and market, top 6. Modes: independent and market_anchored
(the v2.2 Mode is read from stored forward runs and is not archived).

Each run appends the cards of games not yet kicked off to <archive>/cards_<season>.parquet with `archived_at`. The
graded set per game is the last archive before kickoff. The archive holds book prices: it stays out of git.

    PYTHONPATH=src python -m nflsim.site_cards_archive [--archive DIR]
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

from . import app_support as A
from . import site_results as SR

MODES = ("independent", "market_anchored")
ARCHIVE = Path(os.environ.get("NFLSIM_SITE_CARDS", Path.home() / "site_cards_archive"))


def cards(priced: pd.DataFrame, pslot: dict | None) -> pd.DataFrame:
    """The page's default 'Biggest gaps' cards for one game and Mode (streamlit_app, props panel)."""
    if priced.empty:
        return priced
    d = priced[priced["priceable"] | ~priced["offered"]]
    d = d[d["modal"] & ~d["alternate"]]
    has = d[d["offered"] & d["p_win"].notna()]
    dg = A.gap_card_rows(has, pslot)
    k = dg["player_id"].fillna(dg["label"]).astype(str) + "|" + dg["market"].astype(str)
    hi = dg.assign(_k=k)[dg["edge"] > 0.01].sort_values("edge", ascending=False).drop_duplicates("_k")
    return hi.head(6).drop(columns=["_k"])


def run(now: pd.Timestamp, archive: Path) -> int:
    man = SR.read_json(SR.RESULTS / "manifest.json") or {}
    games = man.get("games", {})
    rows = []
    for gid, gm in games.items():
        ko = pd.Timestamp(gm.get("kickoff")) if gm.get("kickoff") else None
        if ko is None or ko <= now:
            continue
        for mode in MODES:
            s = SR.load_summary(gid, mode)
            p, _ = SR.load_priced(gid, mode)
            if s is None or p.empty:
                continue
            c = cards(p, s.get("pslot"))
            if c.empty:
                continue
            ps = s.get("pslot") or {}
            keep = [x for x in ("group", "market", "label", "side", "point", "price", "book_p", "p_win", "edge",
                                "n_books", "player_id") if x in c.columns]
            c = c[keep].assign(game_id=gid, mode=mode, kickoff=ko, slot=c["player_id"].map(ps),
                               sim_run_at=s.get("run_at"), priced_at=gm.get("priced_at"))
            rows.append(c)
    if not rows:
        return 0
    new = pd.concat(rows, ignore_index=True).assign(archived_at=now)
    new["point"] = pd.to_numeric(new["point"], errors="coerce")
    archive.mkdir(parents=True, exist_ok=True)
    f = archive / f"cards_{int(str(new['game_id'].iloc[0])[:4])}.parquet"
    out = pd.concat([pd.read_parquet(f), new], ignore_index=True) if f.exists() else new
    tmp = f.with_suffix(".tmp")
    out.to_parquet(tmp, index=False)
    tmp.replace(f)
    return len(new)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--archive", type=Path, default=ARCHIVE)
    ap.add_argument("--now", help="UTC time to use (tests)")
    a = ap.parse_args(argv)
    now = pd.Timestamp(a.now) if a.now else pd.Timestamp.now(tz="UTC")
    n = run(now, a.archive)
    print(f"{now.isoformat()} archived {n} card rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
