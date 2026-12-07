"""Props rule v2.3: walk-forward judging (user 2026-12-06; tags props-rule-v2, -v2.1, -v2.2, -v2.3).
v2.3 change (user 2026-12-06, before anything was judged): the engine only models the 2025 kickoff rules, so the 2023
and 2024 splits also use the 2025 kickoff tables (kickoff_fit_seasons = [2025]), as every 2019-24 screen run did.
v2.2 change (user 2026-12-06, before anything was judged): the 2025 split's engine kickoff tables may use 2025 kickoffs
(the documented 2026-12-03 exception: the 2025 kickoff rules have no earlier data); its manifest lists
kickoff_fit_seasons = [2025]. Every other split's kickoff tables use its 3 prior seasons. Nothing else changes.
v2.1 change (user 2026-12-06, before anything was judged): the availability calibration keeps its pre-existing,
documented 2021 exclusion (COVID lists), so a split's manifest may list availability_fit_seasons = its 3 prior seasons
minus 2021; nothing else may differ. props_rule.py (v1) is kept
unchanged as history; fixes judged before 2026-12-06 (cr2, C1, C2) are NOT re-judged under v2 (user).

    python -m nflsim.pbp_stage3.props_rule_v2 <baseline variant> <candidate variant> [--label "..."]

Reason (user, docs/era_decision.md): v1 judged on 2019-24 screen runs whose eras mix in-sample seasons (2023-24, inside
the engine's 2023-25 fit) with a different passing era (2019-22).

Data: walk-forward seasons 2023, 2024, 2025. Season s is simulated by an engine AND all Stage 3 calibrations (the slot
YAC shift included) fit only on the 3 prior seasons s-3 .. s-1. Outputs: diagnostics/stage3/wf/<s>/screen/
usage_ho_<variant>.parquet with a manifest diagnostics/stage3/wf/<s>/manifest.json:
{"season": s, "engine_fit_seasons": [s-3, s-2, s-1], "stage3_fit_seasons": [s-3, s-2, s-1],
"availability_fit_seasons": [s-3, s-2, s-1] minus 2021}.
The rule refuses to judge a season whose manifest is missing or lists other fit seasons. 2026 (fit on 2023-25) is a
final look only: reported, never used to accept or reject.

Judgement (the same effect-size thresholds, SE rules and stats as v1; only the seasons change):
- Stats: v22_eval.PROPS (QB1 passing yards; WR1-3 / TE1 receiving yards and receptions; RB1-2 as listed there) and the
  catch rates v22_eval.CATCH. Per prop: bias (sim mean - actual), calibration slope (actual on sim mean); deviations
  |bias|, |slope - 1|. SEs: bootstrap over games (300), paired, per season and pooled.
- Screen ("worse") on the pooled 2023-25 games: bias further from zero by more than BIAS_TOL (1 yard; receptions 0.1;
  catch rate 0.01), or slope further from 1 by more than 0.03.
- A screen hit FAILS if (a) the pooled worsening is > 2 SE, or (b) it is worse by > 1 SE in each of 2023, 2024 and
  2025 separately (v1's "each era" with the walk-forward seasons as the eras), or (c) it has a plausible mechanism
  (listed by hand in MECHANISM before the candidate's runs, in its plan).
- Writes diagnostics/pbp_props_rule_v2_<label>.md.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import v22_eval as VE

FROZEN = "2026-12-06"
VERSION = "2.3"
# the second documented exception (user 2026-12-06): {split season: allowed kickoff-table seasons}
KICKOFF_EXCEPTION = {2023: [2025], 2024: [2025], 2025: [2025]}   # v2.2: 2025; v2.3: 2023, 2024
# the one documented, pre-existing exclusion (user 2026-12-06): availability is never fit on 2021 (COVID lists)
AVAILABILITY_EXCLUDE = {2021}
SEASONS = [2023, 2024, 2025]
FINAL_LOOK = 2026
POOLED = "pooled 2023-25"
ERAS = {**{str(s): (s, s) for s in SEASONS}, POOLED: (SEASONS[0], SEASONS[-1])}
WF = D.ROOT / "diagnostics" / "stage3" / "wf"
# plausible mechanisms, by hand, recorded in a candidate's plan before its runs: {(label, stat)}
MECHANISM: set = set()


def prior(s: int) -> list[int]:
    return [s - 3, s - 2, s - 1]


def check_manifest(s: int, root=None) -> None:
    f = (root or WF) / str(s) / "manifest.json"
    if not f.exists():
        raise SystemExit(f"props rule v2: no walk-forward manifest for {s} ({f})")
    m = json.loads(f.read_text())
    av = [x for x in prior(s) if x not in AVAILABILITY_EXCLUDE]
    if (m.get("season") != s or m.get("engine_fit_seasons") != prior(s) or m.get("stage3_fit_seasons") != prior(s)
            or m.get("availability_fit_seasons") != av
            or m.get("kickoff_fit_seasons") != KICKOFF_EXCEPTION.get(s, prior(s))):
        raise SystemExit(f"props rule v{VERSION}: {s} is not walk-forward on {prior(s)} (availability {av}, kickoffs "
                         f"{KICKOFF_EXCEPTION.get(s, prior(s))}): {m}")


def load(variant: str, seasons=None, root=None) -> pl.DataFrame:
    seasons = seasons or SEASONS
    out = []
    for s in seasons:
        if s != FINAL_LOOK:
            check_manifest(s, root)
        out.append(pl.read_parquet((root or WF) / str(s) / "screen" / f"usage_ho_{variant}.parquet"))
    return pl.concat(out, how="diagonal_relaxed")


def judge(d0, d1, label, rng):
    """Same arithmetic as props_rule.judge (v1); eras = the walk-forward seasons, pooled = 2023-25."""
    old = dict(VE.ERAS)
    VE.ERAS.clear()
    VE.ERAS.update(ERAS)
    try:
        res = {era: {st: (f0, f1, se) for st, n, f0, f1, se, _ in VE.prop_compare(d0, d1, era, rng)} for era in ERAS}
    finally:
        VE.ERAS.clear()
        VE.ERAS.update(old)
    out = []
    for st in res[POOLED]:
        cat = "catch" if st.endswith("_catch_rate") else ("rec" if st.endswith("_rec") else "yds")
        tol = VE.BIAS_TOL[cat]
        dev = lambda f: np.array([abs(f[0]), abs(f[2] - 1)])
        d = {e: dev(res[e][st][1]) - dev(res[e][st][0]) for e in ERAS}
        se = {e: res[e][st][2][[0, 2]] for e in ERAS}
        hit = [d[POOLED][0] > tol, d[POOLED][1] > 0.03]
        why = []
        for q, nm in ((0, "bias"), (1, "slope")):
            if not hit[q]:
                continue
            if d[POOLED][q] > 2 * se[POOLED][q]:
                why.append(f"{nm} pooled {d[POOLED][q]:+.3f} > 2 SE ({se[POOLED][q]:.3f})")
            if all(d[str(s)][q] > se[str(s)][q] for s in SEASONS):
                why.append(f"{nm} > 1 SE in each of {', '.join(map(str, SEASONS))}")
            if (label, st) in MECHANISM:
                why.append(f"{nm}: mechanism")
        out.append((st, res[POOLED][st][0], res[POOLED][st][1], d[POOLED], se[POOLED], any(hit), why))
    return out


def final_look(d0, d1, rng):
    """2026: reported only (bias / slope before and after), never a verdict."""
    old = dict(VE.ERAS)
    VE.ERAS.clear()
    VE.ERAS.update({"2026": (FINAL_LOOK, FINAL_LOOK)})
    try:
        return [(st, f0, f1, se) for st, n, f0, f1, se, _ in VE.prop_compare(d0, d1, "2026", rng)]
    finally:
        VE.ERAS.clear()
        VE.ERAS.update(old)


def report(base: str, cand: str, label: str) -> list[str]:
    d0, d1 = load(base), load(cand)
    rows = judge(d0, d1, label, np.random.default_rng(11))
    fails = [r for r in rows if r[6]]
    md = [f"# Props rule v{VERSION} (walk-forward, frozen {FROZEN}): {label}: {'FAIL' if fails else 'pass'}", "",
          f"Baseline `{base}`, candidate `{cand}`. Seasons {SEASONS}, each fit on its 3 prior seasons (manifests "
          "checked). Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.", "",
          "| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |",
          "|---|---:|---:|---:|---:|---|---|---|"]
    for st, f0, f1, d, se, hit, why in rows:
        if hit or st.endswith(("catch_rate", "_rec", "_rec_yds")) or st == "QB1_pass_yds":
            md.append(f"| {st} | {f0[0]:+.4f} | {f1[0]:+.4f} | {f0[2]:.2f} | {f1[2]:.2f} | {d[0]:+.4f}, {d[1]:+.3f} | "
                      f"{se[0]:.4f}, {se[1]:.3f} | "
                      f"{('**fail**: ' + '; '.join(why)) if why else ('screen hit, not significant' if hit else 'no hit')} |")
    f26 = WF / str(FINAL_LOOK) / "screen"
    if (f26 / f"usage_ho_{base}.parquet").exists() and (f26 / f"usage_ho_{cand}.parquet").exists():
        e0, e1 = load(base, [FINAL_LOOK]), load(cand, [FINAL_LOOK])
        md += ["", f"## {FINAL_LOOK} final look (reported only; not used to accept or reject)", "",
               "| prop | bias before | after | slope before | after |", "|---|---:|---:|---:|---:|"]
        for st, f0, f1, se in final_look(e0, e1, np.random.default_rng(11)):
            md.append(f"| {st} | {f0[0]:+.4f} | {f1[0]:+.4f} | {f0[2]:.2f} | {f1[2]:.2f} |")
    return md


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    base, cand = a[0], a[1]
    label = a[a.index("--label") + 1] if "--label" in a else cand
    md = report(base, cand, label)
    out = D.ROOT / "diagnostics" / f"pbp_props_rule_v23_{label.replace(' ', '_')}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
