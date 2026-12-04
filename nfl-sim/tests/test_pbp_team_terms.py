"""Stage 2 team strength in the engine: zero ratings = Stage 1 exactly; ratings move results the right way."""
from __future__ import annotations

import datetime as dt

import numpy as np
import pytest

from nflsim.pbp_engine.engine import CONFIG, Params, simulate
from nflsim.pbp_engine.team_terms import tilt

pytestmark = pytest.mark.skipif(not CONFIG.exists(), reason="run python -m nflsim.pbp_engine.fit first")


@pytest.fixture(scope="module")
def P():
    return Params()


def test_zero_ratings_identical_to_stage1(P):
    a = simulate(400, seed=21, params=P, log_sample=3)
    b = simulate(400, seed=21, params=P, log_sample=3, ratings=np.zeros((2, 8)))
    assert np.array_equal(a.score, b.score)
    assert np.array_equal(a.team, b.team) and np.array_equal(a.player, b.player)
    assert a.logs == b.logs


def test_tilt_zero_shift_is_exact():
    u = np.random.default_rng(1).uniform(size=1000)
    assert np.array_equal(tilt(u, np.zeros(1000)), u)
    up = tilt(u, np.full(1000, 0.3))
    assert (up >= u).all() and (up > u).mean() > 0.99


def test_better_offense_scores_more(P):
    base = np.zeros((2, 5))
    good = base.copy()
    good[0, 0] = good[0, 2] = 0.10          # home offense +0.10 EPA/play pass and run
    a = simulate(1500, seed=3, params=P, ratings=base + 1e-12)
    b = simulate(1500, seed=3, params=P, ratings=good)
    assert b.score[:, 0].mean() > a.score[:, 0].mean() + 3
    assert abs(b.score[:, 1].mean() - a.score[:, 1].mean()) < 1.5


def test_ratings_replay_from_seed(P):
    R = np.array([[0.05, -0.02, 0.01, 0.0, 1], [-0.03, 0.04, -0.02, 0.01, 0]])
    a = simulate(200, seed=9, params=P, ratings=R)
    one = simulate(seeds=a.seeds[[17]], params=P, ratings=R, log_sample=1)
    assert np.array_equal(one.score[0], a.score[17])


def test_per_sim_ratings_match_single_matchup(P):
    """A batch with one matchup per sim gives each sim the same result as simulating that matchup alone."""
    R1 = np.array([[0.06, -0.03, 0.02, 0.01, 1, 0.2, 0.3, -0.2], [-0.04, 0.05, -0.01, 0.02, 0, -0.1, 0.0, 0.3]])
    R2 = np.array([[-0.05, 0.02, 0.0, -0.02, 1, 0.0, -0.4, 0.1], [0.08, -0.02, 0.03, 0.0, 0, 0.3, 0.1, -0.3]])
    seeds = simulate(6, seed=33, params=P).seeds
    mixed = simulate(seeds=seeds, params=P, ratings=np.stack([R1, R2, R1, R2, R1, R2]))
    a = simulate(seeds=seeds[0::2], params=P, ratings=R1)
    b = simulate(seeds=seeds[1::2], params=P, ratings=R2)
    assert np.array_equal(mixed.score[0::2], a.score) and np.array_equal(mixed.score[1::2], b.score)
    assert np.array_equal(mixed.team[1::2], b.team)


def test_team_terms_fit_window_excludes_holdout():
    """[team_terms] in every config is fitted on 2019-2024 plays only (user decision 2026-12-03)."""
    import tomllib

    from nflsim.pbp_engine import team_fit as TF
    from nflsim.pbp_engine.fit import CONFIG
    from nflsim.pbp_engine.stage2 import HOLDOUT_CFG
    assert max(TF.TERM_SEASONS) <= 2024 and TF.DATA_BEFORE <= dt.date(2025, 3, 1)
    for p in (CONFIG, HOLDOUT_CFG[2025], HOLDOUT_CFG[2026]):
        t = tomllib.load(open(p, "rb"))["team_terms"]
        assert t["fit_window"] == [2019, 2024], p
        for name, seasons in t["seasons_used"].items():
            assert seasons and min(seasons) >= 2019 and max(seasons) <= 2024, (p, name)


def test_tilt_stretch_keeps_median_and_widens_tails():
    u = np.array([0.5, 0.1, 0.9, 0.01])
    out = tilt(u, np.zeros(4), np.full(4, 0.5))
    assert out[0] == 0.5
    assert out[1] < 0.1 and out[2] > 0.9 and out[3] < 0.01
    assert np.array_equal(tilt(u, np.zeros(4), np.zeros(4)), u)


def test_late_fg_features_states_and_windows():
    from nflsim.pbp_engine.team_terms import LATE_FG, late_fg_features
    # (qtr, clock, sd, yl) -> expected active feature (or None)
    cases = [((4, 90, -3, 30), "fg_ties_or_leads_2min"), ((4, 90, 0, 30), "fg_ties_or_leads_2min"),
             ((4, 90, -4, 30), "fg_still_behind_2min"), ((4, 90, 2, 30), "fg_extends_lead_2min"),
             ((4, 200, -1, 30), "fg_ties_or_leads_5min"), ((4, 400, -1, 30), None),   # before 5:00
             ((3, 90, -1, 30), None), ((4, 90, -1, 45), None), ((4, 90, -9, 30), None), ((4, 90, 4, 30), None)]
    for (q, c, sd, yl), want in cases:
        f = late_fg_features([q], [c], [sd], [yl])[0]
        assert f.sum() == (0 if want is None else 1), (q, c, sd, yl)
        if want is not None:
            assert LATE_FG[int(f.argmax())] == want
