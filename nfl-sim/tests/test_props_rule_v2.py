"""Props rule v2 (walk-forward, frozen at tag props-rule-v2): manifests enforce fits on the 3 prior seasons; the judge
passes an identical candidate and fails a clearly worse one."""
import json

import numpy as np
import polars as pl
import pytest

from nflsim.pbp_stage3 import props_rule_v2 as R2
from nflsim.pbp_stage3 import v22_eval as VE


def test_fixed_sections_must_be_the_original_constants(tmp_path):
    _write_manifest(tmp_path, 2025, [2022, 2023, 2024], [2022, 2023, 2024], [2022, 2023, 2024])
    R2.check_manifest(2025, tmp_path)
    m = json.loads((tmp_path / "2025" / "manifest.json").read_text())
    m["fixed_sections"]["run_ypc_shrink"] = [2022, 2023, 2024]
    (tmp_path / "2025" / "manifest.json").write_text(json.dumps(m))
    with pytest.raises(SystemExit):
        R2.check_manifest(2025, tmp_path)
    assert R2.SEASONS == [2024, 2025] and R2.POOLED == "pooled 2024-25"


def _write_manifest(root, s, eng, s3, av, ko=None):
    (root / str(s)).mkdir(parents=True, exist_ok=True)
    ko = ko if ko is not None else [2025]
    (root / str(s) / "manifest.json").write_text(json.dumps({"season": s, "engine_fit_seasons": eng, "stage3_fit_seasons": s3,
                                                            "availability_fit_seasons": av, "kickoff_fit_seasons": ko,
                                                            "fixed_sections": dict(R2.FIXED_SECTIONS),
                                                            "data_seasons": {"usage_shares": s3, "availability": av}}))


def test_manifest_must_be_three_prior_seasons(tmp_path):
    _write_manifest(tmp_path, 2024, [2021, 2022, 2023], [2021, 2022, 2023], [2022, 2023])     # 2021 out: allowed
    R2.check_manifest(2024, tmp_path)
    _write_manifest(tmp_path, 2025, [2022, 2023, 2024], [2022, 2023, 2024], [2022, 2023, 2024])
    R2.check_manifest(2025, tmp_path)
    _write_manifest(tmp_path, 2024, [2021, 2022, 2023], [2021, 2022, 2023], [2021, 2022, 2023])  # must drop 2021
    with pytest.raises(SystemExit):
        R2.check_manifest(2024, tmp_path)
    _write_manifest(tmp_path, 2025, [2022, 2023, 2024], [2022, 2023, 2024], [2023, 2024])  # no other exclusion
    with pytest.raises(SystemExit):
        R2.check_manifest(2025, tmp_path)
    _write_manifest(tmp_path, 2023, [2020, 2021, 2022], [2019, 2020, 2021, 2022], [2020, 2022])   # Stage 3 too long
    with pytest.raises(SystemExit):
        R2.check_manifest(2023, tmp_path)
    with pytest.raises(SystemExit):
        R2.check_manifest(2026, tmp_path)                                            # missing
    _write_manifest(tmp_path, 2025, [2022, 2023, 2024], [2022, 2023, 2024], [2022, 2023, 2024], [2022, 2023, 2024])
    with pytest.raises(SystemExit):                                                  # 2025 kickoffs: exception only
        R2.check_manifest(2025, tmp_path)
    _write_manifest(tmp_path, 2024, [2021, 2022, 2023], [2021, 2022, 2023], [2022, 2023], [2021, 2022, 2023])
    with pytest.raises(SystemExit):                                                  # v2.3: 2024 uses the 2025 tables
        R2.check_manifest(2024, tmp_path)


def _synthetic(shift=0.0):
    rng = np.random.default_rng(3)
    rows = []
    for s in R2.SEASONS:
        for g in range(60):
            for t in ("A", "B"):
                gid = f"{s}_{g:02d}"
                for st in VE.PROPS:
                    m = rng.uniform(2, 80)
                    rows.append((gid, t, s, st, m + (shift if st == "QB1_pass_yds" else 0.0), 25.0, m + rng.normal(0, 5)))
                for c in VE.CATCH:
                    tg = float(rng.integers(3, 10))
                    rows.append((gid, t, s, f"{c}_targets", tg, 4.0, tg))
                    rows.append((gid, t, s, f"{c}_rec", 0.65 * tg, 3.0, float(rng.binomial(int(tg), 0.65))))
    return pl.DataFrame(rows, schema=["game_id", "team", "season", "stat", "mean", "var", "actual"], orient="row")


def test_judge_identical_passes_and_shift_fails():
    d0 = _synthetic()
    same = R2.judge(d0, d0, "same", np.random.default_rng(0))
    assert not any(r[6] for r in same) and not any(r[5] for r in same)
    worse = R2.judge(d0, _synthetic(shift=8.0), "worse", np.random.default_rng(0))
    qb = [r for r in worse if r[0] == "QB1_pass_yds"][0]
    assert qb[5] and qb[6]
    assert VE.ERAS == {"2019-22": (2019, 2022), "2023-24": (2023, 2024)}      # v1's eras restored


def test_fixed_sections_agree_with_walkforward():
    from nflsim.pbp_stage3 import walkforward as W
    assert W.FIXED_SECTIONS == R2.FIXED_SECTIONS and set(W.FIXED_VALUES) == set(R2.FIXED_SECTIONS)
    assert "not walk-forward-clean" in R2.CAVEAT


def test_data_coverage_must_match_the_label(tmp_path):
    _write_manifest(tmp_path, 2025, [2022, 2023, 2024], [2022, 2023, 2024], [2022, 2023, 2024])
    R2.check_manifest(2025, tmp_path)
    m = json.loads((tmp_path / "2025" / "manifest.json").read_text())
    for bad in ({"usage_shares": [2022, 2023]}, {}):      # a season missing from the fit rows; no record at all
        m["data_seasons"] = bad
        (tmp_path / "2025" / "manifest.json").write_text(json.dumps(m))
        with pytest.raises(SystemExit):
            R2.check_manifest(2025, tmp_path)
