"""Weekly forward-test sim on the VPS (user kevin): Tuesday ~05:00 ET, after MNF and nflverse's overnight
update, done before the 08:00 early odds pull.

    python -m nflsim.forward_weekly              # cron: 0 10 * * 2  (10:00 UTC = 05:00 EST)
    python -m nflsim.forward_weekly --dry-run    # checks and the week it would run; no refresh, no sim

Steps: (1) skip and alert if less than MIN_FREE_GB of RAM is available; (2) data refresh in this clone
(python -m nflsim.refresh); (3) the memory check again; (4) the frozen forward run for the coming week
(python -m nflsim.pbp_engine.forward --week N, which refuses to run if the engine or config changed);
(5) Discord: the week, games, missing lines and the SHA-256 of each saved file (a timestamped record of
the predictions before kickoff); (6) if FORWARD_GIT_PUSH=1 in .env, commit and push the week's files
(needs a write deploy key). Failures alert on Discord and ping WEEKLY_HEALTHCHECK_URL/fail if it is set.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import time

import pandas as pd

from . import forward_odds as FO
from .ingest import ROOT

MIN_FREE_GB = 1.5
# the refresh peaks at 2.66 GiB on the VPS (2026-12-04), more than the ~2.4 GB free next to the app: it
# pushes the app into swap. Also require RAM + swap free to cover that peak with a margin (no OOM kill).
MIN_RAM_PLUS_SWAP_GB = 3.2
SEASON = 2026


def _meminfo(key: str) -> float | None:
    try:
        for line in open("/proc/meminfo"):
            if line.startswith(key + ":"):
                return int(line.split()[1]) / 2**20
    except OSError:
        return None
    return None


def mem_available_gb() -> float | None:
    return _meminfo("MemAvailable")


def check_memory(log, when: str) -> None:
    free, swap = _meminfo("MemAvailable"), _meminfo("SwapFree")
    if free is None:
        log(f"RAM available ({when}): unknown")
        return
    log(f"RAM available ({when}): {free:.2f} GB, swap free {swap or 0:.2f} GB")
    if free < MIN_FREE_GB:
        raise RuntimeError(f"skipped {when}: only {free:.2f} GB RAM available (< {MIN_FREE_GB})")
    if free + (swap or 0) < MIN_RAM_PLUS_SWAP_GB:
        raise RuntimeError(f"skipped {when}: RAM + swap free {free + (swap or 0):.2f} GB (< {MIN_RAM_PLUS_SWAP_GB})")


def coming_week(season: int, now: pd.Timestamp) -> int | None:
    s = FO.schedule(season)
    up = s[(s["kickoff_utc"] > now) & s["home_score"].isna()].sort_values("kickoff_utc")
    return int(up["week"].iloc[0]) if len(up) else None


def _run(cmd: list[str], log) -> None:
    t = time.time()
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    log(f"$ {' '.join(cmd[1:])}  ({time.time() - t:.0f} s, exit {p.returncode})")
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[1:])} failed (exit {p.returncode}): {(p.stderr or p.stdout)[-800:]}")
    return p.stdout


def _ping(ok: bool) -> None:
    url = FO._env("WEEKLY_HEALTHCHECK_URL")
    if url:
        FO._post(url.rstrip("/") + ("" if ok else "/fail"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nflsim.forward_weekly")
    ap.add_argument("--season", type=int, default=SEASON)
    ap.add_argument("--week", type=int, help="default: the week of the next unplayed game")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-refresh", action="store_true")
    a = ap.parse_args(argv)
    lines = []
    log = lambda s: (lines.append(s), print(s, flush=True))  # noqa: E731
    py = sys.executable
    try:
        check_memory(log, "before the refresh")
        if not a.dry_run and not a.no_refresh:
            _run([py, "-m", "nflsim.refresh"], log)
            check_memory(log, "after the refresh")
        week = a.week or coming_week(a.season, pd.Timestamp.now(tz="UTC"))
        if week is None:
            log("no unplayed games left")
            return 0
        s = FO.schedule(a.season)
        wk = s[(s["week"] == week) & s["home_score"].isna()]
        missing = wk[wk["spread_line"].isna() | wk["total_line"].isna()]["game_id"].tolist()
        log(f"week {week}: {len(wk)} unplayed games; missing lines: {missing or 'none'}")
        if a.dry_run:
            return 0
        _run([py, "-m", "nflsim.pbp_engine.forward", "--season", str(a.season), "--week", str(week)], log)
        d = ROOT / "forward_test" / str(a.season)
        files = [d / f"week{week:02d}_{k}.csv" for k in ("games", "props", "prop_pctl")]
        for f in files:
            h = hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if f.exists() else "missing"
            log(f"{f.name} sha256 {h}")
        if FO._env("FORWARD_GIT_PUSH") == "1":
            rel = [str(f.relative_to(ROOT)) for f in files if f.exists()]
            _run(["git", "add", *rel], log)
            _run(["git", "commit", "-q", "-m", f"Forward test: week {week} predictions (VPS, frozen engine)"], log)
            _run(["git", "push", "-q", "origin", "HEAD"], log)
        FO.alert("weekly sim OK\n" + "\n".join(lines))
        _ping(True)
        return 0
    except Exception as e:  # noqa: BLE001 - every failure alerts
        FO.alert(f"weekly sim FAILED: {type(e).__name__}: {e}\n" + "\n".join(lines[-8:]))
        _ping(False)
        print(f"FAILED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
