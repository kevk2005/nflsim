"""v2.3 step 1 report: target counting fix V1 vs v2.2 (docs/v23_untargeted_plan.md; report only, nothing tagged).

    NFLSIM_S3_HOLDOUT=2025|2026 NFLSIM_S3_HOLDOUT_SUFFIX=_avfix NFLSIM_S3_ROLES=<stage3_roles_status_ho.parquet> \
        python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4 --variants plain_av_dir_pm_gs4_cu12_tf_rs
    python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4 --variants plain_av_dir_pm_gs4_cu12_tf
    python -m nflsim.pbp_stage3.v23_untargeted [--runtime "..."]
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import props_rule as PR
from . import v22_eval as VE

MD = D.ROOT / "diagnostics" / "pbp_v23_untargeted_eval.md"
HO = {"v2.2": "plain_av_dir_pm_gs4_cu12_rs", "V1": "plain_av_dir_pm_gs4_cu12_tf_rs"}
PRE = {"v2.2": "plain_av_dir_pm_gs4_cu12", "V1": "plain_av_dir_pm_gs4_cu12_tf"}
TGT = "targets|target_share|yds_per_target|catch_rate"
SLOTS = ["WR1", "WR2", "WR3", "TE1", "RB1", "RB2"]


def ho(v):
    return pl.concat([pl.read_parquet(D.ROOT / "diagnostics" / "stage3" / "holdout" / f"{s}_avfix" / "screen" / f"usage_ho_{v}.parquet")
                      for s in (2025, 2026)], how="diagonal_relaxed")


def identity(b, v):
    j = b.join(v, on=["game_id", "team", "stat"], suffix="_v").with_columns(diff=(pl.col("mean") - pl.col("mean_v")).abs())
    other = j.filter(~pl.col("stat").str.contains(TGT))
    return other["diff"].max(), other.height, j.filter(pl.col("stat").str.contains(TGT) & (pl.col("diff") > 1e-12)).height


def team_rows(d, lab, seasons):
    out = []
    for s in seasons:
        x = d.filter(pl.col("season") == s)
        m = lambda st: (x.filter(pl.col("stat") == st)["mean"].mean(), x.filter((pl.col("stat") == st) & pl.col("actual").is_not_null())["actual"].mean())
        (pa, par), (tt, ttr), (pr, prr) = m("team_pass_att"), m("team_targets"), m("team_pass_rate")
        out.append(f"| {s} | {lab} | {pa:.2f} / {par:.2f} | {tt:.2f} / {ttr:.2f} ({tt - ttr:+.2f}) | {pa - tt:.2f} / {par - ttr:.2f} | "
                   f"{tt / pa:.3f} / {ttr / par:.3f} | {pr:.4f} / {prr:.4f} |")
    return out


def slot_bias(d, st):
    y = d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null() & (pl.col("played") != "none"))
    return float((y["mean"] - y["actual"]).mean()), y.height


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    rt = a[a.index("--runtime") + 1] if "--runtime" in a else ""
    hb, hv = ho(HO["v2.2"]), ho(HO["V1"])
    pb, pv = VE.load(PRE["v2.2"]), VE.load(PRE["V1"])
    md = ["# v2.3 step 1: untargeted pass attempts, V1 (target counting fix) vs v2.2 — report only", "",
          "Plan: `docs/v23_untargeted_plan.md` (written before the runs). V1 reverses the target on a throw whose down is "
          "nullified by an accepted replay penalty (and on a DPI-wiped interception), as nflverse counts targets. No fit, "
          "no random draw, no game-state change. Walk-forward: 2025 with the 2022-24 fit, 2026 weeks 1-13 with the 2023-25 fit "
          "(holdout `_avfix` prep, corrected availability); props rule on the pre-holdout 2019-24 screen runs (frozen rule).", ""]
    md += ["## Check 0: nothing but targets moves", ""]
    for lab, (b, v) in (("holdout 2025-26", (hb, hv)), ("2019-24", (pb, pv))):
        mx, n, nt = identity(b, v)
        md.append(f"- {lab}: max |difference| over {n} non-target game-stat means = {mx}; target-derived means changed: {nt}.")
    md += ["", "## Team passing per team-game (model / real)", "",
           "| season | version | pass attempts | targets (bias) | untargeted attempts | targets per attempt | pass rate |",
           "|---|---|---|---|---|---|---|"]
    for lab, d in (("v2.2", hb), ("V1", hv)):
        md += team_rows(d, lab, (2025, 2026))
    for lab, d in (("v2.2", pb), ("V1", pv)):
        md += team_rows(d, lab, (2019, 2022, 2024))
    md += ["", "## Slot biases (model - real, player-games played), holdout 2025-26", "",
           "| stat | v2.2 | V1 | n |", "|---|---:|---:|---:|"]
    for st in [f"{s}_targets" for s in SLOTS] + [f"{s}_rec_yds" for s in SLOTS] + [f"{s}_rec" for s in SLOTS] + ["QB1_pass_yds"]:
        (b0, n), (b1, _) = slot_bias(hb, st), slot_bias(hv, st)
        md.append(f"| {st} | {b0:+.3f} | {b1:+.3f} | {n} |")
    md += ["", "Catch rate (receptions / targets, as the props rule computes it), holdout 2025-26 pooled, model vs real:", ""]
    rng = np.random.default_rng(11)
    old = dict(VE.ERAS); VE.ERAS.clear(); VE.ERAS.update({"2025-26": (2025, 2026)})
    try:
        cr = {st: (f0, f1) for st, n, f0, f1, se, _ in VE.prop_compare(hb, hv, "2025-26", rng) if st.endswith("catch_rate") or st == "QB1_pass_yds"}
    finally:
        VE.ERAS.clear(); VE.ERAS.update(old)
    md += ["| prop | v2.2 bias | V1 bias | v2.2 slope | V1 slope |", "|---|---:|---:|---:|---:|"]
    for st, (f0, f1) in cr.items():
        md.append(f"| {st} | {f0[0]:+.4f} | {f1[0]:+.4f} | {f0[2]:.2f} | {f1[2]:.2f} |")
    rows = PR.judge(pb, pv, "V1 target counting fix", np.random.default_rng(11))
    fails = [r for r in rows if r[6]]
    md += ["", f"## Frozen props rule (2019-24, v2.2 -> V1): {'FAIL' if fails else 'pass'}", "",
           "| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |",
           "|---|---:|---:|---:|---:|---|---|---|"]
    for st, f0, f1, d, se, hit, why in rows:
        if hit or st.endswith("catch_rate"):
            md.append(f"| {st} | {f0[0]:+.4f} | {f1[0]:+.4f} | {f0[2]:.2f} | {f1[2]:.2f} | {d[0]:+.4f}, {d[1]:+.3f} | {se[0]:.4f}, {se[1]:.3f} | "
                      f"{('**fail**: ' + '; '.join(why)) if why else ('screen hit, not significant' if hit else 'no hit')} |")
    if rt:
        md += ["", f"Runtime: {rt}."]
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
