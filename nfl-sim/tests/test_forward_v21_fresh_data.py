"""Forward v2.1 Tuesday and Saturday modes from a fresh data copy (run before the freeze, as for v2).

Copies the code and configs to an empty folder, copies data/raw and the processed files the main (v1) pipeline
makes (everything except Stage 3's own stage3_* tables), leaves out data/cache, and runs one unplayed game of the
coming week (50 sims, not saved), each mode in its own fresh copy. Any file v2.1 needs but does not build itself
fails it. Saturday mode may find no listed slot player in that game ("no games to predict"); it must still run
cleanly. (The Saturday simulation path itself was checked on 2026-12-05 with a synthetic report: week 13 statuses
relabelled week 14 in a scratch copy, since nflverse had not published week 14.) Skipped when the season
has no unplayed games.

    pytest -m slow tests/test_forward_v21_fresh_data.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from test_forward_v2_fresh_data import REPO, _next_game


@pytest.fixture()            # one fresh copy per mode: Saturday must not rely on files a Tuesday run made
def fresh(tmp_path_factory):
    nxt = _next_game()
    if nxt is None:
        pytest.skip("no unplayed games this season")
    root = tmp_path_factory.mktemp("v21") / "nfl-sim"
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
    return root, env, nxt


@pytest.mark.slow
@pytest.mark.parametrize("saturday", [False, True], ids=["tuesday", "saturday"])
def test_v21_runs_from_fresh_data(fresh, saturday):
    root, env, (season, week, gid) = fresh
    r = subprocess.run([sys.executable, "-m", "nflsim.pbp_stage3.forward_v21", "--season", str(season), "--week", str(week),
                        "--games", gid, "--sims", "50", "--unfrozen", "--no-save"] + (["--saturday"] if saturday else []),
                       cwd=root, env=env, capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    assert gid in r.stdout or (saturday and "no games to predict" in r.stdout), r.stdout[-2000:]
