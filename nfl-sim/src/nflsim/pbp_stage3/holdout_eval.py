"""v2.2 final check on the 2025-26 holdout (user 2026-12-05: report only, no tuning).

    NFLSIM_S3_HOLDOUT=2025 / 2026 python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4 \
        --variants plain_av_dir_pm_gs4_cu12_cr2_rs plain_av_dir_pm_rs
    python -m nflsim.pbp_stage3.holdout_eval [--runtime "..."]

Games: every played 2025 game and 2026 through week 13 (as of 2026-12-05), with the Stage 2 holdout prep (that season's
holdout config: 2025 fit on 2022-24, 2026 fit on 2023-25; ratings / tendencies walk-forward per game). Stage 3 usage,
QB term, availability, goal line and scramble inputs walk-forward; share calibration factors from the 2019-22 fit with
walk-forward other rates (as forward v2.1). v2.2 = shared factor 0.047 + catch-up CU[12] + catch-rate intercepts
(config [catch_up], [catch_rate]); v2.1 reference = the same usage model without them. Anchors re-solved under each
variant (screen mode: 150 sims x 4 iterations), then 200 sims per game. Writes diagnostics/pbp_stage3_holdout.md.
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import spread_diag as SD
from . import v22_eval as VE

import os  # noqa: E402
SUFFIX = os.environ.get("NFLSIM_S3_HOLDOUT_SUFFIX", "")     # "_avfix": corrected-availability re-run (2026-12-06)
MD = D.ROOT / "diagnostics" / f"pbp_stage3_holdout{SUFFIX}.md"
V22, V21 = "plain_av_dir_pm_gs4_cu12_cr2_rs", "plain_av_dir_pm_rs"
ERAS = {"2025": (2025, 2025), "2026 to date": (2026, 2026), "2025-26": (2025, 2026)}
SLOTS = ("QB1", "WR1", "WR2", "WR3", "TE1", "RB1", "RB2")


def load(v: str) -> pl.DataFrame:
    fs = [D.ROOT / "diagnostics" / "stage3" / "holdout" / (str(s) + SUFFIX) / "screen" / f"usage_ho_{v}.parquet" for s in (2025, 2026)]
    d = pl.concat([pl.read_parquet(f) for f in fs], how="diagonal_relaxed")
    return d.with_columns(actual=pl.when(pl.col("stat").str.ends_with("_anytd")).then(
        pl.when(pl.col("f_lo").is_null()).then(None).otherwise((pl.col("f_lo") > 1e-9).cast(pl.Float64))).otherwise(pl.col("actual")))


def real():
    ss = (2025, 2026)
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet",
                                     columns=["game_id", "home_score", "away_score", "overtime", "spread_line", "total_line"]) for s in ss])
    pbp = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet",
                                     columns=["game_id", "posteam", "rush_touchdown", "pass_touchdown", "field_goal_result"])
                     for s in ss], how="diagonal_relaxed")
    sc = pbp.filter(pl.col("posteam").is_not_null()).group_by("game_id", pl.col("posteam").alias("team")).agg(
        rush_td=pl.col("rush_touchdown").fill_null(0).sum(), pass_td=pl.col("pass_touchdown").fill_null(0).sum(),
        fg_made=(pl.col("field_goal_result") == "made").sum())
    return sch, sc


def stat_fit(d, st, era):
    """(n, bias, spread ratio, slope) of one prop, or of a catch rate (st = '<slot>_catch_rate')."""
    if st.endswith("_catch_rate"):
        x = VE._catch_rows(d, st.split("_")[0], era)
        w = x["w"].to_numpy().astype(float) if "w" in x.columns else None
        f = VE._m(x["mean"].to_numpy(), x["actual"].to_numpy(), None, w)
    else:
        x = VE._prop_rows(d, st, era)
        f = VE._m(x["mean"].to_numpy(), x["actual"].to_numpy(), x["var"].to_numpy() if "var" in x.columns else None)
    return x.height, f


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    runtime = a[a.index("--runtime") + 1] if "--runtime" in a else ""
    global V22, MD
    if "--variant" in a:                 # candidate other than the default (e.g. v2.2 without cr2, user 2026-12-05)
        V22 = a[a.index("--variant") + 1]
        MD = D.ROOT / "diagnostics" / f"pbp_stage3_holdout_{V22}{SUFFIX}.md"
    old = dict(VE.ERAS)
    VE.ERAS.clear()
    VE.ERAS.update(ERAS)
    d2, d1 = load(V22), load(V21)
    sch, sc = real()
    yr = pl.col("game_id").str.slice(0, 4).cast(pl.Int32)
    P = {lab: {e: SD.step_stats(d.filter(yr.is_between(*ERAS[e])), sch, sc) for e in ERAS} for lab, d in (("v2.2", d2), ("v2.1", d1))}
    md = [f"# v2.2 holdout check: 2025 and 2026 to date (report only, no tuning; 2026-12-05); v2.2 = {V22}"
          + (" -- re-run with corrected availability (stage3/roster_status.py, 2026-12-06)" if SUFFIX else ""), "",
          __doc__.split("\n\n")[1].replace("\n", " "), "",
          "**Not fully out of sample:** the live long-run TD targets (longplay_fit, RUN_BLEND_W = 0.5) use 2025-26 at half "
          "weight; no adopted v2.2 parameter reads them, but read the long-play and yardage results with that in mind. The "
          "2026 game-level config (Stage 2 holdout) was fit on 2023-25, so 2026 games are out of sample for it, 2025 games "
          "were in its fit. 2026 has no participation data (snap-count exit piece off, as in live v2.1).",
          "", f"Runtime: {runtime}." if runtime else "", "",
          "## Team scoring and margins", "",
          "Tolerances as in Stage 2: margin / total SD 6%, blowout (|margin| >= 21) 15%, one-score 8%, OT 35%.", "",
          "| period | games | variant | points / team | rush TDs | pass TDs | FG made | margin SD | total SD | blowout | one-score | OT |",
          "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for e in ERAS:
        R = P["v2.2"][e]["real"]
        md.append(f"| {e} | {P['v2.2'][e]['n']} | real | {R['points']:.2f} | {R['tm_rush_td']:.3f} | {R['tm_pass_td']:.3f} | "
                  f"{R['tm_fg_made']:.3f} | {R['margin_sd']:.2f} | {R['total_sd']:.2f} | {R['blowout']:.1%} | {R['onescore']:.1%} | {R['ot']:.1%} |")
        for lab in ("v2.1", "v2.2"):
            s = P[lab][e]
            rel = lambda k: f" ({s[k] / R[k] - 1:+.0%})" if R[k] else ""
            md.append(f"| {e} | | {lab} | {s['points']:.2f} | {s['tm_rush_td']:.3f} | {s['tm_pass_td']:.3f} | {s['tm_fg_made']:.3f} | "
                      f"{s['margin_sd']:.2f}{rel('margin_sd')} | {s['total_sd']:.2f}{rel('total_sd')} | {s['blowout']:.1%}{rel('blowout')} | "
                      f"{s['onescore']:.1%}{rel('onescore')} | {s['ot']:.1%}{rel('ot')} |")
    md += ["", "## Margin key numbers (share of games with |final margin| = k)", "",
           "| period | k | real | v2.1 | v2.2 |", "|---|---:|---:|---:|---:|"]
    for e in ERAS:
        for k in (3, 6, 7, 10):
            md.append(f"| {e} | {k} | {P['v2.2'][e]['real'][f'm{k}']:.3f} | {P['v2.1'][e][f'm{k}']:.3f} | {P['v2.2'][e][f'm{k}']:.3f} |")
    props = [p for p in VE.PROPS] + ["RB1_rec", "RB2_rec", "RB1_rec_yds", "RB2_rec_yds"] + \
            [f"{s}_catch_rate" for s in ("WR1", "WR2", "WR3", "TE1", "RB1", "RB2")]
    md += ["", "## Props vs actual: bias / spread ratio / calibration slope", "",
           "Bias = sim mean - actual; spread ratio = mean squared error / sim variance (1 = right width); slope of actual on "
           "sim mean (1 = right). Pre-holdout references (2019-24) in docs/backlog.md and diagnostics/pbp_stage3_cr2_eval.md. "
           "**Flag (user):** RB2 receptions bias was +0.10 on 2023-24, at the 0.1 limit.", ""]
    for e in ERAS:
        md += [f"### {e}", "", "| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |",
               "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for st in props:
            try:
                n, f1 = stat_fit(d1, st, e)
                _, f2 = stat_fit(d2, st, e)
            except Exception as ex:                       # noqa: BLE001 (a stat missing in one season)
                md.append(f"| {st} | | ({type(ex).__name__}) | | | | | |")
                continue
            dec = 3 if st.endswith("catch_rate") or st.endswith("_rec") else 2
            md.append(f"| {st} | {n} | {f1[0]:+.{dec}f} | {f2[0]:+.{dec}f} | {f1[1]:.2f} | {f2[1]:.2f} | {f1[2]:.2f} | {f2[2]:.2f} |")
        md.append("")
    md += ["## Props rule (final) applied to v2.1 -> v2.2 on the holdout (for the record; not a decision input)", "",
           "| period | prop | bias v2.1 -> v2.2 | slope v2.1 -> v2.2 | SE (bias, slope) | screen |", "|---|---|---|---|---|---|"]
    rng = np.random.default_rng(11)
    for e in ERAS:
        for st, n, f0, f1, se, worse in VE.prop_compare(d1, d2, e, rng):
            if worse:
                md.append(f"| {e} | {st} | {f0[0]:+.2f} -> {f1[0]:+.2f} | {f0[2]:.2f} -> {f1[2]:.2f} | {se[0]:.2f}, {se[2]:.2f} | {worse} |")
    md += ["", "## TD calibration by position (sim / actual TDs)", "", "| period | slot | v2.1 | v2.2 |", "|---|---|---:|---:|"]
    for e in ERAS:
        t1, t2 = VE.td_tables(d1, e), VE.td_tables(d2, e)
        for s in t2[0]:
            md.append(f"| {e} | {s} | {t1[0][s][0]:.2f} | {t2[0][s][0]:.2f} |")
    md += ["", "## Same-game: QB1 passing yards vs each slot (sim: within-game across sims; real: residuals vs v2.2 means)", "",
           "Real side still measured against the sim's own means (v2.3 item 1 fixes the measurement).", "",
           "| period | slot | stat | real | v2.1 | v2.2 |", "|---|---|---|---:|---:|---:|"]
    e = "2025-26"
    for nm in ("WR1", "WR2", "WR3", "TE1", "RB1", "RB2"):
        for k2 in ("rec", "rec_yds"):
            st_ = f"cor_qb_{nm}_{k2}"
            r_ = d2.filter(pl.col("stat").is_in(["QB1_pass_yds", f"{nm}_{k2}"]) & pl.col("actual").is_not_null()).unique(
                ["game_id", "team", "stat"]).with_columns(res=pl.col("actual") - pl.col("mean")).pivot(
                on="stat", index=["game_id", "team"], values="res").drop_nulls()
            rc = float(np.corrcoef(r_["QB1_pass_yds"].to_numpy(), r_[f"{nm}_{k2}"].to_numpy())[0, 1]) if r_.height > 10 else np.nan
            m1 = d1.filter(pl.col("stat") == st_)["mean"].drop_nans().drop_nulls().mean()
            m2 = d2.filter(pl.col("stat") == st_)["mean"].drop_nans().drop_nulls().mean()
            md.append(f"| {e} | {nm} | {k2} | {rc:.3f} | {m1 or float('nan'):.3f} | {m2 or float('nan'):.3f} |")
    VE.ERAS.clear()
    VE.ERAS.update(old)
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
