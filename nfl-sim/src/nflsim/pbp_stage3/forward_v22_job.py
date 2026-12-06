"""Cron job for forward track v2.2 on the VPS (user kevin), run from the v2.2 checkout at tag pbp-forward-v2.2.

    python -m nflsim.pbp_stage3.forward_v22_job                # Tuesday (after v1, v2 and v2.1)
    python -m nflsim.pbp_stage3.forward_v22_job --saturday     # Saturday (after v2.1's job)
    python -m nflsim.pbp_stage3.forward_v22_job --grade-only   # Wednesday retry
    python -m nflsim.pbp_stage3.forward_v22_job --dry-run

Same steps as forward_v21_job except Saturday's data step (no refresh: v2.1's refreshed data, only if
v2.1's refresh finished successfully today, else stop and alert; reuse_v21_data). Also (avail2: fresh rosters / injuries, reserve-only carry-forward, ghost check,
information_as_of column, Tuesday may-return list), except: waits up to 45 min for v1's, v2's and v2.1's jobs (never
runs beside them); outputs and grades go to <season>/v2.2/; health pings only to V22_HEALTHCHECK_URL; the results
branch can be set with V22_RESULTS_BRANCH (dry runs push to a test branch, never forward-results).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
import time

import pandas as pd

from nflsim import forward_odds as FO
from nflsim import forward_weekly as FW
from nflsim.pbp_engine import data as D

from . import forward_v2_job as J2

ROOT = D.ROOT
SEASON = 2026
WAIT_MIN = 45
MODEL = "v2.2"
# v1's weekly job, v2's and v2.1's jobs / prediction modules (not this job: "forward_v22" matches neither pattern)
OTHERS = ("nflsim.forward_weekly", r"nflsim\.pbp_stage3\.forward_v2(_job)?( |$)", r"nflsim\.pbp_stage3\.forward_v21(_job)?( |$)")


def results_branch() -> str:
    return FO._env("V22_RESULTS_BRANCH") or FW.RESULTS_BRANCH


def others_running() -> list[str]:
    out = []
    for pat in OTHERS:
        p = subprocess.run(["pgrep", "-f", pat], capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            out.append(pat)
    return out


REFRESH_MAX_AGE_H = 6
REFRESH_STEPS = ("ingest", "features", "players", "features (injury usage)")


def reuse_v21_data(log, now=None) -> dict:
    """Saturday (pbp-forward-v2.2.1, user 2026-12-06, option B): no refresh of its own (one 3 GB peak fewer); copy
    v2.1's data after v2.1's Saturday refresh, only if that refresh finished successfully today. Success marker =
    V21_DATA/processed/refresh_log.json: nflsim.refresh writes it only after all four steps, with finished_at.
    Stale (not today UTC, or older than REFRESH_MAX_AGE_H), missing or incomplete -> RuntimeError: the job stops and
    alerts; it never runs on stale data. v2.2's own Tuesday table (stage3_roles_tuesday.parquet) is kept."""
    import datetime as dt
    import json
    from pathlib import Path
    src = FO._env("V21_DATA")
    if not src:
        raise RuntimeError("V21_DATA not set (path of the v2.1 checkout's data/ folder)")
    rl = Path(src) / "processed" / "refresh_log.json"
    if not rl.exists():
        raise RuntimeError(f"v2.1 refresh marker missing: {rl}")
    info = json.loads(rl.read_text())
    now = now or dt.datetime.now(dt.timezone.utc)
    fin = info.get("finished_at")
    if not fin:
        raise RuntimeError(f"v2.1 refresh not finished (no finished_at in {rl})")
    f = dt.datetime.fromisoformat(fin)
    steps = [x["step"] for x in info.get("steps", [])]
    if f.date() != now.date() or now - f > dt.timedelta(hours=REFRESH_MAX_AGE_H):
        raise RuntimeError(f"v2.1 data is stale: its last refresh finished {fin} (need today UTC, within "
                           f"{REFRESH_MAX_AGE_H} h); v2.2 Saturday not run")
    if len(steps) != 4 or not steps[0].startswith(REFRESH_STEPS[0]) or tuple(steps[1:]) != REFRESH_STEPS[1:]:
        raise RuntimeError(f"v2.1 refresh incomplete: steps {steps}")
    log(f"v2.1 refresh OK: finished {fin}, steps {steps}; copying its data")
    FW._run(["rsync", "-a", "--delete", "--exclude", "forward_odds/cron.log", "--exclude", "forward_odds/weekly.log",
             "--exclude", "raw/rosters_weekly/",
             "--exclude", "processed/stage3_roles_tuesday.parquet",
             src.rstrip("/") + "/", str(ROOT / "data") + "/"], log)
    return info


def ping(ok: bool) -> None:
    url = FO._env("V22_HEALTHCHECK_URL")
    if url:
        FO._post(url.rstrip("/") + ("" if ok else "/fail"))


def grade_pending(season: int, log) -> list[str]:
    from nflsim import forward_grade as FG
    from . import forward_v2_grade as G
    base = FW.out_dir() / str(season)
    d = base / MODEL
    msgs = []
    for f in sorted(d.glob("week[0-9][0-9]_games.csv")):
        week = int(f.name[4:6])
        if (d / "graded" / f"week{week:02d}_summary.md").exists():
            continue
        ok, why = FG.is_final(season, week, d, ROOT / "data")
        if not ok:
            log(f"v2.2 week {week}: {why}")
            continue
        g, p, _ = G.grade(season, week, d, ROOT / "data", base)
        msgs.append("v2.2 " + FG.discord_summary(week, g, p))
        log(f"v2.2 week {week} graded")
    return msgs


def push(season: int, msg: str, log) -> None:
    """Commit the v2.2 folder only, push to the results branch (forward-results, or V22_RESULTS_BRANCH)."""
    if FO._env("FORWARD_GIT_PUSH") != "1":
        return
    d = FW.out_dir() / str(season) / MODEL
    top = FW._run(["git", "rev-parse", "--show-toplevel"], log, cwd=d).strip()
    br = FW._run(["git", "branch", "--show-current"], log, cwd=top).strip()
    want = results_branch()
    if br != want:
        raise RuntimeError(f"refusing to push: {top} is on branch {br!r}, not {want!r}")
    FW._run(["git", "add", "--", str(d)], log, cwd=top)
    if not FW._run(["git", "status", "--porcelain", "--", str(d)], log, cwd=top).strip():
        log("nothing new to commit")
        return
    FW._run(["git", "commit", "-q", "-m", msg, "--", str(d)], log, cwd=top)
    FW._run(["git", "push", "-q", FW.RESULTS_REMOTE, f"HEAD:refs/heads/{want}"], log, cwd=top)
    log(f"pushed to {want}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nflsim.pbp_stage3.forward_v22_job")
    ap.add_argument("--season", type=int, default=SEASON)
    ap.add_argument("--week", type=int)
    ap.add_argument("--saturday", action="store_true")
    ap.add_argument("--grade-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    lines = []
    log = J2.log_to(lines)
    py = sys.executable
    t0 = time.time()
    # --dry-run (user 2026-12-06): fetches fresh rosters / injuries and runs the ghost check like the real run (the
    # Saturday nflsim.refresh stays skipped: 3 GB peak), sends no Discord alert and no health ping
    alert = (lambda msg: log("[dry run, not sent] " + msg.splitlines()[0])) if a.dry_run else FO.alert
    pg = (lambda ok: None) if a.dry_run else ping
    avail = None
    try:
        waited = 0
        while run := others_running():
            if waited >= WAIT_MIN:
                raise RuntimeError(f"v1 / v2 / v2.1 jobs still running after {WAIT_MIN} min: {run}")
            if waited == 0:
                log(f"waiting for v1 / v2 / v2.1 to finish: {run}")
            time.sleep(60)
            waited += 1
        J2.check_memory(log, "start", J2.MIN_RAM_PLUS_SWAP_GB)        # no refresh in this job (option B)
        if a.saturday:
            if not a.dry_run:
                reuse_v21_data(log)          # option B: v2.1's refreshed data, or stop
                J2.check_memory(log, "after the data copy")
        elif not a.dry_run:
            J2.sync_data(log)
        if not a.grade_only:
            # availability input fix (avail2 code): fresh weekly rosters + injury report, player list rebuilt;
            # any fetch failure raises -> the job stops and alerts instead of running with the old list
            from nflsim import live_avail as LA
            avail = LA.prepare(a.season, log)
        if a.grade_only:
            for m in grade_pending(a.season, log):
                alert(m)
            push(a.season, "Forward v2.2: grades (VPS)", log)
            pg(True)
            return 0
        week = a.week or FW.coming_week(a.season, pd.Timestamp.now(tz="UTC"))
        if week is None:
            log("no unplayed games left")
            pg(True)
            return 0
        if a.saturday and not J2.injuries_final(a.season, week, log):
            alert(f"v2.2 Saturday week {week} skipped: the injury file has no final statuses yet (Tuesday prediction stands)")
            pg(True)
            return 0
        from nflsim import live_avail as LA
        LA.ghost_check(a.season, week, log)
        if a.dry_run:
            log(f"dry run: week {week}")
            return 0
        env = dict(os.environ, FORWARD_OUT=str(FW.out_dir()))
        cmd = [py, "-m", "nflsim.pbp_stage3.forward_v22", "--season", str(a.season), "--week", str(week)]
        FW._run(cmd + (["--saturday"] if a.saturday else []), log, env=env)
        d = FW.out_dir() / str(a.season) / MODEL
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
        log(f"v2.2 run time {time.time() - t0:.0f} s")
        alert(f"v2.2 {'Saturday' if a.saturday else 'Tuesday'} sim OK\ninformation as of: {info_as_of}\n"
                 + ("" if mr is None else "may return (not in the sims): "
                    + (", ".join(mr["player"] + " (" + mr["team"] + ")") or "none") + "\n")
                 + "\n".join(lines))
        if not a.saturday:
            for m in grade_pending(a.season, log):
                alert(m)
        push(a.season, f"Forward v2.2: week {week} {'Saturday' if a.saturday else 'Tuesday'} predictions (VPS, frozen)", log)
        pg(True)
        return 0
    except Exception as e:  # noqa: BLE001 - every failure alerts
        alert(f"v2.2 job FAILED: {type(e).__name__}: {e}\n" + "\n".join(lines[-8:]))
        pg(False)
        print(f"FAILED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
