"""Share noise (stage3/share_noise.py): per-sim multipliers keep the mean shares and give about the Dirichlet spread."""
import numpy as np

from nflsim.pbp_stage3 import share_noise as SN


def _base():
    car = np.zeros((4, 14)); car[:, [0, 2, 3, 4]] = [0.1, 0.55, 0.25, 0.1]
    tgt = np.zeros((4, 14)); tgt[:, [2, 3, 6, 7, 8, 9, 11, 12]] = [0.1, 0.05, 0.25, 0.2, 0.13, 0.04, 0.15, 0.04]
    return car, tgt / tgt[0].sum()


def test_means_kept_and_spread():
    car, tgt = _base()
    conc = SN.concentration()
    c, t = SN.draw(car, tgt, 100000, np.random.default_rng(3), conc)
    assert c.shape == (100000, 4, 14) and t.shape == (100000, 4, 14)
    for U_, D_ in ((car, c), (tgt, t)):
        sh = D_[:, 0] / D_[:, 0].sum(1, keepdims=True)
        np.testing.assert_allclose(sh.mean(0), U_[0], atol=0.004)
        assert (D_[:, :, U_[0] == 0] == 0).all()                       # empty slots stay empty
    sh = c[:, 0] / c[:, 0].sum(1, keepdims=True)
    a = conc[(0, "RB1")]
    assert abs(sh[:, 2].std() / np.sqrt(0.55 * 0.45 / (a + 1)) - 1) < 0.15
    assert np.ptp(c[:, 0, 0]) == 0              # QB: no noise (only the constant mean correction)
