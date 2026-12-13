"""QB rushing fix: baseline vs R1 vs R2 (independent Mode, site code), by QB type. Aggregates only.
    python compare_v.py <Q> <prop_snapshots.parquet>"""
import glob
import sys

import numpy as np
import pandas as pd

Q, SNAP = sys.argv[1], sys.argv[2]
V = ["base", "R1", "R2"]
act = pd.read_parquet(f"{Q}/actuals.parquet").rename(columns={"pid": "qb_id"})
KEEP = ["rush_att", "rush_yards", "scr_att", "scr_yds", "kn_att", "kn_yds", "pass_att", "completions", "pass_yards"]
LINES = [("rush_yards", 0.5, "rushing_yards"), ("rush_yards", 1.5, "rushing_yards"), ("rush_yards", 9.5, "rushing_yards"),
         ("rush_yards", 19.5, "rushing_yards"), ("rush_att", 1.5, "carries"), ("rush_att", 2.5, "carries"),
         ("rush_att", 4.5, "carries")]
D, SIMS = {}, {}
for v in V:
    rows = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{Q}/out_{v}/rows_*.parquet"))], ignore_index=True)
    sims = {}
    for f in sorted(glob.glob(f"{Q}/out_{v}/sims_*.npz")):
        z = np.load(f)
        sims.update({k: z[k] for k in z.files})
    d = rows.merge(act, on=["game_id", "qb_id"], how="left", suffixes=("", "_a"))
    d = d[d["attempts"].fillna(0) >= 10].copy()
    d["type"] = pd.cut(d["prior_nonkneel"], [-1, 2.5, 4.5, 99], labels=["pocket", "middle", "mobile"])
    d["type"] = d["type"].cat.add_categories("no history").fillna("no history")
    d["set"] = np.where(d["season"] < 2026, "2024-25", "2026 wk 1-13")
    S = lambda r, c, sims=sims: sims[f"{r.game_id}|{r.team}|{r.mode}|{c}"].astype(float)
    for c in KEEP:
        d[f"m_{c}"] = [S(r, c).mean() for r in d.itertuples()]
        d[f"md_{c}"] = [np.median(S(r, c)) for r in d.itertuples()]
    for c, ln, _ in LINES:
        d[f"p_{c}_{ln}"] = [(S(r, c) > ln).mean() for r in d.itertuples()]
    d["cov_py"] = [np.quantile(S(r, "pass_yards"), .1) <= r.passing_yards <= np.quantile(S(r, "pass_yards"), .9) for r in d.itertuples()]
    d["cov_pa"] = [np.quantile(S(r, "pass_att"), .1) <= r.attempts <= np.quantile(S(r, "pass_att"), .9) for r in d.itertuples()]
    d["cov_ry"] = [np.quantile(S(r, "rush_yards"), .1) <= r.rushing_yards <= np.quantile(S(r, "rush_yards"), .9) for r in d.itertuples()]
    D[v], SIMS[v] = d, sims

b = D["base"]
assert all(len(D[v]) == len(b) for v in V), {v: len(D[v]) for v in V}


def se(x):
    x = np.asarray(x, float)
    return x.std(ddof=1) / np.sqrt(len(x))


out = ["## Results: baseline vs R1 vs R2 (independent Mode, 2024-25 decides; 2026 weeks 1-13 shown, not used)", ""]
TY = ["pocket", "middle", "mobile"]
for st in ["2024-25", "2026 wk 1-13"]:
    out += [f"### {st}: QB rushing per game, model (base / R1 / R2) vs real", "",
            "| QB type | QB-games | scrambles | real | rush att | real | rush yds | real | median rush yds | real |",
            "|---|---:|---|---:|---|---:|---|---:|---|---:|"]
    for ty in TY:
        x = {v: D[v][(D[v]["set"] == st) & (D[v]["type"] == ty)] for v in V}
        r = x["base"]
        g = lambda c: " / ".join(f"{x[v][c].mean():.2f}" for v in V)
        gm = " / ".join(f"{np.median(x[v]['md_rush_yards']):.1f}" for v in V)
        out.append(f"| {ty} | {len(r)} | {g('m_scr_att')} | {r.n_scramble.mean():.2f} | {g('m_rush_att')} | {r.carries.mean():.2f} | "
                   f"{g('m_rush_yards')} | {r.rushing_yards.mean():.2f} | {gm} | {r.rushing_yards.median():.1f} |")
    out += ["", f"### {st}: rushing components, model (base / R1 / R2) vs real", "",
            "| QB type | scramble yds | real | designed runs | real | designed yds | real | kneels | real |", "|---|---|---:|---|---:|---|---:|---|---:|"]
    for ty in TY:
        x = {v: D[v][(D[v]["set"] == st) & (D[v]["type"] == ty)] for v in V}
        r = x["base"]
        g = lambda f_: " / ".join(f"{f_(x[v]).mean():.2f}" for v in V)
        out.append(f"| {ty} | {g(lambda z: z.m_scr_yds)} | {r.y_scramble.mean():.2f} | "
                   f"{g(lambda z: z.m_rush_att - z.m_scr_att - z.m_kn_att)} | {(r.n_designed + r.n_sneak_or_short).mean():.2f} | "
                   f"{g(lambda z: z.m_rush_yards - z.m_scr_yds - z.m_kn_yds)} | {(r.y_designed + r.y_sneak_or_short).mean():.2f} | "
                   f"{g(lambda z: z.m_kn_att)} | {r.n_kneel.mean():.2f} |")
    out += ["", f"### {st}: P(over), model (base / R1 / R2) vs real (SE)", "",
            "| QB type | " + " | ".join(f"{'yds' if c == 'rush_yards' else 'att'} > {ln}" for c, ln, _ in LINES) + " |",
            "|---|" + "---|" * len(LINES)]
    for ty in TY:
        x = {v: D[v][(D[v]["set"] == st) & (D[v]["type"] == ty)] for v in V}
        cells = []
        for c, ln, ac in LINES:
            y = (x["base"][ac] > ln).astype(float)
            cells.append(" / ".join(f"{x[v][f'p_{c}_{ln}'].mean():.2f}" for v in V) + f" vs {y.mean():.2f} ({se(y):.2f})")
        out.append(f"| {ty} | " + " | ".join(cells) + " |")
    out += ["", f"### {st}: passing knock-on, model (base / R1 / R2) vs real; p10-p90 coverage (0.80 = right)", "",
            "| QB type | pass att | real | completions | real | pass yds | real | coverage pass att | coverage pass yds | coverage rush yds |",
            "|---|---|---:|---|---:|---|---:|---|---|---|"]
    for ty in TY + ["all"]:
        x = {v: D[v][(D[v]["set"] == st) & ((D[v]["type"] == ty) | (ty == "all"))] for v in V}
        r = x["base"]
        g = lambda c: " / ".join(f"{x[v][c].mean():.2f}" for v in V)
        out.append(f"| {ty} | {g('m_pass_att')} | {r.attempts.mean():.2f} | {g('m_completions')} | {r.completions.mean():.2f} | "
                   f"{g('m_pass_yards')} | {r.passing_yards.mean():.1f} | {g('cov_pa')} | {g('cov_py')} | {g('cov_ry')} |")
    out.append("")

# decision checks (2024-25), with paired SEs of the gap change
out += ["### Decision checks (2024-25, rules fixed in the plan)", "",
        "| check | QB type | base gap (model − real) | R1 gap | R2 gap |", "|---|---|---|---|---|"]
real_col = {"m_scr_att": "n_scramble", "m_rush_yards": "rushing_yards", "m_rush_att": "carries",
            "m_pass_att": "attempts", "m_completions": "completions", "m_pass_yards": "passing_yards"}
for lab, mc in [("scrambles", "m_scr_att"), ("rushing yards", "m_rush_yards"), ("rush attempts", "m_rush_att"),
                ("designed-run yards", None), ("pass attempts", "m_pass_att"), ("completions", "m_completions"), ("passing yards", "m_pass_yards")]:
    for ty in TY:
        cells = []
        for v in V:
            z = D[v][(D[v]["set"] == "2024-25") & (D[v]["type"] == ty)]
            if mc is None:
                e = (z.m_rush_yards - z.m_scr_yds - z.m_kn_yds) - (z.y_designed + z.y_sneak_or_short)
            else:
                e = z[mc] - z[real_col[mc]]
            cells.append(f"{e.mean():+.2f} ({se(e):.2f})")
        out.append(f"| {lab} | {ty} | " + " | ".join(cells) + " |")
out.append("")
out.append("Scramble ratio m (2024-25 QB-games): " + ", ".join(
    f"{ty} median {D['R1'][(D['R1']['set'] == '2024-25') & (D['R1']['type'] == ty)]['scr_mult'].median():.2f}" for ty in TY))
print("\n".join(out))
for v in V:
    D[v].to_parquet(f"{Q}/cmp_{v}.parquet", index=False)
