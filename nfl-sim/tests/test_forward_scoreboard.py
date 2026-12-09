import numpy as np
import pandas as pd

from nflsim import forward_scoreboard as FS


def _rows(early_line, early_p, close_line, close_p, sim_p):
    base = {"version": "v2", "mode": "tuesday", "week": 14, "game_id": "g", "player_id": "p", "stat": "rec"}
    return pd.DataFrame([{**base, "pull": "early", "line": early_line, "mkt_p_over": early_p, "sim_p_over": sim_p},
                         {**base, "pull": "close", "line": close_line, "mkt_p_over": close_p, "sim_p_over": np.nan}])


def test_same_line_probability_move_toward_over():
    j = FS.clv(_rows(4.5, 0.50, 4.5, 0.55, 0.60), "close")
    assert j["toward"].iloc[0] == 1.0 and abs(j["prob_move"].iloc[0] - 0.05) < 1e-12


def test_line_move_against_under_side():
    j = FS.clv(_rows(4.5, 0.50, 5.5, 0.50, 0.40), "close")          # model under, line went up = away
    assert j["toward"].iloc[0] == 0.0 and np.isnan(j["prob_move"].iloc[0]) and bool(j["moved"].iloc[0])


def test_unmoved_and_no_side():
    assert not bool(FS.clv(_rows(4.5, 0.50, 4.5, 0.50, 0.60), "close")["moved"].iloc[0])
    assert len(FS.clv(_rows(4.5, 0.50, 4.5, 0.55, 0.50), "close")) == 0   # model = market: no side
