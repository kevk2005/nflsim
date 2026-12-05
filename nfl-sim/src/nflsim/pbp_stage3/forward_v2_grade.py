"""Grade forward track v2 for one week (docs/forward_v2_design.md). No API calls; results only, no betting columns.

    python -m nflsim.pbp_stage3.forward_v2_grade --week 15

Uses nflsim.forward_grade (v1's grading, unchanged) on <season>/v2, then:
- anytime TD priced with the calibrated probability (mean_cal; RB2 only differs);
- Saturday: the Saturday prediction where a game was re-simulated, else the Tuesday one; graded on the close pull;
- TD calibration by bin over every predicted slot player who played (not only those with a market line);
- percentile coverage per stat: share of actuals below the 10th / 50th / 90th percentile;
- v1 vs v2 on the props both priced (same game, player, stat, pull): log loss and Brier of each vs the market.
Writes <season>/v2/graded/weekNN_{games,props,props_sat,td_cal,coverage,v1v2}.csv and weekNN_summary.md.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from nflsim import forward_grade as FG
from nflsim.pbp_engine import data as D

TD_BINS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 1.0]
EPS = 1e-6


def _rescore(p: pd.DataFrame) -> pd.DataFrame:
    p = p.copy()
    for who in ("sim", "mkt"):
        q = p[f"{who}_p_over"].clip(EPS, 1 - EPS)
        p[f"logloss_{who}"] = -(p["over"] * np.log(q) + (1 - p["over"]) * np.log(1 - q))
        p[f"brier_{who}"] = (p[f"{who}_p_over"] - p["over"]) ** 2
    p["sim_side"] = np.where(p["sim_p_over"] >= p["mkt_p_over"], "over", "under")
    p["sim_side_won"] = np.where(p["over"].isna(), np.nan, (p["sim_side"] == "over") == (p["over"] == 1)).astype(float)
    return p


def _cal_td(p: pd.DataFrame, props: pd.DataFrame) -> pd.DataFrame:
    """anytime TD rows: sim_p_over from mean_cal."""
    if not len(p):
        return p
    cal = props[props["stat"] == "anytime_td"][["game_id", "player_id", "mean_cal"]]
    p = p.merge(cal.assign(stat="anytime_td"), on=["game_id", "player_id", "stat"], how="left")
    m = (p["stat"] == "anytime_td") & p["mean_cal"].notna()
    p.loc[m, "sim_p_over"] = p.loc[m, "mean_cal"]
    return _rescore(p.drop(columns="mean_cal"))


def td_actual(season: int, week: int, data: Path) -> pd.DataFrame:
    ps = pd.read_parquet(data / "raw" / "player_stats" / f"{season}.parquet",
                         columns=["game_id", "player_id", "week", "rushing_tds", "receiving_tds"])
    ps = ps[ps["week"] == week]
    return ps.assign(td=((ps["rushing_tds"].fillna(0) + ps["receiving_tds"].fillna(0)) >= 1).astype(float))[
        ["game_id", "player_id", "td"]]


def td_calibration(props: pd.DataFrame, season: int, week: int, data: Path) -> pd.DataFrame:
    x = props[(props["stat"] == "anytime_td") & props["player_id"].notna()].merge(
        td_actual(season, week, data), on=["game_id", "player_id"], how="inner")
    if not len(x):
        return pd.DataFrame()
    x["p"] = x["mean_cal"].fillna(x["mean"])
    b = pd.cut(x["p"], TD_BINS, include_lowest=True)
    return x.groupby([x["slot"], b], observed=True).agg(n=("td", "size"), pred=("p", "mean"), actual=("td", "mean")).reset_index()


def coverage(pct: pd.DataFrame, season: int, week: int, data: Path) -> pd.DataFrame:
    act = FG.actual_stats(season, week, data)
    x = pct.merge(act, on=["game_id", "player_id", "stat"], how="inner")
    x = x[x["actual"].notna()]
    rows = [(st, len(g), float((g["actual"] < g["p10"]).mean()), float((g["actual"] < g["p50"]).mean()),
             float((g["actual"] < g["p90"]).mean())) for st, g in x.groupby("stat")]
    return pd.DataFrame(rows, columns=["stat", "n", "below_p10", "below_p50", "below_p90"])


def _md(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    f = lambda v: f"{v:.3f}" if isinstance(v, (float, np.floating)) else str(v)      # noqa: E731
    return chr(10).join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
                     + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def v1v2(p2: pd.DataFrame, v1dir: Path, week: int) -> pd.DataFrame:
    f = v1dir / "graded" / f"week{week:02d}_props.csv"
    if not f.exists() or not len(p2):
        return pd.DataFrame()
    p1 = pd.read_csv(f)
    k = ["game_id", "player_id", "stat", "pull"]
    j = p1[k + ["over", "mkt_p_over", "sim_p_over", "logloss_sim", "brier_sim", "logloss_mkt", "brier_mkt"]].merge(
        p2[k + ["sim_p_over", "logloss_sim", "brier_sim"]], on=k, suffixes=("_v1", "_v2"))
    j = j[j["over"].notna()]
    return j.groupby(["pull", "stat"]).agg(n=("over", "size"), logloss_v1=("logloss_sim_v1", "mean"),
                                            logloss_v2=("logloss_sim_v2", "mean"), logloss_mkt=("logloss_mkt", "mean"),
                                            brier_v1=("brier_sim_v1", "mean"), brier_v2=("brier_sim_v2", "mean"),
                                            brier_mkt=("brier_mkt", "mean")).reset_index()


def saturday_props(fdir: Path, week: int) -> tuple[pd.DataFrame, pd.DataFrame] | None:
    fs = fdir / f"week{week:02d}_sat_props.csv"
    if not fs.exists():
        return None
    tp, tq = pd.read_csv(fdir / f"week{week:02d}_props.csv"), pd.read_csv(fdir / f"week{week:02d}_prop_pctl.csv")
    sp, sq = pd.read_csv(fs), pd.read_csv(fdir / f"week{week:02d}_sat_prop_pctl.csv")
    re = set(sp["game_id"])
    return (pd.concat([tp[~tp["game_id"].isin(re)], sp], ignore_index=True),
            pd.concat([tq[~tq["game_id"].isin(re)], sq], ignore_index=True))


def grade(season: int, week: int, fdir: Path, data: Path, v1dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, Path]:
    g, p, gd = FG.grade(season, week, fdir, data)          # v1 grading on the v2 Tuesday files
    props = pd.read_csv(fdir / f"week{week:02d}_props.csv")
    pct = pd.read_csv(fdir / f"week{week:02d}_prop_pctl.csv")
    p = _cal_td(p, props)
    keep = [c for c in p.columns if c in pd.read_csv(gd / f"week{week:02d}_props.csv", nrows=0).columns] if \
        (gd / f"week{week:02d}_props.csv").exists() else list(p.columns)
    if len(p):
        p[keep].to_csv(gd / f"week{week:02d}_props.csv", index=False, float_format="%.4f")
    extra = {"td_cal": td_calibration(props, season, week, data), "coverage": coverage(pct, season, week, data),
             "v1v2": v1v2(p, v1dir, week)}
    sat = saturday_props(fdir, week)
    ps = pd.DataFrame()
    if sat is not None:      # Saturday predictions on the close pull: grade a temporary copy through v1's grader
        tmp = gd / "_sat"
        tmp.mkdir(exist_ok=True)
        sat[0].to_csv(tmp / f"week{week:02d}_props.csv", index=False)
        sat[1].to_csv(tmp / f"week{week:02d}_prop_pctl.csv", index=False)
        ps = FG.grade_props(season, week, tmp, data)
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()
        if len(ps):
            ps = _cal_td(ps[ps["pull"] == "close"], sat[0])
            ps[keep].to_csv(gd / f"week{week:02d}_props_sat.csv", index=False, float_format="%.4f")
    for k, df in extra.items():
        if len(df):
            df.to_csv(gd / f"week{week:02d}_{k}.csv", index=False, float_format="%.4f")
    md = [FG.summary(week, g, p), "", "## v2 additions", ""]
    if len(ps):
        c = ps[ps["over"].notna()]
        md.append(f"Saturday (close pull, {c['game_id'].nunique()} games re-simulated or carried): log loss sim "
                  f"{c['logloss_sim'].mean():.3f} vs market {c['logloss_mkt'].mean():.3f}; Brier {c['brier_sim'].mean():.3f} "
                  f"vs {c['brier_mkt'].mean():.3f} (n {len(c)})")
    for k, title in (("td_cal", "Anytime TD calibration (all predicted slot players who played)"),
                     ("coverage", "Percentile coverage (share of actuals below p10 / p50 / p90)"),
                     ("v1v2", "v1 vs v2 on the same props")):
        df = extra[k]
        md += ["", f"### {title}", ""]
        md += [_md(df)] if len(df) else ["(none)"]
    (gd / f"week{week:02d}_summary.md").write_text("\n".join(md) + "\n")
    return g, p, gd


def discord_summary(week: int, g, p) -> str:
    return "v2 " + FG.discord_summary(week, g, p)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nflsim.pbp_stage3.forward_v2_grade")
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--fdir", type=Path, help="season folder (default forward_test/<season>); v2 = <fdir>/v2")
    a = ap.parse_args(argv)
    base = a.fdir or D.ROOT / "forward_test" / str(a.season)
    data = D.ROOT / "data"
    ok, why = FG.is_final(a.season, a.week, base / "v2", data)
    if not ok:
        print(why)
        return 2
    g, p, gd = grade(a.season, a.week, base / "v2", data, base)
    print((gd / f"week{a.week:02d}_summary.md").read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
