"""Scores fix_backtest.py runs against actual outcomes (and the book on the slate).

  python diagnostics/fix_eval.py base shrink pass_volume ...   (tags)
Prints tables and writes diagnostics/out/fix_eval.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "diagnostics" / "out"
LINE_STATS = ["pass_yards", "pass_att", "completions", "pass_td", "rush_att", "rush_yards", "receptions",
              "rec_yards"]
FLOOR = {"pass_yards": 25, "rush_yards": 10, "rec_yards": 10, "pass_att": 3, "completions": 3,
         "rush_att": 2, "receptions": 1, "targets": 1, "pass_td": .5, "interceptions": .5}
BINS = [.5, .6, .7, .8, .9, 1.0001]
BIN_LBL = ["50–60", "60–70", "70–80", "80–90", "90+"]
QL = ["Q1 low", "Q2", "Q3", "Q4", "Q5 high"]
ROLE_CAP = {"WR": 5, "TE": 3, "RB": 3, "FB": 1, "QB": 2}


def load(tag: str) -> pd.DataFrame:
    d = pd.read_parquet(OUT / f"fix_{tag}.parquet")
    d["resid"] = d["actual"] - d["mean"]
    d["key"] = d["game_id"] + "|" + d["player_id"] + "|" + d["stat"]
    return d


def cuts_from(base: pd.DataFrame) -> dict:
    out = {}
    for s, x in base[base["ntrail"] >= 4].groupby("stat"):
        sel = x if s not in ("rush_att", "rush_yards") else x[x["position"] != "QB"]
        out[s] = np.quantile(sel["trail"], [.2, .4, .6, .8])
    return out


def quint(d: pd.DataFrame, cuts: dict) -> pd.Series:
    q = pd.Series(index=d.index, dtype=object)
    for s, c in cuts.items():
        m = (d["stat"] == s) & (d["ntrail"] >= 4)
        q[m] = [QL[i] for i in np.searchsorted(c, d.loc[m, "trail"], side="right")]
    return q


def role_change(d: pd.DataFrame) -> pd.Series:
    fl = d["stat"].map(FLOOR).fillna(1)
    dev = (d["mean"] - d["trail"]).abs() / np.maximum(d["trail"].fillna(0), fl)
    role = d["position"] + d["rank"].clip(upper=d["position"].map(ROLE_CAP).fillna(1)).astype(int).astype(str)
    return (d["ntrail"] < 4) | (dev > .35) | ((d["usage_role"] != "") & (role != d["usage_role"]))


def line_rows(d: pd.DataFrame) -> pd.DataFrame:
    x = d[d["stat"].isin(LINE_STATS) & d["line"].notna() & d["p_under"].notna()].copy()
    x["y"] = (x["actual"] < x["line"]).astype(float)
    return x


def scores(x: pd.DataFrame, col="p_under") -> dict:
    p = x[col].clip(1e-4, 1 - 1e-4)
    y = x["y"]
    pu = x[col] > .5
    return {"n": int(len(x)), "brier": float(((p - y) ** 2).mean()),
            "logloss": float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean()),
            "under_picks": int(pu.sum()), "over_picks": int((x[col] < .5).sum()),
            "share_under": float(pu.mean()), "actual_under_rate": float(y.mean()),
            "mean_p_under": float(x[col].mean()),
            "pick_hit": float(np.where(pu, y, 1 - y)[x[col] != .5].mean())}


def calib(x: pd.DataFrame, col="p_under") -> list:
    side_p = np.maximum(x[col], 1 - x[col])
    hit = np.where(x[col] >= .5, x["y"], 1 - x["y"])
    k = pd.cut(side_p, BINS, right=False, labels=BIN_LBL)
    return (pd.DataFrame({"bin": k, "p": side_p, "hit": hit}).groupby("bin", observed=False)
            .agg(n=("hit", "size"), model=("p", "mean"), actual=("hit", "mean")).reset_index()
            .to_dict("records"))


def evaluate(d: pd.DataFrame, cuts: dict, center: bool = False) -> dict:
    out = {}
    nonqb = ~((d["stat"].isin(["rush_att", "rush_yards"])) & (d["position"] == "QB"))
    b = d[nonqb]
    out["bias"] = (b.groupby("stat").agg(n=("resid", "size"), sim=("mean", "mean"), actual=("actual", "mean"),
                                         bias=("resid", "mean"), below_median=("pit", lambda p: (p < .5).mean()),
                                         below_p10=("pit", lambda p: (p < .1).mean()),
                                         above_p90=("pit", lambda p: (p > .9).mean()))
                   .assign(bias_pct=lambda t: t["bias"] / t["sim"]).reset_index().to_dict("records"))
    q = quint(b, cuts)
    out["quintile"] = (b.assign(q=q).dropna(subset=["q"]).groupby(["stat", "q"])
                       .agg(n=("resid", "size"), trail=("trail", "mean"), sim=("mean", "mean"),
                            actual=("actual", "mean"), bias=("resid", "mean"))
                       .assign(bias_pct=lambda t: t["bias"] / t["sim"]).reset_index().to_dict("records"))
    rc = role_change(b)
    out["role_change"] = (b.assign(rc=rc).groupby(["stat", "rc"])
                          .agg(n=("resid", "size"), sim=("mean", "mean"), bias=("resid", "mean"))
                          .assign(bias_pct=lambda t: t["bias"] / t["sim"]).reset_index().to_dict("records"))
    qb = d[d["is_qb1"] & (d["stat"] == "pass_att")]
    out["qb_pass_att"] = {"n": int(len(qb)), "corr_sim_actual": float(qb["mean"].corr(qb["actual"])),
                          "corr_trail_actual": float(qb["trail"].corr(qb["actual"])),
                          "sd_sim_mean": float(qb["mean"].std()), "below_p10": float((qb["pit"] < .1).mean()),
                          "above_p90": float((qb["pit"] > .9).mean()), "sim": float(qb["mean"].mean()),
                          "actual": float(qb["actual"].mean())}
    for s in ("completions", "pass_yards"):
        z = d[d["is_qb1"] & (d["stat"] == s)]
        out["qb_pass_att"][f"{s}_below_p10"] = float((z["pit"] < .1).mean())
    rec = d[(d["stat"] == "rec_yards")].groupby(["game_id", "team"])["resid"].sum()
    qbr = qb.set_index(["game_id", "team"])["resid"]
    j = pd.concat([rec.rename("rec"), qbr.rename("qb")], axis=1).dropna()
    out["carryover"] = {"team_rec_yards_resid_sd": float(rec.std()),
                        "team_rec_yards_resid_mean": float(rec.mean()),
                        "corr_qb_att_resid_vs_team_rec_resid": float(j["qb"].corr(j["rec"]))}
    qr = d[d["is_qb1"] & (d["stat"] == "rush_yards") & (d["ntrail"] >= 4)].copy()
    if len(qr):
        qr["q"] = pd.qcut(qr["trail"], 5, labels=["Q1 pocket", "Q2", "Q3", "Q4", "Q5 runners"])
        out["qb_rush"] = (qr.groupby("q", observed=True).agg(n=("resid", "size"), trail=("trail", "mean"),
                                                             sim=("mean", "mean"), actual=("actual", "mean"),
                                                             bias=("resid", "mean")).reset_index()
                          .astype({"q": str}).to_dict("records"))
    # pinball (quantile) loss over the stored percentiles: a CRPS proxy, per stat
    qs = [5, 10, 25, 50, 75, 90, 95]
    pin = {}
    for st_, z in b.groupby("stat"):
        y = z["actual"].to_numpy()
        L = [np.mean(np.maximum(q / 100 * (y - z[f"p{q}"]), (q / 100 - 1) * (y - z[f"p{q}"]))) for q in qs]
        pin[st_] = float(np.mean(L))
    out["pinball"] = pin
    x = line_rows(d)
    if center:
        x = center_shift(x)
    out["scores"] = scores(x)
    out["scores_by_stat"] = {s: scores(g) for s, g in x.groupby("stat")}
    out["calib"] = calib(x)
    return out


def center_shift(x: pd.DataFrame) -> pd.DataFrame:
    """Fix 7a (evaluation only): per stat, multiply the simulation by the factor
    that removes the pooled mean bias of all EARLIER weeks (expanding window,
    starting after 4 weeks). Uses the stored P(under) at shifted lines."""
    from fix_backtest import FGRID
    x = x.sort_values(["season", "week"]).copy()
    x["wk"] = x["season"] * 100 + x["week"]
    p_new = np.full(len(x), np.nan)
    wks = sorted(x["wk"].unique())
    for s, g in x.groupby("stat"):
        for i, w in enumerate(wks):
            m = (g["wk"] == w).to_numpy()
            if not m.any():
                continue
            prev = g[g["wk"] < w]
            f = 1.0
            if prev["wk"].nunique() >= 4:
                f = float(prev["actual"].mean() / max(prev["mean"].mean(), 1e-9))
            j = int(np.argmin(np.abs(FGRID - f)))
            idx = np.flatnonzero(x.index.isin(g.index[m]))
            p_new[idx] = [v[j] for v in x["p_under_f"].iloc[idx]]
    x["p_under"] = p_new
    return x


def slate_summary(tag: str) -> dict | None:
    p = OUT / f"fix_slate_{tag}.parquet"
    if not p.exists():
        return None
    s = pd.read_parquet(p)
    cnt = {}
    for th in (0.0, .05, .10, .20):
        z = s[s["gap"].abs() > th]
        cnt[f">{int(th * 100)}"] = f"{int((z.gap > 0).sum())}/{int((z.gap < 0).sum())}"
    top = s.reindex(s["gap"].abs().sort_values(ascending=False).index).head(20)
    fl = s["stat"].map(FLOOR).fillna(1)
    s["rc"] = (s["ntrail"] < 4) | ((s["line"] - s["trail"]).abs() / np.maximum(s["trail"].fillna(0), fl) > .35)
    cases = s[s["player"].str.contains("Roush|Burrow", case=False)][
        ["player", "stat", "line", "book_under", "model_under", "sim_mean"]].round(3).to_dict("records")
    return {"n": int(len(s)), "counts": cnt, "mean_gap": float(s["gap"].mean()),
            "mean_abs_gap": float(s["gap"].abs().mean()),
            "top20_role_change": int(s.loc[top.index, "rc"].sum()),
            "top20_by_game": top["game_id"].value_counts().to_dict(),
            "top10": top.head(10)[["game_id", "player", "stat", "line", "book_under", "model_under", "sim_mean",
                                   "trail"]].round(3).to_dict("records"),
            "cases": cases}


def main(tags):
    sys.path.insert(0, str(ROOT / "diagnostics"))
    base = load(tags[0])
    cuts = cuts_from(base)
    keys = set(base["key"])
    res = {}
    for t in tags:
        center = t.endswith("+center")
        d = load(t.replace("+center", ""))
        d = d[d["key"].isin(keys)]            # same player-games as the baseline
        res[t] = evaluate(d, cuts, center=center)
        res[t]["slate"] = slate_summary(t.replace("+center", ""))
    (OUT / "fix_eval.json").write_text(json.dumps(res, indent=1, default=float))
    return res


if __name__ == "__main__":
    r = main(sys.argv[1:])
    pd.set_option("display.width", 250)
    for t, v in r.items():
        q = pd.DataFrame(v["quintile"])
        q = q[q["q"].isin(["Q1 low", "Q5 high"])].pivot(index="stat", columns="q", values="bias_pct").round(3)
        print(f"== {t}: brier {v['scores']['brier']:.4f} logloss {v['scores']['logloss']:.4f} "
              f"under/over {v['scores']['under_picks']}/{v['scores']['over_picks']} "
              f"qb att corr {v['qb_pass_att']['corr_sim_actual']:.3f} below p10 {v['qb_pass_att']['below_p10']:.3f}")
        print(q.T.to_string())
