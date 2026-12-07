"""Mode play_by_play_v2.2: stored v2.2 forward files -> app numbers (no simulation)."""
import numpy as np
import pandas as pd

from nflsim import site_v22 as V
from nflsim.markets import Leg

GID = "2026_13_BUF_NE"


def _write(d, tag, wp, predicted_on, pct_shift=0.0):
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{"game_id": GID, "home_team": "NE", "away_team": "BUF", "anc_wp": wp, "anc_margin": -9.6,
                   "anc_total": 45.0, "anc_home_pts": 17.7, "model": "v2.2", "mode": "saturday",
                   "engine": "pbp-forward-v2.2.1", "frozen": True, "commit": "1f2f8ca", "predicted_on": predicted_on,
                   "sims": 4000, "information_as_of": "x"}]).to_csv(d / f"{tag}_games.csv", index=False)
    base = {"game_id": GID, "team": "NE", "slot": "WR1", "player_id": "00-1", "player": "A", "p_active": 1.0}
    pd.DataFrame([{**base, "stat": "anytime_td", "mean": 0.30, "mean_cal": 0.25},
                  {**base, "stat": "rec", "mean": 5.0, "mean_cal": None}]).to_csv(d / f"{tag}_props.csv", index=False)
    rec = np.repeat(np.arange(0, 10), 10)[:99].astype(float)            # discrete: 10 percentiles per count
    yds = np.linspace(1, 99, 99) + pct_shift                              # continuous
    rows = [{**base, "stat": s, **dict(zip(V.PCTL_COLS, v))} for s, v in (("rec", rec), ("rec_yds", yds))]
    pd.DataFrame(rows).to_csv(d / f"{tag}_prop_pctl.csv", index=False)


def test_newest_run_and_prices(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "FORWARD_DIR", tmp_path)
    d = tmp_path / "2026" / "v2.2"
    _write(d, "week13", 0.30, "2026-12-01")
    _write(d, "week13_sat", 0.22, "2026-12-06", pct_shift=0.5)
    g = V.game(GID)
    assert g["_tag"] == "week13_sat" and g["anc_wp"] == 0.22
    assert V.game("2026_13_KC_LA") is None
    props, pctl = V.player_rows(GID, g["_tag"])
    assert np.allclose(V.leg_prob(Leg("moneyline", "BUF"), g, props, pctl), (0.78, 0.0))
    assert V.leg_prob(Leg("spread", "NE", -8.5), g, props, pctl) is None          # no distribution stored
    assert V.leg_prob(Leg("anytime_td", "yes", None, "00-1"), g, props, pctl) == (0.25, 0.0)   # calibrated
    w, p = V.leg_prob(Leg("receiving_yards", "over", 49.5, "00-1"), g, props, pctl)
    assert abs(w - 0.51) < 1e-9 and p == 0.0                                    # interpolated, shift 0.5
    w, p = V.leg_prob(Leg("receptions", "over", 4.5, "00-1"), g, props, pctl)
    assert abs(w - 0.50) < 1e-9
    w, p = V.leg_prob(Leg("receptions", "under", 5.0, "00-1"), g, props, pctl)   # whole line: push share
    assert abs(w - 0.50) < 1e-9 and abs(p - 0.10) < 1e-9
    assert V.leg_prob(Leg("receptions", "over", 4.5, "00-9"), g, props, pctl) is None   # player not covered
    assert V.leg_prob(Leg("rushing_yards", "over", 4.5, "00-1"), g, props, pctl) is None


def test_missing_folder_is_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "FORWARD_DIR", tmp_path / "nope")
    assert V.runs(2026).empty and V.game(GID) is None
