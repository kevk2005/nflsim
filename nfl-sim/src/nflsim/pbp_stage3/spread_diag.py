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
    for k in (3, 6, 7, 10):
        out[f"m{k}"] = float(gm(f"game_m{k}").mean()) if f"mean_game_m{k}" in w.columns else np.nan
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
                   "tm_fg_made": float(s2["fg_made"].mean()),
                   **{f"m{k}": float((np.abs(m) == k).mean()) for k in (3, 6, 7, 10)}}
    return out


def by_period(d: pl.DataFrame, sch: pl.DataFrame, sc: pl.DataFrame) -> dict:
    """step_stats on 2019-22 and 2023-24 games separately."""
    yr = pl.col("game_id").str.slice(0, 4).cast(pl.Int32)
    return {lab: step_stats(d.filter(yr.is_between(a, b)), sch, sc) for lab, (a, b) in
            (("2019-22", (2019, 2022)), ("2023-24", (2023, 2024)))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default="")
    ap.add_argument("--gs", action="store_true", help="v2.2 shared game factor report")
    a = ap.parse_args(argv)
    if a.gs:
        return gs_report(a.runtime)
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



# --------------------------------------------------------------------------- v2.2 shared game factor (user 2026-12-05)
GS_VARIANTS = [f"plain_av_dir_pm_gs{n}" for n in range(4)]
GS_MD = D.ROOT / "diagnostics" / "pbp_stage3_shared_factor.md"
PAIRS = [("QB1 vs opposing QB1 passing yards", "cor_qb_qb"), ("points vs own QB1 passing yards", "cor_pts_QB1"),
         ("points vs own RB1 rush + rec yards", "cor_pts_RB1"), ("points vs own WR1 rec yards", "cor_pts_WR1"),
         ("points vs own TE1 rec yards", "cor_pts_TE1")]


def real_cov_all(seasons) -> float:
    """Real within-game score covariance against closing lines, all games with lines in the seasons."""
    y = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet", columns=["home_score", "away_score", "spread_line",
                                                                                   "total_line"]) for s in seasons]).drop_nulls()
    m = (y["home_score"] - y["away_score"] - y["spread_line"]).to_numpy()
    t = (y["home_score"] + y["away_score"] - y["total_line"]).to_numpy()
    return float((t.var() - m.var()) / 4)


def same_game(d: pl.DataFrame) -> dict:
    """Sim: mean over games of the within-game correlation across sims. Real: correlation across games of the
    residuals (actual - sim mean) of the same two quantities (includes the sim's own mean errors)."""
    out = {}
    w = d.filter(pl.col("stat").is_in(["team_points", "QB1_pass_yds", "RB1_rush_yds", "RB1_rec_yds", "WR1_rec_yds",
                                       "TE1_rec_yds"])).with_columns(res=pl.col("actual") - pl.col("mean"))
    p = w.pivot(on="stat", index=["game_id", "team", "side"], values="res")
    p = p.with_columns(RB1_yds=pl.col("RB1_rush_yds") + pl.col("RB1_rec_yds"))
    for lab, st in PAIRS:
        sim = d.filter(pl.col("stat") == st)["mean"].drop_nans().drop_nulls()
        if st == "cor_qb_qb":
            h = p.filter(pl.col("side") == 0).select("game_id", a="QB1_pass_yds")
            a = p.filter(pl.col("side") == 1).select("game_id", b="QB1_pass_yds")
            x = h.join(a, on="game_id").drop_nulls()
        else:
            col = {"cor_pts_QB1": "QB1_pass_yds", "cor_pts_RB1": "RB1_yds", "cor_pts_WR1": "WR1_rec_yds",
                   "cor_pts_TE1": "TE1_rec_yds"}[st]
            x = p.select(a="team_points", b=col).drop_nulls()
        rc = float(np.corrcoef(x["a"].to_numpy(), x["b"].to_numpy())[0, 1])
        out[lab] = (float(sim.mean()), rc, x.height)
    return out


def gs_report(runtime: str) -> int:
    from . import remeasure as RM
    sch, sc = real()
    eras = (("2019-22", (2019, 2022)), ("2023-24", (2023, 2024)))
    res = {}
    for v in GS_VARIANTS:
        d = load("screen", v)
        if d is None:
            continue
        yr = pl.col("season")
        res[v] = {lab: (step_stats(d.filter(yr.is_between(a, b)), sch, sc), same_game(d.filter(yr.is_between(a, b))))
                  for lab, (a, b) in eras}
    gsv = {v: RM.GS[int(v.rsplit("gs", 1)[1])] for v in res}
    tg = {"2019-22 (all games)": real_cov_all(range(2019, 2023)), "2023-24 (all games)": real_cov_all(range(2023, 2025)),
          "2019-25 pooled (all games)": real_cov_all(range(2019, 2026))}
    md = ["# v2.2 shared game-level factor, screen (2026-12-05)", "",
          "v2.1 model (plain_av_dir_pm) on Part C's screen anchors (plain, re-solved under engine3), 989 control + "
          "QB-change games, 200 sims, common seeds; the per-sim draw z ~ N(0, gs) is added to both offenses' pass and "
          f"run ratings (anchor-shift scale). Runtime: {runtime}.", "",
          "Real within-game score covariance (residuals against closing lines), all games: " +
          ", ".join(f"{k} {x:+.1f}" for k, x in tg.items()) + " (one season's SE about 5).", ""]
    for era, _ in eras:
        R0 = next(iter(res.values()))[era][0]["real"]
        md += [f"## {era}", "",
               "| gs | points / team | cov(home, away) | total noise | margin noise | margin SD | total SD | blowout | one-score |",
               "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
               f"| real (these games) | {R0['points']:.2f} | {R0['cov_within']:+.1f} | {R0['total_sd_within']:.2f} | "
               f"{R0['margin_sd_within']:.2f} | {R0['margin_sd']:.2f} | {R0['total_sd']:.2f} | {R0['blowout']:.1%} | {R0['onescore']:.1%} |"]
        for v, r in res.items():
            s = r[era][0]
            rel = lambda k: f"{(s[k] - s['real'][k]) / s['real'][k]:+.1%}"
            md.append(f"| {gsv[v]:.3f} | {s['points']:.2f} ({s['points'] - s['real']['points']:+.2f}) | {s['cov_within']:+.1f} | "
                      f"{s['total_sd_within']:.2f} | {s['margin_sd_within']:.2f} | {s['margin_sd']:.2f} ({rel('margin_sd')}) | "
                      f"{s['total_sd']:.2f} ({rel('total_sd')}) | {s['blowout']:.1%} ({rel('blowout')}) | "
                      f"{s['onescore']:.1%} ({rel('onescore')}) |")
        md += ["", "Same-game correlations (sim: mean within-game correlation across sims; real: correlation across "
               "games of actual minus sim mean, which also holds the sim's own mean errors):", "",
               "| pair | real | " + " | ".join(f"sim gs {gsv[v]:.3f}" for v in res) + " | n |",
               "|---|---:|" + "---:|" * len(res) + "---:|"]
        for lab, _ in PAIRS:
            first = next(iter(res.values()))[era][1][lab]
            md.append(f"| {lab} | {first[1]:+.3f} | " + " | ".join(f"{r[era][1][lab][0]:+.3f}" for r in res.values()) +
                      f" | {first[2]} |")
        md.append("")
    # covariance per gs^2 (least squares through the gs = 0 point), per era, and the gs that hits each target
    md += ["## Fit", ""]
    fit = {}
    for era, _ in (eras if len(res) >= 2 else ()):
        x = np.array([gsv[v] ** 2 for v in res])
        y = np.array([res[v][era][0]["cov_within"] for v in res])
        b = float(np.polyfit(x, y, 1)[0])
        c0 = y[0]
        md.append(f"- {era}: covariance {c0:+.1f} at gs 0, slope {b:.0f} per unit gs^2")
        fit[era] = (c0, b)
    for lab, era, tkey in () if len(res) < 3 else (("backtest (fit 2019-22)", "2019-22", "2019-22 (all games)"),
                           ("live (pooled 2019-25)", None, "2019-25 pooled (all games)")):
        c0b = [fit[e] for e in ("2019-22", "2023-24")] if era is None else [fit[era]]
        c0, b = np.mean([z[0] for z in c0b]), np.mean([z[1] for z in c0b])
        t = tg[tkey]
        g = float(np.sqrt(max(t - c0, 0) / b)) if b > 0 else np.nan
        md.append(f"- {lab}: target {t:+.1f} -> gs {g:.4f}")
    GS_MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
