"""Model fixes (src/nflsim/fixes.py): off = the original model; the app's no-vig edge."""
import numpy as np
import pandas as pd
import pytest

from nflsim import app_support as A
from nflsim.fixes import Fixes, adjust_scrambles, load_fixes
from nflsim.players import PASS, PASS_NT, SACK, SCRAM


def test_fixes_parse_and_config(tmp_path):
    assert not Fixes().any() and Fixes().tag() == "none"
    f = Fixes.parse("shrink+qb_rush")
    assert f.shrink and f.qb_rush and not f.pass_volume
    with pytest.raises(ValueError):
        Fixes.parse("blend")
    p = tmp_path / "fx.toml"
    p.write_text("[fixes]\nshrink = true\n")
    assert load_fixes(p) == Fixes(shrink=True)
    assert load_fixes(tmp_path / "missing.toml") == Fixes()


def test_shipped_config_is_all_off():
    assert load_fixes() == Fixes()


def test_adjust_scrambles_directions():
    rng = np.random.default_rng(0)
    n = 20000
    sk = rng.choice([PASS, PASS_NT, SACK, SCRAM], n, p=[.6, .1, .2, .1])
    sy = np.where(sk == SCRAM, 6, 0).astype(float)
    sc = np.where(sk == PASS, rng.integers(0, 2, n), 0)
    std = np.zeros(n, int)
    starter = np.ones(n, bool)
    k0 = (sk == SCRAM).sum()
    lo, _, _ = adjust_scrambles(sk, sy, sc, std, starter, 0.5, np.random.default_rng(1), PASS, PASS_NT, SACK, SCRAM)
    hi, hy, _ = adjust_scrambles(sk, sy, sc, std, starter, 1.5, np.random.default_rng(1), PASS, PASS_NT, SACK, SCRAM)
    assert abs((lo == SCRAM).sum() / k0 - 0.5) < 0.05
    assert abs((hi == SCRAM).sum() / k0 - 1.5) < 0.05
    assert (hy[hi == SCRAM] == 6).all()
    assert len(lo) == n                      # plays are converted, never added or dropped


def test_no_vig_pairs_two_sided_only():
    d = pd.DataFrame({
        "book": ["b1"] * 5, "market_key": ["player_receptions"] * 2 + ["spreads"] * 2 + ["player_anytime_td"],
        "player_id": ["p1", "p1", None, None, "p2"], "point": [3.5, 3.5, -2.5, 2.5, np.nan],
        "side": ["Over", "Under", "KC", "LA", "Yes"], "price": [-120, 100, -110, -110, 150]})
    d["dec"] = A.O.american_to_decimal(d["price"].to_numpy(float))
    nv = A.no_vig_probs(d)
    i_o, i_u = 1 / d["dec"].iloc[0], 1 / d["dec"].iloc[1]
    assert nv[0] == pytest.approx(i_o / (i_o + i_u)) and nv[0] + nv[1] == pytest.approx(1)
    assert nv[2] == pytest.approx(0.5) and nv[3] == pytest.approx(0.5)
    assert np.isnan(nv[4])                   # one-sided: no no-vig price
