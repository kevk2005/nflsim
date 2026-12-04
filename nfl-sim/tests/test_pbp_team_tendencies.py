"""Stage 2 team tendencies: walk-forward, head-coach resets, engine effects."""
from __future__ import annotations

import datetime as dt
import tomllib

import numpy as np
import polars as pl
import pytest

from nflsim.pbp_engine import team_tendencies as TN
from nflsim.pbp_engine.engine import CONFIG, TS, Params, simulate

pytestmark = pytest.mark.skipif(not CONFIG.exists(), reason="run python -m nflsim.pbp_engine.fit first")
CUT = dt.date(2025, 11, 2)


@pytest.fixture(scope="module")
def obs_tuned():
    cfg = tomllib.load(open(CONFIG, "rb"))
    obs = TN.load_observations(dt.date(2026, 3, 1), cfg)
    tuned = {k: {"params": {a: cfg["team_tendencies"][k][a] for a in ("K", "halflife", "season_carry", "coach_carry")}}
             for k in TN.KINDS}
    return obs, tuned


def test_tendencies_before_cut_ignore_later_games(obs_tuned):
    obs, tuned = obs_tuned
    end = dt.date(2026, 3, 1)
    full = TN.build_table(obs, tuned, schedule_through=end)
    cut = TN.build_table(obs.filter(pl.col("gdate") < CUT), tuned, schedule_through=end)
    k = ["game_id", "team"]
    a = full.filter(pl.col("gameday") < CUT).sort(k)
    b = cut.filter(pl.col("gameday") < CUT).sort(k)
    assert a.height == b.height > 3000
    for c in TN.KINDS:
        assert np.allclose(a[c].to_numpy(), b[c].to_numpy(), atol=1e-12, rtol=0), c
    after_a = full.filter(pl.col("gameday") >= CUT).sort(k)
    after_b = cut.filter(pl.col("gameday") >= CUT).sort(k)
    assert not np.allclose(after_a["proe"].to_numpy(), after_b["proe"].to_numpy())


def test_coach_change_resets_history():
    """Same games, but the last game is under a new coach: earlier games lose weight (coach_carry)."""
    n = 10
    rows = []
    for t, sign in (("A", 1.0), ("B", -1.0)):      # mirror team keeps the league mean at 0
        for i in range(n + 1):
            rows.append({"game_id": f"g{i}{t}", "posteam": t, "gdate": dt.date(2025, 9, 7) + dt.timedelta(days=7 * i),
                         "season": 2025, **{f"{k}_n": 5.0 for k in TN.KINDS},
                         **{f"{k}_s": (2.5 * sign if i < n else 0.0) for k in TN.KINDS}})
    obs = pl.DataFrame(rows).sort(["gdate", "game_id"])
    same = {(f"g{i}{t}", t): f"Coach {t}" for i in range(n + 1) for t in "AB"}
    new = {**same, (f"g{n}A", "A"): "Coach Y"}
    p = TN.TendParams(K=10, halflife=8, season_carry=1.0, coach_carry=0.2)
    last = obs.with_row_index("r").filter(pl.col("game_id") == f"g{n}A")["r"][0]
    t_same = TN.tendency(TN._Prep(obs, same), "proe", p)[last]
    t_new = TN.tendency(TN._Prep(obs, new), "proe", p)[last]
    assert t_same > 0.2 and 0 < t_new < 0.6 * t_same   # 0.39 -> 0.21 with these settings


def test_tendencies_move_engine():
    P = Params()
    a = simulate(1500, seed=4, params=P, ratings=np.full((2, 8), 1e-12))
    R = np.zeros((2, 8))
    R[0, 5] = 0.6          # pass-happy home offense
    R[0, 7] = -0.6         # fast home offense
    b = simulate(1500, seed=4, params=P, ratings=R)
    share = lambda r: r.team[:, 0, TS["dropbacks"]].sum() / r.team[:, 0, TS["plays"]].sum()  # noqa: E731
    assert share(b) > share(a) + 0.05
    assert b.team[:, 0, TS["plays"]].mean() > a.team[:, 0, TS["plays"]].mean() + 1.5
