"""Game-level spread diagnosis (user 2026-12-05): which Stage 3 change widened margins? python -m nflsim.pbp_stage3.spread_diag

Reads the remeasure outputs (diagnostics/stage3/{screen,final}/usage_{ctl,chg}_<variant>.parquet) for the ladder
  A (final mode): v1 = Stage 2 engine + QB term on its own final anchors vs plain (final, anchors re-solved under
     engine3, the v2 model);
  B (screen, fixed Stage 2-engine anchors): lad0 Stage 2 engine without QB term -> v1 + QB term -> plain0 + usage
     shares -> lad3 + share calibration / YAC shift / goal-line usage -> lad4 + scramble model -> plain + run-yards
     shrink;
  C (screen): plain_rs = plain with anchors re-solved under engine3 (screen solve).
Per step, over all control + QB-change games: mean points per team (sim vs real), margin SD / total SD / blowout /
one-score / OT vs real, and the within-game part of the margin SD (mean over games of the sim's own margin SD; the
between-game part is set by the market lines through the anchor); scoring mix per team-game (rushing TDs, passing
TDs, field goals) vs real (pbp). Writes diagnostics/pbp_stage3_spread_diag.md.
"""
from __future__ import annotations

import argparse

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import backtest as B
from . import props_check as PC

STEPS = [("A", "final", "v1", "Stage 2 engine + QB term, its own final anchors"),
         ("A", "final", "plain", "plain (v2 model), anchors re-solved under engine3"),
         ("B0", "screen", "lad0", "Stage 2 engine, no QB term"),
         ("B1", "screen", "v1", "+ QB term"),
         ("B2", "screen", "plain0", "+ usage shares"),
         ("B3", "screen", "lad3", "+ share calibration, YAC shift, goal-line usage"),
         ("B4", "screen", "lad4", "+ scramble model"),
         ("B5", "screen", "plain", "+ run-yards shrink (= plain)"),
         ("C", "screen", "plain_rs", "plain, anchors re-solved under engine3")]
TOL = {"margin_sd": 0.06, "total_sd": 0.06, "blowout": 0.15, "onescore": 0.08, "ot": 0.35}


def real() -> tuple[pl.DataFrame, pl.DataFrame]:
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet",
                                     columns=["game_id", "home_score", "away_score", "overtime", "spread_line", "total_line"]) for s in range(2019, 2025)])
    pbp = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet",
                                     columns=["game_id", "posteam", "rush_touchdown", "pass_touchdown", "field_goal_result"])
                     for s in range(2019, 2025)], how="diagonal_relaxed")
    sc = pbp.filter(pl.col("posteam").is_not_null()).group_by("game_id", pl.col("posteam").alias("team")).agg(
        rush_td=pl.col("rush_touchdown").fill_null(0).sum(), pass_td=pl.col("pass_touchdown").fill_null(0).sum(),
        fg_made=(pl.col("field_goal_result") == "made").sum())
    return sch, sc


def load(mode: str, v: str) -> pl.DataFrame | None:
    fs = [B.OUT / mode / f"usage_{g}_{v}.parquet" for g in PC.GROUPS]
    if not all(f.exists() for f in fs):
        return None
    return pl.concat([pl.read_parquet(f) for f in fs], how="diagonal_relaxed")


def step_stats(d: pl.DataFrame, sch: pl.DataFrame, sc: pl.DataFrame) -> dict:
    g = d.filter(pl.col("stat").str.starts_with("game_") & (pl.col("side") == 0)).unique(["game_id", "stat"])
    w = g.pivot(on="stat", index="game_id", values=["mean", "var"])
    gm, gv = (lambda s: w[f"mean_{s}"].to_numpy()), (lambda s: w[f"var_{s}"].to_numpy())
    out = {"n": w.height,
           "margin_sd": float(np.sqrt(gv("game_margin").mean() + gm("game_margin").var())),
           "margin_sd_within": float(np.sqrt(gv("game_margin").mean())),
           "total_sd": float(np.sqrt(gv("game_total").mean() + gm("game_total").var())),
           "blowout": gm("game_blowout").mean(), "onescore": gm("game_onescore").mean(), "ot": gm("game_ot").mean()}
    # within-game covariance of the two teams' points: (var total - var margin) / 4, mean over games; real: from
    # the residuals against the closing lines (margin - spread_line, total - total_line)
    out["cov_within"] = float((gv("game_total") - gv("game_margin")).mean() / 4)
    out["total_sd_within"] = float(np.sqrt(gv("game_total").mean()))
    pts = d.filter(pl.col("stat") == "team_points").unique(["game_id", "team"])
    out["points"] = float(pts["mean"].mean())
    for k in ("tm_rush_td", "tm_pass_td", "tm_fg_made"):
        x = d.filter(pl.col("stat") == k).unique(["game_id", "team"])
        out[k] = float(x["mean"].mean()) if x.height else np.nan
    ids = set(w["game_id"].to_list())
    r = sch.filter(pl.col("game_id").is_in(list(ids)))
    m = (r["home_score"] - r["away_score"]).to_numpy().astype(float)
    t = (r["home_score"] + r["away_score"]).to_numpy().astype(float)
    s2 = sc.filter(pl.col("game_id").is_in(list(ids)))
    rm, rt = m - r["spread_line"].to_numpy(), t - r["total_line"].to_numpy()
    out["real"] = {"margin_sd_within": rm.std(), "total_sd_within": rt.std(), "cov_within": (rt.var() - rm.var()) / 4,
                   "margin_sd": m.std(), "total_sd": t.std(), "blowout": (np.abs(m) >= 21).mean(),
                   "onescore": (np.abs(m) <= 8).mean(), "ot": r["overtime"].fill_null(0).to_numpy().mean(),
                   "points": float(np.concatenate([r["home_score"].to_numpy(), r["away_score"].to_numpy()]).mean()),
                   "tm_rush_td": float(s2["rush_td"].mean()), "tm_pass_td": float(s2["pass_td"].mean()),
                   "tm_fg_made": float(s2["fg_made"].mean())}
    return out


def by_period(d: pl.DataFrame, sch: pl.DataFrame, sc: pl.DataFrame) -> dict:
    """step_stats on 2019-22 and 2023-24 games separately."""
    yr = pl.col("game_id").str.slice(0, 4).cast(pl.Int32)
    return {lab: step_stats(d.filter(yr.is_between(a, b)), sch, sc) for lab, (a, b) in
            (("2019-22", (2019, 2022)), ("2023-24", (2023, 2024)))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default="")
    a = ap.parse_args(argv)
    sch, sc = real()
    rows = []
    for lab, mode, v, desc in STEPS:
        d = load(mode, v)
        if d is not None:
            rows.append((lab, mode, v, desc, step_stats(d, sch, sc), by_period(d, sch, sc)))
    R = rows[0][4]["real"]
    f = lambda k, x: f"{x:.2f}" if k in ("margin_sd", "total_sd", "points", "margin_sd_within") else (
        f"{x:.3f}" if k.startswith("tm_") else f"{x:.1%}")
    md = ["# Game-level spread diagnosis (2026-12-05)", "",
          "All control + QB-change games 2019-24 (989), common seeds. A = final mode (500 sims); B / C = screen (200 sims). "
          "Relative difference to real in brackets; tolerances as in Stage 2 (margin / total SD 6%, blowout 15%, "
          f"one-score 8%, OT 35%). Runtime: {a.runtime}.", "",
          "| step | model | points / team | margin SD | within-game margin SD | total SD | blowout | one-score | OT |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|",
          f"| real | | {R['points']:.2f} | {R['margin_sd']:.2f} | | {R['total_sd']:.2f} | {R['blowout']:.1%} | "
          f"{R['onescore']:.1%} | {R['ot']:.1%} |"]
    for lab, mode, v, desc, s, _ in rows:
        cell = lambda k: f"{f(k, s[k])} ({(s[k] - s['real'][k]) / s['real'][k]:+.1%})"
        md.append(f"| {lab} | {desc} ({v}) | {s['points']:.2f} ({s['points'] - s['real']['points']:+.2f}) | {cell('margin_sd')} | "
                  f"{s['margin_sd_within']:.2f} | {cell('total_sd')} | {cell('blowout')} | {cell('onescore')} | {cell('ot')} |")
    md += ["", "Scoring mix per team-game (sim vs real):", "",
           "| step | model | rushing TDs | passing TDs | field goals |", "|---|---|---:|---:|---:|",
           f"| real | | {R['tm_rush_td']:.3f} | {R['tm_pass_td']:.3f} | {R['tm_fg_made']:.3f} |"]
    for lab, mode, v, desc, s, _ in rows:
        md.append(f"| {lab} | {v} | " + " | ".join("n/a" if not np.isfinite(s[k]) else f"{s[k]:.3f} ({s[k] / s['real'][k] - 1:+.1%})"
                                                     for k in ("tm_rush_td", "tm_pass_td", "tm_fg_made")) + " |")
    P0 = rows[0][5]
    md += ["", "Within-game noise (sim: mean over games of the sim's own spread; real: residual against the closing "
           "line, which also holds the market's error, so real is an upper bound for a sim that matches the line):", "",
           "| step | model | " + " | ".join(f"{p} {k}" for p in ("2019-22", "2023-24") for k in ("margin SD", "total SD", "cov(home, away)")) + " |",
           "|---|---|" + "---:|" * 6]
    md.append("| real | | " + " | ".join(f"{P0[p]['real']['margin_sd_within']:.2f} | {P0[p]['real']['total_sd_within']:.2f} | "
                                       f"{P0[p]['real']['cov_within']:+.1f}" for p in ("2019-22", "2023-24")) + " |")
    for lab, mode, v, desc, s, P in rows:
        md.append(f"| {lab} | {v} | " + " | ".join(f"{P[p]['margin_sd_within']:.2f} | {P[p]['total_sd_within']:.2f} | "
                                                     f"{P[p]['cov_within']:+.1f}" for p in ("2019-22", "2023-24")) + " |")
    md += ["", "By period (relative to real; real values in the header row):", "",
           "| step | model | " + " | ".join(f"{p} {k}" for p in ("2019-22", "2023-24") for k in ("points", "margin SD", "blowout", "one-score")) + " |",
           "|---|---|" + "---:|" * 8]
    md.append("| real | | " + " | ".join(f"{P0[p]['real']['points']:.2f} | {P0[p]['real']['margin_sd']:.2f} | {P0[p]['real']['blowout']:.1%} | "
                                       f"{P0[p]['real']['onescore']:.1%}" for p in ("2019-22", "2023-24")) + " |")
    for lab, mode, v, desc, s, P in rows:
        md.append(f"| {lab} | {v} | " + " | ".join(
            f"{P[p]['points'] - P[p]['real']['points']:+.2f} | " + " | ".join(
                f"{(P[p][k] - P[p]['real'][k]) / P[p]['real'][k]:+.1%}" for k in ("margin_sd", "blowout", "onescore"))
            for p in ("2019-22", "2023-24")) + " |")
    out = D.ROOT / "diagnostics" / "pbp_stage3_spread_diag.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
