"""--dry-run (user 2026-12-06): fresh rosters / injuries like the real run, ghost check, no alerts, no pings."""
import importlib

import pytest

from nflsim import forward_odds as FO
from nflsim import live_avail as LA
from nflsim.pbp_stage3 import forward_v2_job as J2

JOBS = ["forward_v2_job", "forward_v21_job", "forward_v22_job"]


@pytest.fixture
def env(monkeypatch):
    calls = {"prepare": 0, "ghost": 0}
    monkeypatch.setattr(LA, "prepare", lambda season, log: calls.__setitem__("prepare", calls["prepare"] + 1) or {})
    monkeypatch.setattr(LA, "ghost_check", lambda season, week, log: calls.__setitem__("ghost", calls["ghost"] + 1))
    monkeypatch.setattr(J2, "check_memory", lambda *a, **k: None)
    monkeypatch.setattr(J2, "v1_running", lambda: False)
    monkeypatch.setattr(J2.FW, "coming_week", lambda season, now: 14)

    def no_send(*a, **k):
        raise AssertionError("dry run must not send")
    monkeypatch.setattr(FO, "alert", no_send)
    monkeypatch.setattr(FO, "_post", no_send)
    monkeypatch.setattr(J2.FW, "_run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("dry run must not run commands")))
    return calls


@pytest.mark.parametrize("job", JOBS)
@pytest.mark.parametrize("final", [True, False])
def test_saturday_dry_run_fetches_fresh_and_never_alerts(env, monkeypatch, job, final):
    m = importlib.import_module(f"nflsim.pbp_stage3.{job}")
    if hasattr(m, "others_running"):
        monkeypatch.setattr(m, "others_running", lambda: [])
    monkeypatch.setattr(J2, "injuries_final", lambda season, week, log: final)
    assert m.main(["--dry-run", "--saturday"]) == 0
    assert env["prepare"] == 1                         # fresh fetch, as the real run
    assert env["ghost"] == (1 if final else 0)         # not final: skipped, logged, not sent


@pytest.mark.parametrize("job", JOBS)
def test_tuesday_dry_run(env, monkeypatch, job):
    m = importlib.import_module(f"nflsim.pbp_stage3.{job}")
    if hasattr(m, "others_running"):
        monkeypatch.setattr(m, "others_running", lambda: [])
    assert m.main(["--dry-run"]) == 0
    assert env["prepare"] == 1 and env["ghost"] == 1


@pytest.mark.parametrize("job", JOBS)
def test_dry_run_failure_is_logged_not_sent(env, monkeypatch, job):
    m = importlib.import_module(f"nflsim.pbp_stage3.{job}")
    if hasattr(m, "others_running"):
        monkeypatch.setattr(m, "others_running", lambda: [])
    monkeypatch.setattr(LA, "prepare", lambda season, log: (_ for _ in ()).throw(RuntimeError("fetch failed")))
    assert m.main(["--dry-run"]) == 1
