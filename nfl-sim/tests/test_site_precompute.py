"""Server job: quiet windows, slate, and what re-runs when."""
import pandas as pd
import pytest

from nflsim import site_precompute as J
from nflsim import site_results as SR

QUIET = [{"time": "10:45-11:30"},
         {"time": "11:30-13:15", "days": ["Tue", "Wed"], "light": True},
         {"time": "13:55-16:15", "days": ["Sat"], "light": True}]


@pytest.mark.parametrize("ts,state", [
    ("2026-12-08T10:44Z", ""), ("2026-12-08T10:45Z", "full"), ("2026-12-08T11:29Z", "full"),
    ("2026-12-08T11:30Z", "light"),        # Tuesday: forward jobs
    ("2026-12-10T11:30Z", ""),             # Thursday: no forward jobs
    ("2026-12-12T14:00Z", "light"),        # Saturday
    ("2026-12-13T14:00Z", ""),             # Sunday
])
def test_quiet_windows(ts, state):
    assert J.quiet_state(pd.Timestamp(ts), QUIET) == state


def test_config_has_the_refresh_window_and_fixed_sims():
    from nflsim import site_odds as SO
    cfg = SO.load_config()
    assert J.quiet_state(pd.Timestamp("2026-12-09T11:00Z"), cfg["job"]["quiet"]) == "full"
    assert cfg["sim"]["n_sims"] == 10000 and cfg["sim"]["seed"] == 0
    assert cfg["sim"]["modes"] == ["independent", "market_anchored"]


def _games():
    k = pd.to_datetime(["2026-12-11T01:15Z", "2026-12-13T18:00Z", "2026-12-15T01:15Z", "2026-12-18T01:15Z"], utc=True)
    return pd.DataFrame({"game_id": ["14_A", "14_B", "14_C", "15_A"], "season": 2026, "week": [14, 14, 14, 15],
                         "home_team": ["H1", "H2", "H3", "H4"], "away_team": ["A1", "A2", "A3", "A4"], "kickoff": k})


def test_slate_is_next_week_not_kicked_off():
    g = _games()
    assert list(J.slate(g, pd.Timestamp("2026-12-09T00:00Z"))["game_id"]) == ["14_A", "14_B", "14_C"]
    # Thursday game kicked off: stays frozen, the rest of week 14 still runs
    assert list(J.slate(g, pd.Timestamp("2026-12-12T00:00Z"))["game_id"]) == ["14_B", "14_C"]
    assert list(J.slate(g, pd.Timestamp("2026-12-16T00:00Z"))["game_id"]) == ["15_A"]


def _board(spread, total, price=-110):
    return pd.DataFrame({
        "rid": ["s", "t"], "price": [price, -110], "book_p": [0.5, 0.5], "offered": True, "modal": True,
        "alternate": False, "base_key": ["spreads", "totals"], "sel_side": ["h1", "over"],
        "point": [spread, total], "book_p_vig": False, "bk_draftkings": [f"{spread}", f"{total}"]})


def _manifest(line, data="d1", fp=None, n=10000):
    m = {"games": {"14_A": {"board_fp": fp, "modes": {
        mode: {"n_sims": n, "seed": 0, "job_version": J.JOB_VERSION, "data_refreshed_at": data,
               "anchor_line": line} for mode in ("independent", "market_anchored")}}}}
    return m


CFG = {"sim": {"n_sims": 10000, "seed": 0, "modes": ["independent", "market_anchored"]}}


def _plan(manifest, board, data="d1", force=False):
    g = _games().iloc[:1]
    return {(t["mode"], t["kind"], t["why"]) for t in J.plan(manifest, g, {"14_A": board}, CFG, data, force)}


def test_nothing_changed_nothing_runs():
    b = _board(-3.0, 44.5)
    assert _plan(_manifest([-3.0, 44.5], fp=SR.board_fingerprint(b)), b) == set()


def test_line_move_reruns_anchored_only():
    b = _board(-3.5, 44.5)
    p = _plan(_manifest([-3.0, 44.5], fp="old"), b)
    assert p == {("market_anchored", "sim", "line moved"), (None, "price", "odds changed")}


def test_price_only_change_reprices_without_simulating():
    b = _board(-3.0, 44.5, price=-115)
    p = _plan(_manifest([-3.0, 44.5], fp=SR.board_fingerprint(_board(-3.0, 44.5))), b)
    assert p == {(None, "price", "odds changed")}


def test_data_refresh_reruns_both_modes():
    b = _board(-3.0, 44.5)
    p = _plan(_manifest([-3.0, 44.5], fp=SR.board_fingerprint(b)), b, data="d2")
    assert p == {("independent", "sim", "data refresh"), ("market_anchored", "sim", "data refresh")}


def test_settings_change_reruns():
    b = _board(-3.0, 44.5)
    p = _plan(_manifest([-3.0, 44.5], fp=SR.board_fingerprint(b), n=2000), b)
    assert {x[2] for x in p} == {"settings"}
