"""Stage 2 team ratings: walk-forward (no game on or after a game's date reaches its rating) and QB flags."""
from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

from nflsim.pbp_engine import team_ratings as T

pytestmark = pytest.mark.skipif(not (T.RAW / "pbp" / "2024.parquet").exists(), reason="needs nflverse play-by-play")

CUT = dt.date(2025, 11, 2)       # a Sunday in the 2025 holdout
COLS = ["off_pass", "def_pass", "off_run", "def_run"]


@pytest.fixture(scope="module")
def params():
    return {"pass": T.SideParams(K_off=150, K_def=450, halflife=14, season_carry=0.45, garbage_w=1.0, backup_w=0.75),
            "run": T.SideParams(K_off=200, K_def=450, halflife=14, season_carry=0.3, garbage_w=1.0)}


@pytest.fixture(scope="module")
def tables(params):
    end = dt.date(2026, 3, 1)
    full = T.build_table(params, before=end, schedule_through=end)
    cut = T.build_table(params, before=CUT, schedule_through=end)
    return full, cut


def test_ratings_before_cut_ignore_later_games(tables):
    """Ratings for games before CUT are identical whether or not later games are in the data."""
    full, cut = tables
    k = ["game_id", "team"]
    a = full.filter(pl.col("gameday") < CUT).sort(k)
    b = cut.filter(pl.col("gameday") < CUT).sort(k)
    assert a.height == b.height > 4000
    assert (a["game_id"] == b["game_id"]).all() and (a["team"] == b["team"]).all()
    for c in COLS:
        assert np.allclose(a[c].to_numpy(), b[c].to_numpy(), atol=1e-12, rtol=0), c


def test_games_after_cut_use_only_data_before_cut(tables):
    """In the truncated build, games on/after CUT get ratings from data before CUT only, and they
    differ from the full build (so the test can tell the two apart)."""
    full, cut = tables
    after = cut.filter(pl.col("gameday") >= CUT)
    assert after.height > 0 and (~after["played"]).all()
    assert (after["asof_last_game"].drop_nulls() < CUT).all()
    k = ["game_id", "team"]
    a = full.filter(pl.col("gameday") >= CUT).sort(k)
    b = after.sort(k)
    assert not np.allclose(a["off_pass"].to_numpy(), b["off_pass"].to_numpy())


def test_every_rating_predates_its_game(tables):
    full, _ = tables
    x = full.filter(pl.col("asof_last_game").is_not_null())
    assert (x["asof_last_game"] < x["gameday"]).all()


def test_changing_a_games_result_leaves_its_own_rating_alone(params):
    """Perturb every play of one game: that game's pregame ratings (and earlier games') don't move."""
    tg = T.load_team_games(dt.date(2026, 3, 1))
    gid = tg.filter(pl.col("season") == 2025).sort("gdate")["game_id"][300]
    bump = tg.with_columns([pl.when(pl.col("game_id") == gid).then(pl.col(c) + 50.0).otherwise(pl.col(c)).alias(c)
                            for c in ("db_s0", "run_s0")])
    gday = tg.filter(pl.col("game_id") == gid)["gdate"][0]
    p0, p1 = T._Prep(tg), T._Prep(bump)
    for side in ("pass", "run"):
        o0, d0, *_ = T.ratings(p0, side, params[side])
        o1, d1, *_ = T.ratings(p1, side, params[side])
        upto = (p0.tg["gdate"] <= gday).to_numpy()
        assert np.array_equal(o0[upto], o1[upto]) and np.array_equal(d0[upto], d1[upto])
        assert not np.array_equal(o0, o1)   # later games do see it


def test_qb_flags_use_earlier_games_only():
    g = pl.DataFrame({
        "posteam": ["A"] * 7,
        "gdate": [dt.date(2025, 9, 7) + dt.timedelta(days=7 * i) for i in range(7)],
        "game_id": [f"g{i}" for i in range(7)],
        "starter": ["Q1", "Q1", "Q1", "Q2", "Q2", "Q2", "Q2"],
    })
    f = T.add_qb_flags(g)
    assert f["regular_qb"].to_list() == [None, "Q1", "Q1", "Q1", "Q1", "Q1", "Q2"]
    assert f["qb_change"].to_list() == [False, False, False, True, True, True, False]
