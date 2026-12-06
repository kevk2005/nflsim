"""QB1 passing-yards ladder v1 -> v2 -> v2.1 (user 2026-12-06; report only, nothing fixed).

Each step adds one change on top of the previous one (remeasure variants, holdout group, unanchored token _ua, re-run
per season with that season's holdout config and the _avfix prep):

    NFLSIM_S3_HOLDOUT=<2025|2026> NFLSIM_S3_HOLDOUT_SUFFIX=_avfix NFLSIM_S3_ROLES=<stage3_roles_status_ho.parquet> \\
        python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4 --variants <step>_ua_rs ...
    python -m nflsim.pbp_stage3.qb_ladder [--runtime "..."]

Writes diagnostics/pbp_qb_yards_ladder.md.
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

MD = D.ROOT / "diagnostics" / "pbp_qb_yards_ladder.md"
STEPS = [("lad0", "v1 (forward v1: v1 engine, Stage 2 QB handling)"),
         ("v1", "+ Stage 3 QB term (off_pass shift for QB changes)"),
         ("plain0", "+ Stage 3 touch shares (walk-forward carry / target shares, snap slots), uncalibrated"),
         ("lad3_noyac", "+ share calibration, goal-line usage (split: YAC shift still off)"),
         ("lad3", "+ slot YAC shift (= lad3: calibration + YAC shift + goal line)"),
         ("lad4", "+ per-QB scramble model"),
         ("plain", "+ run-yards matchup shrink (= v2 model)"),
         ("plain_av", "+ availability (surprise inactives, exits, redistribution; full-availability calibration)"),
         ("plain_av_dir", "+ per-game share variation"),
         ("plain_av_dir_pm", "+ pass / run mix shift (= v2.1)")]
STATS = ["QB1_pass_att", "QB1_pass_cmp", "QB1_pass_yds"]


def load(season: int, step: str, ua: bool = True) -> pl.DataFrame | None:
    f = (D.ROOT / "diagnostics" / "stage3" / "holdout" / f"{season}_avfix" / "screen"
         / f"usage_ho_{step}{'_ua' if ua else ''}_rs.parquet")
    return pl.read_parquet(f) if f.exists() else None


def qb(d: pl.DataFrame, weeks=None) -> dict:
    x = d.filter(pl.col("stat").is_in(STATS) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
    if weeks:
        wk = x["game_id"].str.slice(5, 2).cast(pl.Int32)
        x = x.filter(wk.is_between(*weeks))
    if (x["played"] != "none").sum():
        x = x.filter(pl.col("played") != "none")
    w = x.pivot(on="stat", index=["game_id", "team"], values=["mean", "actual"]).drop_nulls()
    out = {"n": w.height}
    for st in STATS:
        out[st] = (float(w[f"mean_{st}"].mean()), float(w[f"actual_{st}"].mean()))
    out["ypc"] = (out["QB1_pass_yds"][0] / out["QB1_pass_cmp"][0], out["QB1_pass_yds"][1] / out["QB1_pass_cmp"][1])
    out["cmp_pct"] = (out["QB1_pass_cmp"][0] / out["QB1_pass_att"][0], out["QB1_pass_cmp"][1] / out["QB1_pass_att"][1])
    return out


def table(season, weeks, ua=True):
    rows, prev = [], None
    for step, lab in STEPS:
        d = load(season, step, ua)
        if d is None:
            rows.append(f"| {step} | {lab} | not run | | | | | |")
            continue
        q = qb(d, weeks)
        b = {k: q[k][0] - q[k][1] for k in ("QB1_pass_att", "QB1_pass_cmp", "QB1_pass_yds", "ypc", "cmp_pct")}
        dy = "" if prev is None else f"{b['QB1_pass_yds'] - prev:+.2f}"
        rows.append(f"| {step} | {lab} | {q['n']} | {b['QB1_pass_att']:+.2f} | {b['QB1_pass_cmp']:+.2f} | "
                    f"{b['cmp_pct']:+.4f} | {b['ypc']:+.3f} | {b['QB1_pass_yds']:+.2f} | {dy} |")
        prev = b["QB1_pass_yds"]
    d0 = load(season, STEPS[0][0], ua)
    d0 = d0 if d0 is not None else load(season, "v1", ua)
    if d0 is None:
        return ["not run"]
    real = qb(d0, weeks)
    hdr = (f"Real per QB1 game: attempts {real['QB1_pass_att'][1]:.2f}, completions {real['QB1_pass_cmp'][1]:.2f}, "
           f"yards {real['QB1_pass_yds'][1]:.1f}, yards per completion {real['ypc'][1]:.2f}.")
    return [hdr, "", "| step | change added | QB1 games | attempts bias | completions bias | completion % bias | "
            "yards per completion bias | passing yards bias | change in yards bias |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"] + rows


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    rt = a[a.index("--runtime") + 1] if "--runtime" in a else ""
    md = ["# QB1 passing yards: v1 -> v2 -> v2.1 ladder (report only)", "",
          "One change added per step (cumulative). Remeasure holdout runs, screen mode (200 sims per game), "
          "**unanchored** (no anchor shift, as the weeks 7-11 game report), same walk-forward ratings and corrected "
          "player set as the backtests. 2025: holdout config fit on 2022-24; 2026: holdout config fit on 2023-25 "
          "(data before 2026-09-01). Bias = sim mean - actual per QB1 team-game.", "",
          "## 2025 (fit 2022-24)", ""] + table(2025, None) + ["", "## 2026 weeks 7-11", ""] + table(2026, (7, 11))
    if rt:
        md += ["", f"Runtime: {rt}"]
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
