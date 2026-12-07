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


def test_merge_keeps_sections_and_hand_keys():
    import tomllib
    from nflsim.pbp_stage3 import walkforward as W
    base = '# head\n\n[a]\nx = 1\nchosen = "plain"\n\n[b]\ny = 2\n\n[c]\nz = 3\n'
    new = '[a]\nx = 5\nfit_seasons = [2022, 2023, 2024]\n'            # a fitter that truncated b and c
    t = tomllib.loads(W.merge(base, new))
    assert t == {"a": {"x": 5, "fit_seasons": [2022, 2023, 2024], "chosen": "plain"}, "b": {"y": 2}, "c": {"z": 3}}
    t2 = tomllib.loads(W.merge(W.merge(base, new), '[d]\nw = 1\n'))
    assert set(t2) == {"a", "b", "c", "d"}


def test_manifest_refuses_sections_off_the_window(tmp_path, monkeypatch):
    import pytest
    from nflsim.pbp_stage3 import walkforward as W
    F = [2021, 2022, 2023]
    eng = (f'[meta]\nseasons = {F}\n[team_ratings]\ntune_seasons = [2021, 2023]\n[team_tendencies]\ntune_seasons = [2021, 2023]\n'
           f'[team_terms]\nfit_window = [2021, 2023]\n[team_terms.league_pace]\ntune_seasons = [2021, 2023]\n'
           f'[team_terms.seasons_used]\nyac = [2022, 2023]\n[kickoff]\nseasons = [2025]\n')
    s3 = "".join(f"[{n}]\nfit_seasons = {F}\n" for n in W.TEST_SECTIONS) + "[availability]\nfit_seasons = [2022, 2023]\n"
    (tmp_path / "pbp_engine_2024.toml").write_text(eng)
    fixed = "".join(f"[{n}]\nk = 0.5\nfit_seasons = {v}\n" for n, v in W.FIXED_SECTIONS.items())
    s3 = s3 + fixed
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3)
    (tmp_path / "seed.toml").write_text(fixed)
    (tmp_path / "pbp_stage3_onfield_2024.toml").write_text(f"[meta]\nseasons = {F}\n")
    monkeypatch.setattr(W, "SEED_CFG", tmp_path / "seed.toml")
    monkeypatch.setattr(W, "CFG_DIR", tmp_path)
    monkeypatch.setattr(W, "OUT_DIR", tmp_path / "out")
    m = W.write_manifest(2024)
    assert m["availability_fit_seasons"] == [2022, 2023] and m["kickoff_fit_seasons"] == [2025]
    assert m["fixed_sections"] == W.FIXED_SECTIONS
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3.replace("[run_ypc_shrink]\nk = 0.5", "[run_ypc_shrink]\nk = 0.93"))
    with pytest.raises(SystemExit):                       # rule v2.4: a fixed section must equal the original
        W.write_manifest(2024)
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3.replace("[catch_up]\nfit_seasons = [2021, 2022, 2023]",
                                                              "[catch_up]\nfit_seasons = [2019, 2020, 2021, 2022, 2023, 2024]"))
    with pytest.raises(SystemExit):
        W.write_manifest(2024)
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3)
    (tmp_path / "pbp_engine_2024.toml").write_text(eng.replace("yac = [2022, 2023]", "yac = [2019, 2023]"))
    with pytest.raises(SystemExit):
        W.write_manifest(2024)
