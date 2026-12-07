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
NESTED = int(os.environ.get("NFLSIM_WF_NESTED") or 0) or None   # nested fit season (backtest.py; wf_fits.run_shrink)
AVAILABILITY_EXCLUDE = {2021}
_RECORDED: set = set()      # sections recorded by this process (first record of a section in a run replaces it)


def record(section: str, seasons) -> None:
    """Data coverage (user 2026-12-07): in a split, union the seasons actually present in a fitter's fit rows into
    diagnostics/stage3/wf/<s>/fit/data_seasons.json; the manifest refuses a section whose seasons differ from its
    label. No-op outside a split (default and live paths unchanged)."""
    if not SEASON:
        return
    import json
    import numpy as np
    f = OUT_DIR / str(SEASON) / "fit" / "data_seasons.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    cur = set(d.get(section, [])) if section in _RECORDED else set()
    cur |= {int(x) for x in np.unique(np.asarray(seasons))}
    _RECORDED.add(section)
    d[section] = sorted(cur)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=1, sort_keys=True))   # props rule v2.1: the one documented exclusion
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


def last(default: int = 2024) -> int:
    """Last season of data the fitters read (input-bug fix, user 2026-12-07): the hard-coded 2024 limit, or in a split
    whose fit seasons end later (the 2026 split, F = 2023-25) its last fit season. Splits ending at or before the
    default keep it, so the default path and the 2024 / 2025 splits are unchanged (their fits use F rows only)."""
    return max(default, SEASON - 1) if SEASON else default


def fit_availability(default):
    """Split: the 3 prior seasons minus 2021 (rule v2.1). No split: the default, unchanged."""
    return tuple(x for x in prior(SEASON) if x not in AVAILABILITY_EXCLUDE) if SEASON else tuple(default)


def engine_cfg():
    return CFG_DIR / f"pbp_engine_{SEASON}.toml"


def stage3_cfg():
    return CFG_DIR / f"pbp_stage3_{SEASON}.toml"


def onfield_cfg():
    return CFG_DIR / f"pbp_stage3_onfield_{SEASON}.toml"


# --------------------------------------------------------------------------- config merge
# Stage 3 writers rebuild the file from their own section on and drop what follows (the config was built in order).
# For a split, every fitter's output is merged over the last complete file instead: sections it wrote replace the
# old ones, keys it does not write (hand-set choices such as usage_shares.chosen_model) are kept, nothing is dropped.
import re as _re

_HDR = _re.compile(r"^\[([^\]]+)\]\s*$")
_KEY = _re.compile(r"^([A-Za-z0-9_.\-\"]+)\s*=")


def _sections(text: str) -> tuple[str, dict]:
    head, secs, cur = [], {}, None
    for line in text.splitlines():
        m = _HDR.match(line)
        if m:
            cur = m.group(1)
            secs[cur] = [line]
        elif cur is None:
            head.append(line)
        else:
            secs[cur].append(line)
    return "\n".join(head), {k: "\n".join(v).rstrip("\n") for k, v in secs.items()}


def _keys(body: str) -> dict:
    out = {}
    for line in body.splitlines()[1:]:
        m = _KEY.match(line)
        if m:
            out[m.group(1)] = line
    return out


def merge(base_text: str, new_text: str) -> str:
    """base: the last complete split config; new: the file a fitter just wrote."""
    import tomllib
    head, base = _sections(base_text)
    _, new = _sections(new_text)
    out = dict(base)
    for name, body in new.items():
        if name in base and body != base[name]:
            have = _keys(body)
            keep = [ln for k, ln in _keys(base[name]).items() if k not in have]
            body = body + ("\n" + "\n".join(["# kept from before the refit (not written by the fitter):"] + keep) if keep else "")
        out[name] = body
    text = head.rstrip("\n") + "\n\n" + "\n\n".join(out.values()) + "\n"
    tomllib.loads(text)
    return text


def _merge_cli(argv=None) -> int:
    """python -m nflsim.pbp_stage3.walkforward --merge <base copy>: merge the split's Stage 3 file over <base copy>."""
    import sys
    a = argv or sys.argv[1:]
    from pathlib import Path
    base = Path(a[a.index("--merge") + 1]).read_text(encoding="utf-8")
    f = stage3_cfg()
    f.write_text(merge(base, f.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"merged {f.name}")
    return 0




# --------------------------------------------------------------------------- manifest (props rule v2.2)
# Stage 3 sections the test path (v2.2 + V1: plain_av_dir_pm_gs4_cu12_tf) reads; each must be fit on F
# props rule v2.4 (user 2026-12-06): shared fixed constants. pass_mix, run shrink, shared game factor and TD calibration
# use the LIVE v2.2 values (config/pbp_stage3.toml at tag pbp-forward-v2.2.1), identical in the baseline and every
# candidate, in every split, never refit. They are NOT walk-forward-clean (docs/era_decision.md): acceptable because the
# rule judges baseline-vs-candidate differences, both sides use the same values, and the joint fix does not change them.
# {section: {key: value}} as the split's screen runs read them; FIXED_SECTIONS = {section: the source fit's seasons}.
FIXED_VALUES = {
    "run_ypc_shrink": {"k": 0.21},                                  # [run_ypc_shrink] k (fit 2019-22)
    "shared_game_factor": {"sd_backtest": 0.053},                   # live sd_live (fit 2019-25); remeasure reads sd_backtest
    "pass_mix": {"k": 1.0, "sigma": 0.2007},                        # [pass_mix_live] (fit 2019-24, live engine)
    "td_calibration": {"RB2": [-0.3472, 0.9349]},                   # [td_calibration] (fit 2019-22)
}
FIXED_SECTIONS = {"run_ypc_shrink": [2019, 2020, 2021, 2022], "shared_game_factor": [2019, 2020, 2021, 2022, 2023, 2024, 2025],
                  "pass_mix": [2019, 2020, 2021, 2022, 2023, 2024], "td_calibration": [2019, 2020, 2021, 2022]}
FIXED_SOURCE = "live v2.2 (config/pbp_stage3.toml at tag pbp-forward-v2.2.1)"


def fix_sections(s: int) -> None:
    """Replace the fixed sections of split s's Stage 3 config with the v2.4 shared constants (whole sections)."""
    import re
    f = CFG_DIR / f"pbp_stage3_{s}.toml"
    t = f.read_text(encoding="utf-8")
    for name, vals in FIXED_VALUES.items():
        t = re.sub(rf"(?ms)^\[{name}\]\n.*?(?=^\[|\Z)", "", t)
        body = [f"[{name}]", f"# SHARED FIXED CONSTANT (props rule v2.4, user 2026-12-06): {FIXED_SOURCE}; not refit, not",
                "# walk-forward-clean (docs/era_decision.md); identical in baseline and candidates.",
                f'fixed = "{FIXED_SOURCE}"', f"fit_seasons = {FIXED_SECTIONS[name]}"]
        body += [f"{k} = {v}" for k, v in vals.items()]
        t = t.rstrip("\n") + "\n\n" + "\n".join(body) + "\n"
    f.write_text(t, encoding="utf-8")
TEST_SECTIONS = ["qb_ratings", "qb_c_walk", "snap_slots", "usage_buckets", "usage_shares", "usage_calibration",
                 "usage_calibration_av", "ypt_calibration", "qb_scramble", "goal_line_usage", "q_active",
                 "share_noise", "catch_up"]
KICKOFF_EXCEPTION = {2023: [2025], 2024: [2025], 2025: [2025]}   # props rule v2.2 (2025) / v2.3 (2023, 2024)


def manifest_problems(s: int) -> tuple[dict, list[str]]:
    import tomllib
    F = list(prior(s))
    av = [x for x in F if x not in AVAILABILITY_EXCLUDE]
    eng = tomllib.loads((CFG_DIR / f"pbp_engine_{s}.toml").read_text(encoding="utf-8"))
    s3 = tomllib.loads((CFG_DIR / f"pbp_stage3_{s}.toml").read_text(encoding="utf-8"))
    bad = []
    want = lambda name, got, exp: bad.append(f"{name}: {got} != {exp}") if got != exp else None
    want("engine meta.seasons", eng["meta"]["seasons"], F)
    for k in ("team_ratings", "team_tendencies"):
        want(f"engine {k}.tune_seasons", eng[k]["tune_seasons"], [F[0], F[-1]])
    want("engine team_terms.fit_window", eng["team_terms"]["fit_window"], [F[0], F[-1]])
    want("engine team_terms.league_pace.tune_seasons", eng["team_terms"]["league_pace"]["tune_seasons"], [F[0], F[-1]])
    for k, v in eng["team_terms"]["seasons_used"].items():
        if not set(v) <= set(F):
            bad.append(f"engine team_terms.seasons_used.{k}: {v} outside {F}")
    ko = KICKOFF_EXCEPTION.get(s, F)
    if s >= 2026:     # final-look splits are not judged: kickoffs = the 2025+ seasons inside F (recorded as they are)
        ko = eng["kickoff"]["seasons"]
        if not set(ko) <= set(F):
            bad.append(f"engine kickoff.seasons {ko} outside {F}")
    want("engine kickoff.seasons", eng["kickoff"]["seasons"], ko)
    for name in TEST_SECTIONS:
        if name not in s3:
            bad.append(f"stage3 [{name}] missing")
            continue
        want(f"stage3 [{name}].fit_seasons", s3[name].get("fit_seasons"), F)
    onf = tomllib.loads((CFG_DIR / f"pbp_stage3_onfield_{s}.toml").read_text(encoding="utf-8"))
    want("on-field meta.seasons", onf["meta"]["seasons"], F)
    for name, vals in FIXED_VALUES.items():
        sec = s3.get(name, {})
        want(f"stage3 [{name}] (shared fixed constant, rule v2.4)",
             ({k: sec.get(k) for k in vals}, sec.get("fit_seasons")), (vals, FIXED_SECTIONS[name]))
    want("stage3 [availability].fit_seasons", s3.get("availability", {}).get("fit_seasons"), av)
    cov = coverage(s)
    want("stage3 [qb_c_walk].enabled (off in splits, as v2.2 + V1; user 2026-12-07)", s3.get("qb_c_walk", {}).get("enabled"), False)
    cov.pop("qb_c_walk", None)      # disabled: not read by the test path, so its fit rows are not checked
    for name in COVERAGE_SECTIONS:
        if name == "qb_c_walk":
            continue
        exp = av if name == "availability" else F
        want(f"data coverage [{name}] (seasons in the fit rows)", cov.get(name), exp)
    m = {"season": s, "engine_fit_seasons": F, "stage3_fit_seasons": F, "availability_fit_seasons": av,
         "kickoff_fit_seasons": ko, "fixed_sections": FIXED_SECTIONS, "data_seasons": cov, "engine_config": f"config/walkforward/pbp_engine_{s}.toml",
         "stage3_config": f"config/walkforward/pbp_stage3_{s}.toml"}
    return m, bad


COVERAGE_SECTIONS = [x for x in TEST_SECTIONS if x != "qb_c_walk"] + ["qb_c_walk", "availability"]


def coverage(s: int) -> dict:
    """{section: seasons actually present in its fit data}: the fitters' records (record()), plus the screen-based
    fits read from their input files: [ypt_calibration] = the plain0 F screens, [catch_up] = the catch-up F screens."""
    import json
    import polars as pl
    fit = OUT_DIR / str(s) / "fit"
    f = fit / "data_seasons.json"
    cov = json.loads(f.read_text()) if f.exists() else {}
    for name, var in (("ypt_calibration", "plain0"), ("catch_up", "plain_av_dir_pm_gs4_cu99_rz")):
        fs = [fit / "screen" / f"usage_{g}_{var}.parquet" for g in ("ctl", "chg")]
        if all(x.exists() for x in fs):
            cov[name] = sorted({int(v) for x in fs for v in pl.read_parquet(x, columns=["season"])["season"].unique()})
    return cov


def write_manifest(s: int) -> dict:
    import json
    m, bad = manifest_problems(s)
    if bad:
        raise SystemExit(f"split {s} is not walk-forward:\n  " + "\n  ".join(bad))
    f = OUT_DIR / str(s) / "manifest.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(m, indent=1))
    return m


if __name__ == "__main__":
    import sys as _sys
    if _sys.argv[1:2] == ["--fix"]:
        fix_sections(int(_sys.argv[2]))
        print("fixed sections written:", list(FIXED_VALUES))
        raise SystemExit(0)
    raise SystemExit(_merge_cli())
