"""Play-by-play engine (Stage 1): replay from seed, walk-forward data, bookkeeping invariants."""
from __future__ import annotations

import datetime as dt
import tomllib

import numpy as np
import pytest

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.engine import CONFIG, PS, TS, Params, simulate

pytestmark = pytest.mark.skipif(not CONFIG.exists(), reason="run python -m nflsim.pbp_engine.fit first")


@pytest.fixture(scope="module")
def P():
    return Params()


@pytest.fixture(scope="module")
def batch(P):
    return simulate(300, seed=11, params=P, log_sample=5)


# ---------------------------------------------------------------- replay
def test_single_sim_replays_from_its_seed(P, batch):
    for k in (0, 7, 211):
        one = simulate(seeds=batch.seeds[[k]], params=P, log_sample=1)
        assert (one.score[0] == batch.score[k]).all()
        assert np.array_equal(one.team[0], batch.team[k])
        assert np.array_equal(one.player[0], batch.player[k])


def test_replay_independent_of_batch_and_trace(P, batch):
    sub = simulate(seeds=batch.seeds[[3, 0, 250]], params=P, log_sample=3, trace=True)
    for j, k in enumerate((3, 0, 250)):
        assert np.array_equal(sub.team[j], batch.team[k])
    assert sub.logs[1] == batch.logs[0]  # sampled play log identical too


def test_store_roundtrip(tmp_path, P, batch):
    from nflsim.pbp_engine.store import load, replay, save
    f = save(batch, tmp_path / "s.npz")
    z = load(f)
    assert np.array_equal(z["score"], batch.score)
    assert np.allclose(z["team"], batch.team) and np.allclose(z["player"], batch.player)
    assert len(z["logs"]) == 5 and z["logs"][2] == batch.logs[2]
    assert (z["margin"] == batch.margin).all()
    r = replay(int(z["seeds"][42]), P)
    assert (r.score[0] == z["score"][42]).all()


# ---------------------------------------------------------------- walk-forward
def test_loader_never_returns_games_on_or_after_as_of():
    as_of = dt.date(2024, 11, 3)
    d = D.load_pbp(as_of, n_seasons=2, include_current=True)
    assert d.height > 0
    assert d["gdate"].max() < as_of


def test_completed_seasons_only_by_default():
    as_of = dt.date(2024, 11, 3)
    d = D.load_pbp(as_of, n_seasons=3)
    assert set(d["season"].unique().to_list()) == {2021, 2022, 2023}


def test_config_fit_used_only_data_before_its_as_of():
    c = tomllib.load(open(CONFIG, "rb"))["meta"]
    as_of = dt.date.fromisoformat(c["as_of"])
    assert "fit_date" in c
    d = D.load_pbp(as_of, seasons=c["seasons"])
    assert d["gdate"].max() < as_of
    assert d["game_id"].n_unique() == c["n_games"]


# ---------------------------------------------------------------- invariants
def test_points_add_up(batch):
    T = batch.team
    g = lambda k: T[..., TS[k]]  # noqa: E731
    opp = lambda k: T[:, ::-1, TS[k]]  # noqa: E731
    pts = 6 * g("td") + g("xp_made") + 2 * g("two_made") + 3 * g("fg_made") + 2 * opp("safeties_allowed") \
        + 2 * g("def_two_pt")
    assert np.array_equal(pts, g("points"))
    assert np.array_equal(g("points"), batch.score)


def test_player_lines_sum_to_team(batch):
    T, PL = batch.team, batch.player
    for ps, ts in [("pass_att", "pass_att"), ("pass_cmp", "pass_cmp"), ("pass_int", "ints"),
                   ("rush_att", "rush_att"), ("rec", "pass_cmp"), ("fg_made", "fg_made")]:
        assert np.allclose(PL[..., PS[ps]].sum(2), T[..., TS[ts]]), ps
    assert np.allclose(PL[..., PS["rec_yds"]].sum(2), PL[..., PS["pass_yds"]].sum(2))


def test_games_end_and_overtime_ties(batch):
    tie = batch.score[:, 0] == batch.score[:, 1]
    assert not (tie & ~batch.ot).any()  # regulation ties always go to OT
    drives = batch.team[..., TS["drives"]].sum(1)
    assert drives.min() >= 12 and drives.max() < 40


# ---------------------------------------------------------------- situational check
def test_urgency_bands():
    from nflsim.pbp_engine.features import URG_NAMES, score_band, time_band, urgency
    assert list(score_band([-17, -16, -9, -8, -1, 0, 1, 8, 9, 16, 17])) == [0, 1, 1, 2, 2, 3, 4, 4, 5, 5, 6]
    assert list(time_band([1, 2, 2, 4, 4, 4, 5], [100, 121, 120, 301, 300, 120, 500])) == [0, 0, 1, 2, 3, 4, 2]
    U = urgency(np.array([-3, 5, 0]), np.array([4, 2, 1]), np.array([100, 100, 900]), np.array([1, 2, 1]))
    assert U.shape == (3, len(URG_NAMES)) and U[2].sum() == 0  # early game: no urgency column
    assert U[0].sum() == 2 and U[1].sum() == 1                  # 1st down adds its own column


def test_situational_report_runs(P):
    from nflsim.pbp_engine.situational import report
    r = simulate(150, seed=4, params=P, log_sample=0, record_snaps=True)
    d = D.load_pbp(dt.date(2025, 3, 1), n_seasons=1)
    lines, flags, summ = report(d, r)
    text = "\n".join(lines)
    assert "Dropback rate on 1st & 10" in text and "Team pass attempts by final margin" in text
    assert set(summ) == {"dropback_all", "dropback_1st10", "pace"}


# ---------------------------------------------------------------- end of half / game
def test_endgame_states():
    from nflsim.pbp_engine.fit import need_fg, needs_clock, shot_state
    assert list(need_fg([2, 4, 4, 4, 5], [10, 0, -3, -4, 0])) == [True, True, True, False, True]
    assert list(needs_clock([2, 4, 4, 4], [10, -16, -17, 3])) == [True, True, False, False]
    # one play left / no timeout with 7-20 s / timeout left with 15 s / Q4 leading
    assert list(shot_state([2, 2, 2, 4], [0, 0, 0, 7], [5, 15, 15, 5], [2, 0, 1, 0])) == [1, 2, 0, 0]


def test_field_goals_happen_on_early_downs_late(P):
    r = simulate(3000, seed=21, params=P, log_sample=0)
    lk = r.diag["late_kick"]
    assert lk[0, :, 0].sum() > 0                      # kicks on 1st-3rd down with 1-3 s left
    assert lk[0, 0, 2].sum() <= 0.1 * lk[0, 0].sum()  # almost never a normal play with 1-3 s and no timeout
    assert r.diag["expired_fg"][0] / 3000 < 0.08      # time rarely runs out in field-goal range


# ---------------------------------------------------------------- QB exits by cause
def test_exit_cause_rules():
    from nflsim.pbp_engine.exits import classify, rest_cell
    # leading 20 in Q4 -> rest; trailing 20 in Q4 with a pick -> bench; trailing 10 Q3 with a pick -> bench;
    # tied Q4 -> injury; leading 20 Q4 but the text says injured -> injury
    c = classify([20, -20, -10, 0, 20], [4, 4, 3, 4, 4], [400] * 5, [0, 0, 0, 0, 1], [0, 1, 1, 0, 0])
    assert list(c) == [0, 2, 2, 1, 1]
    assert list(rest_cell([3, 20, 20], [4, 4, 2], [100, 100, 100])) == [-1, 8, -1]


def test_close_game_exits_are_injuries_only(P):
    r = simulate(4000, seed=31, params=P, log_sample=0)
    ex = r.diag["qb_exit"]                     # [cause][margin bin][quarter]
    assert ex[[0, 2], 0].sum() == 0            # no rest or benching in close games
    assert ex[0, :3].sum() == 0                # rest only at 17+


# ---------------------------------------------------------------- depth-slot usage
def test_usage_situations():
    from nflsim.pbp_engine.features import usage_situ
    # early, 3rd down, goal line, red zone, Q2 two-minute, Q4 up 20 (blowout), 3rd & 1 at midfield
    s = usage_situ([1, 1, 1, 1, 2, 4, 1], [900, 900, 900, 900, 100, 100, 900], [0, 0, 0, 0, 0, 20, 0],
                   [1, 3, 1, 2, 1, 1, 3], [10, 7, 2, 8, 10, 10, 1], [60, 60, 2, 15, 60, 60, 50])
    assert list(s) == [0, 1, 2, 3, 4, 5, 2]


def test_usage_record_matches_box_score(P):
    from nflsim.pbp_engine.usage import sim_usage
    r = simulate(200, seed=8, params=P, log_sample=0, record_usage=True)
    S = sim_usage(r.usage)
    T = r.team
    counted = T[..., TS["rush_att"]].sum() - T[..., TS["scrambles"]].sum() - T[..., TS["kneels"]].sum()
    assert counted <= S["carries"].sum() <= 1.08 * counted   # the log also has runs wiped out by penalties
    on = S["on"].sum(0)
    assert on[2] > on[4] and on[6] > on[9] and on[11] > on[13]   # RB1 > RB3, WR1 > WR4, TE1 > TE3
    assert np.isclose(on[2:].sum() / S["snaps"].sum(), 5.0)       # 5 skill players every snap


def test_every_config_has_nonempty_clock_duration_tables():
    """Each clock-duration table in every engine config is fitted on real plays (an empty table makes the
    event take 0 seconds: the 2025 holdout config once had no kickoff clock time)."""
    import tomllib
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "config"
    for p in [root / "pbp_engine.toml", *sorted((root / "holdout").glob("pbp_engine_*.toml"))]:
        dur = tomllib.load(open(p, "rb"))["clock"]["duration"]
        for nm, t in dur.items():
            if not isinstance(t, dict) or "q" not in t:
                continue
            n = t.get("n")
            total = sum(n) if isinstance(n, list) else n
            assert total and total > 0, f"{p.name}: clock.duration.{nm} has no data"


def test_timeout_rows_placed_after_the_play_before_them():
    """The feed numbers most timeout rows out of sequence since 2022; the loader re-keys them from file order."""
    import polars as pl
    from nflsim.pbp_engine.data import _fix_timeout_order
    f = pl.DataFrame({"game_id": ["g"] * 6, "play_id": [10.0, 30.0, 99.0, 40.0, 98.0, 97.0],
                      "timeout": [0.0, 0.0, 1.0, 0.0, 1.0, 1.0],
                      "desc": ["run", "run", "Timeout #1 by A at 1:52.", "run", "Timeout #2 by A", "Timeout #1 by B"]})
    out = _fix_timeout_order(f)
    assert out["play_id"].to_list() == [10.0, 30.0, 30.5, 40.0, 40.5, 40.6]
    assert out.sort("play_id")["desc"].to_list() == f["desc"].to_list()   # play_id order now equals file order


def test_participation_without_a_file_keeps_its_columns():
    # 2026 has no participation file yet: prepare_season joins on game_id/play_id, so the empty frame
    # needs the same columns as a real season's
    from nflsim.pbp_engine import data as D
    empty = D._participation([1900])
    assert empty.height == 0 and dict(empty.schema) == D.PARTICIPATION_SCHEMA
    if (D.RAW / "participation" / "2024.parquet").exists():
        assert dict(D._participation([2024]).schema) == D.PARTICIPATION_SCHEMA
