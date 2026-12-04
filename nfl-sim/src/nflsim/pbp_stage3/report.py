"""Stage 3 item 1 report from the backtest jobs: python -m nflsim.pbp_stage3.report [--mode final] [--before DIR]

Reads diagnostics/stage3/<mode>/ and writes diagnostics/pbp_stage3_qb.md (screen mode: pbp_stage3_qb_screen.md).
``--before DIR`` adds a before/after table for an earlier run's on_s3 (e.g. diagnostics/stage3/v1).
Every table is split into the fit seasons (2019-22, in-sample) and the
check seasons (2023-24, out-of-sample). Prop rows for QB-change games are the side whose starter differs from
its regular starter; the control is both sides of regular-starter games (Stage 2 and Stage 3 are identical
there by construction). CRPS from the sim's 1st-99th percentiles (2 x mean pinball loss); coverage = share of
actuals inside the sim's 10th-90th percentile (0.80 if calibrated; lower for TDs and interceptions, which
are counts with ties).

Split rule selection (2019-22 QB-change sides only, chosen before looking at 2023-24): score per team-game =
mean over pass_att, pass_yds, rb_carries, pass_rate of CRPS / (the equal split's mean CRPS for that stat);
the simplest rule within one paired SE of the best wins (order: equal, binary, g0 = 0.20, 0.10, 0.05).
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib
from pathlib import Path

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.data import RAW, ROOT

from . import backtest as B

OUT = ROOT / "diagnostics" / "pbp_stage3_qb.md"
FIT, CHECK = (2019, 2020, 2021, 2022), (2023, 2024)
SPLITS = [("on_s3", "equal split"), ("on_s3_bin", "binary (all on pass)"), ("on_s3_g20", "g0 = 0.20"),
          ("on_s3_g10", "g0 = 0.10"), ("on_s3_g05", "g0 = 0.05")]
SEL_STATS = ["pass_att", "pass_yds", "rb_carries", "pass_rate"]
PCOLS = [f"p{p:02d}" for p in B.PCT]
DIR = B.OUT / "final"   # set by main()
TAU = B.PCT / 100.0


def actuals() -> pl.DataFrame:
    tg = TR.add_qb_flags(TR.load_team_games())
    team = tg.select(pl.col("game_id"), pl.col("posteam").alias("team"), "season", "starter", "qb_change",
                     dropbacks=pl.col("db_n0") + pl.col("db_n1") + pl.col("bk_n0") + pl.col("bk_n1"),
                     designed_runs=pl.col("run_n0") + pl.col("run_n1"))
    team = team.with_columns(pass_rate=pl.col("dropbacks") / (pl.col("dropbacks") + pl.col("designed_runs")))
    ps = pl.concat([pl.read_parquet(RAW / "player_stats" / f"{s}.parquet",
                                    columns=["game_id", "player_id", "position", "team", "attempts", "completions",
                                             "passing_yards", "passing_tds", "passing_interceptions", "carries"])
                    for s in B.SEASONS], how="diagonal_relaxed")
    qb = team.join(ps.rename({"player_id": "starter"}).drop("position"), on=["game_id", "team", "starter"], how="left")
    rb = ps.filter(pl.col("position").is_in(["RB", "FB"])).group_by(["game_id", "team"]).agg(rb_carries=pl.col("carries").sum())
    a = qb.join(rb, on=["game_id", "team"], how="left").rename(
        {"attempts": "pass_att", "completions": "pass_cmp", "passing_yards": "pass_yds", "passing_tds": "pass_td",
         "passing_interceptions": "pass_int"})
    return a.unpivot(index=["game_id", "team", "season", "qb_change"], on=B.STATS, variable_name="stat",
                     value_name="actual").drop_nulls("actual")


def load(job: str, act: pl.DataFrame, where: Path | None = None) -> pl.DataFrame:
    d = pl.read_parquet((where or DIR) / f"{job}.parquet").join(act, on=["game_id", "team", "stat"], how="inner")
    Qm = d.select(PCOLS).to_numpy()
    y = d["actual"].to_numpy().astype(float)[:, None]
    pin = ((y < Qm).astype(float) - TAU) * (Qm - y)          # pinball loss at each percentile
    return d.with_columns(crps=pl.Series(2 * pin.mean(1)),
                          cover=pl.Series(((d["p10"].to_numpy() <= y[:, 0]) & (y[:, 0] <= d["p90"].to_numpy())).astype(float)),
                          err=pl.col("mean") - pl.col("actual")).drop(PCOLS)


def _se(x) -> float:
    x = np.asarray(x, float)
    return float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def brier_table(games: pl.DataFrame) -> list[str]:
    g = games.with_columns(mkt=pl.Series(S.no_vig(games["home_moneyline"].to_numpy(), games["away_moneyline"].to_numpy())),
                           y=pl.when(pl.col("home_score") > pl.col("away_score")).then(1.0)
                           .when(pl.col("home_score") < pl.col("away_score")).then(0.0).otherwise(0.5))
    jobs = {"off_s2": "Stage 2, anchor off", "off_s3": "Stage 3, anchor off", "on_s2": "Stage 2, anchor on",
            "on_s3": "Stage 3, anchor on (equal split)"}
    wp = {}
    for j in jobs:
        d = pl.read_parquet(DIR / f"{j}.parquet", columns=["game_id", "side", "wp", "margin", "stat"]).filter(
            (pl.col("side") == 0) & (pl.col("stat") == "pass_att"))
        wp[j] = dict(zip(d["game_id"], d["wp"]))
    g = g.filter(pl.col("game_id").is_in(list(wp["off_s2"])) & pl.col("mkt").is_not_nan() & pl.col("y").is_not_null())
    out = ["## Win probability, QB-change games", "",
           "Brier score (lower is better). Market: no-vig closing moneyline. Paired difference Stage 3 - Stage 2 with SE.", "",
           "| predictor | 2019-22 (in-sample) | 2023-24 (out-of-sample) |", "|---|---:|---:|"]
    res = {}
    for lab, ss in (("in", FIT), ("out", CHECK)):
        x = g.filter(pl.col("season").is_in(list(ss)))
        y = x["y"].to_numpy()
        res[lab] = {j: (np.array([wp[j][k] for k in x["game_id"]]) - y) ** 2 for j in jobs}
        res[lab]["mkt"] = (x["mkt"].to_numpy() - y) ** 2
        res[lab]["n"] = x.height
    for j, nm in list(jobs.items()) + [("mkt", "Market")]:
        out.append(f"| {nm} | {res['in'][j].mean():.4f} | {res['out'][j].mean():.4f} |")
    for a, b, nm in (("off_s3", "off_s2", "Stage 3 - Stage 2, anchor off"), ("on_s3", "on_s2", "Stage 3 - Stage 2, anchor on")):
        cells = [f"{(res[k][a] - res[k][b]).mean():+.4f} (SE {_se(res[k][a] - res[k][b]):.4f})" for k in ("in", "out")]
        out.append(f"| {nm} | {cells[0]} | {cells[1]} |")
    out.append(f"| games | {res['in']['n']} | {res['out']['n']} |")
    return out + [""]


def split_tables(act) -> tuple[list[str], str]:
    D = {j: load(j, act).filter(pl.col("qb_change")) for j, _ in SPLITS + [("on_s2", "")]}
    base = D["on_s3"]
    norm = {st: base.filter((pl.col("stat") == st) & pl.col("season").is_in(list(FIT)))["crps"].mean() for st in SEL_STATS}

    def per_game(d, ss):
        x = d.filter(pl.col("stat").is_in(SEL_STATS) & pl.col("season").is_in(list(ss)))
        x = x.with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(norm, return_dtype=pl.Float64))
        return x.group_by(["game_id", "team"]).agg(sc=pl.col("sc").mean()).sort(["game_id", "team"])

    out = ["## Anchor shift split, QB-change sides (anchor on, Stage 3 QB term on)", "",
           "Score: mean over pass attempts, pass yards, RB carries and pass rate of CRPS relative to the equal split "
           "(1.000 = equal split; lower is better). Selection on 2019-22 only.", ""]
    sc = {lab: {j: per_game(D[j], ss) for j, _ in SPLITS} for lab, ss in (("in", FIT), ("out", CHECK))}
    best = min((j for j, _ in SPLITS), key=lambda j: sc["in"][j]["sc"].mean())
    chosen = None
    out += ["| split rule | score 2019-22 | diff vs best (SE) | score 2023-24 | diff vs equal 2023-24 (SE) |", "|---|---:|---:|---:|---:|"]
    for j, nm in SPLITS:
        d = sc["in"][j]["sc"].to_numpy() - sc["in"][best]["sc"].to_numpy()
        e = sc["out"][j]["sc"].to_numpy() - sc["out"]["on_s3"]["sc"].to_numpy()
        out.append(f"| {nm} | {sc['in'][j]['sc'].mean():.4f} | {d.mean():+.4f} ({_se(d):.4f}) | "
                   f"{sc['out'][j]['sc'].mean():.4f} | {e.mean():+.4f} ({_se(e):.4f}) |")
        if chosen is None and d.mean() <= _se(d):
            chosen = j
    out += ["", f"Best on 2019-22: {dict(SPLITS)[best]}. Chosen (simplest within one SE): **{dict(SPLITS)[chosen]}**.", ""]
    out += ["Sim mean vs actual on QB-change sides (anchor on):", "",
            "| run | seasons | anchor shift d | pass weight w | pass rate sim / real | QB pass yds sim / real | RB carries sim / real |",
            "|---|---|---:|---:|---:|---:|---:|"]
    for j, nm in [("on_s2", "Stage 2"), ("on_s3", "Stage 3, equal split")] + ([(chosen, f"Stage 3, {dict(SPLITS)[chosen]}")] if chosen != "on_s3" else []):
        for lab, ss in (("2019-22", FIT), ("2023-24", CHECK)):
            x = D[j].filter(pl.col("season").is_in(list(ss)))
            m = lambda st, c: x.filter(pl.col("stat") == st)[c].mean()  # noqa: E731
            sh = x.filter(pl.col("stat") == "pass_att")
            out.append(f"| {nm} | {lab} | {sh['shift'].mean():+.4f} | {sh['w_pass'].mean():.3f} | "
                       f"{m('pass_rate', 'mean'):.3f} / {m('pass_rate', 'actual'):.3f} | {m('pass_yds', 'mean'):.1f} / {m('pass_yds', 'actual'):.1f} | "
                       f"{m('rb_carries', 'mean'):.1f} / {m('rb_carries', 'actual'):.1f} |")
    return out + [""], chosen


def before_after(act, before: Path) -> list[str]:
    """Earlier run's on_s3 vs this run's, QB-change sides; paired CRPS difference with SE."""
    out = [f"## Before vs after ({before.resolve().relative_to(ROOT.resolve()).as_posix()} vs this run), QB-change sides, anchor on", "",
           "Bias = sim mean - actual. CRPS diff = after - before, paired by team-game (SE).", "",
           "| stat | seasons | Stage 2 bias / CRPS | before bias / CRPS | after bias / CRPS | CRPS diff (SE) | team-games |",
           "|---|---|---:|---:|---:|---:|---:|"]
    D = {k: load("on_s3" if k != "s2" else "on_s2", act, w).filter(pl.col("qb_change"))
         for k, w in (("s2", DIR), ("before", before), ("after", DIR))}
    for st in ("pass_yds", "pass_att", "rb_carries"):
        for lab, ss in (("2019-22", FIT), ("2023-24", CHECK)):
            x = {k: v.filter((pl.col("stat") == st) & pl.col("season").is_in(list(ss))).sort(["game_id", "team"]) for k, v in D.items()}
            dif = x["after"]["crps"].to_numpy() - x["before"]["crps"].to_numpy()
            cell = lambda v: f"{v['err'].mean():+.2f} / {v['crps'].mean():.3f}"  # noqa: E731
            out.append(f"| {st} | {lab} | {cell(x['s2'])} | {cell(x['before'])} | {cell(x['after'])} | "
                       f"{dif.mean():+.3f} ({_se(dif):.3f}) | {len(dif)} |")
    return out + [""]


def prop_tables(act, chosen) -> list[str]:
    runs = [("on_s2", "Stage 2", True), (chosen, f"Stage 3, {dict(SPLITS)[chosen]}", True), ("ctl_s2", "Control: regular starters", False)]
    out = ["## Starting QB and RB props (anchor on)", "",
           "Bias = sim mean - actual; cover = share inside the sim's 10-90% range (0.80 if calibrated; counts with "
           "ties sit lower); CRPS lower is better. QB-change rows: the side with the new starter.", ""]
    for lab, ss in (("2019-22 (in-sample)", FIT), ("2023-24 (out-of-sample)", CHECK)):
        out += [f"### {lab}", "", "| stat | " + " | ".join(f"{nm} bias / cover / CRPS" for _, nm, _ in runs) + " |",
                "|---|" + "---:|" * len(runs)]
        tabs = []
        for j, _, chg in runs:
            d = load(j, act).filter(pl.col("season").is_in(list(ss)))
            d = d.filter(pl.col("qb_change")) if chg else d
            tabs.append(d)
        for st in B.QB_STATS + ["rb_carries", "pass_rate"]:
            cells = []
            for d in tabs:
                x = d.filter(pl.col("stat") == st)
                f = "{:+.3f}" if st == "pass_rate" else "{:+.2f}"
                cells.append(f"{f.format(x['err'].mean())} / {x['cover'].mean():.2f} / {x['crps'].mean():.3f}")
            out.append(f"| {st} | " + " | ".join(cells) + " |")
        out.append("| team-games | " + " | ".join(str(d.filter(pl.col("stat") == "pass_att").height) for d in tabs) + " |")
        out.append("")
    return out


def main(argv=None):
    global DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=list(B.MODES), default="final")
    ap.add_argument("--before", type=Path)
    a = ap.parse_args(argv)
    DIR = B.OUT / a.mode
    M = B.MODES[a.mode]
    q = tomllib.load(open(B.S3_CFG, "rb"))
    qr, sp = q["qb_ratings"], q["anchor_split"]
    lc = qr.get("lam_c_fit_seasons", qr["fit_seasons"])
    act = actuals()
    _, games, _, _ = B.inputs()
    ctl = pl.read_parquet(DIR / "ctl_s2.parquet", columns=["game_id"])["game_id"].n_unique()
    md = [f"# Stage 3, item 1: QB-change games ({dt.date.today().isoformat()}, {a.mode} run)", "",
          f"QB ratings: {qr['candidate']} ({qr['chosen_by']}); rating settings fit on "
          f"{qr['fit_seasons'][0]}-{qr['fit_seasons'][-1]}; lambda {qr['lam']:.3f} and c {qr['c']:+.4f} fit on "
          f"{lc[0]}-{lc[-1]}. Anchor split: {sp['rule']} (chosen using 2019-24). **2023-24 is not a clean "
          "out-of-sample check for lambda, c or the split**; it still is for the rating settings. Engine and "
          "Stage 2 settings: config/holdout/pbp_engine_2025.toml (tuned on 2019-24). "
          f"{M['sims']} sims per game; the anchor solves with {M['solve_sims']} sims, up to {M['iters']} updates. "
          f"Control: {ctl} regular-starter games (fixed sample).", ""]
    md += brier_table(games)
    if all((DIR / f"{j}.parquet").exists() for j, _ in SPLITS):
        md += split_tables(act)[0]
    else:
        md += ["## Anchor shift split", "", "Settled on 2026-12-04 (equal split); the comparison of split rules is in "
               "diagnostics/pbp_stage3_qb_v1.md (draft-group prior, lambda and c fit on 2019-22).", ""]
    if a.before:
        md += before_after(act, a.before)
    md += prop_tables(act, "on_s3")
    out = OUT if a.mode == "final" else OUT.with_name("pbp_stage3_qb_screen.md")
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    raise SystemExit(main())
