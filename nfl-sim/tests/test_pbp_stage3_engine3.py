"""Stage 3 engine hook: usage=None is bit-identical to v1; usage shares are respected."""
import numpy as np
import pytest

from nflsim.pbp_engine import engine as E
from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_stage3 import engine3 as E3

CUT = {"long": 20, "two_min": 60, "late_s": 900, "late_d": 19}


@pytest.fixture(scope="module")
def setup():
    from nflsim.pbp_stage3 import backtest as B
    _, games, R, _ = B.inputs()
    return E.Params(B.CFG), R[100]


def _usage(car, tgt):
    onm = np.ones((2, 14))
    return {"car": np.broadcast_to(car, (2, 4, 14)), "tgt": np.broadcast_to(tgt, (2, 4, 14)), "onm": onm, "cut": CUT}


@pytest.mark.slow
def test_usage_none_is_v1(setup):
    P, R = setup
    seeds = S.sim_seeds(5, 40)
    a = E.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], 40, 0), log_sample=0)
    b = E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], 40, 0), log_sample=0, usage=None)
    for f in ("score", "team", "player"):
        np.testing.assert_array_equal(getattr(a, f), getattr(b, f))


class _Checked(E3.Game3):
    """Game3 that asserts the drawn carrier / target is always in the on-field set."""
    misses = 0

    def personnel(self, i, X, is_pass):
        g, on = super().personnel(i, X, is_pass)
        t = self.touch[i]
        skill = t >= 2                                   # QB carriers aren't part of the on-field skill set
        _Checked.misses += int((~on[np.arange(len(i)), t] & skill).sum())
        return g, on


@pytest.mark.slow
def test_shares_respected(setup):
    P, R = setup
    car = np.zeros(14)
    car[E.SLOTS.index("RB1")], car[E.SLOTS.index("RB2")] = 0.75, 0.25        # QB1 share 0: no designed QB runs
    tgt = np.zeros(14)
    tgt[E.SLOTS.index("TE1")], tgt[E.SLOTS.index("WR3")] = 0.6, 0.4
    n = 300
    g = _Checked(P, n, seeds=S.sim_seeds(9, n), ratings=np.repeat(R[None], n, 0), log_sample=0, usage=_usage(car, tgt))
    g.usage_rec = []
    r = g.run()
    assert _Checked.misses == 0
    rec = r.usage
    runs, tg = rec[rec[:, 0] == 1, 2], rec[rec[:, 0] == 2, 2]
    assert set(np.unique(runs)) == {E.SLOTS.index("RB1"), E.SLOTS.index("RB2")}
    assert abs((runs == E.SLOTS.index("RB1")).mean() - 0.75) < 0.02
    assert set(np.unique(tg)) == {E.SLOTS.index("TE1"), E.SLOTS.index("WR3")}
    assert abs((tg == E.SLOTS.index("TE1")).mean() - 0.6) < 0.02
    # recorded player stats follow: TE1 + WR3 hold every target
    PS = E.PS
    tot = r.player[:, :, :, PS["targets"]].sum()
    assert r.player[:, :, [E.SLOTS.index("TE1"), E.SLOTS.index("WR3")], PS["targets"]].sum() == tot


def _shares():
    car = np.zeros(14); car[[0, 2, 3]] = [0.1, 0.6, 0.3]
    tgt = np.zeros(14); tgt[[2, 3, 6, 7, 8, 11]] = [0.1, 0.05, 0.3, 0.25, 0.15, 0.15]
    return car, tgt


@pytest.mark.slow
def test_exit_never_is_identical(setup):
    """Availability hook: exit = inf everywhere gives the same games as no exit key."""
    P, R = setup
    n = 60
    seeds = S.sim_seeds(11, n)
    car, tgt = _shares()
    a = E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0, usage=_usage(car, tgt))
    u = _usage(car, tgt) | {"exit": np.full((n, 2, 14), np.inf)}
    b = E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0, usage=u)
    for f in ("score", "team", "player"):
        np.testing.assert_array_equal(getattr(a, f), getattr(b, f))


@pytest.mark.slow
def test_exit_zeroes_player_after_exit(setup):
    """RB1 inactive (exit 0) in every sim: no carries, targets or snaps; WR1 out after 10 team plays: at most
    the touches of those plays; the shares move to teammates."""
    from nflsim.pbp_engine.engine import PS
    P, R = setup
    n = 80
    seeds = S.sim_seeds(12, n)
    car, tgt = _shares()
    ex = np.full((n, 2, 14), np.inf)
    ex[:, :, 2] = 0.0
    ex[:, :, 6] = 10.0
    base = E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0, usage=_usage(car, tgt))
    r = E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0,
                    usage=_usage(car, tgt) | {"exit": ex})
    for side in (0, 1):
        assert r.player[:, side, 2, PS["rush_att"]].sum() == 0 and r.player[:, side, 2, PS["targets"]].sum() == 0
        assert r.player[:, side, 6, PS["targets"]].max() <= 10
        assert r.player[:, side, 3, PS["rush_att"]].mean() > 1.5 * base.player[:, side, 3, PS["rush_att"]].mean()


@pytest.mark.slow
def test_replacement_goes_to_depth_and_keeps_qb_share(setup):
    """RB1 inactive with replace 1 to RB3: RB3 takes his carries, RB2 keeps about its own, the QB's carries
    don't scale up (QB share held fixed); with replace 0 (proportional, QB fixed) RB3 stays at 0."""
    from nflsim.pbp_engine.engine import PS
    P, R = setup
    n = 120
    seeds = S.sim_seeds(13, n)
    car, tgt = _shares()
    ex = np.full((n, 2, 14), np.inf)
    ex[:, :, 2] = 0.0
    M1 = np.zeros((14, 14)); M1[2, 4] = 1.0
    run = lambda M: E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0,
                                usage=_usage(car, tgt) | {"exit": ex, "repl": M})
    base = E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0, usage=_usage(car, tgt))
    r1, r0 = run(M1), run(np.zeros((14, 14)))
    ra = lambda r, k: r.player[:, :, k, PS["rush_att"]].sum(1).mean()
    assert ra(r1, 2) == 0 and ra(r0, 2) == 0
    assert ra(r0, 4) == 0 and ra(r1, 4) > 0.8 * ra(base, 2)
    assert abs(ra(r1, 3) - ra(base, 3)) < 0.25 * ra(base, 3)
    assert ra(r0, 0) < 1.3 * ra(base, 0) and ra(r1, 0) < 1.3 * ra(base, 0)


@pytest.mark.slow
def test_pass_mix_zero_is_identical_and_shift_moves_dropbacks(setup):
    """pm_k = 1 with zero shifts gives the same games; a +1 logit shift for the home team raises its dropbacks."""
    from nflsim.pbp_engine.engine import TS
    P, R = setup
    n = 80
    seeds = S.sim_seeds(14, n)
    car, tgt = _shares()
    sim = lambda u: E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0, usage=u)
    a = sim(_usage(car, tgt))
    b = sim(_usage(car, tgt) | {"pm_k": 1.0, "pm_shift": np.zeros((n, 2))})
    for f in ("score", "team", "player"):
        np.testing.assert_array_equal(getattr(a, f), getattr(b, f))
    sh = np.zeros((n, 2)); sh[:, 0] = 1.0
    c = sim(_usage(car, tgt) | {"pm_shift": sh})
    db = lambda r, s: r.team[:, s, TS["dropbacks"]].mean() / r.team[:, s, TS["plays"]].mean()
    assert db(c, 0) > db(a, 0) + 0.05


@pytest.mark.slow
def test_throwaway_shift_zero_is_identical_and_negative_shift_cuts_throwaways(setup):
    """v2.3 step 2 (C2): ta = 0 / None leaves the games unchanged; a negative shift lowers throwaways per dropback."""
    from nflsim.pbp_engine.engine import TS
    P, R = setup
    n = 80
    seeds = S.sim_seeds(15, n)
    car, tgt = _shares()
    sim = lambda u: E3.simulate(seeds=seeds, params=P, ratings=np.repeat(R[None], n, 0), log_sample=0, usage=u)
    a = sim(_usage(car, tgt))
    b = sim(_usage(car, tgt) | {"ta": 0.0})
    for f in ("score", "team", "player"):
        np.testing.assert_array_equal(getattr(a, f), getattr(b, f))
    c = sim(_usage(car, tgt) | {"ta": -1.0})
    rate = lambda r: r.team[..., TS["throwaways"]].sum() / r.team[..., TS["dropbacks"]].sum()
    assert rate(c) < 0.6 * rate(a)
