"""Cron job for forward track v2.1 on the VPS (user kevin), run from the v2.1 checkout at tag pbp-forward-v2.1.

    python -m nflsim.pbp_stage3.forward_v21_job                # Tuesday 12:00 UTC (after v1 10:00 and v2 11:00)
    python -m nflsim.pbp_stage3.forward_v21_job --saturday     # Saturday 15:00 UTC (after v2's 14:00 job)
    python -m nflsim.pbp_stage3.forward_v21_job --grade-only   # Wednesday 12:00 UTC retry
    python -m nflsim.pbp_stage3.forward_v21_job --dry-run

Same steps as forward_v2_job (memory check, data copy / Saturday refresh with the final-status check, predictions,
grading, Discord with file hashes, commit and push of the v2.1 folder only), except: it waits up to 45 min for both
v1's and v2's jobs (never runs beside them); outputs and grades go to <season>/v2.1/; health pings only to
V21_HEALTHCHECK_URL (unset until the user sends it: alerts are on Discord only, user 2026-12-05).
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
MODEL = "v2.1"
# v1's weekly job and v2's job / prediction module (not this job: forward_v21 has no "_job" or space after "v2")
OTHERS = ("nflsim.forward_weekly", r"nflsim\.pbp_stage3\.forward_v2(_job)?( |$)")


def others_running() -> list[str]:
    out = []
    for pat in OTHERS:
        p = subprocess.run(["pgrep", "-f", pat], capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            out.append(pat)
    return out


def ping(ok: bool) -> None:
    url = FO._env("V21_HEALTHCHECK_URL")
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
            log(f"v2.1 week {week}: {why}")
            continue
        g, p, _ = G.grade(season, week, d, ROOT / "data", base)
        msgs.append("v2.1 " + FG.discord_summary(week, g, p))
        log(f"v2.1 week {week} graded")
    return msgs


def push(season: int, msg: str, log) -> None:
    """Commit the v2.1 folder only, push to the forward-results branch."""
    if FO._env("FORWARD_GIT_PUSH") != "1":
        return
    d = FW.out_dir() / str(season) / MODEL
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
    ap = argparse.ArgumentParser(prog="python -m nflsim.pbp_stage3.forward_v21_job")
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
                raise RuntimeError(f"v1 / v2 jobs still running after {WAIT_MIN} min: {run}")
            if waited == 0:
                log(f"waiting for v1 / v2 to finish: {run}")
            time.sleep(60)
            waited += 1
        J2.check_memory(log, "start", FW.MIN_RAM_PLUS_SWAP_GB if a.saturday else J2.MIN_RAM_PLUS_SWAP_GB)
        if a.saturday:
            if not a.dry_run:
                FW._run([py, "-m", "nflsim.refresh"], log)
                J2.check_memory(log, "after the refresh")
        elif not a.dry_run:
            J2.sync_data(log)
        if not a.grade_only:
            # availability input fix (pbp-v2.1-avail): fresh weekly rosters + injury report, player list rebuilt;
            # any fetch failure raises -> the job stops and alerts instead of running with the old list
            from nflsim import live_avail as LA
            avail = LA.prepare(a.season, log)
        if a.grade_only:
            for m in grade_pending(a.season, log):
                alert(m)
            push(a.season, "Forward v2.1: grades (VPS)", log)
            pg(True)
            return 0
        week = a.week or FW.coming_week(a.season, pd.Timestamp.now(tz="UTC"))
        if week is None:
            log("no unplayed games left")
            pg(True)
            return 0
        if a.saturday and not J2.injuries_final(a.season, week, log):
            alert(f"v2.1 Saturday week {week} skipped: the injury file has no final statuses yet (Tuesday prediction stands)")
            pg(True)
            return 0
        from nflsim import live_avail as LA
        LA.ghost_check(a.season, week, log)
        if a.dry_run:
            log(f"dry run: week {week}")
            return 0
        env = dict(os.environ, FORWARD_OUT=str(FW.out_dir()))
        cmd = [py, "-m", "nflsim.pbp_stage3.forward_v21", "--season", str(a.season), "--week", str(week)]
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
        log(f"v2.1 run time {time.time() - t0:.0f} s")
        alert(f"v2.1 {'Saturday' if a.saturday else 'Tuesday'} sim OK\ninformation as of: {info_as_of}\n"
                 + ("" if mr is None else "may return (not in the sims): "
                    + (", ".join(mr["player"] + " (" + mr["team"] + ")") or "none") + "\n")
                 + "\n".join(lines))
        if not a.saturday:
            for m in grade_pending(a.season, log):
                alert(m)
        push(a.season, f"Forward v2.1: week {week} {'Saturday' if a.saturday else 'Tuesday'} predictions (VPS, frozen)", log)
        pg(True)
        return 0
    except Exception as e:  # noqa: BLE001 - every failure alerts
        alert(f"v2.1 job FAILED: {type(e).__name__}: {e}\n" + "\n".join(lines[-8:]))
        pg(False)
        print(f"FAILED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
