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

import datetime as dt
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
    info["fetched_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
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


# --------------------------------------------------------------------------- output labels (pbp-*-avail2)
def info_label(saturday: bool, info: dict | None) -> str:
    when = (info or {}).get("fetched_at", "unknown")
    if saturday:
        return f"final injury report (Out / Doubtful removed) + reserve lists, fetched {when}"
    return f"pre-injury-report: depth chart + reserve lists (IR / PUP / NFI / suspended), fetched {when}"


def annotate(d, tag: str, label: str, log=print) -> None:
    """Add the information_as_of column to the week's output files (games, props, prop_pctl)."""
    for k in ("games", "props", "prop_pctl"):
        f = d / f"{tag}_{k}.csv"
        if f.exists():
            x = pd.read_csv(f, dtype=str, keep_default_na=False)
            x["information_as_of"] = label
            x.to_csv(f, index=False)
    log(f"information as of: {label}")


def may_return(season: int, week: int) -> pd.DataFrame:
    """Skill players of the week's teams on a reserve list who show return signs: designated for return (roster code
    R48) or on the latest injury report with a practice status. Listed only; not in the simulations."""
    import polars as pl
    from .features import read_processed
    g = read_processed("games")
    g = g[(g["season"] == season) & (g["week"] == week)]
    teams = {t: gid for gid, h, a in zip(g["game_id"], g["home_team"], g["away_team"]) for t in (h, a)}
    rw = pl.read_parquet(RAW / "rosters_weekly" / f"{season}.parquet").filter(
        (pl.col("week") <= week) & pl.col("position").is_in(["QB", "RB", "WR", "TE", "FB"]))
    last = rw.sort("week").unique(["gsis_id"], keep="last").filter((pl.col("status") == "RES") & pl.col("team").is_in(list(teams)))
    inj = pl.read_parquet(RAW / "injuries" / f"{season}.parquet")
    wk = int(inj["week"].max())
    inj = inj.filter(pl.col("week") == wk).select("gsis_id", "practice_status", "report_status")
    x = last.join(inj, on="gsis_id", how="left").filter((pl.col("status_description_abbr") == "R48") | pl.col("practice_status").is_not_null())
    x = x.to_pandas()
    return pd.DataFrame({"game_id": [teams[t] for t in x["team"]], "team": x["team"], "player_id": x["gsis_id"],
                         "player": x["full_name"], "position": x["position"], "roster_code": x["status_description_abbr"],
                         "roster_week": x["week"], f"practice_status_week{wk}": x["practice_status"],
                         f"report_status_week{wk}": x["report_status"],
                         "note": "on a reserve list, may return; NOT in the simulations"}).sort_values(["team", "player"])


def write_may_return(d, tag: str, season: int, week: int, log=print) -> pd.DataFrame:
    m = may_return(season, week)
    m.to_csv(d / f"{tag}_may_return.csv", index=False)
    log(f"may return (not in the sims): {len(m)} players -> {tag}_may_return.csv")
    return m
