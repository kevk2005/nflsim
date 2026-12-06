"""Score-state catch-up check (user 2026-12-05): do sim games lack real late-game margin compression?
    python -m nflsim.pbp_stage3.catchup_diag
Sim: remeasure variant plain_av_dir_pm_gs0_rz (v2.1 on Part C's screen anchors, 50 sims, every play logged), tallies
from remeasure.rz_counts (cu:...). Real: pbp of the same games. Per drive, by game phase (H1 / Q3 / Q4 with more
than 5:00 left / last 5:00) and the offense's score difference at the drive's first snap (trailing 17+, 9-16, 1-8,
tied, leading 1-8, 9-16, 17+): drives per team-game, TD and FG rates, points per drive, pass share of plays, plays and
seconds per drive. Per game: margin at the end of Q3 by size, and how the absolute margin changes to the final
(mean change, share of games where the leader at Q3 loses). Writes diagnostics/pbp_stage3_catchup.md.
"""
from __future__ import annotations

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import longplay_fit as LF
from . import remeasure as RM

MD = D.ROOT / "diagnostics" / "pbp_stage3_catchup.md"
VAR = "plain_av_dir_pm_gs0_rz"
PH = (("h1", "1st half"), ("q3", "Q3"), ("q4a", "Q4 > 5:00"), ("q4b", "last 5:00"))
SDB = (("t17", "trail 17+"), ("t9", "trail 9-16"), ("t1", "trail 1-8"), ("tie", "tied"), ("l1", "lead 1-8"),
       ("l9", "lead 9-16"), ("l17", "lead 17+"))
MB = (("m0", "0-3"), ("m4", "4-8"), ("m9", "9-16"), ("m17", "17+"))


def real(game_ids) -> pl.DataFrame:
    seasons = sorted({int(g[:4]) for g in game_ids})
    p = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet", columns=[
        "game_id", "posteam", "qtr", "game_seconds_remaining", "posteam_score", "defteam_score", "fixed_drive",
        "fixed_drive_result", "play_type", "qb_dropback", "qb_kneel", "two_point_attempt", "total_home_score",
        "total_away_score", "home_team", "yardline_100", "down", "ydstogo"]) for s in seasons], how="diagonal_relaxed").filter(pl.col("game_id").is_in(list(game_ids)))
    sc = p.filter(pl.col("posteam").is_not_null() & pl.col("play_type").is_in(["run", "pass", "field_goal", "punt", "qb_kneel", "qb_spike"]))
    dr = sc.sort("game_id", "fixed_drive", "game_seconds_remaining", descending=[False, False, True]).group_by(
        "game_id", "posteam", "fixed_drive", maintain_order=True).agg(
        qtr=pl.col("qtr").first(), gs=pl.col("game_seconds_remaining").first(), so=pl.col("posteam_score").first(),
        sd=pl.col("defteam_score").first(), res=pl.col("fixed_drive_result").first(),
        plays=(pl.col("play_type").is_in(["run", "pass"]) & (pl.col("qb_kneel") != 1)).sum(),
        drop=(pl.col("qb_dropback") == 1).sum(), gend=pl.col("game_seconds_remaining").last(),
        y0=pl.col("yardline_100").first(), ymin=pl.col("yardline_100").min())
    # points: the offense's score at the next drive's first snap (either team) minus its score at this drive's start
    nxt = sc.group_by("game_id", "fixed_drive").agg(gs1=pl.col("game_seconds_remaining").max(),
                                                   h=pl.col("total_home_score").first(), a=pl.col("total_away_score").first(),
                                                   home=pl.col("home_team").first()).sort("game_id", "fixed_drive")
    nxt = nxt.with_columns(nh=pl.col("h").shift(-1).over("game_id"), na=pl.col("a").shift(-1).over("game_id"),
                           ngs=pl.col("gs1").shift(-1).over("game_id"))
    dr = dr.join(nxt.select("game_id", "fixed_drive", "nh", "na", "ngs", "home"), on=["game_id", "fixed_drive"], how="left")
    dr = dr.with_columns(pts=pl.when(pl.col("posteam") == pl.col("home")).then(pl.col("nh")).otherwise(pl.col("na")) - pl.col("so"),
                         secs=pl.col("gs") - pl.col("ngs"))
    rows = []
    for r in dr.iter_rows(named=True):
        if r["qtr"] is None or r["so"] is None:
            continue
        clock = r["gs"] - (4 - min(r["qtr"], 4)) * 900 if r["qtr"] <= 4 else 0.0
        k = f"cu:{RM.cu_phase(r['qtr'], clock)}_{RM.cu_sd(int(r['so'] - r['sd']))}"
        g, t = r["game_id"], r["posteam"]
        rows += [(g, t, f"{k}_n", 1.0), (g, t, f"{k}_plays", float(r["plays"])), (g, t, f"{k}_drop", float(r["drop"])),
                 (g, t, f"{k}_td", float(r["res"] == "Touchdown")), (g, t, f"{k}_fg", float(r["res"] == "Field goal")),
                 (g, t, f"{k}_yds", float(r["y0"] - (0 if r["res"] == "Touchdown" else r["ymin"])))]
        if r["pts"] is not None and r["secs"] is not None:
            rows += [(g, t, f"{k}_pts", float(max(r["pts"], 0))), (g, t, f"{k}_secs", float(max(r["secs"], 0))), (g, t, f"{k}_m", 1.0)]
    # 4th-down calls, Q3 and Q4, by phase and the offense's score difference (go = run or pass)
    f4 = p.filter((pl.col("down") == 4) & (pl.col("qtr").is_between(3, 4)) & pl.col("posteam").is_not_null()
                  & pl.col("play_type").is_in(["run", "pass", "punt", "field_goal"]) & (pl.col("qb_kneel") != 1))
    for r in f4.iter_rows(named=True):
        clock = r["game_seconds_remaining"] - (4 - r["qtr"]) * 900
        c = "fg" if r["play_type"] == "field_goal" else ("punt" if r["play_type"] == "punt" else "go")
        rows.append((r["game_id"], r["posteam"], f"c4:{RM.cu_phase(r['qtr'], clock)}_{RM.cu_sd(int(r['posteam_score'] - r['defteam_score']))}_{c}", 1.0))
    # 4th-down audit cells, all quarters
    f4a = p.filter((pl.col("down") == 4) & pl.col("posteam").is_not_null() & pl.col("ydstogo").is_not_null()
                   & pl.col("play_type").is_in(["run", "pass", "punt", "field_goal"]) & (pl.col("qb_kneel") != 1))
    for r in f4a.iter_rows(named=True):
        q = min(r["qtr"], 5)
        clock = r["game_seconds_remaining"] - (4 - min(q, 4)) * 900 if q <= 4 else 0.0
        c = "fg" if r["play_type"] == "field_goal" else ("punt" if r["play_type"] == "punt" else "go")
        rows.append((r["game_id"], r["posteam"], f"f4:{RM.f4_cell(r['yardline_100'], r['ydstogo'], q, clock, int(r['posteam_score'] - r['defteam_score']))}_{c}", 1.0))
    # game level: margin at the first Q4 snap vs the final
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet", columns=["game_id", "home_team", "home_score", "away_score"])
                     for s in seasons]).filter(pl.col("game_id").is_in(list(game_ids)))
    q4 = p.filter(pl.col("qtr") >= 4).sort("game_id", "game_seconds_remaining", descending=[False, True]).group_by("game_id").agg(
        q3=(pl.col("total_home_score") - pl.col("total_away_score")).first())
    for r in q4.join(sch, on="game_id").iter_rows(named=True):
        fm, q = r["home_score"] - r["away_score"], r["q3"]
        b = RM.cu_mb(q)
        rows += [(r["game_id"], r["home_team"], f"cu:g_{b}_n", 1.0), (r["game_id"], r["home_team"], f"cu:g_{b}_dabs", float(abs(fm) - abs(q)))]
        if q != 0 and np.sign(fm) != np.sign(q):
            rows.append((r["game_id"], r["home_team"], f"cu:g_{b}_flip", 1.0))
    return pl.DataFrame(rows, schema=["game_id", "team", "stat", "real"], orient="row")


def main(argv=None) -> int:
    import sys
    var = (argv or sys.argv[1:] or [VAR])[0]
    md_path = MD if var == VAR else MD.with_name(f"pbp_stage3_catchup_{var}.md")
    tg, s = LF.sim_tallies(var)
    r = real(tg["game_id"].unique().to_list())
    md = ["# Score-state catch-up check (2026-12-05)", "",
          "v2.1 on Part C's screen anchors, 50 sims per game, every play logged; real = pbp, same games. Per team-game "
          "(drive tables) or per game (margin table). Definitions in src/nflsim/pbp_stage3/catchup_diag.py.", ""]
    for era, (a, b) in (("2019-22", (2019, 2022)), ("2023-24", (2023, 2024))):
        T = tg.filter(pl.col("season").is_between(a, b)).select("game_id", "team")
        S_, R_ = LF.per_game(s, T, "mean"), LF.per_game(r, T, "real")
        g = lambda D_, k: D_.get(k, 0.0)
        nd = lambda D_: sum(v for k_, v in D_.items() if k_.startswith("cu:") and not k_.startswith("cu:g_") and k_.endswith("_n"))
        md += [f"## {era}", "", f"Drives per team-game: sim {nd(S_):.2f}, real {nd(R_):.2f}.", "",
               "### 4th-down calls in Q3-Q4 (go = run or pass; offense's score difference)", "",
               "| phase | offense | 4th downs / team-game sim | real | go rate sim | real | FG rate sim | real |", "|---|---|---:|---:|---:|---:|---:|---:|"]
        for ph, pl_ in PH[1:]:
            for sd, sl in SDB:
                k = f"c4:{ph}_{sd}"
                t_ = lambda D_: sum(g(D_, f"{k}_{c}") for c in ("go", "punt", "fg"))
                if t_(R_) < 0.01:
                    continue
                md.append(f"| {pl_} | {sl} | {t_(S_):.3f} | {t_(R_):.3f} | {g(S_, k + '_go') / max(t_(S_), 1e-9):.3f} | "
                          f"{g(R_, k + '_go') / t_(R_):.3f} | {g(S_, k + '_fg') / max(t_(S_), 1e-9):.3f} | {g(R_, k + '_fg') / t_(R_):.3f} |")
        md += ["", "### Margin from the end of Q3 to the final (per game)", "",
               "| Q3 margin | games share sim | real | mean change in |margin| sim | real | leader loses sim | real |",
               "|---|---:|---:|---:|---:|---:|---:|"]
        ns = sum(g(S_, f"cu:g_{k}_n") for k, _ in MB)
        nr = sum(g(R_, f"cu:g_{k}_n") for k, _ in MB)
        for k, lab in MB:
            a_, b_ = g(S_, f"cu:g_{k}_n"), g(R_, f"cu:g_{k}_n")
            md.append(f"| {lab} | {a_ / ns:.3f} | {b_ / nr:.3f} | {g(S_, f'cu:g_{k}_dabs') / a_:+.2f} | {g(R_, f'cu:g_{k}_dabs') / b_:+.2f} | "
                      f"{g(S_, f'cu:g_{k}_flip') / a_:.3f} | {g(R_, f'cu:g_{k}_flip') / b_:.3f} |")
        md += ["", "### Drives by phase and score difference (offense)", "",
               "| phase | offense | drives / team-game sim | real | TD rate sim | real | FG rate sim | real | points / drive sim | real | "
               "pass share sim | real | plays / drive sim | real | yards / drive sim | real | secs / drive sim | real |", "|---|---|" + "---:|" * 16]
        for ph, pl_ in PH:
            for sd, sl in SDB:
                k = f"cu:{ph}_{sd}"
                ns_, nr_ = g(S_, f"{k}_n"), g(R_, f"{k}_n")
                if nr_ < 0.02:
                    continue
                q = lambda D_, x, y: g(D_, f"{k}_{x}") / g(D_, f"{k}_{y}") if g(D_, f"{k}_{y}") else np.nan
                md.append(f"| {pl_} | {sl} | {ns_:.3f} | {nr_:.3f} | {q(S_, 'td', 'n'):.3f} | {q(R_, 'td', 'n'):.3f} | "
                          f"{q(S_, 'fg', 'n'):.3f} | {q(R_, 'fg', 'n'):.3f} | {q(S_, 'pts', 'm'):.2f} | {q(R_, 'pts', 'm'):.2f} | "
                          f"{q(S_, 'drop', 'plays'):.3f} | {q(R_, 'drop', 'plays'):.3f} | {q(S_, 'plays', 'n'):.2f} | {q(R_, 'plays', 'n'):.2f} | "
                          f"{q(S_, 'yds', 'n'):.1f} | {q(R_, 'yds', 'n'):.1f} | "
                          f"{q(S_, 'secs', 'm'):.0f} | {q(R_, 'secs', 'm'):.0f} |")
        md.append("")
    md[2] = md[2].replace("v2.1 on Part C", f"{var} on Part C")
    md_path.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
