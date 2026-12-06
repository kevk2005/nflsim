"""Walk-forward splits (props rule v2.1): without NFLSIM_WF_SEASON every fit window is unchanged; with it, every
window is exactly the 3 prior seasons (availability: minus 2021)."""
import json
import os
import subprocess
import sys

CODE = """
import json
from nflsim.pbp_engine import team_ratings as TR, team_tendencies as TN, team_fit as TF
from nflsim.pbp_stage3 import (usage, slots, qb_scramble, goal_line, qb_ratings, share_noise, pass_mix, availability,
                               props_check, q_active, td_calib, backtest as B)
print(json.dumps({"tr": [TR.TUNE_FIRST, TR.TUNE_THROUGH], "lp": list(TN.LP_TUNE), "tf": TF.TERM_SEASONS,
  "fit": [list(m.FIT) for m in (usage, slots, qb_scramble, goal_line, share_noise, pass_mix, props_check, q_active, td_calib)],
  "qb": list(qb_ratings.FIT_SEASONS), "av": list(availability.FIT), "seasons": B.SEASONS, "cfg": B.S3_CFG.name}))
"""


def _run(season):
    env = {k: v for k, v in os.environ.items() if k not in ("NFLSIM_WF_SEASON", "NFLSIM_S3_HOLDOUT")}
    if season:
        env["NFLSIM_WF_SEASON"] = str(season)
    out = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True, check=True).stdout
    return json.loads(out.strip().splitlines()[-1])


def test_no_split_is_unchanged():
    r = _run(None)
    assert r["tr"] == [2019, 2024] and r["lp"] == [2020, 2024] and r["tf"] == list(range(2019, 2025))
    assert all(f == [2019, 2020, 2021, 2022] for f in r["fit"]) and r["qb"] == [2019, 2020, 2021, 2022]
    assert r["av"] == [2019, 2020, 2021, 2022] and r["seasons"] == list(range(2019, 2025))
    assert r["cfg"] == "pbp_stage3.toml"


def test_split_uses_three_prior_seasons():
    r = _run(2025)
    p = [2022, 2023, 2024]
    assert r["tr"] == [2022, 2024] and r["lp"] == [2022, 2024] and r["tf"] == p
    assert all(f == p for f in r["fit"]) and r["qb"] == p and r["seasons"] == p and r["av"] == p
    assert r["cfg"] == "pbp_stage3_2025.toml"


def test_availability_drops_only_2021(monkeypatch):
    from nflsim.pbp_stage3 import walkforward as W
    monkeypatch.setattr(W, "SEASON", 2024)
    assert W.fit_availability((2019, 2020, 2021, 2022)) == (2022, 2023) and W.fit((0,)) == (2021, 2022, 2023)
    monkeypatch.setattr(W, "SEASON", 2023)
    assert W.fit_availability(()) == (2020, 2022)
    monkeypatch.setattr(W, "SEASON", None)
    assert W.fit_availability((2019, 2020, 2021, 2022)) == (2019, 2020, 2021, 2022)
