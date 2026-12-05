"""Stage 3 goal-line usage and forward v2: walk-forward and freeze checks (2026-12-05)."""
from __future__ import annotations

import json

import numpy as np
import polars as pl
import pytest

from nflsim.pbp_stage3 import goal_line as GL
from nflsim.pbp_stage3 import qb_scramble as QS
from nflsim.pbp_stage3 import usage as U


@pytest.fixture(scope="module")
def qb_table():
    return GL.qb_table(U.Data(U.cutoffs(), log=lambda *a: None))


def test_goal_line_share_is_walk_forward(qb_table):
    g = qb_table
    ev = g.filter(pl.col("season") == 2022).head(40)
    lg = GL.league(g)
    before = GL.rates(ev, QS.Hist(g), lg, 20, None, 0.5)
    cut = ev["day"].min()
    later = g.with_columns(x=pl.when(pl.col("day") >= cut).then(pl.col("n")).otherwise(pl.col("x")))   # change only later games
    lg2 = {y: v for y, v in GL.league(later).items() if y <= 2022}                                   # same-season league rate is prior seasons only
    after = GL.rates(ev, QS.Hist(later), {**lg, **lg2}, 20, None, 0.5)
    first_day = (ev["day"] == cut).to_numpy()
    assert np.allclose(before[first_day], after[first_day])


def test_starters_played_games_are_actual():
    from nflsim.pbp_engine import team_ratings as TR
    tg = TR.add_qb_flags(TR.load_team_games()).filter(pl.col("season") == 2023).head(60)
    st = U.starters(tg["game_id"].unique().to_list())
    act = tg.filter(pl.col("starter").is_not_null()).select("game_id", pl.col("posteam").alias("team"), pl.col("starter").alias("qb"))
    j = st.join(act, on=["game_id", "team"], how="full", coalesce=True)
    assert j.filter(pl.col("qb") != pl.col("qb_right")).height == 0
    assert st.height == act.height


def test_v2_freeze_detects_change(tmp_path, monkeypatch):
    from nflsim.pbp_stage3 import forward_v2 as V
    f = tmp_path / "x.py"
    f.write_text("a = 1\n")
    monkeypatch.setattr(V, "ROOT", tmp_path)
    monkeypatch.setattr(V, "FREEZE", tmp_path / "freeze.json")
    monkeypatch.setattr(V, "files", lambda: [f])
    V.freeze("test-tag")
    assert V.frozen_ok()[0]
    f.write_text("a = 2\n")
    ok, tag, diff = V.frozen_ok()
    assert not ok and diff == ["x.py"] and json.loads((tmp_path / "freeze.json").read_text())["tag"] == "test-tag"


@pytest.mark.slow
def test_engine3_goal_line_qb_share():
    """q = 1: every designed carry at the 10 or closer goes to QB1 while the starter plays."""
    from nflsim.pbp_engine import engine as E
    from nflsim.pbp_engine import stage2 as S
    from nflsim.pbp_stage3 import backtest as B
    from nflsim.pbp_stage3 import engine3 as E3
    games, R, *_ = B.cached_anchor("ctl_s2", "screen")
    k = np.arange(4)
    sims = 50
    gid, ht, at = games["game_id"].to_list(), games["home_team"].to_list(), games["away_team"].to_list()
    us = U.game_usage([gid[i] for i in k], "plain")
    uu = {c: np.repeat(np.stack([np.stack([us[(gid[i], ht[i])][c], us[(gid[i], at[i])][c]]) for i in k]), sims, axis=0)
          for c in ("car", "tgt", "onm")}
    uu.update(cut=U.cutoffs(), gl_q=np.ones((len(k) * sims, 2)), gl_car=np.ones(len(E.SLOTS)), gl_tgt=np.ones(len(E.SLOTS)))
    seen = []

    class Rec(E3.Game3):
        def personnel(self, i, X, is_pass):
            out = super().personnel(i, X, is_pass)
            m = (np.asarray(is_pass) == 0) & (self.yl[i] <= E3.GL_YL) & ~self.qb_out[i, self.pos[i].astype(int)]
            seen.append(self.touch[i][m])
            return out

    n = len(k) * sims
    Rec(E.Params(B.CFG), n, seeds=S.sim_seeds(5, n), ratings=np.repeat(R[k], sims, 0), log_sample=0, usage=uu).run()
    t = np.concatenate(seen)
    assert len(t) > 50 and np.all(t == E.QB1)
