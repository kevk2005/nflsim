"""v2.2 catch-up fix: before / after (user 2026-12-05).  python -m nflsim.pbp_stage3.cu_eval [cu index]
before = plain_av_dir_pm_gs4 (v2.1 + shared factor 0.047), after = plain_av_dir_pm_gs4_cu<k>; both on Part C's
screen anchors, 200 sims (same anchors, so props compare cleanly; points shift reported). Team scoring and margins,
yardage props (v22_eval.prop_compare: worse = more than 1 SE), TD calibration, RB2 layer. Writes
diagnostics/pbp_stage3_cu_eval.md.
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import remeasure as RM
from . import spread_diag as SD
from . import v22_eval as VE

MD = D.ROOT / "diagnostics" / "pbp_stage3_cu_eval.md"
MDQ = D.ROOT / "diagnostics" / "stage3" / "cu_grid"


def main(argv=None) -> int:
    a = argv or sys.argv[1:] or ["8"]
    if a[0].startswith("plain"):                      # explicit: before after out-name [title]
        V0, V1, sfx, k = a[0], a[1], "", None
        out_md = D.ROOT / "diagnostics" / f"pbp_stage3_{a[2]}.md"
        title = a[3] if len(a) > 3 else f"{V1} vs {V0}"
    else:
        k = int(a[0])
        sfx = a[1] if len(a) > 1 else ""              # e.g. "_rz" for the logged 50-sim runs
        V0, V1 = f"plain_av_dir_pm_gs4{sfx}", f"plain_av_dir_pm_gs4_cu{k}{sfx}"
        out_md = MD if not sfx else MDQ / f"cu{k}{sfx}.md"
        title = "v2.2 catch-up fix"
    rng = np.random.default_rng(11)
    sch, sc = SD.real()
    md = [f"# {title}: before / after (2026-12-05)", "",
          f"before = {V0}, after = {V1}" + (f", settings {RM.CU[k]}" if k is not None else "") + "; Part C screen anchors.", "",
          "## Team scoring and margins", "",
          "| era | variant | points / team | rushing TDs | passing TDs | FG made | margin SD | margin noise | total noise | cov | blowout | one-score | OT |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    d0, d1 = VE.load(V0), VE.load(V1)
    for d, lab in ((d0, "before"), (d1, "after")):
        P = SD.by_period(d, sch, sc)
        for era in VE.ERAS:
            s, R = P[era], P[era]["real"]
            if lab == "before":
                md.append(f"| {era} | real | {R['points']:.2f} | {R['tm_rush_td']:.3f} | {R['tm_pass_td']:.3f} | {R['tm_fg_made']:.3f} | "
                          f"{R['margin_sd']:.2f} | {R['margin_sd_within']:.2f} | {R['total_sd_within']:.2f} | {R['cov_within']:+.1f} | "
                          f"{R['blowout']:.1%} | {R['onescore']:.1%} | {R.get('ot', float('nan')):.1%} |")
            md.append(f"| {era} | {lab} | {s['points']:.2f} | {s['tm_rush_td']:.3f} | {s['tm_pass_td']:.3f} | {s['tm_fg_made']:.3f} | "
                      f"{s['margin_sd']:.2f} ({(s['margin_sd'] / R['margin_sd'] - 1):+.1%}) | {s['margin_sd_within']:.2f} | "
                      f"{s['total_sd_within']:.2f} | {s['cov_within']:+.1f} | {s['blowout']:.1%} ({s['blowout'] / R['blowout'] - 1:+.0%}) | "
                      f"{s['onescore']:.1%} ({s['onescore'] / R['onescore'] - 1:+.0%}) | {s.get('ot', float('nan')):.1%} |")
    minors = {}
    md += ["", "## Margin key numbers (share of games with |final margin| = k)", "",
           "| era | k | real | before | after |", "|---|---:|---:|---:|---:|"]
    P0, P1 = SD.by_period(d0, sch, sc), SD.by_period(d1, sch, sc)
    for era in VE.ERAS:
        for kk in (3, 6, 7, 10):
            md.append(f"| {era} | {kk} | {P0[era]['real'][f'm{kk}']:.3f} | {P0[era][f'm{kk}']:.3f} | {P1[era][f'm{kk}']:.3f} |")
    md += ["", "## Yardage props: bias / spread ratio / calibration slope", "",
           "Worse = bias further from zero by more than 1 yard (receptions 0.1, catch rate 0.01), or slope further from 1 "
           "by more than 0.03 and more than 1 bootstrap SE (user rule 2026-12-05, amended).", ""]
    for era in VE.ERAS:
        md += [f"### {era}", "", "| prop | n | bias before | after | spread ratio before | after | slope before | after | SE (bias, ratio, slope) | worse > 1 SE |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---|---|"]
        for st, n, f0, f1, se, worse in VE.prop_compare(d0, d1, era, rng):
            lab = {"fail": "**fail (> 2 SE)**", "minor": "minor"}.get(worse, "no") if isinstance(worse, str) else ("**yes**" if worse else "no")
            minors.setdefault(st, []).append(era) if worse == "minor" else None
            md.append(f"| {st} | {n} | {f0[0]:+.2f} | {f1[0]:+.2f} | {f0[1]:.2f} | {f1[1]:.2f} | {f0[2]:.2f} | {f1[2]:.2f} | "
                      f"{se[0]:.2f}, {se[1]:.2f}, {se[2]:.2f} | {lab} |")
        md.append("")
    both = [k for k, v in minors.items() if len(v) == 2]
    md += [f"Minor in both eras (fail under the amended rule): {', '.join(both) if both else 'none'}.", ""]
    md += ["## Same-game: QB1 passing yards vs each slot (sim: within-game across sims; real: residuals across games)", "",
           "| era | slot | stat | real | before | after |", "|---|---|---|---:|---:|---:|"]
    for era, (a_, b_) in VE.ERAS.items():
        e0 = d0.filter(pl.col("season").is_between(a_, b_))
        e1 = d1.filter(pl.col("season").is_between(a_, b_))
        for nm in ("WR1", "WR2", "WR3", "TE1", "RB1", "RB2"):
            for k2 in ("rec", "rec_yds"):
                st_ = f"cor_qb_{nm}_{k2}"
                r_ = e0.filter(pl.col("stat").is_in(["QB1_pass_yds", f"{nm}_{k2}"]) & pl.col("actual").is_not_null()).unique(
                    ["game_id", "team", "stat"]).with_columns(res=pl.col("actual") - pl.col("mean")).pivot(
                    on="stat", index=["game_id", "team"], values="res").drop_nulls()
                rc = float(np.corrcoef(r_["QB1_pass_yds"].to_numpy(), r_[f"{nm}_{k2}"].to_numpy())[0, 1]) if r_.height > 10 else np.nan
                m0 = e0.filter(pl.col("stat") == st_)["mean"].drop_nans().drop_nulls().mean()
                m1 = e1.filter(pl.col("stat") == st_)["mean"].drop_nans().drop_nulls().mean()
                md.append(f"| {era} | {nm} | {k2} | {rc:.3f} | {m0 if m0 is not None else float('nan'):.3f} | {m1 if m1 is not None else float('nan'):.3f} |")
    md.append("")
    md += ["## TD calibration by position (sim / actual TDs)", ""]
    for era in VE.ERAS:
        t0, t1 = VE.td_tables(d0, era), VE.td_tables(d1, era)
        md += [f"### {era}", "", "| slot | before | after |", "|---|---:|---:|"]
        for s in t0[0]:
            md.append(f"| {s} | {t0[0][s][0]:.2f} | {t1[0][s][0]:.2f} |")
        md += ["", "| slot | Brier before | after |", "|---|---:|---:|"]
        for s in ("RB1", "RB2", "WR1", "TE1"):
            b0 = [r for r in t0[1][s] if r[0] == "Brier"][0]
            b1 = [r for r in t1[1][s] if r[0] == "Brier"][0]
            md.append(f"| {s} | {b0[2]:.4f} | {b1[2]:.4f} |")
        md.append("")
    md += ["## RB2 anytime-TD layer, after", "", "| era | Brier raw | with layer | change | SE |", "|---|---:|---:|---:|---:|"]
    for era in VE.ERAS:
        b0, b1, dd, se, pm, om = VE.rb2_layer(d1, era)
        md.append(f"| {era} | {b0:.4f} | {b1:.4f} | {dd:+.4f} | {se:.4f} |")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
