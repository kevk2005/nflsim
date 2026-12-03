"""Milestone 5: pregame context (availability, QB split, injuries, travel, weather)."""
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from nflsim.team_model import (DYN_COLS, FEATURES, STATIC_COLS, M5Options, dynamic_features)


# --------------------------------------------------------------------------- #
# Options / static columns
# --------------------------------------------------------------------------- #
def test_default_options_reproduce_pre_m5_features():
    assert M5Options().static_cols == STATIC_COLS
    assert STATIC_COLS + DYN_COLS == FEATURES
    X, _ = dynamic_features(np.arange(len(STATIC_COLS), dtype=float), STATIC_COLS,
                            np.array([75.0]), np.array([1]), np.array([900.0]), np.array([0.0]))
    assert X.shape == (1, len(FEATURES))


def test_option_parsing_and_columns():
    o = M5Options.parse("qb_split,key_injuries")
    assert o.qb_split and o.key_injuries and not o.travel
    assert "off_epa" not in o.static_cols and "qb_delta" not in o.static_cols
    assert {"off_run", "off_pass_resid", "inj_skill", "inj_ol", "opp_inj_rush"} <= set(o.static_cols)
    assert M5Options.parse("none") == M5Options()
    assert o.tag() == "qb_split+key_injuries"
    with pytest.raises(ValueError):
        M5Options.parse("weather")


def test_matchup_must_match_team_model(model, data):
    from nflsim.simulator import matchup_from_features, simulate
    row = data["gf"][data["gf"]["game_id"] == "2023_01_DET_KC"].iloc[0]
    mu = matchup_from_features(row, M5Options(travel=True))
    with pytest.raises(ValueError):
        simulate(model, mu, 10, seed=0)


def test_new_features_are_pregame(data):
    """Every M5 column exists for every game and only uses pre-game information:
    a game's own injury report and venue, never its results."""
    gf = data["gf"]
    for c in ("off_run_epa", "off_pass_resid", "qb_start_prob", "inj_skill", "inj_ol",
              "inj_rush", "travel_mi", "tz_shift"):
        for s in ("home", "away"):
            assert f"{s}_{c}" in gf, c
    assert gf["home_qb_start_prob"].between(0, 1).all()
    # home teams at their usual stadium travel 0 miles
    reg = gf[gf["neutral"] == 0]
    assert (reg["home_travel_mi"] < 50).mean() > 0.97


# --------------------------------------------------------------------------- #
# Availability estimates
# --------------------------------------------------------------------------- #
def test_practice_bucket_and_name_key():
    from nflsim.availability import norm_name, practice_bucket
    assert practice_bucket("Did Not Participate In Practice") == "dnp"
    assert practice_bucket("Limited Participation in Practice") == "limited"
    assert practice_bucket("Full Participation in Practice") == "full"
    assert practice_bucket(None) == "none"
    assert norm_name("D.J. Moore") == norm_name("DJ Moore")
    assert norm_name("Odell Beckham Jr.") == norm_name("Odell Beckham")


def _rows(season, status, practice, y, group="OTHER", n=1):
    return pd.DataFrame({"season": [season] * n, "status": [status] * n, "practice": [practice] * n,
                         "group": [group] * n, "y": [y] * n, "game_id": [f"g{season}"] * n,
                         "gsis_id": [f"p{i}" for i in range(n)]})


def test_rates_use_only_earlier_seasons():
    from nflsim.availability import with_p_play
    # 2019: questionable players always play; 2020: never. 2020's estimate must
    # come from 2019 only, so it is high; Out is always 0.
    rows = pd.concat([_rows(2019, "Questionable", "full", 1.0, n=200),
                      _rows(2020, "Questionable", "full", 0.0, n=200),
                      _rows(2020, "Out", "dnp", 1.0, n=5)], ignore_index=True)
    r = with_p_play(rows)
    p20 = r[(r.season == 2020) & (r.status == "Questionable")]["p_play"].iloc[0]
    assert p20 > 0.9
    assert (r[r.status == "Out"]["p_play"] == 0).all()
    assert r[r.season == 2020]["p_source"].iloc[0].startswith("seasons 2019")


def test_rates_are_ordered_on_real_data(data):
    from nflsim.availability import fit_rates, injury_rows
    r = injury_rows(data["games"], data["qb_games"])
    f = fit_rates(r[r.season < 2021])
    for g in ("OTHER", "QB"):
        assert f[(g, "Questionable", "dnp")] < f[(g, "Questionable", "full")]
        assert f[(g, "Doubtful", "dnp")] < 0.1 < f[(g, "Questionable", "dnp")]


# --------------------------------------------------------------------------- #
# QB availability in the simulator and player layer
# --------------------------------------------------------------------------- #
def test_qb_scratch_draws(model, matchup):
    from nflsim.simulator import simulate
    assert matchup.home_static_backup is not None
    base = simulate(model, matchup, 2000, seed=3)
    same = simulate(model, replace(matchup, qb_start_probs=(1.0, 1.0)), 2000, seed=3)
    assert np.array_equal(base.home_score, same.home_score) and not same.qb_scratch.any()
    r = simulate(model, replace(matchup, qb_start_probs=(0.7, 1.0), qb_exits=False), 4000, seed=3)
    assert abs(r.qb_scratch[:, 0].mean() - 0.3) < 0.03 and not r.qb_scratch[:, 1].any()
    # scratched simulations use the backup on every home drive, even with exits off
    d = r.drives
    home = d["side"] == 0
    assert np.array_equal(d["qb_out"][home], r.qb_scratch[d["sim"][home], 0])


def test_scratched_qb_is_inactive_and_backup_passes():
    from nflsim.ingest import PROCESSED
    if not (PROCESSED / "drive_plays.parquet").exists():
        pytest.skip("run `python -m nflsim.players` first")
    from nflsim.pipeline import load_context, simulate_game
    from nflsim.team_model import fit_team_model
    ctx = load_context()
    gid = "2024_05_BAL_CIN"
    row = ctx.gf[ctx.gf.game_id == gid].iloc[0]
    tm = fit_team_model(row["gameday"], ctx.drives, ctx.pat, ctx.gf, m5=M5Options(qb_avail=True))
    g2 = ctx.gf.copy()
    g2.loc[g2.game_id == gid, "home_qb_start_prob"] = 0.5
    ctx2 = replace(ctx, gf=g2)
    sg = simulate_game(ctx2, gid, 2000, seed=1, team_model=tm)
    scr = sg.sim.qb_scratch[:, 0]
    assert 0.4 < scr.mean() < 0.6
    tp = sg.players.teams[0]
    act = sg.players.active[0]
    st = sg.players.stats[0]
    assert not act[scr, tp.qb_idx].any()
    assert (st["pass_att"][scr, tp.qb_idx] == 0).all()
    if tp.qb2_idx >= 0:
        assert act[scr, tp.qb2_idx].all()


# --------------------------------------------------------------------------- #
# Travel, fumble luck, weather
# --------------------------------------------------------------------------- #
def test_travel_geometry():
    from nflsim.travel import VENUES, haversine_miles
    nyc, la = VENUES["MetLife Stadium"], VENUES["SoFi Stadium"]
    assert 2400 < haversine_miles(nyc[0], nyc[1], la[0], la[1]) < 2500


def test_travel_features_neutral_and_wrap():
    from nflsim.travel import travel_features
    g = pd.DataFrame({
        "game_id": ["a", "b", "c"], "season": [2026, 2026, 2026],
        "gameday": pd.to_datetime(["2026-09-10", "2026-09-20", "2026-09-27"]),
        "home_team": ["LA", "LA", "SF"], "away_team": ["SF", "SF", "LA"], "neutral": [0, 1, 0],
        "stadium": ["SoFi Stadium", "Melbourne Cricket Ground", "Levi's Stadium"],
        "stadium_id": ["LAX01", "MEL00", "SFO01"]})
    t = travel_features(g).set_index(["game_id", "team"])
    assert t.loc[("a", "LA"), "travel_mi"] < 1
    assert 250 < t.loc[("a", "SF"), "travel_mi"] < 400
    assert t.loc[("b", "LA"), "travel_mi"] > 7000
    assert -12 <= t.loc[("b", "LA"), "tz_shift"] < 12      # +18 h wraps to -6 h
    assert t.loc[("b", "LA"), "tz_shift"] == -6


def test_fumble_neutral_epa_touches_only_fumbles():
    from nflsim.features import fumble_neutral_epa
    p = pd.DataFrame({"season": [2020] * 4 + [2021] * 2, "play_type": ["run"] * 6,
                      "fumble": [1, 1, 0, 0, 1, 0], "epa": [-4.0, 0.0, 0.5, 0.1, -3.0, 0.2]})
    e = fumble_neutral_epa(p)
    assert e[2] == 0.5 and e[3] == 0.1 and e[5] == 0.2
    assert e[0] == e[1] == -2.0          # first season: its own fumble mean
    assert e[4] == -2.0                  # later season: earlier seasons only


def test_weather_forecasts_upcoming_only():
    from nflsim.weather import forecast_rows
    now = pd.Timestamp("2026-12-02 12:00", tz="UTC")
    g = pd.DataFrame({"game_id": ["past", "dome", "open"],
                      "gameday": pd.to_datetime(["2026-11-30", "2026-12-06", "2026-12-06"]),
                      "gametime": ["13:00", "13:00", "13:00"], "roof": ["outdoors", "dome", "outdoors"],
                      "stadium": ["Soldier Field", "Ford Field", "Soldier Field"]})
    calls = []

    def fake(lat, lon):
        calls.append((lat, lon))
        times = pd.date_range("2026-12-02", periods=24 * 10, freq="h").strftime("%Y-%m-%dT%H:%M")
        n = len(times)
        return {"hourly": {"time": list(times), "temperature_2m": [30.0] * n,
                           "wind_speed_10m": [20.0] * n, "wind_gusts_10m": [30.0] * n,
                           "precipitation_probability": [50] * n, "precipitation": [0.1] * n}}
    r = forecast_rows(g, now, days=7, fetch=fake).set_index("game_id")
    assert "past" not in r.index
    assert r.loc["dome", "status"] == "indoor" and pd.isna(r.loc["dome", "temp_f"])
    assert r.loc["open", "temp_f"] == 30.0 and len(calls) == 1


def test_inj_margin_option():
    """Retest 2b: inj_margin needs key_injuries; its total target comes from the
    same options with injuries off."""
    from nflsim.team_model import M5Options
    o = M5Options.parse("qb_split,key_injuries,inj_margin")
    assert o.tag() == "qb_split+key_injuries+inj_margin"
    assert o.without_injuries() == M5Options(qb_split=True)
    assert "inj_skill" in o.static_cols and "inj_skill" not in o.without_injuries().static_cols
    with pytest.raises(ValueError):
        M5Options(inj_margin=True)
