"""Market lines for the forward test (2026 weeks 13-18): two pulls per game from The Odds API.

    early   Tuesday morning ET (08:00-12:00): props for every game of the coming week + game lines
    close   each game once, 60-90 min before its own kickoff (from the API's free event list):
            that game's props + game lines
    final   each game once, 8-15 min before its own kickoff (closing snapshot; user 2026-12-06): that game's props
            + game lines. Own cron line every 3 min (--final); waits for the lock instead of skipping.

    python -m nflsim.forward_odds --auto                 # cron, every 15 min: does whatever is due, else nothing
    python -m nflsim.forward_odds --early --week 13      # manual early pull for a week
    python -m nflsim.forward_odds --close --game-id G    # manual close pull for one game
    python -m nflsim.forward_odds --final                # cron, every 3 min: final pulls due now, else nothing
    add --dry-run to any of them: the plan and credit estimate, no paid call

Costs (v4 guide, read 2026-12-04): event odds = unique markets RETURNED x regions (props: <= 10 x 1);
/odds = markets requested x regions (lines: 3 x 1). The free /events list gives event ids and kickoffs.

Safety:
  * per-run cap: --max-credits (default 10 x games + 3 x line calls), never above HARD_CEILING = 250.
    Before every call: credits spent this run + the call's worst case (markets requested x regions) must
    fit, else the run stops and alerts. After each call the billed cost (x-requests-last) is counted.
  * the monthly caps, the reserve floor and the ledger of nflsim.odds_feed apply too (one ledger:
    data/raw/odds/ledger.jsonl on the machine that pulls); the historical endpoint is never called.
  * the API key comes from ODDS_API_KEY (.env, git-ignored) and is never printed or logged.
  * this module does not import or touch the frozen engine (pbp_engine) or forward_test/ files.

Files (git-ignored, under data/forward_odds/<season>/): raw/<kind>_<what>_<utc>.json (every response),
market_props.parquet and market_lines.parquet (one row per book x player/team x side), state.json
(what was pulled), runs.jsonl (one line per run). Grading (nflsim.forward_grade) matches player
names to player ids on the machine that grades.

Alerts: on any failure, a Discord message (DISCORD_WEBHOOK_URL) and a healthchecks.io /fail ping;
every run that works pings HEALTHCHECK_URL, so a stopped cron shows up as a missed ping.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from . import odds_feed as OF
from .ingest import RAW, ROOT

ET = ZoneInfo("America/New_York")
SPORT = OF.SPORT
REGIONS = "us"
N_REGIONS = 1
HARD_CEILING = 250
EARLY_WINDOW = (8, 12)               # Tuesday, ET hours [8, 12)
CLOSE_WINDOW = (60, 90)              # minutes before kickoff
CLOSE_LATE_MIN = 10                  # missed the window (server down)? still pull up to 10 min before kickoff
FINAL_WINDOW = (8, 15)               # minutes before kickoff: closing snapshot (checked every 3 min)
LOCK_WAIT_S = 90                     # --final waits this long for another run's lock
# market key -> forward-test stat name (forward.py PROP_STATS); targets have no market
MARKETS = {"player_pass_yds": "pass_yds", "player_pass_attempts": "pass_att", "player_pass_completions": "pass_cmp",
           "player_pass_tds": "pass_td", "player_pass_interceptions": "pass_int", "player_rush_yds": "rush_yds",
           "player_rush_attempts": "rush_att", "player_receptions": "rec", "player_reception_yds": "rec_yds",
           "player_anytime_td": "anytime_td"}
GAME_MARKETS = ["h2h", "spreads", "totals"]
PROP_EST = len(MARKETS) * N_REGIONS          # worst case per game: every requested market returned
LINES_EST = len(GAME_MARKETS) * N_REGIONS


def odir(season: int) -> Path:
    return RAW.parent / "forward_odds" / str(season)


def _env(name: str) -> str | None:
    v = os.environ.get(name)
    if v is None and (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text().splitlines():
            if line.strip().startswith(name + "="):
                v = line.split("=", 1)[1].strip() or None
    return v


class RunCapReached(Exception):
    pass


class RunCap:
    """Hard per-run credit cap, checked before every paid call with the call's worst case."""

    def __init__(self, limit: int):
        self.limit = max(0, min(int(limit), HARD_CEILING))
        self.spent = 0

    def check(self, est: int) -> None:
        if self.spent + est > self.limit:
            raise RunCapReached(f"run cap: spent {self.spent} + worst case {est} > cap {self.limit}")

    def add(self, billed, est: int) -> None:
        self.spent += int(billed) if billed is not None else est


# --------------------------------------------------------------------------- schedule
def schedule(season: int) -> pd.DataFrame:
    """nflverse schedule (game_id, week, teams, ET kickoff); the API's event list has the real kickoff."""
    s = pd.read_parquet(RAW / "schedules" / f"{season}.parquet")
    s = s[s["game_type"].isin(["REG", "WC", "DIV", "CON", "SB"])].copy()
    s["gameday"] = pd.to_datetime(s["gameday"])
    t = s["gametime"].fillna("13:00")
    s["kickoff_utc"] = (pd.to_datetime(s["gameday"].dt.strftime("%Y-%m-%d") + " " + t)
                        .dt.tz_localize(ET, ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("UTC"))
    return s


def refresh_schedule(season: int, state: dict, now: pd.Timestamp) -> None:
    """Once a day: re-download the season's schedule (free, nflverse) so flexed kickoffs are current."""
    day = now.tz_convert(ET).strftime("%Y-%m-%d")
    if state.get("schedule_day") == day:
        return
    from .ingest import ingest
    ingest(seasons=[season], datasets=["schedules"])
    state["schedule_day"] = day


# --------------------------------------------------------------------------- state / storage
def load_state(season: int) -> dict:
    p = odir(season) / "state.json"
    return json.loads(p.read_text()) if p.exists() else {"early": {}, "close": {}}


def save_state(season: int, st: dict) -> None:
    p = odir(season) / "state.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=1, sort_keys=True))
    tmp.replace(p)


def _append(path: Path, df: pd.DataFrame) -> None:
    if not len(df):
        return
    if path.exists():
        df = pd.concat([pd.read_parquet(path), df], ignore_index=True)
    tmp = path.with_suffix(".tmp")
    df.to_parquet(tmp, index=False)
    tmp.replace(path)


def _save_raw(season: int, name: str, payload: dict) -> None:
    d = odir(season) / "raw"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(json.dumps(payload))


def _stamp(ts: pd.Timestamp) -> str:
    return ts.strftime("%Y%m%dT%H%M%SZ")


def prop_rows(ev: dict, game_id: str, kind: str, pulled: pd.Timestamp) -> pd.DataFrame:
    rows = []
    for bk in ev.get("bookmakers", []):
        for mk in bk.get("markets", []):
            stat = MARKETS.get(mk["key"])
            if stat is None:
                continue
            for oc in mk.get("outcomes", []):
                rows.append({"game_id": game_id, "event_id": ev.get("id"), "pull": kind, "pulled_at": pulled,
                             "commence_time": ev.get("commence_time"), "book": bk["key"],
                             "book_last_update": mk.get("last_update") or bk.get("last_update"),
                             "stat": stat, "market_key": mk["key"], "player_raw": oc.get("description") or "",
                             "side": str(oc["name"]).lower(), "point": oc.get("point"), "price": oc.get("price")})
    df = pd.DataFrame(rows)
    if len(df):   # no-vig probability per two-sided pair (same book, player, stat, line); one-sided -> NaN
        df["pull_id"] = f"{kind}_{game_id}_{_stamp(pulled)}"
        df = OF.add_prop_devig(df.assign(market=df["stat"])).drop(columns=["market"])
    return df


def line_rows(events: list, kind: str, pulled: pd.Timestamp, sched: pd.DataFrame) -> pd.DataFrame:
    df, _ = OF.normalize_lines(events, f"{kind}_lines_{_stamp(pulled)}", pulled, sched)
    if len(df):
        df["pull"] = kind
    return df


# --------------------------------------------------------------------------- planning
def week_of(sched: pd.DataFrame, now: pd.Timestamp) -> int | None:
    up = sched[sched["kickoff_utc"] > now].sort_values("kickoff_utc")
    return int(up["week"].iloc[0]) if len(up) else None


def early_due(now: pd.Timestamp, state: dict, week: int | None) -> bool:
    et = now.tz_convert(ET)
    return (week is not None and et.weekday() == 1 and EARLY_WINDOW[0] <= et.hour < EARLY_WINDOW[1]
            and str(week) not in state["early"])


def close_due(events: list, sched: pd.DataFrame, now: pd.Timestamp, state: dict) -> list[tuple[dict, str, bool]]:
    """(event, game_id, late) for games in their close window (or past it, >= 10 min before kickoff)
    that have no close pull yet."""
    out = []
    for ev in events:
        gid, _ = OF.map_game(ev["home_team"], ev["away_team"], ev["commence_time"], sched)
        if gid is None or gid in state["close"]:
            continue
        mins = (pd.Timestamp(ev["commence_time"]) - now).total_seconds() / 60
        if CLOSE_WINDOW[0] <= mins <= CLOSE_WINDOW[1]:
            out.append((ev, gid, False))
        elif CLOSE_LATE_MIN <= mins < CLOSE_WINDOW[0]:
            out.append((ev, gid, True))
    return out


def final_due(events: list, sched: pd.DataFrame, now: pd.Timestamp, state: dict) -> list[tuple[dict, str]]:
    """(event, game_id) for games 8-15 min before their kickoff with no final pull yet."""
    out = []
    for ev in events:
        gid, _ = OF.map_game(ev["home_team"], ev["away_team"], ev["commence_time"], sched)
        if gid is None or gid in state.get("final", {}):
            continue
        mins = (pd.Timestamp(ev["commence_time"]) - now).total_seconds() / 60
        if FINAL_WINDOW[0] <= mins <= FINAL_WINDOW[1]:
            out.append((ev, gid))
    return out


# --------------------------------------------------------------------------- pulls
class Puller:
    def __init__(self, season: int, client: OF.Client, cap: RunCap, sched: pd.DataFrame, state: dict, log):
        self.season, self.client, self.cap, self.sched, self.state, self.log = season, client, cap, sched, state, log

    def events(self, now: pd.Timestamp, hours: float) -> list:
        ev, _ = self.client.get(f"/v4/sports/{SPORT}/events",
                                {"dateFormat": "iso", "commenceTimeFrom": OF._iso(now),
                                 "commenceTimeTo": OF._iso(now + pd.Timedelta(hours=hours))}, "free", 0, "event list")
        return ev

    def props(self, ev: dict, gid: str, kind: str) -> int:
        self.cap.check(PROP_EST)
        pulled = OF.utcnow()
        try:
            data, hdr = self.client.get(f"/v4/sports/{SPORT}/events/{ev['id']}/odds",
                                        {"regions": REGIONS, "markets": ",".join(MARKETS), "oddsFormat": "american",
                                         "dateFormat": "iso"}, "props", PROP_EST, f"forward {kind} {gid}")
        except OF.CostOverrun as e:     # paid for: save it, then stop
            data, hdr = e.data, e.headers
            self._store_props(data, gid, kind, pulled, hdr)
            raise
        return self._store_props(data, gid, kind, pulled, hdr)

    def _store_props(self, data, gid, kind, pulled, hdr) -> int:
        billed = hdr.get("x-requests-last")
        billed = int(float(billed)) if billed not in (None, "") else None
        self.cap.add(billed, PROP_EST)
        _save_raw(self.season, f"{kind}_{gid}_{_stamp(pulled)}.json", {"pulled_at": OF._iso(pulled), "data": data})
        df = prop_rows(data, gid, kind, pulled)
        _append(odir(self.season) / "market_props.parquet", df)
        self.state.setdefault({"close": "close", "final": "final"}.get(kind, "early_games"), {})[gid] = OF._iso(pulled)
        self.log(f"  {kind} props {gid}: {len(df)} rows, {df['book'].nunique() if len(df) else 0} books, billed {billed}")
        return len(df)

    def lines(self, kind: str) -> int:
        self.cap.check(LINES_EST)
        pulled = OF.utcnow()
        data, hdr = self.client.get(f"/v4/sports/{SPORT}/odds",
                                    {"regions": REGIONS, "markets": ",".join(GAME_MARKETS), "oddsFormat": "american",
                                     "dateFormat": "iso"}, "lines", LINES_EST, f"forward {kind} lines")
        billed = hdr.get("x-requests-last")
        self.cap.add(int(float(billed)) if billed not in (None, "") else None, LINES_EST)
        _save_raw(self.season, f"{kind}_lines_{_stamp(pulled)}.json", {"pulled_at": OF._iso(pulled), "data": data})
        df = line_rows(data, kind, pulled, self.sched)
        _append(odir(self.season) / "market_lines.parquet", df)
        self.log(f"  {kind} lines: {len(df)} rows, billed {billed}")
        return len(df)


def plan_and_run(args, now: pd.Timestamp | None = None, client: OF.Client | None = None, log=print) -> dict:
    now = now or OF.utcnow()
    season = args.season
    state = load_state(season)
    if args.auto and not args.dry_run and not getattr(args, "no_schedule_refresh", False):
        refresh_schedule(season, state, now)
        save_state(season, state)      # keep the once-a-day mark even when nothing is pulled
    sched = schedule(season)
    client = client or OF.Client()
    final = getattr(args, "final", False)
    res = {"time": OF._iso(now), "mode": "auto" if args.auto else ("early" if args.early else ("final" if final else "close")),
           "pulled": [], "dry_run": bool(args.dry_run)}
    jobs: list[tuple[str, dict | None, str]] = []    # (kind, event, game_id); event None = lines call
    if client.budget.remaining() is None and not args.dry_run:
        client.get("/v4/sports", {}, "free", 0, "refresh remaining credits")
    if args.auto or args.early:
        week = args.week if args.early else week_of(sched, now)
        if args.early or early_due(now, state, week):
            wk = sched[(sched["week"] == week) & (sched["kickoff_utc"] > now)]
            if len(wk):
                evs = Puller(season, client, RunCap(0), sched, state, log).events(now, 24 * 8)
                for ev in evs:
                    gid, _ = OF.map_game(ev["home_team"], ev["away_team"], ev["commence_time"], sched)
                    if gid in set(wk["game_id"]) and gid not in state.get("early_games", {}):
                        jobs.append(("early", ev, gid))
                jobs.append(("early", None, f"week {week}"))
                res["early_week"] = week
    if args.auto or args.close:
        soon = sched[(sched["kickoff_utc"] > now) & (sched["kickoff_utc"] <= now + pd.Timedelta(hours=3))]
        if len(soon) or args.close:      # the free event list only when a kickoff is near
            evs = Puller(season, client, RunCap(0), sched, state, log).events(now, 3 if not args.close else 24 * 8)
            if args.close:
                due = [(ev, gid, False) for ev in evs
                       for gid in [OF.map_game(ev["home_team"], ev["away_team"], ev["commence_time"], sched)[0]]
                       if gid == args.game_id and gid not in state["close"]]
            else:
                due = close_due(evs, sched, now, state)
            for ev, gid, late in due:
                jobs.append(("close", ev, gid))
                if late:
                    res.setdefault("late", []).append(gid)
            if due:
                jobs.append(("close", None, "lines"))
    if final:
        soon = sched[(sched["kickoff_utc"] > now) & (sched["kickoff_utc"] <= now + pd.Timedelta(minutes=30))]
        if len(soon):                    # the free event list only when a kickoff is near
            evs = Puller(season, client, RunCap(0), sched, state, log).events(now, 1)
            due = final_due(evs, sched, now, state)
            for ev, gid in due:
                jobs.append(("final", ev, gid))
            if due:
                jobs.append(("final", None, "lines"))
    n_props = sum(1 for k, e, _ in jobs if e is not None)
    n_lines = sum(1 for k, e, _ in jobs if e is None)
    default_cap = PROP_EST * n_props + LINES_EST * n_lines
    cap = RunCap(args.max_credits if args.max_credits is not None else default_cap)
    res.update(plan=[(k, g) for k, _, g in jobs], worst_case=default_cap, cap=cap.limit)
    if args.dry_run or not jobs:
        return res
    P = Puller(season, client, cap, sched, state, log)
    try:
        for kind, ev, gid in jobs:
            if ev is None:
                P.lines(kind)
                if kind == "early":
                    state["early"][str(res["early_week"])] = OF._iso(OF.utcnow())
            else:
                P.props(ev, gid, kind)
            res["pulled"].append((kind, gid))
            save_state(season, state)
    finally:
        save_state(season, state)
        res["spent"] = cap.spent
    return res


# --------------------------------------------------------------------------- alerts
def _post(url: str, payload: dict | None = None) -> None:
    try:
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json",
                                                              "User-Agent": "forward-odds/1"})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception:   # alerting must never break the run or leak the URL
        pass


def alert(msg: str) -> None:
    hook = _env("DISCORD_WEBHOOK_URL")
    if hook:
        _post(hook, {"content": f"forward_odds: {msg}"[:1900]})


def ping(ok: bool) -> None:
    hc = _env("HEALTHCHECK_URL")
    if hc:
        _post(hc.rstrip("/") + ("" if ok else "/fail"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nflsim.forward_odds")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--auto", action="store_true", help="cron: pull whatever is due now")
    g.add_argument("--early", action="store_true", help="early pull for --week")
    g.add_argument("--close", action="store_true", help="close pull for --game-id")
    g.add_argument("--final", action="store_true", help="cron (every 3 min): final pulls 8-15 min before kickoff")
    ap.add_argument("--week", type=int)
    ap.add_argument("--game-id")
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--max-credits", type=int, help=f"per-run cap (default: worst case of the plan; never above {HARD_CEILING})")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-schedule-refresh", action="store_true")
    ap.add_argument("--_waited", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.early and a.week is None or a.close and not a.game_id:
        ap.error("--early needs --week, --close needs --game-id")
    lock = odir(a.season) / "run.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
    except FileExistsError:
        age = datetime.now(timezone.utc).timestamp() - lock.stat().st_mtime
        if a.final and age < 3600 and (argv is None or "--_waited" not in argv):    # wait for the other run
            import time
            t0 = time.time()
            while lock.exists() and time.time() - t0 < LOCK_WAIT_S:
                time.sleep(3)
            if not lock.exists():
                return main((argv if argv is not None else sys.argv[1:]) + ["--_waited"])
        if age < 3600:
            print("another run holds the lock; exiting")
            return 0
        lock.unlink()   # stale (crashed run): take over
        return main(argv)
    ok = True
    try:
        res = plan_and_run(a)
        print(json.dumps(res, default=str))
        if res.get("late"):
            alert(f"close pull after its window (server was late?): {res['late']}")
    except (RunCapReached, OF.BudgetRefused, OF.CostOverrun, OF.ApiError) as e:
        ok, res = False, {"error": f"{type(e).__name__}: {e}"}
        alert(res["error"])
    except Exception as e:  # noqa: BLE001 - any failure alerts
        ok, res = False, {"error": f"{type(e).__name__}: {e}"}
        alert(res["error"] + "\n" + traceback.format_exc()[-1200:])
    finally:
        lock.unlink(missing_ok=True)
    with (odir(a.season) / "runs.jsonl").open("a") as f:
        f.write(json.dumps({"time": OF._iso(OF.utcnow()), "ok": ok, **res}, default=str) + "\n")
    if not a.dry_run:
        ping(ok)
    if not ok:
        print(res["error"], file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
