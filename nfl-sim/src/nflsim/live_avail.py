"""Live availability input fix (tags pbp-v2-avail / pbp-v2.1-avail, user 2026-12-06): an INPUT-BUG FIX, data only.

The 2025+ depth-chart snapshots keep players on reserve lists (IR / PUP / NFI / suspended), which the weekly injury
report never lists, so the forward player list (players.build_roles) carried them ("ghost" players). From 2026 on,
build_roles now also drops every player whose weekly roster status says he is unavailable (players._roster_unavailable;
the same rule as stage3/roster_status.py on the blind v2 predictions). No model setting, fitted value or config changes.

At run time (forward_v2_job / forward_v21_job, before predicting) prepare():
  1. fetches the season's weekly rosters and injury report FRESH from nflverse (never a cached file) and writes them to
     data/raw/{rosters_weekly,injuries}/<season>.parquet; any failure raises, so the job stops and alerts instead of
     running with the old list;
  2. rebuilds data/processed/roles.parquet with the patched build_roles.
ghost_check() then counts the coming week's players that are still unavailable (must be 0, else the job stops).

Only public pre-run information is used: reserve-list status (from the roster transactions; for a week whose roster
rows are not published yet, the player's latest earlier status is carried forward, except game-day INA, which only
counts for its own week) and Out / Doubtful from the latest final injury report (Saturday runs; Tuesday runs drop no
one for injury status, by design). Game-day inactives are not used before they are announced.
"""
from __future__ import annotations

import hashlib

import pandas as pd

from . import players as PLY
from .ingest import PROCESSED, RAW, normalize_teams

SOURCES = (("rosters_weekly", "load_rosters_weekly", "rosters"), ("injuries", "load_injuries", "injuries"))


def fetch(season: int, log=print) -> dict:
    """Fresh pull of the weekly rosters and the injury report; raises on any failure or an empty result."""
    import nflreadpy as nfl
    info = {}
    for ds, fn, norm in SOURCES:
        try:
            df = normalize_teams(getattr(nfl, fn)([season]), norm)
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f"availability source {ds} {season} could not be fetched: {type(e).__name__}: {e}") from e
        if df.height == 0 or "week" not in df.columns:
            raise RuntimeError(f"availability source {ds} {season} came back empty")
        p = RAW / ds / f"{season}.parquet"
        p.parent.mkdir(parents=True, exist_ok=True)
        df.write_parquet(p)
        h = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
        info[ds] = {"rows": df.height, "max_week": int(df["week"].max()), "sha256_12": h}
        log(f"fresh {ds} {season}: {df.height} rows, weeks up to {int(df['week'].max())}, sha256 {h}")
    return info


def rebuild_roles(log=print) -> int:
    from .features import read_processed
    games = read_processed("games")
    pg = pd.read_parquet(PROCESSED / "player_games.parquet")
    roles = PLY.build_roles(games, pg)
    roles.to_parquet(PROCESSED / "roles.parquet", index=False)
    log(f"roles.parquet rebuilt with the availability fix: {len(roles)} rows")
    return len(roles)


def prepare(season: int, log=print) -> dict:
    info = fetch(season, log)
    info["roles_rows"] = rebuild_roles(log)
    return info


def ghosts(season: int, week: int, roles_path=None) -> pd.DataFrame:
    """Rows of the week's player list whose pregame status rules them out (should be empty after the fix)."""
    roles = pd.read_parquet(roles_path or PROCESSED / "roles.parquet")
    roles = roles[roles["game_id"].str.startswith(f"{season}_{week:02d}_")]
    unav = PLY._roster_unavailable([season])
    out = PLY._status_out([season])
    rows = []
    for g, t, p in zip(roles["game_id"], roles["team"], roles["player_id"]):
        st = PLY._unavailable_status(unav, season, week, t, p)
        od = (season, week, t, p) in out
        if st or od:
            rows.append({"game_id": g, "team": t, "player_id": p, "status": st, "out_doubtful": od})
    return pd.DataFrame(rows, columns=["game_id", "team", "player_id", "status", "out_doubtful"])


def ghost_check(season: int, week: int, log=print) -> None:
    g = ghosts(season, week)
    log(f"ghost check week {week}: {len(g)} unavailable players in the player list")
    if len(g):
        raise RuntimeError(f"{len(g)} unavailable players still in the week-{week} player list: "
                           f"{g.head(8).to_dict('records')}")
