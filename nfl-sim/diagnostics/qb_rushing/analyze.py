"""QB diagnosis analysis: site-model backtest (out/) vs real QB stats (actuals.parquet) and saved closing lines
(backfill weeks 1-7 closing + week-13 final consensus). Prints markdown tables (aggregates only)."""
import glob
import sys

import numpy as np
import pandas as pd

Q = sys.argv[1]
SNAP = sys.argv[2]           # data/processed/prop_snapshots.parquet (backfill)
rows = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{Q}/out/rows_*.parquet"))], ignore_index=True)
sims = {}
for f in sorted(glob.glob(f"{Q}/out/sims_*.npz")):
    z = np.load(f)
    sims.update({k: z[k] for k in z.files})
act = pd.read_parquet(f"{Q}/actuals.parquet")
act = act.rename(columns={"pid": "qb_id"})
d = rows.merge(act, on=["game_id", "qb_id"], how="left", suffixes=("", "_a"))
d["played"] = d["attempts"].fillna(0) >= 10
d = d[d["played"]].copy()


def S(r, c):
    return sims[f"{r.game_id}|{r.team}|{r.mode}|{c}"].astype(float)


d["type"] = pd.cut(d["prior_nonkneel"], [-1, 2.5, 4.5, 99], labels=["pocket (<2.5)", "middle (2.5-4.5)", "mobile (4.5+)"])
d["type"] = d["type"].cat.add_categories("no history").fillna("no history")
for c in ["rush_att", "rush_yards", "scr_att", "scr_yds", "kn_att", "kn_yds", "pass_att", "completions", "pass_yards"]:
    d[f"m_{c}"] = [S(r, c).mean() for r in d.itertuples()]
d["m_des_att"] = d["m_rush_att"] - d["m_scr_att"] - d["m_kn_att"]
d["m_des_yds"] = d["m_rush_yards"] - d["m_scr_yds"] - d["m_kn_yds"]
d["a_des_att"] = d["n_designed"] + d["n_sneak_or_short"]
d["a_des_yds"] = d["y_designed"] + d["y_sneak_or_short"]
d["set"] = np.where(d["season"] < 2026, "2024-25", "2026 wk 1-13")


def se(v):
    v = np.asarray(v, float)
    return v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan


def f(a, b):
    return f"{a:.2f} / {b:.2f}"


out = []
I = d[d["mode"] == "independent"]
out += ["### 3a. QB1 rushing, model vs actual (independent Mode; QBs who started, 10+ pass attempts)", "",
        "| set | QB type | QB-games | rush att mean model / real | median model / real | rush yds mean model / real | median model / real |",
        "|---|---|---:|---|---|---|---|"]
for (st, ty), x in I.groupby(["set", "type"], observed=True):
    med = lambda c: np.median([np.median(S(r, c)) for r in x.itertuples()])
    out.append(f"| {st} | {ty} | {len(x)} | {f(x.m_rush_att.mean(), x.carries.mean())} | {f(med('rush_att'), x.carries.median())} | "
               f"{f(x.m_rush_yards.mean(), x.rushing_yards.mean())} | {f(med('rush_yards'), x.rushing_yards.median())} |")
out += ["", "### 3b. P(over) at common lines: model average vs real frequency (SE)", "",
        "| set | QB type | n | yds > 0.5 | yds > 1.5 | yds > 9.5 | yds > 19.5 | att > 1.5 | att > 2.5 | att > 4.5 |",
        "|---|---|---:|---|---|---|---|---|---|---|"]
for (st, ty), x in I.groupby(["set", "type"], observed=True):
    cells = []
    for c, ln, ac in [("rush_yards", 0.5, "rushing_yards"), ("rush_yards", 1.5, "rushing_yards"), ("rush_yards", 9.5, "rushing_yards"),
                      ("rush_yards", 19.5, "rushing_yards"), ("rush_att", 1.5, "carries"), ("rush_att", 2.5, "carries"), ("rush_att", 4.5, "carries")]:
        pm = np.array([(S(r, c) > ln).mean() for r in x.itertuples()])
        y = (x[ac].to_numpy() > ln).astype(float)
        cells.append(f"{pm.mean():.2f} vs {y.mean():.2f} ({se(y):.2f})")
    out.append(f"| {st} | {ty} | {len(x)} | " + " | ".join(cells) + " |")
out += ["", "### 3c. Where QB rushes come from: model vs real per QB-game (attempts; yards)", "",
        "| set | QB type | n | scrambles | kneels | designed (incl. sneaks) | of which ydstogo<=1 (real) | scramble yds | kneel yds | designed yds |",
        "|---|---|---:|---|---|---|---|---|---|---|"]
for (st, ty), x in I.groupby(["set", "type"], observed=True):
    out.append(f"| {st} | {ty} | {len(x)} | {f(x.m_scr_att.mean(), x.n_scramble.mean())} | {f(x.m_kn_att.mean(), x.n_kneel.mean())} | "
               f"{f(x.m_des_att.mean(), x.a_des_att.mean())} | {x.n_sneak_or_short.mean():.2f} | {f(x.m_scr_yds.mean(), x.y_scramble.mean())} | "
               f"{f(x.m_kn_yds.mean(), x.y_kneel.mean())} | {f(x.m_des_yds.mean(), x.a_des_yds.mean())} |")
# does the model track individual QBs? slope of real on model, by component
out += ["", "### 3d. Does the model's per-QB number track reality? (slope of real on model across QB-games, 2024-25; 1 = tracks, 0 = no information)", "",
        "| component | SD of model mean across QB-games | slope (SE) |", "|---|---:|---|"]
x = I[I["set"] == "2024-25"]
for lab, mc, ac in [("rush attempts", "m_rush_att", "carries"), ("rushing yards", "m_rush_yards", "rushing_yards"),
                    ("scrambles", "m_scr_att", "n_scramble"), ("designed runs", "m_des_att", "a_des_att"), ("kneels", "m_kn_att", "n_kneel"),
                    ("pass attempts", "m_pass_att", "attempts"), ("completions", "m_completions", "completions"), ("passing yards", "m_pass_yards", "passing_yards")]:
    a, b = x[mc].to_numpy(), x[ac].to_numpy(float)
    A = np.c_[np.ones_like(a), a]
    beta, res, *_ = np.linalg.lstsq(A, b, rcond=None)
    s2 = ((b - A @ beta) ** 2).sum() / (len(b) - 2)
    sb = np.sqrt(s2 * np.linalg.inv(A.T @ A)[1, 1])
    out.append(f"| {lab} | {a.std():.2f} | {beta[1]:.2f} ({sb:.2f}) |")

# ---- item 6: passing
out += ["", "### 6. QB passing, model vs actual (independent Mode)", "",
        "| set | QB-games | pass att model / real | completions model / real | passing yds model / real | model SD vs real SD of pass att | PIT coverage p10-p90 pass yds |",
        "|---|---:|---|---|---|---|---|"]
for st, x in I.groupby("set"):
    sdm = np.mean([S(r, "pass_att").std() for r in x.itertuples()])
    resid = (x.attempts - x.m_pass_att).std()
    cov = np.mean([(np.quantile(S(r, "pass_yards"), 0.1) <= r.passing_yards <= np.quantile(S(r, "pass_yards"), 0.9)) for r in x.itertuples()])
    out.append(f"| {st} | {len(x)} | {f(x.m_pass_att.mean(), x.attempts.mean())} | {f(x.m_completions.mean(), x.completions.mean())} | "
               f"{f(x.m_pass_yards.mean(), x.passing_yards.mean())} | {sdm:.2f} vs {resid:.2f} | {cov:.2f} (0.80 = right) |")

# ---- item 4: calibration vs closing lines
snap = pd.read_parquet(SNAP)
snap = snap[(snap["pull_kind"] == "closing") & snap["market"].isin(["rushing_yards", "rush_attempts", "passing_yards", "pass_attempts", "completions"])]
snap = snap[pd.to_datetime(snap["snapshot_ts"], utc=True) < pd.to_datetime(snap["commence_time"], utc=True)]
M = {"rushing_yards": "rush_yds", "rush_attempts": "rush_att", "passing_yards": "pass_yds", "pass_attempts": "pass_att", "completions": "pass_cmp"}
cl = []
for (g, p, m), x in snap.dropna(subset=["player_id"]).groupby(["game_id", "player_id", "market"]):
    pt = x["point"].mode()
    if pt.empty:
        continue
    pt = float(pt.iloc[0])
    o = x[(x["point"] == pt) & (x["side"].str.lower() == "over") & x["fair_prob"].notna()]
    if len(o):
        cl.append({"game_id": g, "player_id": p, "stat": M[m], "line": pt, "mkt_p_over": float(o["fair_prob"].median()), "src": "backfill closing"})
cl = pd.DataFrame(cl)
w13 = pd.read_csv(f"{Q}/qb_closes.csv")
w13 = w13[(w13["pull"] == "final") & w13["vig_removed"]][["game_id", "player_id", "stat", "line", "mkt_p_over"]].assign(src="week-13 final")
cl = pd.concat([cl, w13], ignore_index=True)
SIM = {"rush_yds": "rush_yards", "rush_att": "rush_att", "pass_yds": "pass_yards", "pass_att": "pass_att", "pass_cmp": "completions"}
ACT = {"rush_yds": "rushing_yards", "rush_att": "carries", "pass_yds": "passing_yards", "pass_att": "attempts", "pass_cmp": "completions"}
j = d.merge(cl, left_on=["game_id", "qb_id"], right_on=["game_id", "player_id"], how="inner")
j["p_model"] = [(S(r, SIM[r.stat]) > r.line).mean() for r in j.itertuples()]
j["y"] = [float(getattr(r, ACT[r.stat]) > r.line) for r in j.itertuples()]
j = j[j["line"] % 1 != 0]          # half-point lines only (no pushes)
j["kind"] = np.where(j["stat"] == "rush_yds", np.where(j["line"] <= 1.5, "rush yds <= 1.5", "rush yds > 1.5"),
                     np.where(j["stat"] == "rush_att", "rush att", "passing (att / cmp / yds)"))
out += ["", f"### 4. Calibration vs closing lines (2026: backfill weeks 1-7 closing, week-13 final; {j[j['mode']=='independent'].game_id.nunique()} games)", "",
        "| Mode | market | QB type | n | model P(over) | market P(over) | real over rate (SE) | Brier model / market | the model's side: hit rate (SE) vs market break-even |",
        "|---|---|---|---:|---:|---:|---|---|---|"]
for (mo, k, ty), x in j.groupby(["mode", "kind", "type"], observed=True):
    if len(x) < 8:
        continue
    pm, pk, y = x["p_model"].to_numpy(), x["mkt_p_over"].to_numpy(), x["y"].to_numpy()
    side_over = pm > pk
    hit = np.where(side_over, y, 1 - y)
    be = np.where(side_over, pk, 1 - pk)
    out.append(f"| {mo} | {k} | {ty} | {len(x)} | {pm.mean():.2f} | {pk.mean():.2f} | {y.mean():.2f} ({se(y):.2f}) | "
               f"{np.mean((pm - y) ** 2):.3f} / {np.mean((pk - y) ** 2):.3f} | {hit.mean():.2f} ({se(hit):.2f}) vs {be.mean():.2f} |")
out += ["", "#### 4b. By the model's probability bin (independent Mode, QB rushing markets)", "",
        "| model P(over) bin | n | model | market | real (SE) |", "|---|---:|---:|---:|---|"]
x = j[(j["mode"] == "independent") & j["stat"].isin(["rush_yds", "rush_att"])]
for lo, hi in [(0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)]:
    z = x[(x.p_model >= lo) & (x.p_model < hi)]
    if len(z):
        out.append(f"| {lo:.1f}-{min(hi, 1):.1f} | {len(z)} | {z.p_model.mean():.2f} | {z.mkt_p_over.mean():.2f} | {z.y.mean():.2f} ({se(z.y):.2f}) |")
out.append("")
out.append(f"QB types (walk-forward, previous 10 games' non-kneel rushes per game): {I.groupby(['set', 'type'], observed=True).size().to_dict()}")
print("\n".join(out))
d.drop(columns=[]).to_parquet(f"{Q}/qb_games_model_vs_real.parquet", index=False)
j.to_parquet(f"{Q}/qb_close_calib.parquet", index=False)
