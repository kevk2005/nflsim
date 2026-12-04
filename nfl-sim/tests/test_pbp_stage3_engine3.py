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
