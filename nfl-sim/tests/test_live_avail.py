"""Availability input fix (pbp-v2-avail / pbp-v2.1-avail): roster-status rule."""
from nflsim import players as PLY


def test_unavailable_status_rule():
    unav = {(2026, "MIA", "p1"): [(5, "ACT"), (6, "RES")],          # placed on IR in week 6
            (2026, "MIA", "p2"): [(7, "INA"), (8, "ACT")],          # game-day inactive week 7 only
            (2026, "MIA", "p3"): [(9, "ACT")]}
    f = PLY._unavailable_status
    assert f(unav, 2026, 5, "MIA", "p1") is None
    assert f(unav, 2026, 6, "MIA", "p1") == "RES"
    assert f(unav, 2026, 9, "MIA", "p1") == "RES"                   # carried forward (week 9 not published)
    assert f(unav, 2026, 7, "MIA", "p2") == "INA"
    assert f(unav, 2026, 8, "MIA", "p2") is None
    unav[(2026, "MIA", "p4")] = [(13, "INA")]
    assert f(unav, 2026, 14, "MIA", "p4") is None                   # INA never carries forward
    assert f(unav, 2026, 9, "MIA", "p3") is None
    assert f(unav, 2026, 9, "BUF", "p1") is None                    # other team: no row
    assert f(unav, 2026, 4, "MIA", "p1") is None                    # no status yet
    unav[(2026, "MIA", "p5")] = [(13, "DEV")]
    unav[(2026, "MIA", "p6")] = [(13, "CUT")]
    assert f(unav, 2026, 13, "MIA", "p5") == "DEV"                  # same week: any non-ACT status
    assert f(unav, 2026, 14, "MIA", "p5") is None                   # carried: reserve lists only (avail2)
    assert f(unav, 2026, 14, "MIA", "p6") is None


def test_rule_off_before_2026(tmp_path, monkeypatch):
    assert PLY._roster_unavailable([2019, 2024, 2025]) == {}
