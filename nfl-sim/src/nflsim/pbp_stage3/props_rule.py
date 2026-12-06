"""Props rule, final (user 2026-12-05; frozen for the rest of v2.2 / v2.3).  python -m nflsim.pbp_stage3.props_rule

A change (before -> after, same games) is judged per prop on bias (sim mean - actual), spread ratio and calibration
slope (v22_eval._m), deviations |bias|, |slope - 1|. Screen ("worse"): bias further from zero by more than BIAS_TOL
(1 yard; receptions 0.1; catch rate 0.01) or slope further from 1 by more than 0.03 -- on the pooled 2019-24 games.
A screen hit FAILS if (a) the pooled worsening is > 2 bootstrap SE, or (b) it is worse by > 1 SE in each era
(2019-22 and 2023-24) separately, or (c) it has a plausible mechanism (listed by hand in MECHANISM). SEs: bootstrap over
games (300), paired. This module re-judges every v2.2 change: CU[12], the 4th-down table, catch-rate cr1-cr3.
Writes diagnostics/pbp_stage3_props_rule.md.
"""
from __future__ import annotations

import numpy as np

from nflsim.pbp_engine import data as D

from . import v22_eval as VE

MD = D.ROOT / "diagnostics" / "pbp_stage3_props_rule.md"
ERAS = {"2019-22": (2019, 2022), "2023-24": (2023, 2024), "pooled 2019-24": (2019, 2024)}
CHANGES = [("CU[12] catch-up (adopted)", "plain_av_dir_pm_gs4", "plain_av_dir_pm_gs4_cu12"),
           ("4th-down table (dropped)", "plain_av_dir_pm_gs4_cu12", "plain_av_dir_pm_gs4_cu12_f4p"),
           ("cr1 slot-group scaling (rejected)", "plain_av_dir_pm_gs4_cu12", "plain_av_dir_pm_gs4_cu12_cr1"),
           ("cr2 intercepts (adopted)", "plain_av_dir_pm_gs4_cu12", "plain_av_dir_pm_gs4_cu12_cr2"),
           ("cr3 scaling + intercepts (rejected)", "plain_av_dir_pm_gs4_cu12", "plain_av_dir_pm_gs4_cu12_cr3")]
# plausible mechanisms (by hand): scaling the team / QB completion term on TE / RB targets shrinks the QB spread
MECHANISM = {("cr1 slot-group scaling (rejected)", "QB1_pass_yds"), ("cr3 scaling + intercepts (rejected)", "QB1_pass_yds")}


def judge(d0, d1, label, rng):
    old = dict(VE.ERAS)
    VE.ERAS.clear()
    VE.ERAS.update(ERAS)
    try:
        res = {era: {st: (f0, f1, se) for st, n, f0, f1, se, _ in VE.prop_compare(d0, d1, era, rng)} for era in ERAS}
    finally:
        VE.ERAS.clear()
        VE.ERAS.update(old)
    out = []
    for st in res["pooled 2019-24"]:
        cat = "catch" if st.endswith("_catch_rate") else ("rec" if st.endswith("_rec") else "yds")
        tol = VE.BIAS_TOL[cat]
        dev = lambda f: np.array([abs(f[0]), abs(f[2] - 1)])
        d = {e: dev(res[e][st][1]) - dev(res[e][st][0]) for e in ERAS}
        se = {e: res[e][st][2][[0, 2]] for e in ERAS}
        P = "pooled 2019-24"
        hit = [d[P][0] > tol, d[P][1] > 0.03]
        why = []
        for q, nm in ((0, "bias"), (1, "slope")):
            if not hit[q]:
                continue
            if d[P][q] > 2 * se[P][q]:
                why.append(f"{nm} pooled {d[P][q]:+.3f} > 2 SE ({se[P][q]:.3f})")
            if all(d[e][q] > se[e][q] for e in ("2019-22", "2023-24")):
                why.append(f"{nm} > 1 SE in each era")
            if (label, st) in MECHANISM:
                why.append(f"{nm}: mechanism")
        out.append((st, res[P][st][0], res[P][st][1], d[P], se[P], any(hit), why))
    return out


def main(argv=None) -> int:
    rng = np.random.default_rng(11)
    md = ["# Props rule, final (2026-12-05): re-judging every v2.2 change", "", __doc__.split("\n\n")[1].replace("\n", " "), "",
          "Previous verdicts: CU[12] adopted (passed the amended rule), 4th-down table dropped (user decision; WR2 "
          "catch-rate slope minor in both eras), cr1 / cr3 rejected (QB1 passing-yards slope > 2 SE), cr2 adopted "
          "(TE1 catch-rate slope minor in both eras).", ""]
    for label, v0, v1 in CHANGES:
        d0, d1 = VE.load(v0), VE.load(v1)
        rows = judge(d0, d1, label, rng)
        fails = [r for r in rows if r[6]]
        hits = [r for r in rows if r[5] and not r[6]]
        md += [f"## {label}: {'FAIL' if fails else 'pass'}", "",
               "| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |",
               "|---|---:|---:|---:|---:|---|---|---|"]
        for st, f0, f1, d, se, hit, why in rows:
            if hit:
                md.append(f"| {st} | {f0[0]:+.3f} | {f1[0]:+.3f} | {f0[2]:.2f} | {f1[2]:.2f} | {d[0]:+.3f}, {d[1]:+.3f} | "
                          f"{se[0]:.3f}, {se[1]:.3f} | {'**fail**: ' + '; '.join(why) if why else 'screen hit, not significant'} |")
        if not any(r[5] for r in rows):
            md.append("| (no screen hits) | | | | | | | |")
        md.append("")
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
