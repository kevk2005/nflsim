"""Rating engine: hand-calculated examples, no-leak checks, option-B redraw."""
import numpy as np
import pandas as pd
import pytest

from nflsim.ratings import Ratings
from nflsim.ratings.engine import RatingConfig, run, shrink, trust


def test_trust_hand_example():
    # spec example: 140 attempts, K = 400 -> 140 / 540 = 25.9% trust
    assert trust(140, 400) == pytest.approx(0.259259, abs=1e-6)
    # +5% over expected on 140 attempts, prior 0 -> 0.05 * 0.2593 = 0.012963
    assert shrink(0.05, 140, 0.0, 400) == pytest.approx(0.012963, abs=1e-6)


def test_run_shrinkage_and_targets():
    cfg = RatingConfig(K=400)
    r = run([140], [7.0], [30.0], ["A"], [0.0], cfg, prior=-0.02)
    assert r["est"][0] == pytest.approx(-0.02)                 # before any game: the prior
    assert r["est"][1] == pytest.approx((7.0 + 400 * -0.02) / 540)  # (sum s + K prior)/(n + K)


def test_recency_by_games_played():
    # half-life 1 game: the older game counts 0.5
    cfg = RatingConfig(K=10, halflife=1.0)
    r = run([10, 10], [1.0, 3.0], [2, 2], ["A", "A"], [0, 0], cfg, prior=0.0)
    assert r["est"][2] == pytest.approx((0.5 * 1 + 3) / (0.5 * 10 + 10 + 10))


def test_team_change_carry():
    cfg = RatingConfig(K=10, team_carry=0.5)
    r = run([10, 10], [1.0, 3.0], [2, 2], ["A", "B"], [0, 0], cfg, prior=0.0)
    # same-team context after game 2 (team B): the team-A game carries 0.5
    assert r["est"][2] == pytest.approx((0.5 * 1 + 3) / (0.5 * 10 + 10 + 10))
    # moving to a new team: every past game carries 0.5
    assert r["est_new"][2] == pytest.approx((0.5 * 1 + 0.5 * 3) / (5 + 5 + 10))


def test_age_shift_moves_old_games_to_target_age():
    cfg = RatingConfig(K=0.0, age=True)
    # one game played when the curve was 0.00; target age's curve value is -0.01
    r = run([100], [5.0], [20], ["A"], [0.0], cfg, prior=0.0, target_age_c=[0.0, -0.01])
    assert r["est"][1] == pytest.approx(0.05 - 0.01)


@pytest.mark.parametrize("mode", ["symmetric", "decline"])
def test_change_detection_direction(mode):
    cfg = RatingConfig(K=1.0, change=mode, change_window=2, change_z=1.0, change_strength=1.0)
    n = [30] * 6
    good, bad = 0.10 * 30, -0.10 * 30
    up = run(n, [bad] * 4 + [good] * 2, [7] * 6, ["A"] * 6, [0] * 6, cfg, 0.0)
    down = run(n, [good] * 4 + [bad] * 2, [7] * 6, ["A"] * 6, [0] * 6, cfg, 0.0)
    plain = RatingConfig(K=1.0)
    up0 = run(n, [bad] * 4 + [good] * 2, [7] * 6, ["A"] * 6, [0] * 6, plain, 0.0)
    down0 = run(n, [good] * 4 + [bad] * 2, [7] * 6, ["A"] * 6, [0] * 6, plain, 0.0)
    assert down["est"][6] < down0["est"][6]                      # declines are always followed
    if mode == "symmetric":
        assert up["est"][6] > up0["est"][6]                      # ... and improvements too
    else:
        assert up["est"][6] == pytest.approx(up0["est"][6])


def test_no_future_leak_in_engine():
    rng = np.random.default_rng(0)
    G = 30
    n = rng.integers(10, 40, G).astype(float)
    s = rng.normal(0, 3, G)
    v = n * .22
    team = np.array(["A"] * 15 + ["B"] * 15)
    ac = np.linspace(0, -0.01, G)
    cfg = RatingConfig(K=100, halflife=17, change="symmetric", age=True, team_carry=0.7)
    r1 = run(n, s, v, team, ac, cfg, -0.02)
    s2 = s.copy()
    s2[20:] += 50                                               # change the future
    r2 = run(n, s2, v, team, ac, cfg, -0.02)
    np.testing.assert_allclose(r1["est"][:21], r2["est"][:21])  # ratings before game 20 unchanged


def test_qb_table_rows_use_only_earlier_games():
    from nflsim.ratings.qb_accuracy import lookup_table, rate_all
    g = pd.DataFrame({"player_id": ["q"] * 4, "game_id": list("abcd"),
                      "gameday": pd.to_datetime(["2024-09-08", "2024-09-15", "2024-09-22", "2024-09-29"]),
                      "team": ["X"] * 4, "n": [30.0] * 4, "s": [1.0, 2.0, 3.0, 4.0], "v": [6.0] * 4,
                      "age": [25.0] * 4, "group": ["r1"] * 4})
    t1 = lookup_table(rate_all(g, RatingConfig(K=100), {"r1": 0.0}), 1.0)
    g2 = g.copy()
    g2.loc[3, "s"] = 99.0
    t2 = lookup_table(rate_all(g2, RatingConfig(K=100), {"r1": 0.0}), 1.0)
    early = t1["after"] < pd.Timestamp("2024-09-29")
    np.testing.assert_allclose(t1.loc[early, "est"], t2.loc[early, "est"])
    assert (t1["after"].iloc[0] == pd.Timestamp("2024-09-08"))   # valid only after the game


def test_redraw_completions_neutral_and_direction():
    from nflsim.players import PASS, RUN, Templates, redraw_completions
    n = 20000
    rng = np.random.default_rng(1)
    cp = np.full(n, 0.6)
    comp = (rng.random(n) < cp).astype(np.int8)
    kind = np.full(n, PASS, np.int8)
    kind[:100] = RUN
    intc = np.zeros(n, np.int8)
    td = np.zeros(n, np.int8)
    td[100:200] = 1
    air = np.full(n, 8.0)
    yards = np.where(comp == 1, 12.0, 0.0)
    plays = pd.DataFrame({"drive_uid": np.zeros(n, int), "kind": kind, "yards": yards, "complete": comp,
                          "intercept": intc, "td": td})
    tm = Templates(plays, 1)
    tm.attach_extras(pd.DataFrame({"cp": cp, "air_yards": air, "yac": np.full(n, 4.0)}))
    c0, y0 = comp.copy(), yards.copy()
    redraw_completions(kind, y0, c0, intc, td, cp, air, np.zeros(n), tm, rng)
    assert (c0 == comp).all() and (y0 == yards).all()          # shift 0 = no change
    for sh, target in ((0.5, 1 / (1 + np.exp(-(np.log(1.5) + 0.5)))), (-0.5, 1 / (1 + np.exp(-(np.log(1.5) - 0.5))))):
        c1, y1 = comp.copy(), yards.copy()
        redraw_completions(kind, y1, c1, intc, td, cp, air, np.full(n, sh), tm, np.random.default_rng(2))
        free = (kind == PASS) & (td == 0)
        assert c1[free].mean() == pytest.approx(target, abs=0.015)
        assert (c1[~free] == comp[~free]).all()                # runs and TD plays untouched
        assert (y1[(c1 == 0)] == 0).all()


def test_ratings_switches():
    assert Ratings.parse("qb_accuracy").qb_accuracy
    assert not Ratings.parse("none").any()
    with pytest.raises(ValueError):
        Ratings.parse("bogus")


def test_shipped_config_all_off():
    from nflsim.ratings import load_ratings, settings
    settings.cache_clear()
    assert not load_ratings().any()
