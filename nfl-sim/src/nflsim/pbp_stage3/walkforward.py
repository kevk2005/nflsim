"""Walk-forward splits for props rule v2.1 (user 2026-12-06; docs/joint_completion_yac_plan.md Phase A).

NFLSIM_WF_SEASON=<s> switches Stage 2 and Stage 3 to the split for season s; unset, nothing changes:
- engine config config/walkforward/pbp_engine_<s>.toml (pbp_engine.fit with the same switch: Stage 2 tuned on F);
- Stage 3 config config/walkforward/pbp_stage3_<s>.toml and on-field config pbp_stage3_onfield_<s>.toml: every
  Stage 3 reader AND fitter goes through backtest.S3_CFG / ONFIELD_CFG, so fitters write their split's file;
- fit screens (no NFLSIM_S3_HOLDOUT): the chg / ctl groups drawn from F = s-3 .. s-1, outputs diagnostics/stage3/wf/<s>/fit;
- test season (NFLSIM_S3_HOLDOUT=<s> as well): outputs diagnostics/stage3/wf/<s> (what props_rule_v2 reads).
Each fitter takes its window from fit(default); availability from fit_availability(default) (2021 never used).
"""
from __future__ import annotations

import os

from nflsim.pbp_engine.data import ROOT

SEASON = int(os.environ.get("NFLSIM_WF_SEASON") or 0) or None
AVAILABILITY_EXCLUDE = {2021}   # props rule v2.1: the one documented exclusion
CFG_DIR = ROOT / "config" / "walkforward"
OUT_DIR = ROOT / "diagnostics" / "stage3" / "wf"


def prior(s: int) -> tuple[int, ...]:
    return (s - 3, s - 2, s - 1)


def fit(default):
    """The fit window: the split's 3 prior seasons, or the default when no split is set."""
    return prior(SEASON) if SEASON else tuple(default)


def check(default):
    """Check seasons used by some fitters' reports. Inside a split there is no later season to check on: the last fit
    season is reported (in sample, diagnostics only; never used to choose)."""
    return (SEASON - 1,) if SEASON else tuple(default)


def fit_availability(default):
    """Split: the 3 prior seasons minus 2021 (rule v2.1). No split: the default, unchanged."""
    return tuple(x for x in prior(SEASON) if x not in AVAILABILITY_EXCLUDE) if SEASON else tuple(default)


def engine_cfg():
    return CFG_DIR / f"pbp_engine_{SEASON}.toml"


def stage3_cfg():
    return CFG_DIR / f"pbp_stage3_{SEASON}.toml"


def onfield_cfg():
    return CFG_DIR / f"pbp_stage3_onfield_{SEASON}.toml"
