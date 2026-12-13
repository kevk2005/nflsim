import numpy as np
import pandas as pd

from nflsim.players import KNEEL, PASS, PASS_NT, RUN, SACK, SCRAM
from nflsim.qb_rush import QBRush, adjust_plays


def _plays(n=20000, seed=0):
    r = np.random.default_rng(seed)
    sk = r.choice([PASS, PASS_NT, SACK, RUN, SCRAM, KNEEL], n, p=[.5, .05, .04, .35, .04, .02]).astype(np.int8)
    sy = np.where(sk == SCRAM, r.integers(-2, 15, n), np.where(sk == PASS, r.integers(0, 20, n), 0)).astype(float)
    sc = ((sk == PASS) & (sy > 0)).astype(np.int8)
    si = ((sk == PASS) & (sy == 0) & (r.random(n) < .05)).astype(np.int8)
    std = np.zeros(n, np.int8)
    return sk, sy, sc, si, std


def test_ratio_one_is_noop():
    a = _plays()
    b = [x.copy() for x in a]
    adjust_plays(*b, np.ones(len(a[0]), bool), 1.0, np.random.default_rng(1))
    assert all(np.array_equal(x, y) for x, y in zip(a, b))


def test_drop_and_add_hit_target_share():
    for m in (0.4, 1.8):
        sk, sy, sc, si, std = _plays()
        db = (sk == SCRAM) | (sk == PASS) | (sk == PASS_NT)
        s0 = (sk == SCRAM).sum() / db.sum()
        n_run, n_kneel, n_sack = (sk == RUN).sum(), (sk == KNEEL).sum(), (sk == SACK).sum()
        adjust_plays(sk, sy, sc, si, std, np.ones(len(sk), bool), m, np.random.default_rng(2))
        db2 = (sk == SCRAM) | (sk == PASS) | (sk == PASS_NT)
        assert db2.sum() == db.sum()                       # dropbacks preserved
        assert (sk == RUN).sum() == n_run and (sk == KNEEL).sum() == n_kneel and (sk == SACK).sum() == n_sack
        assert abs((sk == SCRAM).sum() / db2.sum() - s0 * m) < 0.01
        assert not np.any((sk == SCRAM) & (sc == 1))      # scrambles are never completions
        assert not np.any((sk == PASS) & (sc == 1) & (sy <= 0))


def test_only_on_field_plays_change():
    sk, sy, sc, si, std = _plays()
    on = np.zeros(len(sk), bool)
    on[: len(sk) // 2] = True
    before = sk.copy()
    adjust_plays(sk, sy, sc, si, std, on, 0.3, np.random.default_rng(3))
    assert np.array_equal(sk[~on], before[~on])


def test_rate_walk_forward_and_shrunk():
    t = pd.DataFrame({"qb_id": ["a"] * 3 + ["b"] * 3, "game_id": list("123456"), "team": "X",
                      "season": [2024, 2025, 2025] * 2, "day": pd.to_datetime(["2024-10-01", "2025-10-01", "2025-11-01"] * 2),
                      "dropbacks": [40] * 6, "scrambles": [8, 8, 30, 0, 0, 0],
                      **{f"sb{i}": 0 for i in range(6)}})
    r = QBRush(t)
    lg = r.league(2025)                                   # 2024 games only: 8 / 80
    assert abs(lg - 0.1) < 1e-12
    ra = r.rate("a", pd.Timestamp("2025-10-15"), 2025)    # uses 2024-10-01 and 2025-10-01, not 2025-11-01
    assert lg < ra < 0.2                                  # his 0.2 shrunk toward 0.1; the later 30-of-40 game unused
    assert r.rate("b", pd.Timestamp("2025-12-01"), 2025) < lg
    assert r.rate("zzz", pd.Timestamp("2025-12-01"), 2025) == lg
