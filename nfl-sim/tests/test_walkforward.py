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
    s3 = s3.replace(f"[qb_c_walk]\nfit_seasons = {F}\n", f"[qb_c_walk]\nfit_seasons = {F}\nenabled = false\n")
    (tmp_path / "pbp_engine_2024.toml").write_text(eng)
    s3 = s3 + f"[run_ypc_shrink]\nfit_seasons = {F}\nk = 0.93\n[pass_mix]\nfit_seasons = {F}\nk = 1.0\nsigma = 0.199\n"
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3)
    (tmp_path / "pbp_stage3_onfield_2024.toml").write_text(f"[meta]\nseasons = {F}\n")
    monkeypatch.setattr(W, "CFG_DIR", tmp_path)
    monkeypatch.setattr(W, "OUT_DIR", tmp_path / "out")
    with pytest.raises(SystemExit):                       # rule v2.4: split-fit values where the shared constants belong
        W.write_manifest(2024)
    W.fix_sections(2024)
    s3 = (tmp_path / "pbp_stage3_2024.toml").read_text()
    assert "k = 0.93" not in s3 and s3.count("[pass_mix]") == 1
    with pytest.raises(SystemExit):                       # no data-coverage record yet
        W.write_manifest(2024)
    monkeypatch.setattr(W, "SEASON", 2024)
    monkeypatch.setattr(W, "_RECORDED", set())
    for n in W.COVERAGE_SECTIONS:
        W.record(n, [2022, 2023] if n == "availability" else F + F)
    W.record("availability", [2022])                      # same process: union, not replace
    m = W.write_manifest(2024)
    assert m["data_seasons"]["availability"] == [2022, 2023] and m["data_seasons"]["usage_shares"] == F
    W._RECORDED.clear()
    W.record("share_noise", [2021, 2022])                 # a capped fit: 2023 missing from the rows
    with pytest.raises(SystemExit):
        W.write_manifest(2024)
    W.record("share_noise", F)
    assert m["availability_fit_seasons"] == [2022, 2023] and m["kickoff_fit_seasons"] == [2025]
    assert m["fixed_sections"] == W.FIXED_SECTIONS
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3.replace("[catch_up]\nfit_seasons = [2021, 2022, 2023]",
                                                              "[catch_up]\nfit_seasons = [2019, 2020, 2021, 2022, 2023, 2024]"))
    with pytest.raises(SystemExit):
        W.write_manifest(2024)
    (tmp_path / "pbp_stage3_2024.toml").write_text(s3)
    (tmp_path / "pbp_engine_2024.toml").write_text(eng.replace("yac = [2022, 2023]", "yac = [2019, 2023]"))
    with pytest.raises(SystemExit):
        W.write_manifest(2024)


def test_share_history_counts_zero_touch_active_games_after_2024():
    """Input-bug fix 2026-12-07: usage.Data's active player-games come from snap rows of every season on disk."""
    import inspect
    from nflsim.pbp_stage3 import usage as U
    src = inspect.getsource(U.Data.__init__)
    assert "snap_rows()" in src and "filter(pl.col(\"season\") <= 2024)" not in src


def test_data_limit_is_the_splits_last_fit_season(monkeypatch):
    """Input-bug fix 2026-12-07: fitters read data through walkforward.last(): 2024 by default and for splits whose
    F ends by 2024; the split's last fit season after that (2026 split: 2025)."""
    from nflsim.pbp_stage3 import walkforward as W
    monkeypatch.setattr(W, "SEASON", None)
    assert W.last() == 2024
    for s, want in ((2024, 2024), (2025, 2024), (2026, 2025), (2027, 2026)):
        monkeypatch.setattr(W, "SEASON", s)
        assert W.last() == want


def test_no_fitter_keeps_a_hard_coded_2024_data_limit():
    import inspect
    from nflsim.pbp_stage3 import usage as U, share_noise as SN, goal_line as GL, walk_c as WC
    src = {"usage.fit_calibration": inspect.getsource(U.fit_calibration), "share_noise": inspect.getsource(SN),
           "goal_line.fit_qb": inspect.getsource(GL.fit_qb), "walk_c.rows": inspect.getsource(WC.rows)}
    for name, s in src.items():
        for bad in ("is_between(2019, 2024)", "<= 2024)", "range(2017, 2025)", "range(2019, 2025)", "range(2016, 2025)"):
            assert bad not in s, (name, bad)
