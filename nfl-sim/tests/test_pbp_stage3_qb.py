"""Stage 3 QB ratings: walk-forward (a rating as of a date uses earlier games only) and the gap model."""
import datetime as dt
import tomllib

import numpy as np
import polars as pl
import pytest

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_stage3 import qb_ratings as Q

CUT = dt.date(2022, 11, 1)


@pytest.fixture(scope="module")
def preps():
    cfg = tomllib.load(open(Q.TR.RAW.parents[1] / "config" / "holdout" / "pbp_engine_2025.toml", "rb"))
    pp = S._side_params(cfg)["pass"]
    full_ctx = Q.team_context(pp)
    cut_ctx = Q.team_context(pp, before=CUT)
    return (Q.Prep(Q.load_qb_games(), full_ctx), full_ctx), (Q.Prep(Q.load_qb_games(before=CUT), cut_ctx), cut_ctx)


def test_rating_as_of_cut_ignores_later_games(preps):
    (full, _), (cut, _) = preps
    p = Q.QBParams(K=200, halflife=20.0, season_carry=0.7, garbage_w=1.0)
    qbs = [q for q, r in cut.rows.items() if len(r) >= 3][:60]
    assert len(qbs) >= 30
    for q in qbs:
        a = full.rate(q, CUT.toordinal(), 2022, p)
        b = cut.rate(q, CUT.toordinal(), 2022, p)
        assert a == pytest.approx(b, abs=1e-12), q


def test_change_rows_before_cut_unchanged(preps):
    (full, fctx), (cut, cctx) = preps
    p = Q.QBParams(K=200, halflife=20.0, season_carry=0.7, garbage_w=1.0)
    th = np.array([-0.07, -0.12, -0.17, -0.19, 0.02])
    a = Q.change_rows(full, fctx, p, th, (2022,)).filter(pl.col("game_id").str.slice(0, 6) == "2022_0")
    b = Q.change_rows(cut, cctx, p, th, (2022,)).filter(pl.col("game_id").str.slice(0, 6) == "2022_0")
    j = a.join(b, on=["game_id", "team"], suffix="_cut")
    assert j.height >= 20
    for c in ("r_starter", "r_regular", "gap", "y"):
        np.testing.assert_allclose(j[c].to_numpy(), j[f"{c}_cut"].to_numpy(), atol=1e-12)


def test_rating_ignores_the_games_own_result(preps):
    (full, fctx), _ = preps
    p = Q.QBParams()
    q = max(full.rows, key=lambda k: len(full.rows[k]))
    r = full.rows[q][40]
    before = full.rate(q, full.ord[r], int(full.season[r]), p)
    full.d0[r] += 50.0
    try:
        assert full.rate(q, full.ord[r], int(full.season[r]), p) == before
        assert full.rate(q, full.ord[r] + 1, int(full.season[r]), p) != before
    finally:
        full.d0[r] -= 50.0


def test_fit_lambda_recovers_slope():
    rng = np.random.default_rng(0)
    g = rng.normal(0, 0.1, 400)
    n = rng.integers(20, 50, 400).astype(float)
    y = -0.05 + 0.4 * g + rng.normal(0, 0.3, 400) / np.sqrt(n)
    ch = pl.DataFrame({"gap": g, "y": y, "n": n})
    lam, se, c, se_c = Q.fit_lambda(ch, intercept=True)
    assert abs(lam - 0.4) < 3 * se and abs(c + 0.05) < 3 * se_c


@pytest.mark.slow
def test_equal_split_anchor_matches_stage2():
    """rule None (equal split, and every regular-starter game) reproduces Stage 2's anchor exactly."""
    from nflsim.pbp_engine.engine import Params
    from nflsim.pbp_stage3 import backtest as B
    cfg, games, R, info = B.inputs()
    idx = np.arange(0, 1600, 200)
    g, Rs = games[idx], R[idx]
    sp, tl = g["spread_line"].cast(pl.Float64).to_numpy(), g["total_line"].cast(pl.Float64).to_numpy()
    P = Params(B.CFG)
    po = (g["game_type"] != "REG").to_numpy()
    d2, _, _ = S.anchor(P, Rs, (tl + sp) / 2, (tl - sp) / 2, 40, 7, playoff=po, log=lambda *a: None)
    gap = np.where(np.arange(len(idx))[:, None] % 2 == 0, 0.1, -0.1) * np.ones((len(idx), 2))
    d3, W = B.anchor_split(P, Rs, (tl + sp) / 2, (tl - sp) / 2, gap, None, 40, 7, po, log=lambda *a: None)
    np.testing.assert_array_equal(d2, d3)
    assert (W == 0.5).all()
    io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
    Ra = B.apply_shift(Rs, d3, W)
    np.testing.assert_array_equal(Ra[:, :, io], Rs[:, :, io] + d2)
    np.testing.assert_array_equal(Ra[:, :, ir], Rs[:, :, ir] + d2)


def test_pass_weight_rule():
    from nflsim.pbp_stage3 import backtest as B
    d = np.array([[-1.0, 1.0], [-1.0, 0.5]])
    gap = np.array([[-0.05, -0.05], [0.0, 0.2]])
    np.testing.assert_allclose(B.pass_weight(d, gap, 0.10), [[0.75, 0.5], [0.5, 1.0]])
    np.testing.assert_allclose(B.pass_weight(d, gap, "bin"), [[1.0, 0.5], [0.5, 1.0]])
    np.testing.assert_allclose(B.pass_weight(d, gap, None), 0.5)


@pytest.mark.slow
def test_parallel_split_matches_single_process():
    """Splitting games across workers gives bit-identical sims (per-sim seeds, batch-invariant engine)."""
    from nflsim.pbp_engine.engine import Params
    from nflsim.pbp_stage3 import backtest as B
    _, games, R, _ = B.inputs()
    idx = np.arange(0, 1600, 160)
    Rs, po = R[idx], np.zeros(len(idx), bool)
    po[[3, 7]] = True
    _, _, s = S.run_games(Params(B.CFG), Rs, 30, 11, playoff=po, keep=False)
    with B.make_pool(3) as ex:
        p = B.par_scores(ex, Rs, 30, 11, po)
    np.testing.assert_array_equal(s["home_pts"], p["home_pts"])
    np.testing.assert_array_equal(s["total"], p["total"])
