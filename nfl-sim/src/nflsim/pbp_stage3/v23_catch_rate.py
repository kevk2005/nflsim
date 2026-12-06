"""v2.3 step 2: catch-rate fix, C1 / C2 vs v2.2 + V1 (docs/v23_catch_rate_plan.md; report only, nothing tagged).

    python -m nflsim.pbp_stage3.v23_catch_rate fit-ta          # throwaway shift per split, from the V1 runs
    python -m nflsim.pbp_stage3.v23_catch_rate fit-b c1        # C1 intercepts per split, from the V1 runs
    python -m nflsim.pbp_stage3.v23_catch_rate fit-b c2        # C2 intercepts per split, from the shift-only runs
    python -m nflsim.pbp_stage3.v23_catch_rate report [--runtime "..."]

Fit splits: "pre" = the 2019-24 screen runs (in sample, as every v2.2 change); "ho" = the 2025 holdout run (2025
games, engine fit 2022-24, out of sample), used for the 2026 test. Nothing from 2026 enters a fit. The fit commands
only print values; they go into config/pbp_stage3.toml [catch_rate_v23] by hand with the fit date.
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import props_rule as PR
from . import v22_eval as VE

MD = D.ROOT / "diagnostics" / "pbp_v23_catch_rate_eval.md"
BASE = "plain_av_dir_pm_gs4_cu12_tf"
VARS = {"v2.2 + V1": BASE, "C1": BASE + "_cr4", "C2": BASE + "_ta_cr5"}
SHIFT_ONLY = BASE + "_ta"
GROUPS = {"WR": ["WR1", "WR2", "WR3"], "TE": ["TE1"], "RB": ["RB1", "RB2"]}
SPIKES = 0.15   # spikes per team-game in the sim (v2.3 step 1 diagnosis, v2.2.1 engine); both sides count them
SLOTS = ["WR1", "WR2", "WR3", "TE1", "RB1", "RB2"]


def ho(season: int, v: str) -> pl.DataFrame:
    return pl.read_parquet(D.ROOT / "diagnostics" / "stage3" / "holdout" / f"{season}_avfix" / "screen" / f"usage_ho_{v}_rs.parquet")


def pre(v: str) -> pl.DataFrame:
    return VE.load(v)


def fit_data(split: str, v: str) -> pl.DataFrame:
    return pre(v) if split == "pre" else ho(2025, v)


def played(d, st):
    # 2026 has no participation data (every row played == "none"): there, all slot rows with an actual are used
    # (corrected availability already drops reserve / inactive players); labelled in the report
    x = d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
    return x if (x["played"] != "none").sum() == 0 else x.filter(pl.col("played") != "none")


def catch(d, slots):
    r = [played(d, f"{s}_rec") for s in slots]
    t = [played(d, f"{s}_targets") for s in slots]
    sr, st = sum(x["mean"].sum() for x in r), sum(x["mean"].sum() for x in t)
    ar, at = sum(x["actual"].sum() for x in r), sum(x["actual"].sum() for x in t)
    return sr / st, ar / at


def untargeted(d):
    m = lambda st: d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null())
    pa, tg = m("team_pass_att"), m("team_targets")
    return pa["mean"].mean() - tg["mean"].mean(), pa["actual"].mean() - tg["actual"].mean()


def logit(p):
    return float(np.log(p / (1 - p)))


def fit_ta():
    for split in ("pre", "ho"):
        s, r = untargeted(fit_data(split, BASE))
        ta = float(np.log((r - SPIKES) / (s - SPIKES)))
        print(f"[{split}] untargeted per team-game sim {s:.3f} real {r:.3f} -> ta = {ta:+.4f}")


def fit_b(which: str):
    v = BASE if which == "c1" else SHIFT_ONLY
    for split in ("pre", "ho"):
        d = fit_data(split, v)
        out = []
        for g, sl in GROUPS.items():
            s, r = catch(d, sl)
            out.append(f"{which}_b_{g.lower()} = {logit(r) - logit(s):+.4f}   # catch rate sim {s:.4f} real {r:.4f}")
        print(f"[{split}] from {v}:\n  " + "\n  ".join(out))


def slot_bias(d, st):
    y = played(d, st)
    return float((y["mean"] - y["actual"]).mean()), y.height


def qb_slope(d):
    y = played(d, "QB1_pass_yds")
    x, a = y["mean"].to_numpy(), y["actual"].to_numpy()
    return float(np.polyfit(x - x.mean(), a, 1)[0])


def section(md, title, data: dict[str, pl.DataFrame]):
    labs = list(data)
    md += [f"## {title}", "", "| | " + " | ".join(labs) + " |", "|---|" + "---:|" * len(labs)]
    for g, sl in GROUPS.items():
        cells = []
        for lab in labs:
            s, r = catch(data[lab], sl)
            cells.append(f"{s:.4f} / {r:.4f} ({s - r:+.4f})")
        md.append(f"| {g} catch rate sim / real | " + " | ".join(cells) + " |")
    cells = []
    for lab in labs:
        c, a = played(data[lab], "QB1_pass_cmp"), played(data[lab], "QB1_pass_att")
        cells.append(f"{c['mean'].sum() / a['mean'].sum():.4f} / {c['actual'].sum() / a['actual'].sum():.4f}")
    md.append("| QB1 completions per attempt sim / real | " + " | ".join(cells) + " |")
    md.append("| untargeted throws per team-game sim / real | " + " | ".join(
        "{:.2f} / {:.2f}".format(*untargeted(data[lab])) for lab in labs) + " |")
    for st in [f"{s}_rec" for s in SLOTS] + [f"{s}_rec_yds" for s in SLOTS] + ["QB1_pass_yds"]:
        md.append(f"| {st} bias | " + " | ".join(f"{slot_bias(data[lab], st)[0]:+.3f}" for lab in labs) + " |")
    md.append("| QB1_pass_yds slope (actual on sim mean) | " + " | ".join(f"{qb_slope(data[lab]):.3f}" for lab in labs) + " |")
    for st, lab_ in (("team_points", "points per team-game"), ("team_pass_rate", "pass rate")):
        cells = []
        for lab in labs:
            x = data[lab].filter((pl.col("stat") == st) & pl.col("actual").is_not_null())
            cells.append(f"{x['mean'].mean():.3f} / {x['actual'].mean():.3f}")
        md.append(f"| {lab_} sim / real | " + " | ".join(cells) + " |")
    md.append("")
    return md


def rule(md, d0, variants):
    for lab, d1 in variants.items():
        rows = PR.judge(d0, d1, lab, np.random.default_rng(11))
        fails = [r for r in rows if r[6]]
        md += [f"## Frozen props rule (2019-24, v2.2 + V1 -> {lab}): {'FAIL' if fails else 'pass'}", "",
               "Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.", "",
               "| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |",
               "|---|---:|---:|---:|---:|---|---|---|"]
        for st, f0, f1, d, se, hit, why in rows:
            if hit or st.endswith(("catch_rate", "_rec", "_rec_yds")) or st == "QB1_pass_yds":
                md.append(f"| {st} | {f0[0]:+.4f} | {f1[0]:+.4f} | {f0[2]:.2f} | {f1[2]:.2f} | {d[0]:+.4f}, {d[1]:+.3f} | "
                          f"{se[0]:.4f}, {se[1]:.3f} | "
                          f"{('**fail**: ' + '; '.join(why)) if why else ('screen hit, not significant' if hit else 'no hit')} |")
        md.append("")
    return md


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    if a[0] == "fit-ta":
        fit_ta()
        return 0
    if a[0] == "fit-b":
        fit_b(a[1])
        return 0
    rt = a[a.index("--runtime") + 1] if "--runtime" in a else ""
    P = {lab: pre(v) for lab, v in VARS.items()}
    H26 = {lab: ho(2026, v) for lab, v in VARS.items()}
    H25 = {"v2.2 + V1": ho(2025, BASE), "C2 shift only": ho(2025, SHIFT_ONLY)}
    md = ["# v2.3 step 2: catch-rate fix, C1 / C2 vs v2.2 + V1 — report only", "",
          "Plan: `docs/v23_catch_rate_plan.md` (written before any change or fit). Baseline v2.2 + V1 (target counting fix, "
          "props rule exemption E1). C1 = slot-group completion intercepts refit under correct counting; C2 = dropback "
          "throwaway logit shift + intercepts refit with the shift on. Values: config/pbp_stage3.toml [catch_rate_v23]. "
          "2019-24: values fit on 2019-24 (in sample, as every v2.2 change). 2026 weeks 1-13: values fit on the 2025 "
          "holdout run (nothing from 2026), 2026 simulated with the 2023-25 holdout config (`_avfix` prep). "
          "Cells: sim / real, or bias = sim mean - actual over player-games played.", ""]
    md = section(md, "2026 weeks 1-13 (walk-forward test; no participation data: all slot rows, not only players who played)", H26)
    md = section(md, "2019-24 (in sample)", P)
    md = section(md, "2025 (fit season of the 2026 values: in sample)", H25)
    md = rule(md, P["v2.2 + V1"], {k: v for k, v in P.items() if k != "v2.2 + V1"})
    if rt:
        md += [f"Runtime: {rt}"]
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("wrote", MD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
