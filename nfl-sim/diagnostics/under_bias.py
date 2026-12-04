"""Under-bias diagnostics (report only; changes no model code).

Backtest part: walk-forward outputs already saved, every prediction made with
data from before its game:
  data/processed/tail_pit.parquet            per player x stat x game: sim mean,
      p10..p90, randomized PIT of the actual result (2024 -> 2026 wk 12,
      market_anchored, QB exits off = the app default, 2,000 sims)
  data/processed/prop_wf_props_anchored_noexits.parquet   P(over) at self-set
      lines (model median and fixed grid), graded on official stats
  data/processed/tail_actuals.parquet        official stats (trailing averages
      use only games before the one predicted)
Live part: this week's saved book props (data/processed/prop_snapshots.parquet),
priced with the app's default settings (market_anchored, QB exits off,
10,000 sims, seed 0).

Run from nfl-sim/:  python diagnostics/under_bias.py
Writes diagnostics/out/*.json and diagnostics/figs/*.png.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

P = ROOT / "data" / "processed"
OUT = ROOT / "diagnostics" / "out"
FIG = ROOT / "diagnostics" / "figs"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

BOOK_STATS = ["pass_yards", "pass_att", "completions", "pass_td", "rush_att", "rush_yards",
              "receptions", "rec_yards"]                     # stats with book over/under markets
ALL_STATS = BOOK_STATS + ["targets", "interceptions", "tds"]
Z90 = 2.5631                                                  # p90 - p10 of a normal, in sds
FLOOR = {"pass_yards": 25, "rush_yards": 10, "rec_yards": 10, "pass_att": 3, "completions": 3,
         "rush_att": 2, "receptions": 1, "targets": 1, "pass_td": .5, "interceptions": .5, "tds": .3}
BINS = [.5, .6, .7, .8, .9, 1.0001]
BIN_LBL = ["50–60", "60–70", "70–80", "80–90", "90+"]
res: dict = {}


def save(name, obj):
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, default=float))


# --------------------------------------------------------------------------- #
# trailing averages (as-of: only games before the predicted one)
# --------------------------------------------------------------------------- #
act = pd.read_parquet(P / "tail_actuals.parquet")
act["gameday"] = pd.to_datetime(act["gameday"])
act = act.sort_values(["player_id", "gameday"])
trail = {}
for s in ALL_STATS:
    g = act.groupby("player_id")[s]
    trail[s] = pd.DataFrame({
        "player_id": act["player_id"], "game_id": act["game_id"], "gameday": act["gameday"],
        "trail": g.transform(lambda x: x.shift(1).rolling(8, min_periods=1).mean()),
        "ntrail": g.transform(lambda x: x.shift(1).rolling(8, min_periods=1).count()).fillna(0)})


def latest_trail(player_id, stat, before):
    """Trailing 8-game average of games strictly before `before` (live slate)."""
    x = act[(act["player_id"] == player_id) & (act["gameday"] < pd.Timestamp(before))].tail(8)
    return (float(x[stat].mean()) if len(x) else np.nan), int(len(x))


# --------------------------------------------------------------------------- #
# 1a-c: bias, spread, tails (game-report walk-forward, regular players)
# --------------------------------------------------------------------------- #
t = pd.read_parquet(P / "tail_pit.parquet")
t = t[t["played"] & t["actual_value"].notna()].copy()
t["sd_sim"] = (t["p90"] - t["p10"]) / Z90
t["resid"] = t["actual_value"] - t["mean"]
reg = t[t["pit_scored"]].copy()
tt = pd.concat([trail[s].assign(stat=s) for s in ALL_STATS])
reg = reg.merge(tt[["player_id", "game_id", "stat", "trail", "ntrail"]], on=["player_id", "game_id", "stat"],
                how="left")

rows = []
for s in ALL_STATS:
    x = reg[reg["stat"] == s]
    if x.empty:
        continue
    rows.append({"stat": s, "n": len(x), "sim_mean": x["mean"].mean(), "actual_mean": x["actual_value"].mean(),
                 "bias": x["resid"].mean(), "bias_pct": x["resid"].mean() / x["mean"].mean(),
                 "sim_median": x["p50"].mean(), "below_sim_median": (x["pit"] < .5).mean(),
                 "rmse_resid": np.sqrt((x["resid"] ** 2).mean()), "rms_sim_sd": np.sqrt((x["sd_sim"] ** 2).mean()),
                 "below_p10": (x["pit"] < .1).mean(), "above_p90": (x["pit"] > .9).mean(),
                 "below_p5": (x["pit"] < .05).mean(), "above_p95": (x["pit"] > .95).mean()})
abc = pd.DataFrame(rows)
abc["spread_ratio"] = abc["rmse_resid"] / abc["rms_sim_sd"]
res["abc"] = abc.to_dict("records")
res["abc_note"] = {"n_rows": int(len(reg)), "games": int(reg["game_id"].nunique()),
                   "seasons": sorted(reg["season"].unique().tolist())}

# PIT histograms: sim vs actual distribution (flat = right)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.4), sharey=True)
for a, s in zip(ax, ["rec_yards", "receptions", "pass_yards"]):
    x = reg[reg["stat"] == s]["pit"]
    a.hist(x, bins=20, range=(0, 1), color="#3b82f6", alpha=.85, weights=np.full(len(x), 20 / len(x)))
    a.axhline(1, color="#f59e0b", ls="--", lw=1.2, label="perfect (flat)")
    a.set_title(f"{s}  (n={len(x):,})"); a.set_xlabel("where the actual result fell in the sim (percentile)")
ax[0].set_ylabel("density"); ax[0].legend(loc="upper center", fontsize=8)
fig.suptitle("Sim vs actual: percentile of the actual result inside the simulated distribution", fontsize=11)
fig.tight_layout(); fig.savefig(FIG / "pit_histograms.png", dpi=130); plt.close(fig)

# sim mean vs actual, binned (stars vs others visually)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
for a, s in zip(ax, ["rec_yards", "receptions", "pass_yards"]):
    x = reg[reg["stat"] == s].copy()
    x["q"] = pd.qcut(x["mean"], 10, duplicates="drop")
    g = x.groupby("q", observed=True).agg(sim=("mean", "mean"), actual=("actual_value", "mean"),
                                          med=("p50", "mean"), amed=("actual_value", "median"))
    a.plot(g["sim"], g["actual"], "o-", color="#3b82f6", label="actual mean")
    a.plot(g["sim"], g["amed"], "s--", color="#a78bfa", label="actual median")
    a.plot(g["sim"], g["med"], "^:", color="#4ade80", label="sim median")
    lim = [g["sim"].min() * .9, g["sim"].max() * 1.05]
    a.plot(lim, lim, color="#94a3b8", lw=1, label="sim mean = actual")
    a.set_title(s); a.set_xlabel("sim mean (decile)")
ax[0].set_ylabel("value"); ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(FIG / "sim_vs_actual_deciles.png", dpi=130); plt.close(fig)

# --------------------------------------------------------------------------- #
# 1d-e: calibration and under lean at self-set lines (no book price history)
# --------------------------------------------------------------------------- #
pr = pd.read_parquet(P / "prop_wf_props_anchored_noexits.parquet")
pr = pr[pr["played"] & pr["y"].notna()].copy()
pr["p_under"] = 1 - pr["p_over"]
pr["y_under"] = 1 - pr["y"].astype(float)
mk2stat = {"passing_yards": "pass_yards", "pass_attempts": "pass_att", "completions": "completions",
           "passing_tds": "pass_td", "rush_attempts": "rush_att", "rushing_yards": "rush_yards",
           "receptions": "receptions", "receiving_yards": "rec_yards", "anytime_td": "tds"}
pr["stat"] = pr["market"].map(mk2stat).fillna(pr["market"])
ou = pr[pr["market"] != "anytime_td"]


def calib(d: pd.DataFrame, side: str) -> pd.DataFrame:
    p = d["p_under"] if side == "under" else d["p_over"]
    y = d["y_under"] if side == "under" else d["y"].astype(float)
    k = pd.cut(p, BINS, right=False, labels=BIN_LBL)
    return (pd.DataFrame({"bin": k, "p": p, "y": y}).dropna(subset=["bin"])
            .groupby("bin", observed=False).agg(n=("y", "size"), model=("p", "mean"), actual=("y", "mean"))
            .reset_index())


res["calib_under"] = calib(ou, "under").to_dict("records")
res["calib_over"] = calib(ou, "over").to_dict("records")
res["calib_under_by_stat"] = {s: calib(ou[ou["stat"] == s], "under").to_dict("records") for s in BOOK_STATS}
med = ou[ou["line_type"] == "median"]
res["median_lines"] = (med.groupby("stat").agg(n=("y", "size"), model_under=("p_under", "mean"),
                                                actual_under=("y_under", "mean")).reset_index().to_dict("records"))
lean = []
for lt, d in ou.groupby("line_type"):
    pu = d["p_under"] > .5
    lean.append({"line_type": lt, "n": len(d), "share_under_picks": pu.mean(),
                 "under_pick_hit": d.loc[pu, "y_under"].mean(), "over_pick_hit": d.loc[~pu, "y"].astype(float).mean(),
                 "actual_under_rate": d["y_under"].mean(), "model_under_rate": d["p_under"].mean()})
res["lean_selfset"] = lean

fig, ax = plt.subplots(figsize=(5.6, 5))
for side, c in (("under", "#3b82f6"), ("over", "#f97316")):
    cb = pd.DataFrame(res[f"calib_{side}"])
    ax.plot(cb["model"], cb["actual"], "o-", color=c, label=f"model picks {side}")
    for _, r in cb.iterrows():
        ax.annotate(f"{int(r['n']):,}", (r["model"], r["actual"]), fontsize=7, xytext=(4, -10),
                    textcoords="offset points", color=c)
ax.plot([.5, 1], [.5, 1], color="#94a3b8", lw=1, ls="--", label="perfect")
ax.set_xlabel("model probability of the picked side"); ax.set_ylabel("actual hit rate")
ax.set_title("Calibration, 2024 → 2026 wk 12 (self-set lines)", fontsize=10); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(FIG / "calibration.png", dpi=130); plt.close(fig)

# --------------------------------------------------------------------------- #
# 1f-g: role changes and stars vs others (backtest)
# --------------------------------------------------------------------------- #
reg["floor"] = reg["stat"].map(FLOOR)
reg["model_vs_trail"] = (reg["mean"] - reg["trail"]) / np.maximum(reg["trail"], reg["floor"])
reg["role_change"] = (reg["ntrail"] < 4) | (reg["model_vs_trail"].abs() > .35) | (reg["role"] != reg["usage_role"])
fg = []
for s in BOOK_STATS:
    for flag, x in reg[reg["stat"] == s].groupby("role_change"):
        fg.append({"stat": s, "role_change": bool(flag), "n": len(x), "bias": x["resid"].mean(),
                   "bias_pct": x["resid"].mean() / x["mean"].mean(), "mae": x["resid"].abs().mean(),
                   "below_sim_median": (x["pit"] < .5).mean(),
                   "tails_out_p10_p90": ((x["pit"] < .1) | (x["pit"] > .9)).mean()})
res["role_change"] = fg
stars = []
for s in BOOK_STATS:
    x = reg[(reg["stat"] == s) & (reg["ntrail"] >= 4)].copy()
    x["q"] = pd.qcut(x["trail"].rank(method="first"), 5, labels=["Q1 low", "Q2", "Q3", "Q4", "Q5 stars"])
    for q, y in x.groupby("q", observed=True):
        stars.append({"stat": s, "quintile": str(q), "n": len(y), "trail": y["trail"].mean(), "sim": y["mean"].mean(),
                      "actual": y["actual_value"].mean(), "bias": y["resid"].mean(),
                      "below_sim_median": (y["pit"] < .5).mean()})
res["stars"] = stars

# --------------------------------------------------------------------------- #
# 1h: game level (volume) and how much player errors move together
# --------------------------------------------------------------------------- #
qb = t[(t["stat"] == "pass_att") & (t["role"] == "QB1")]
rush = t[t["stat"] == "rush_att"].groupby(["game_id", "team"]).agg(sim=("mean", "sum"), act=("actual_value", "sum"))
res["team_volume"] = {
    "qb1_pass_att": {"n": len(qb), "sim": qb["mean"].mean(), "actual": qb["actual_value"].mean(),
                     "below_sim_median": (qb["pit"] < .5).mean(), "below_p10": (qb["pit"] < .1).mean(),
                     "actual_lt_15": (qb["actual_value"] < 15).mean()},
    "tracked_rush_att": {"n": len(rush), "sim": rush["sim"].mean(), "actual": rush["act"].mean()}}
icc = {}
for s in ["rec_yards", "receptions", "rush_yards"]:
    x = reg[reg["stat"] == s]
    z = x["pit"] - .5
    gm = z.groupby([x["game_id"], x["team"]]).transform("mean")
    k = x.groupby(["game_id", "team"]).ngroups
    icc[s] = {"n": len(x), "groups": k, "share_explained_by_team_game": float(((gm - z.mean()) ** 2).sum() / ((z - z.mean()) ** 2).sum()),
              "expected_if_independent": k / len(x)}
qp = qb.set_index(["game_id", "team"])["pit"]
rp = reg[reg["stat"] == "rec_yards"].groupby(["game_id", "team"])["pit"].mean()
j = pd.concat([qp.rename("qb"), rp.rename("rec")], axis=1).dropna()
icc["corr_qb_pass_att_pit_vs_team_rec_yards_pit"] = float(j["qb"].corr(j["rec"]))
res["game_level"] = icc
save("backtest", res)

# --------------------------------------------------------------------------- #
# live slate: this week's book props vs the model (app default settings)
# --------------------------------------------------------------------------- #
from nflsim.pipeline import load_context, simulate_game  # noqa: E402
from nflsim.markets import PLAYER_MARKETS  # noqa: E402

pp = pd.read_parquet(P / "prop_snapshots.parquet")
pp = pp[pp["player_id"].notna() & pp["fair_prob"].notna() & pp["side"].isin(["over", "under"])
        & pp["market"].map(PLAYER_MARKETS).notna()]
pp["t"] = pd.to_datetime(pp["snapshot_ts"], utc=True).fillna(pd.to_datetime(pp["pulled_at"], utc=True))
pp = pp[pp["t"] < pd.to_datetime(pp["commence_time"], utc=True)]
pp = pp[pp["t"] == pp.groupby(["game_id", "book", "market_key"])["t"].transform("max")]
un = pp[pp["side"] == "under"]
cons = (un.groupby(["game_id", "player_id", "player_raw", "market", "point"])
        .agg(book_under=("fair_prob", "median"), nbooks=("book", "nunique"), price=("price", "median"))
        .reset_index())
cons["d50"] = (cons["book_under"] - .5).abs()
cons = cons.sort_values(["nbooks", "d50"], ascending=[False, True])
main = cons.drop_duplicates(["game_id", "player_id", "market"]).copy()     # main line per player-market

ctx = load_context()
gday = ctx.games.set_index("game_id")["gameday"]
live = []
sims = {}
for gid in sorted(main["game_id"].unique()):
    sg = simulate_game(ctx, gid, 10000, seed=0, mode="market_anchored", qb_exits=False, pass_shock=0.0)
    sims[gid] = sg
    for _, r in main[main["game_id"] == gid].iterrows():
        st = PLAYER_MARKETS[r["market"]]
        x = sg.players.player_stat(r["player_id"], st)
        if x is None:
            continue
        a = sg.players.player_active(r["player_id"])
        xa = x[a].astype(float)
        if len(xa) < 200:
            continue
        tr, ntr = latest_trail(r["player_id"], st, gday[gid])
        live.append({"game_id": gid, "player": r["player_raw"], "player_id": r["player_id"], "stat": st,
                     "line": float(r["point"]), "book_under": float(r["book_under"]), "nbooks": int(r["nbooks"]),
                     "model_under": float((xa < r["point"]).mean()), "sim_mean": float(xa.mean()),
                     "sim_median": float(np.median(xa)), "p_active": float(a.mean()),
                     "trail": tr, "ntrail": ntr, "samples": xa})
lv = pd.DataFrame(live)
lv["gap"] = lv["model_under"] - lv["book_under"]
lv["pick"] = np.where(lv["gap"] > 0, "under", "over")
lv["floor"] = lv["stat"].map(FLOOR)
lv["line_vs_trail"] = (lv["line"] - lv["trail"]) / np.maximum(lv["trail"], lv["floor"])
lv["role_change"] = (lv["ntrail"] < 4) | (lv["line_vs_trail"].abs() > .35)


def counts(d: pd.DataFrame, col="gap") -> dict:
    out = {}
    for th in (0.0, 0.05, 0.10, 0.20):
        x = d[d[col].abs() > th]
        out[f"|gap|>{th:.2f}"] = {"under": int((x[col] > 0).sum()), "over": int((x[col] < 0).sum())}
    out["mean_gap_toward_under"] = float(d[col].mean())
    out["mean_abs_gap"] = float(d[col].abs().mean())
    return out


slate = {"n_markets": int(len(lv)), "games": int(lv["game_id"].nunique()), "baseline": counts(lv)}
slate["by_stat"] = (lv.groupby("stat").agg(n=("gap", "size"), mean_gap=("gap", "mean"),
                                           unders=("pick", lambda p: int((p == "under").sum())),
                                           sim_median=("sim_median", "mean"), line=("line", "mean"),
                                           trail=("trail", "mean"))
                    .reset_index().to_dict("records"))
slate["median_vs_line"] = {"share_sim_median_below_line": float((lv["sim_median"] < lv["line"]).mean()),
                           "share_trail_below_line": float((lv["trail"] < lv["line"]).mean())}
slate["role_change"] = (lv.groupby("role_change").agg(n=("gap", "size"), mean_gap=("gap", "mean"),
                                                      mean_abs_gap=("gap", lambda g: g.abs().mean()))
                        .reset_index().to_dict("records"))
top = lv.reindex(lv["gap"].abs().sort_values(ascending=False).index).head(20)
slate["top20_by_game"] = top["game_id"].value_counts().to_dict()
slate["top20"] = top[["game_id", "player", "stat", "line", "book_under", "model_under", "sim_median", "trail",
                      "ntrail", "p_active"]].to_dict("records")
# what-if (analysis only, model untouched): shift by the backtest bias, widen by the spread ratio
bias = {r["stat"]: r["bias"] for r in res["abc"]}
ratio = {r["stat"]: r["spread_ratio"] for r in res["abc"]}
for name, sh, sc in (("center", True, False), ("spread", False, True), ("center+spread", True, True)):
    g = []
    for r in lv.itertuples():
        x = r.samples
        m = x.mean()
        y = (m + (x - m) * (ratio.get(r.stat, 1.0) if sc else 1.0)) + (bias.get(r.stat, 0.0) if sh else 0.0)
        g.append(float((y < r.line).mean()) - r.book_under)
    slate[f"whatif_{name}"] = counts(lv.assign(g=g), "g")
for nm in ("Sam Roush", "Joe Burrow"):
    slate[f"case_{nm}"] = lv[lv["player"].str.contains(nm, case=False)][
        ["game_id", "stat", "line", "book_under", "model_under", "sim_mean", "sim_median", "trail", "ntrail",
         "p_active"]].to_dict("records")
save("slate", slate)

fig, ax = plt.subplots(figsize=(7, 3.4))
ax.hist(lv["gap"] * 100, bins=30, color="#3b82f6", alpha=.85)
ax.axvline(0, color="#94a3b8", lw=1)
ax.set_xlabel("model P(under) − book no-vig P(under), points"); ax.set_ylabel("markets")
ax.set_title(f"This week's main-line props ({len(lv)} markets): right of 0 = model leans under", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "slate_gaps.png", dpi=130); plt.close(fig)
print(json.dumps({"abc": res["abc"], "slate_baseline": slate["baseline"]}, indent=1, default=float)[:3000])

# --------------------------------------------------------------------------- #
# added: how much do (g) stars/shrinkage and (f) role changes explain on the slate
# --------------------------------------------------------------------------- #
st_tab = pd.DataFrame(res["stars"])
cuts = {}
for s in BOOK_STATS:
    x = reg[(reg["stat"] == s) & (reg["ntrail"] >= 4)]["trail"]
    cuts[s] = np.quantile(x, [.2, .4, .6, .8])
qlab = ["Q1 low", "Q2", "Q3", "Q4", "Q5 stars"]


def star_bias(stat, tr):
    if stat not in cuts or pd.isna(tr):
        return 0.0
    q = qlab[int(np.searchsorted(cuts[stat], tr, side="right"))]
    v = st_tab[(st_tab["stat"] == stat) & (st_tab["quintile"] == q)]["bias"]
    return float(v.iloc[0]) if len(v) else 0.0


lv["star_shift"] = [star_bias(s, tr) for s, tr in zip(lv["stat"], lv["trail"])]
lv["gap_star"] = [float(((r.samples + r.star_shift) < r.line).mean()) - r.book_under for r in lv.itertuples()]
slate["whatif_star_shift"] = counts(lv, "gap_star")
slate["whatif_star_shift_no_role_change"] = counts(lv[~lv["role_change"]], "gap_star")
slate["baseline_no_role_change"] = counts(lv[~lv["role_change"]])
slate["top20_role_change"] = int(lv.reindex(lv["gap"].abs().sort_values(ascending=False).index).head(20)["role_change"].sum())
slate["mean_star_shift_by_stat"] = lv.groupby("stat")["star_shift"].mean().to_dict()
q1 = t[(t["stat"] == "pass_att") & (t["role"] == "QB1")].merge(
    trail["pass_att"][["player_id", "game_id", "trail", "ntrail"]], on=["player_id", "game_id"], how="left")
q1 = q1[q1["ntrail"] >= 4]
res["pass_volume_discrimination"] = {
    "n": len(q1), "sd_sim_mean": float(q1["mean"].std()), "sd_trailing": float(q1["trail"].std()),
    "sd_actual": float(q1["actual_value"].std()),
    "corr_sim_actual": float(q1["mean"].corr(q1["actual_value"])),
    "corr_trailing_actual": float(q1["trail"].corr(q1["actual_value"])),
    "corr_sim_trailing": float(q1["mean"].corr(q1["trail"]))}
save("backtest", res)
save("slate", slate)
print(json.dumps({k: slate[k] for k in ("whatif_star_shift", "whatif_star_shift_no_role_change",
                                        "baseline_no_role_change", "top20_role_change", "mean_star_shift_by_stat")},
                 default=float, indent=1))
print(json.dumps(res["pass_volume_discrimination"], default=float))

# --------------------------------------------------------------------------- #
# added: player-level discrimination (is everyone pulled to the role average?)
# actual = a + b * sim_mean, per stat and QB / non-QB, fitted on the backtest.
# b > 1: the sim spreads players too little (shrinkage too strong).
# --------------------------------------------------------------------------- #
allp = t.copy()
allp["grp"] = np.where(allp["position"] == "QB", "QB", "other")
fits = {}
for (s, g), x in allp[allp["stat"].isin(BOOK_STATS)].groupby(["stat", "grp"]):
    if len(x) < 300 or x["mean"].std() < 1e-6:
        continue
    b, a = np.polyfit(x["mean"], x["actual_value"], 1)
    fits[(s, g)] = (float(a), float(b))
res["recalibration_slopes"] = [{"stat": s, "group": g, "n": int(((allp["stat"] == s) & (allp["grp"] == g)).sum()),
                                "intercept": a, "slope": b} for (s, g), (a, b) in fits.items()]
pos = {}
for gid, sg in sims.items():
    for side, tp in sg.players.teams.items():
        for pid, ps in zip(tp.ids, tp.position):
            pos[pid] = ps
lv["grp"] = np.where(lv["player_id"].map(pos) == "QB", "QB", "other")


def recal_gap(r):
    a, b = fits.get((r.stat, r.grp), (0.0, 1.0))
    m = r.samples.mean()
    return float(((r.samples + (a + b * m - m)) < r.line).mean()) - r.book_under


lv["gap_recal"] = [recal_gap(r) for r in lv.itertuples()]
slate["whatif_recalibrated_centers"] = counts(lv, "gap_recal")
slate["whatif_recalibrated_centers_no_role_change"] = counts(lv[~lv["role_change"]], "gap_recal")
slate["recal_by_stat"] = lv.groupby("stat")[["gap", "gap_recal"]].mean().to_dict()
qbr = allp[(allp["grp"] == "QB") & (allp["stat"] == "rush_yards") & (allp["role"] == "QB1")]
save("backtest", res)
save("slate", slate)
print(pd.DataFrame(res["recalibration_slopes"]).round(3).to_string())
for k in ("baseline", "whatif_recalibrated_centers", "whatif_recalibrated_centers_no_role_change"):
    print(k, {kk: (f"{vv['under']}/{vv['over']}" if isinstance(vv, dict) else round(vv, 4)) for kk, vv in slate[k].items()})
print(json.dumps(slate["recal_by_stat"], default=float))
