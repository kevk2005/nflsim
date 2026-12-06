"""Cron job for forward track v2 on the VPS (user kevin), run from the v2 checkout at tag pbp-forward-v2.

    python -m nflsim.pbp_stage3.forward_v2_job                # Tuesday 11:00 UTC: after v1's 10:00 job
    python -m nflsim.pbp_stage3.forward_v2_job --saturday     # Saturday 14:00 UTC: after Friday's final report
    python -m nflsim.pbp_stage3.forward_v2_job --grade-only   # Wednesday retry (after v1's Wednesday job)
    python -m nflsim.pbp_stage3.forward_v2_job --dry-run

Steps: (1) wait up to 45 min for v1's weekly job to finish (never run beside it); (2) memory check (RAM + swap
free >= 2.5 GB); (3) data: Tuesday / grade-only copy the main checkout's data (V2_MAIN_DATA; v1's job refreshed it)
into this checkout's own data/ with rsync, so v2 never writes to the main checkout; Saturday runs its own refresh
here and checks that the injury file has final statuses for the coming week (else it skips and alerts: the Tuesday
prediction stands); (4) predictions (forward_v2), (5) grading of final weeks (forward_v2_grade); (6) Discord: the
SHA-256 of each saved file; (7) commit and push the v2 folder only (FORWARD_GIT_PUSH=1, forward-results branch).
Every failure alerts on Discord and pings V2_HEALTHCHECK_URL/fail; success pings V2_HEALTHCHECK_URL. Without
V2_HEALTHCHECK_URL only failures are pinged, to WEEKLY_HEALTHCHECK_URL/fail (a success ping there could hide a v1
failure).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

from nflsim import forward_odds as FO
from nflsim import forward_weekly as FW
from nflsim.pbp_engine import data as D

ROOT = D.ROOT
SEASON = 2026
MIN_RAM_PLUS_SWAP_GB = 2.5
WAIT_V1_MIN = 45


def log_to(lines):
    return lambda s: (lines.append(s), print(s, flush=True))


def v1_running() -> bool:
    p = subprocess.run(["pgrep", "-f", "nflsim.forward_weekly"], capture_output=True, text=True)
    return p.returncode == 0 and bool(p.stdout.strip())


def check_memory(log, when: str, need: float = MIN_RAM_PLUS_SWAP_GB) -> None:
    free, swap = FW._meminfo("MemAvailable"), FW._meminfo("SwapFree")
    if free is None:
        log(f"RAM available ({when}): unknown")
        return
    log(f"RAM available ({when}): {free:.2f} GB, swap free {swap or 0:.2f} GB")
    if free + (swap or 0) < need:
        raise RuntimeError(f"skipped {when}: RAM + swap free {free + (swap or 0):.2f} GB (< {need})")


def sync_data(log) -> None:
    src = FO._env("V2_MAIN_DATA")
    if not src:
        raise RuntimeError("V2_MAIN_DATA not set (path of the main checkout's data/ folder)")
    FW._run(["rsync", "-a", "--delete", "--exclude", "forward_odds/cron.log", "--exclude", "forward_odds/weekly.log",
             "--exclude", "raw/rosters_weekly/",
             src.rstrip("/") + "/", str(ROOT / "data") + "/"], log)


def injuries_final(season: int, week: int, log) -> bool:
    """The injury file has game statuses for most of the coming week's unplayed teams (Friday's final report)."""
    inj = pd.read_parquet(ROOT / "data" / "raw" / "injuries" / f"{season}.parquet")
    s = FO.schedule(season)
    wk = s[(s["week"] == week) & s["home_score"].isna()]
    teams = set(wk["home_team"]) | set(wk["away_team"])
    x = inj[(inj["week"] == week) & inj["team"].isin(teams)]
    with_status = set(x.loc[x["report_status"].notna(), "team"])
    log(f"injury file week {week}: statuses for {len(with_status)} of {len(teams)} teams")
    return len(with_status) >= 0.75 * len(teams)


def ping(ok: bool) -> None:
    url = FO._env("V2_HEALTHCHECK_URL")
    if url:
        FO._post(url.rstrip("/") + ("" if ok else "/fail"))
    elif not ok and FO._env("WEEKLY_HEALTHCHECK_URL"):
        FO._post(FO._env("WEEKLY_HEALTHCHECK_URL").rstrip("/") + "/fail")


def grade_pending(season: int, log) -> list[str]:
    from nflsim import forward_grade as FG
    from . import forward_v2_grade as G
    base = FW.out_dir() / str(season)
    v2 = base / "v2"
    msgs = []
    for f in sorted(v2.glob("week[0-9][0-9]_games.csv")):
        week = int(f.name[4:6])
        if (v2 / "graded" / f"week{week:02d}_summary.md").exists():
            continue
        ok, why = FG.is_final(season, week, v2, ROOT / "data")
        if not ok:
            log(f"v2 week {week}: {why}")
            continue
        g, p, _ = G.grade(season, week, v2, ROOT / "data", base)
        msgs.append(G.discord_summary(week, g, p))
        log(f"v2 week {week} graded")
    return msgs


def push(season: int, msg: str, log) -> None:
    """Commit the v2 folder only, push to the forward-results branch (forward_weekly's checks)."""
    if FO._env("FORWARD_GIT_PUSH") != "1":
        return
    d = FW.out_dir() / str(season) / "v2"
    top = FW._run(["git", "rev-parse", "--show-toplevel"], log, cwd=d).strip()
    br = FW._run(["git", "branch", "--show-current"], log, cwd=top).strip()
    if br != FW.RESULTS_BRANCH:
        raise RuntimeError(f"refusing to push: {top} is on branch {br!r}, not {FW.RESULTS_BRANCH!r}")
    FW._run(["git", "add", "--", str(d)], log, cwd=top)
    if not FW._run(["git", "status", "--porcelain", "--", str(d)], log, cwd=top).strip():
        log("nothing new to commit")
        return
    FW._run(["git", "commit", "-q", "-m", msg, "--", str(d)], log, cwd=top)
    FW._run(["git", "push", "-q", FW.RESULTS_REMOTE, f"HEAD:refs/heads/{FW.RESULTS_BRANCH}"], log, cwd=top)
    log(f"pushed to {FW.RESULTS_BRANCH}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nflsim.pbp_stage3.forward_v2_job")
    ap.add_argument("--season", type=int, default=SEASON)
    ap.add_argument("--week", type=int)
    ap.add_argument("--saturday", action="store_true")
    ap.add_argument("--grade-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    lines = []
    log = log_to(lines)
    py = sys.executable
    t0 = time.time()
    # --dry-run (user 2026-12-06): fetches fresh rosters / injuries and runs the ghost check like the real run (the
    # Saturday nflsim.refresh stays skipped: 3 GB peak), sends no Discord alert and no health ping
    alert = (lambda msg: log("[dry run, not sent] " + msg.splitlines()[0])) if a.dry_run else FO.alert
    pg = (lambda ok: None) if a.dry_run else ping
    avail = None
    try:
        waited = 0
        while v1_running():
            if waited >= WAIT_V1_MIN:
                raise RuntimeError(f"v1's weekly job still running after {WAIT_V1_MIN} min")
            if waited == 0:
                log("waiting for v1's weekly job to finish")
            time.sleep(60)
            waited += 1
        check_memory(log, "start", FW.MIN_RAM_PLUS_SWAP_GB if a.saturday else MIN_RAM_PLUS_SWAP_GB)
        if a.saturday:
            if not a.dry_run:
                FW._run([py, "-m", "nflsim.refresh"], log)
                check_memory(log, "after the refresh")
        elif not a.dry_run:
            sync_data(log)
        if not a.grade_only:
            # availability input fix (pbp-v2-avail): fresh weekly rosters + injury report, player list rebuilt;
            # any fetch failure raises -> the job stops and alerts instead of running with the old list
            from nflsim import live_avail as LA
            avail = LA.prepare(a.season, log)
        if a.grade_only:
            for m in grade_pending(a.season, log):
                alert(m)
            push(a.season, "Forward v2: grades (VPS)", log)
            pg(True)
            return 0
        week = a.week or FW.coming_week(a.season, pd.Timestamp.now(tz="UTC"))
        if week is None:
            log("no unplayed games left")
            pg(True)
            return 0
        if a.saturday and not injuries_final(a.season, week, log):
            alert(f"v2 Saturday week {week} skipped: the injury file has no final statuses yet (Tuesday prediction stands)")
            pg(True)
            return 0
        from nflsim import live_avail as LA
        LA.ghost_check(a.season, week, log)
        if a.dry_run:
            log(f"dry run: week {week}")
            return 0
        env = dict(os.environ, FORWARD_OUT=str(FW.out_dir()))
        cmd = [py, "-m", "nflsim.pbp_stage3.forward_v2", "--season", str(a.season), "--week", str(week)]
        FW._run(cmd + (["--saturday"] if a.saturday else []), log, env=env)
        d = FW.out_dir() / str(a.season) / "v2"
        tag = f"week{week:02d}{'_sat' if a.saturday else ''}"
        # pbp-*-avail2: information-as-of column on the outputs; Tuesday: separate may-return list (not in the sims)
        from nflsim import live_avail as LA
        info_as_of = LA.info_label(a.saturday, avail)
        LA.annotate(d, tag, info_as_of, log)
        mr = None if a.saturday else LA.write_may_return(d, tag, a.season, week, log)
        for k in ("games", "props", "prop_pctl") + (() if a.saturday else ("may_return",)):
            f = d / f"{tag}_{k}.csv"
            h = hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if f.exists() else "missing"
            log(f"{f.name} sha256 {h}")
        log(f"v2 run time {time.time() - t0:.0f} s")
        alert(f"v2 {'Saturday' if a.saturday else 'Tuesday'} sim OK\ninformation as of: {info_as_of}\n"
                 + ("" if mr is None else "may return (not in the sims): "
                    + (", ".join(mr["player"] + " (" + mr["team"] + ")") or "none") + "\n")
                 + "\n".join(lines))
        if not a.saturday:
            for m in grade_pending(a.season, log):
                alert(m)
        push(a.season, f"Forward v2: week {week} {'Saturday' if a.saturday else 'Tuesday'} predictions (VPS, frozen)", log)
        pg(True)
        return 0
    except Exception as e:  # noqa: BLE001 - every failure alerts
        alert(f"v2 job FAILED: {type(e).__name__}: {e}\n" + "\n".join(lines[-8:]))
        pg(False)
        print(f"FAILED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
