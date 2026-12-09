"""Inactives probe v2 (user GO 2026-12-09 for week 15, incl. Saturday games; plan: docs/inactives_probe_v2_plan.md).

When do game-day inactives become public, relative to kickoff and to the odds job's close / final pulls?
Read-only polling of ESPN's core API (the site API answers 403 to the server); no API key, no .env, no repo import.

One run per game day (date-guarded cron, see run.sh): takes the games kicking off within the next HORIZON_H hours,
polls each team's game roster from T-240 to T+15 min (every 2 min from T-120 to T-60, every 5 min otherwise), and
logs every name that enters or leaves the "did not play" list, classified against the latest injury report and
roster status (nflverse, loaded at the start of the run):
    out_doubtful   on the injury report as Out / Doubtful (known before game day)
    questionable   Questionable on the injury report
    not_active     latest weekly-roster status other than ACT / INA (reserve lists, practice squad, ...)
    gameday        none of the above: a true game-day inactive
    unmapped       ESPN id not in nflverse's weekly rosters
Exits by itself after the last game's T+15. The odds pull times are joined afterwards (not by the probe).

    python probe.py --week 15                  # live (cron)
    python probe.py --week 13 --test           # one pass over a past week's games, ignoring the windows; exit
Output: ~/inactives_probe_v2/events.jsonl (one JSON line per event), baseline_<UTC date>.parquet.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import nflreadpy as nfl
import polars as pl

SEASON = 2026
OUT = Path.home() / "inactives_probe_v2"
SCHED = Path.home() / "nflsim" / "nfl-sim" / "data" / "raw" / "schedules" / f"{SEASON}.parquet"
UA = {"User-Agent": "Mozilla/5.0 (generic client)"}
CORE = "https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/events/{e}/competitions/{e}"
START_MIN, END_MIN, FAST = 240, -15, (120, 60)        # window T-240..T+15; fast polls T-120..T-60
FAST_S, SLOW_S, BACKOFF_S, HORIZON_H = 120, 300, 600, 16
ET = ZoneInfo("America/New_York")


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def log(rec: dict) -> None:
    rec = {"t": now().isoformat(timespec="seconds"), **rec}
    with (OUT / "events.jsonl").open("a") as f:
        f.write(json.dumps(rec, default=str) + "\n")


def get(url: str) -> dict:
    req = urllib.request.Request(url + ("&" if "?" in url else "?") + "lang=en", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def games(week: int, test: bool) -> list[dict]:
    s = pl.read_parquet(SCHED).filter((pl.col("season") == SEASON) & (pl.col("week") == week))
    out, t = [], now()
    for r in s.iter_rows(named=True):
        ko = dt.datetime.fromisoformat(f"{r['gameday']}T{r['gametime']}").replace(tzinfo=ET).astimezone(dt.timezone.utc)
        if test or t <= ko + dt.timedelta(minutes=-END_MIN) and ko <= t + dt.timedelta(hours=HORIZON_H):
            e = str(r["espn"])
            teams = {}
            for it in get(f"{CORE.format(e=e)}/competitors")["items"]:
                teams[it["id"]] = r["home_team"] if it["homeAway"] == "home" else r["away_team"]
            out.append({"game_id": r["game_id"], "espn": e, "ko": ko, "teams": teams})
    return out


def baseline(week: int) -> dict:
    """espn_id -> player info and category inputs: ESPN id -> gsis id from nflverse's players table (the weekly
    rosters lack espn_id for about a quarter of rows), then the latest weekly-roster row and this week's injury
    report by gsis id."""
    pm = nfl.load_players().filter(pl.col("espn_id").is_not_null() & pl.col("gsis_id").is_not_null()).select(
        pl.col("espn_id").cast(pl.Utf8), "gsis_id", pl.col("display_name").alias("full_name"), "position")
    ro = nfl.load_rosters_weekly([SEASON]).filter(pl.col("gsis_id").is_not_null()).sort("week").group_by("gsis_id").last()
    inj = nfl.load_injuries([SEASON]).filter(pl.col("week") == week).select("gsis_id", "report_status", "practice_status")
    b = pm.join(ro.select("gsis_id", "team", "status", pl.col("week").alias("roster_week")), on="gsis_id", how="left"
                ).join(inj, on="gsis_id", how="left")
    b.write_parquet(OUT / f"baseline_{now():%Y-%m-%d}_w{week}.parquet")
    log({"kind": "baseline", "week": week, "players": b.height, "roster_week_max": int(ro["week"].max()),
         "injury_rows_week": inj.height,
         "report_status": dict(b.group_by("report_status").len().iter_rows())})
    return {r["espn_id"]: r for r in b.iter_rows(named=True)}


def category(info: dict | None) -> str:
    if info is None:
        return "unmapped"
    if info.get("report_status") in ("Out", "Doubtful"):
        return "out_doubtful"
    if info.get("report_status") == "Questionable":
        return "questionable"
    if info.get("status") not in (None, "ACT", "INA"):     # INA = inactive for the last game, not a list
        return "not_active"
    return "gameday"


def poll(g: dict, tid: str, team: str, base: dict, known: dict) -> None:
    d = get(f"{CORE.format(e=g['espn'])}/competitors/{tid}/roster")
    ent = d.get("entries", [])
    dnp = {str(x["playerId"]): x.get("displayName") for x in ent if x.get("didNotPlay")}
    key = (g["game_id"], team)
    mins = round((g["ko"] - now()).total_seconds() / 60, 1)
    prev = known.get(key)
    first = prev is None
    if first:
        log({"kind": "first_poll", "game_id": g["game_id"], "team": team, "min_before_ko": mins,
             "entries": len(ent), "dnp": len(dnp)})
        prev = {}
    for pid, nm in dnp.items():
        if pid not in prev:
            i = base.get(pid)
            log({"kind": "dnp_added", "game_id": g["game_id"], "team": team, "min_before_ko": mins, "espn_id": pid,
                 "espn_name": nm, "gsis_id": i and i["gsis_id"], "name": i and i["full_name"],
                 "position": i and i["position"], "roster_status": i and i["status"],
                 "report_status": i and i["report_status"], "practice_status": i and i["practice_status"],
                 "category": category(i), "at_first_poll": first})
    for pid in set(prev) - set(dnp):
        log({"kind": "dnp_removed", "game_id": g["game_id"], "team": team, "min_before_ko": mins, "espn_id": pid,
             "espn_name": prev[pid]})
    known[key] = dnp


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args(argv)
    OUT.mkdir(exist_ok=True)
    G = games(a.week, a.test)
    log({"kind": "start", "week": a.week, "test": a.test,
         "games": [(g["game_id"], g["ko"].isoformat()) for g in G]})
    if not G:
        log({"kind": "stop", "reason": "no games in the horizon"})
        return 0
    base = baseline(a.week)
    known: dict = {}
    nxt: dict = {}
    fails: dict = {}
    stop_at = max(g["ko"] for g in G) + dt.timedelta(minutes=-END_MIN)
    while True:
        t = now()
        for g in G:
            m = (g["ko"] - t).total_seconds() / 60
            if not a.test and not (END_MIN <= m <= START_MIN):
                continue
            for tid, team in g["teams"].items():
                key = (g["game_id"], team)
                if not a.test and t < nxt.get(key, t):
                    continue
                try:
                    poll(g, tid, team, base, known)
                    fails[key] = 0
                    step = FAST_S if FAST[1] <= m <= FAST[0] else SLOW_S
                except Exception as e:      # noqa: BLE001 (probe: log and keep going)
                    code = getattr(e, "code", None)
                    fails[key] = fails.get(key, 0) + 1
                    log({"kind": "error", "game_id": g["game_id"], "team": team, "http": code, "err": repr(e)[:200]})
                    step = BACKOFF_S if code in (403, 429) and fails[key] >= 2 else SLOW_S
                nxt[key] = t + dt.timedelta(seconds=step)
                time.sleep(1.5)
        if a.test or now() > stop_at:
            break
        time.sleep(30)
    log({"kind": "stop", "reason": "test pass done" if a.test else "last game T+15"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
