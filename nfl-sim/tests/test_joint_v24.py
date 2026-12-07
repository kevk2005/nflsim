"""Phase B joint fix: fits read only the split's F seasons; J2 weights the fit seasons 1 / 2 / 4."""
import os
import subprocess
import sys

import polars as pl


def test_weights_and_fit_window():
    env = dict(os.environ, NFLSIM_WF_SEASON="2025")
    env.pop("NFLSIM_S3_HOLDOUT", None)
    code = ("from nflsim.pbp_stage3 import joint_v24 as J; print(J.F, J.WEIGHTS['j2'], J.WEIGHTS['j1'], J.FIT.as_posix())")
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True).stdout.strip()
    assert out.startswith("[2022, 2023, 2024] {2022: 1.0, 2023: 2.0, 2024: 4.0} {2022: 1.0, 2023: 1.0, 2024: 1.0}")
    assert out.endswith("wf/2025/fit/screen")


def test_weighted_catch_rate():
    from nflsim.pbp_stage3 import joint_v24 as J
    rows = []
    for s, rec, tgt in ((2022, 1.0, 2.0), (2024, 3.0, 4.0)):
        for st, v in (("WR1_rec", rec), ("WR1_targets", tgt)):
            rows.append({"season": s, "stat": st, "mean": v, "actual": v, "played": "normal"})
    d = pl.DataFrame(rows)
    assert abs(J.catch(d, ["WR1"])[0] - 4 / 6) < 1e-12
    assert abs(J.catch(d, ["WR1"], {2022: 1.0, 2024: 4.0})[0] - 13 / 18) < 1e-12
