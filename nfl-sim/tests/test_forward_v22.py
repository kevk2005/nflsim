"""forward_v22: the two v2.2 pieces reach the engine (shared game factor on both offenses, catch-up settings)."""
import tomllib
from types import SimpleNamespace

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_stage3 import forward_v22 as F


def _inp(gs=0.053, seed=5):
    inp = F.Inputs.__new__(F.Inputs)
    inp.gs, inp.seed, inp.cu = gs, seed, {"s_per": 20.0}
    inp.block = lambda games, gi, sims, inactive=None: {"cu": inp.cu}
    return inp


def test_config_values_are_the_tested_ones():
    cfg = tomllib.loads(F.S3.read_text())
    assert cfg["shared_game_factor"]["sd_live"] == 0.053
    assert {k: v for k, v in cfg["catch_up"].items() if k != "fit_date"} == {"s_per": 20.0, "lead_run": 0.5, "go_t9": 0.7, "tr_cmp": 0.10}
    assert F.CONFIG.name == "pbp_engine_v22.toml" and F.MODEL == "v2.2"


def test_game_factor_fixed_per_game_and_sd():
    inp = _inp()
    a, b = inp.game_factor("2026_14_MIN_NE", 4000), inp.game_factor("2026_14_MIN_NE", 4000)
    assert np.array_equal(a, b)                                   # common random numbers across anchor iterations
    assert not np.array_equal(a, inp.game_factor("2026_14_DAL_SEA", 4000))
    assert abs(a.std() - 0.053) < 0.003


def test_run_adds_same_draw_to_both_offenses(monkeypatch):
    seen = {}

    def fake(seeds, params, ratings, playoff, log_sample, usage):
        seen["R"], seen["u"] = ratings, usage
        n = len(seeds)
        return SimpleNamespace(score=np.zeros((n, 2)), team=np.zeros((n, 2, 1)), player=np.zeros((n, 2, 1, 1)))
    monkeypatch.setattr(F.E3, "simulate", fake)
    games = pl.DataFrame({"game_id": ["2026_14_MIN_NE"]})
    R = np.zeros((1, 2, len(S.RCOLS)))
    inp = _inp()
    F.run(None, R, games, inp, 200, 1, np.array([False]))
    io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
    z = inp.game_factor("2026_14_MIN_NE", 200)
    for side in (0, 1):
        assert np.allclose(seen["R"][:, side, io], z) and np.allclose(seen["R"][:, side, ir], z)
    others = [c for c in range(len(S.RCOLS)) if c not in (io, ir)]
    assert np.allclose(seen["R"][:, :, others], 0.0)
    assert seen["u"]["cu"] == {"s_per": 20.0}
