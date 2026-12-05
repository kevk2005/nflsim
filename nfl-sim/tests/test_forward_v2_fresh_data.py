"""Forward v2 Tuesday mode from a fresh data copy (user 2026-12-05): run before every freeze.

The first server run of pbp-forward-v2 failed because Tuesday mode read data/processed/stage3_roles.parquet, which
only existed on the PC from earlier work. This test copies the code and configs to an empty folder, copies
data/raw and the processed files the main (v1) pipeline makes (everything except Stage 3's own stage3_* tables),
leaves out data/cache, and runs one unplayed game of the coming week in Tuesday mode (50 sims, not saved). Any
file v2 needs but does not build itself fails it. Skipped when the season has no unplayed games.

    pytest -m slow tests/test_forward_v2_fresh_data.py
"""
from __future__ import annotations

import datetime as dt
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[1]


def _next_game() -> tuple[int, int, str] | None:
    sch = sorted((REPO / "data" / "raw" / "schedules").glob("20*.parquet"))[-1]
    s = pd.read_parquet(sch)
    s = s[s["home_score"].isna() & (pd.to_datetime(s["gameday"]).dt.date >= dt.date.today())
          & s["game_type"].isin(["REG", "WC", "DIV", "CON", "SB"])].sort_values(["gameday", "game_id"])
    if not len(s):
        return None
    r = s.iloc[0]
    return int(r["season"]), int(r["week"]), str(r["game_id"])


@pytest.mark.slow
def test_tuesday_mode_runs_from_fresh_data(tmp_path):
    nxt = _next_game()
    if nxt is None:
        pytest.skip("no unplayed games this season")
    season, week, gid = nxt
    root = tmp_path / "nfl-sim"
    shutil.copytree(REPO / "src", root / "src", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    shutil.copytree(REPO / "config", root / "config")
    shutil.copytree(REPO / "data" / "raw", root / "data" / "raw")
    (root / "data" / "processed").mkdir(parents=True)
    for f in (REPO / "data" / "processed").iterdir():
        if f.is_file() and not f.name.startswith("stage3_"):
            shutil.copy2(f, root / "data" / "processed" / f.name)
    env = dict(os.environ, PYTHONPATH=str(root / "src"), DISCORD_WEBHOOK_URL="", PYTHONDONTWRITEBYTECODE="1")
    where = subprocess.run([sys.executable, "-c", "import nflsim.pbp_engine.data as D; print(D.ROOT)"],
                           cwd=root, env=env, capture_output=True, text=True)
    assert Path(where.stdout.strip()).resolve() == root.resolve(), f"code not loaded from the copy: {where.stdout}{where.stderr}"
    r = subprocess.run([sys.executable, "-m", "nflsim.pbp_stage3.forward_v2", "--season", str(season), "--week", str(week),
                        "--games", gid, "--sims", "50", "--unfrozen", "--no-save"],
                       cwd=root, env=env, capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    assert gid in r.stdout
