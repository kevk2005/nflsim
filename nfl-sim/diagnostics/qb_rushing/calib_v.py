"""2026 closing-line calibration (report only) for base / R1 / R2, independent Mode. python calib_v.py <Q> <snap>"""
import glob, sys
import numpy as np, pandas as pd
Q, SNAP = sys.argv[1], sys.argv[2]
out = []
for VAR in ["base", "R1", "R2"]:
    sims = {}
    for f in sorted(glob.glob(f"{Q}/out_{VAR}/sims_*.npz")):
        z = np.load(f); sims.update({k: z[k] for k in z.files})
    d = pd.read_parquet(f"{Q}/cmp_{VAR}.parquet")
    d["type"] = d["type"].astype(str).map({"pocket": "pocket (<2.5)", "middle": "middle (2.5-4.5)", "mobile": "mobile (4.5+)"}).fillna("no history")
    S = lambda r, c: sims[f"{r.game_id}|{r.team}|{r.mode}|{c}"].astype(float)
    se = lambda v: np.asarray(v, float).std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan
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
    out += [f"### {VAR}: calibration vs closing lines (2026: backfill weeks 1-7 closing, week-13 final; {j[j['mode']=='independent'].game_id.nunique()} games)", "",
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
    out.append("")
print("\n".join(out))
