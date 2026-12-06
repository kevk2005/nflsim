"""forward_odds: timing, per-run cap, no repeat pulls, key never stored. Fake transport, no network."""
import argparse
import json

import pandas as pd
import pytest

from nflsim import forward_odds as FO
from nflsim import odds_feed as OF

KEY = "SECRETKEY123"
NOW = pd.Timestamp("2026-12-06T16:45:00Z")          # Sunday 11:45 ET


def _sched():
    rows = [("2026_13_DET_ATL", 13, "ATL", "DET", "2026-12-06", "13:00"),   # 75 min away
            ("2026_13_HOU_PIT", 13, "PIT", "HOU", "2026-12-06", "20:20"),
            ("2026_14_DAL_PHI", 14, "PHI", "DAL", "2026-12-13", "13:00")]
    s = pd.DataFrame(rows, columns=["game_id", "week", "home_team", "away_team", "gameday", "gametime"])
    s["season"], s["game_type"] = 2026, "REG"
    s["gameday"] = pd.to_datetime(s["gameday"])
    s["kickoff_utc"] = (pd.to_datetime(s["gameday"].dt.strftime("%Y-%m-%d") + " " + s["gametime"])
                        .dt.tz_localize(FO.ET).dt.tz_convert("UTC"))
    return s


def _event(gid, sched):
    r = sched.set_index("game_id").loc[gid]
    return {"id": f"ev_{gid}", "home_team": OF.ABBR_TO_NAME[r.home_team], "away_team": OF.ABBR_TO_NAME[r.away_team],
            "commence_time": r.kickoff_utc.isoformat().replace("+00:00", "Z")}


class Fake:
    def __init__(self, sched):
        self.sched, self.calls = sched, []

    def __call__(self, url):
        self.calls.append(url)
        path = url.split("?")[0].replace(OF.BASE, "")
        if path == "/v4/sports":
            return 200, b"[]", {"x-requests-last": "0", "x-requests-remaining": "19000"}
        if path.endswith("/events"):
            return 200, json.dumps([_event(g, self.sched) for g in self.sched.game_id]).encode(), {"x-requests-last": "0", "x-requests-remaining": "19000"}
        if "/events/" in path:
            gid = path.split("/events/ev_")[1].split("/")[0]
            ev = {**_event(gid, self.sched), "bookmakers": [{"key": "draftkings", "markets": [
                {"key": "player_pass_yds", "outcomes": [
                    {"name": "Over", "description": "Jared Goff", "point": 255.5, "price": -115},
                    {"name": "Under", "description": "Jared Goff", "point": 255.5, "price": -105}]},
                {"key": "player_anytime_td", "outcomes": [{"name": "Yes", "description": "Sam LaPorta", "price": 150}]}]}]}
            return 200, json.dumps(ev).encode(), {"x-requests-last": "2", "x-requests-remaining": "18998"}
        if path.endswith("/odds"):
            return 200, b"[]", {"x-requests-last": "3", "x-requests-remaining": "18995"}
        raise AssertionError(path)


@pytest.fixture
def env(tmp_path, monkeypatch):
    sched = _sched()
    monkeypatch.setattr(FO, "odir", lambda season: tmp_path / "fo" / str(season))
    monkeypatch.setattr(FO, "schedule", lambda season: sched)
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text(json.dumps({"month": NOW.strftime("%Y-%m"), "category": "free", "remaining": 19000,
                                  "actual": 0}) + "\n")
    fake = Fake(sched)
    client = OF.Client(budget=OF.Budget(ledger_path=ledger), transport=fake, key=KEY)
    return sched, client, fake, tmp_path, ledger


def _args(**kw):
    d = dict(auto=True, early=False, close=False, week=None, game_id=None, season=2026, max_credits=None,
             dry_run=False, no_schedule_refresh=True)
    d.update(kw)
    return argparse.Namespace(**d)


def test_close_window_and_late_catch_up():
    sched = _sched()
    st = {"early": {}, "close": {}}
    ev = _event("2026_13_DET_ATL", sched)
    for mins, due, late in ((100, False, None), (90, True, False), (75, True, False), (60, True, False),
                            (30, True, True), (5, False, None)):
        now = pd.Timestamp(ev["commence_time"]) - pd.Timedelta(minutes=mins)
        d = FO.close_due([ev], sched, now, st)
        assert bool(d) == due
        if due:
            assert d[0][2] == late


def test_close_pull_once_per_game(env):
    sched, client, fake, tmp, _ = env
    r = FO.plan_and_run(_args(), now=NOW, client=client, log=lambda *a: None)
    assert r["pulled"] == [("close", "2026_13_DET_ATL"), ("close", "lines")]
    assert r["spent"] == 2 + 3 and r["cap"] == FO.PROP_EST + FO.LINES_EST
    props = pd.read_parquet(tmp / "fo" / "2026" / "market_props.parquet")
    assert set(props["stat"]) == {"pass_yds", "anytime_td"} and props["fair_prob"].notna().sum() == 2
    paid = [u for u in fake.calls if "/odds" in u]
    r2 = FO.plan_and_run(_args(), now=NOW + pd.Timedelta(minutes=15), client=client, log=lambda *a: None)
    assert r2["pulled"] == [] and [u for u in fake.calls if "/odds" in u] == paid


def test_run_cap_stops_before_any_paid_call(env):
    sched, client, fake, tmp, _ = env
    with pytest.raises(FO.RunCapReached):
        FO.plan_and_run(_args(max_credits=5), now=NOW, client=client, log=lambda *a: None)
    assert not [u for u in fake.calls if "/odds" in u]


def test_hard_ceiling():
    assert FO.RunCap(10_000).limit == FO.HARD_CEILING == 250


def test_early_only_tuesday_morning_once(env):
    sched, client, fake, tmp, _ = env
    tue = pd.Timestamp("2026-12-08T14:00:00Z")      # Tuesday 09:00 ET
    st = {"early": {}, "close": {}}
    assert FO.early_due(tue, st, 14) and not FO.early_due(tue + pd.Timedelta(hours=4), st, 14)
    assert not FO.early_due(tue + pd.Timedelta(days=1), st, 14)
    r = FO.plan_and_run(_args(), now=tue, client=client, log=lambda *a: None)
    assert ("early", "2026_14_DAL_PHI") in r["pulled"] and r["early_week"] == 14
    r2 = FO.plan_and_run(_args(), now=tue + pd.Timedelta(minutes=15), client=client, log=lambda *a: None)
    assert r2["pulled"] == []


def test_nothing_due_makes_no_paid_call(env):
    sched, client, fake, tmp, _ = env
    r = FO.plan_and_run(_args(), now=pd.Timestamp("2026-12-09T20:00:00Z"), client=client, log=lambda *a: None)
    assert r["pulled"] == [] and not fake.calls


def test_dry_run_makes_no_paid_call(env):
    sched, client, fake, tmp, _ = env
    r = FO.plan_and_run(_args(dry_run=True), now=NOW, client=client, log=lambda *a: None)
    assert r["worst_case"] == FO.PROP_EST + FO.LINES_EST and not [u for u in fake.calls if "/odds" in u]


def test_api_key_never_written(env):
    sched, client, fake, tmp, ledger = env
    FO.plan_and_run(_args(), now=NOW, client=client, log=lambda *a: None)
    for p in list((tmp / "fo").rglob("*")) + [ledger]:
        if p.is_file():
            assert KEY.encode() not in p.read_bytes(), p


def test_schedule_refresh_once_a_day(env, monkeypatch):
    sched, client, fake, tmp, _ = env
    calls = []
    monkeypatch.setattr(FO, "refresh_schedule",
                        lambda season, st, now: (calls.append(1), st.__setitem__("schedule_day", "x")) if st.get("schedule_day") != "x" else None)
    idle = pd.Timestamp("2026-12-09T20:00:00Z")
    for k in range(3):
        FO.plan_and_run(_args(no_schedule_refresh=False), now=idle + pd.Timedelta(minutes=15 * k), client=client, log=lambda *a: None)
    assert len(calls) == 1


def test_final_window():
    sched = _sched()
    ev = _event("2026_13_DET_ATL", sched)
    for mins, due in ((20, False), (15, True), (12, True), (8, True), (7, False), (2, False)):
        now = pd.Timestamp(ev["commence_time"]) - pd.Timedelta(minutes=mins)
        assert bool(FO.final_due([ev], sched, now, {"early": {}, "close": {}})) == due
    assert not FO.final_due([ev], sched, pd.Timestamp(ev["commence_time"]) - pd.Timedelta(minutes=10),
                            {"final": {"2026_13_DET_ATL": "x"}})


def test_final_pull_once_per_game_and_keeps_close(env):
    sched, client, fake, tmp, _ = env
    ko = sched.set_index("game_id").loc["2026_13_DET_ATL", "kickoff_utc"]
    fa = lambda now: FO.plan_and_run(_args(auto=False, final=True), now=now, client=client, log=lambda *a: None)
    assert fa(ko - pd.Timedelta(minutes=40))["pulled"] == [] and not fake.calls      # nothing near: no call at all
    r = fa(ko - pd.Timedelta(minutes=11))
    assert r["pulled"] == [("final", "2026_13_DET_ATL"), ("final", "lines")] and r["mode"] == "final"
    assert fa(ko - pd.Timedelta(minutes=8.5))["pulled"] == []                          # once per game
    st = json.loads((tmp / "fo" / "2026" / "state.json").read_text())
    assert "2026_13_DET_ATL" in st["final"] and st["close"] == {}                       # close state untouched
    props = pd.read_parquet(tmp / "fo" / "2026" / "market_props.parquet")
    assert set(props["pull"]) == {"final"}
    assert any(p.name.startswith("final_2026_13_DET_ATL_") for p in (tmp / "fo" / "2026" / "raw").iterdir())
