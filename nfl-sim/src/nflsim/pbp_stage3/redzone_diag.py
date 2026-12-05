"""Scoring-mix diagnosis (user 2026-12-05): where does the sim's rushing-TD excess come from? Red-zone play
calling, goal-line runs vs passes, FG vs TD decisions inside the 20, sim (remeasure variant
plain_av_dir_pm_gs0_rz: v2.1 on Part C's screen anchors, 50 sims, every play logged) vs real (pbp, same games).
    python -m nflsim.pbp_stage3.redzone_diag
Writes diagnostics/pbp_stage3_redzone.md.

Definitions (both sides): plays with the offense 1-20 yards from the goal before the snap, zones 1-5 / 6-10 /
11-20; designed runs (kneels excluded) split into QB runs and others; dropbacks = passes, sacks, scrambles;
offensive TDs on them; 4th-down calls inside the 20 (FG / go / punt); red-zone trips = drives with a snap inside
the 20, ended in TD / FG made / other.
"""
from __future__ import annotations

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import backtest as B
from . import props_check as PC

VAR = "plain_av_dir_pm_gs0_rz"
MD = D.ROOT / "diagnostics" / "pbp_stage3_redzone.md"
ZONES = (("g05", "1-5"), ("g10", "6-10"), ("g20", "11-20"))
TYPES = (("run", "designed run (non-QB)"), ("qbrun", "QB designed run"), ("drop", "dropback"))


def real(game_ids) -> pl.DataFrame:
    """Per (game_id, team): the same tallies from pbp."""
    seasons = sorted({int(g[:4]) for g in game_ids})
    p = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet", columns=[
        "game_id", "posteam", "down", "yardline_100", "play_type", "qb_scramble", "sack", "rush_touchdown",
        "pass_touchdown", "td_team", "rusher_player_id", "passer_player_id", "field_goal_result", "fixed_drive",
        "fixed_drive_result", "qb_kneel", "two_point_attempt", "interception"]) for s in seasons],
        how="diagonal_relaxed").filter(pl.col("game_id").is_in(list(game_ids)) & pl.col("posteam").is_not_null())
    passers = p.filter(pl.col("passer_player_id").is_not_null()).select("game_id", "posteam",
                                                                       pl.col("passer_player_id").alias("rusher_player_id")).unique().with_columns(isqb=pl.lit(True))
    p = p.join(passers, on=["game_id", "posteam", "rusher_player_id"], how="left").with_columns(pl.col("isqb").fill_null(False))
    rz = p.filter((pl.col("yardline_100") <= 20) & (pl.col("two_point_attempt") != 1))
    rz = rz.with_columns(
        zone=pl.when(pl.col("yardline_100") <= 5).then(pl.lit("g05")).when(pl.col("yardline_100") <= 10).then(pl.lit("g10")).otherwise(pl.lit("g20")),
        typ=pl.when((pl.col("play_type") == "pass") | (pl.col("qb_scramble") == 1) | (pl.col("sack") == 1)).then(pl.lit("drop"))
        .when((pl.col("play_type") == "run") & (pl.col("qb_kneel") != 1)).then(pl.when(pl.col("isqb")).then(pl.lit("qbrun")).otherwise(pl.lit("run")))
        .otherwise(None),
        td=((pl.col("rush_touchdown") == 1) | (pl.col("pass_touchdown") == 1)) & (pl.col("td_team") == pl.col("posteam")))
    rows = []
    pl_ = rz.filter(pl.col("typ").is_not_null())
    a = pl_.group_by("game_id", "posteam", "zone", "typ").agg(n=pl.len(), ntd=pl.col("td").sum())
    for r in a.iter_rows(named=True):
        rows += [(r["game_id"], r["posteam"], f"rz:{r['zone']}_{r['typ']}", float(r["n"])),
                 (r["game_id"], r["posteam"], f"rz:{r['zone']}_{r['typ']}_td", float(r["ntd"]))]
    d4 = rz.filter(pl.col("down") == 4).with_columns(call=pl.when(pl.col("play_type") == "field_goal").then(pl.lit("fg"))
                                                     .when(pl.col("play_type") == "punt").then(pl.lit("punt"))
                                                     .when(pl.col("play_type").is_in(["run", "pass"])).then(pl.lit("go")).otherwise(None)).drop_nulls("call")
    for r in d4.group_by("game_id", "posteam", "call").len().iter_rows(named=True):
        rows.append((r["game_id"], r["posteam"], f"rz:d4_{r['call']}", float(r["len"])))
    # trips from scrimmage plays only (a PAT snapped at the 15 after a long TD is not a red-zone trip)
    tr = rz.filter(pl.col("play_type").is_in(["run", "pass", "field_goal", "punt", "qb_kneel", "qb_spike"])).group_by(
        "game_id", "posteam", "fixed_drive").agg(res=pl.col("fixed_drive_result").first())
    tr = tr.with_columns(k=pl.when(pl.col("res") == "Touchdown").then(pl.lit("trip_td"))
                         .when(pl.col("res") == "Field goal").then(pl.lit("trip_fg")).otherwise(pl.lit("trip_other")))
    for r in tr.group_by("game_id", "posteam").agg(n=pl.len()).iter_rows(named=True):
        rows.append((r["game_id"], r["posteam"], "rz:trips", float(r["n"])))
    for r in tr.group_by("game_id", "posteam", "k").len().iter_rows(named=True):
        rows.append((r["game_id"], r["posteam"], f"rz:{r['k']}", float(r["len"])))
    return pl.DataFrame(rows, schema=["game_id", "team", "stat", "real"], orient="row")


def main(argv=None) -> int:
    sim = pl.concat([pl.read_parquet(B.OUT / "screen" / f"usage_{g}_{VAR}.parquet") for g in PC.GROUPS], how="diagonal_relaxed")
    tg = sim.select("game_id", "team", "season").unique()
    s = sim.filter(pl.col("stat").str.starts_with("rz:")).select("game_id", "team", "stat", "mean")
    r = real(tg["game_id"].unique().to_list())
    md = ["# Red-zone scoring mix, sim vs real (2026-12-05)", "",
          "v2.1 on Part C's screen anchors, 50 sims per game, every play logged; real = pbp for the same games. "
          "Per team-game. Definitions in src/nflsim/pbp_stage3/redzone_diag.py.", ""]
    for era, (a, b) in (("2019-22", (2019, 2022)), ("2023-24", (2023, 2024))):
        t = tg.filter(pl.col("season").is_between(a, b)).select("game_id", "team")
        n = t.height
        ss = s.join(t, on=["game_id", "team"]).group_by("stat").agg(v=pl.col("mean").sum() / n)
        rr = r.join(t, on=["game_id", "team"]).group_by("stat").agg(v=pl.col("real").sum() / n)
        S_ = dict(zip(ss["stat"], ss["v"]))
        R_ = dict(zip(rr["stat"], rr["v"]))
        g = lambda dct, k: dct.get(f"rz:{k}", 0.0)
        md += [f"## {era} ({n} team-games)", "", "| zone | type | plays sim | plays real | ratio | TD per play sim | real | TDs sim | TDs real | ratio |",
               "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for z, zl in ZONES:
            for ty, tl in TYPES:
                ps, pr, ts, tr_ = g(S_, f"{z}_{ty}"), g(R_, f"{z}_{ty}"), g(S_, f"{z}_{ty}_td"), g(R_, f"{z}_{ty}_td")
                md.append(f"| {zl} | {tl} | {ps:.3f} | {pr:.3f} | {ps / pr if pr else np.nan:.2f} | {ts / ps if ps else np.nan:.3f} | "
                          f"{tr_ / pr if pr else np.nan:.3f} | {ts:.3f} | {tr_:.3f} | {ts / tr_ if tr_ else np.nan:.2f} |")
            ds, dr = g(S_, f"{z}_drop"), g(R_, f"{z}_drop")
            als, alr = sum(g(S_, f"{z}_{t}") for t, _ in TYPES), sum(g(R_, f"{z}_{t}") for t, _ in TYPES)
            md.append(f"| {zl} | dropback share | {ds / als:.3f} | {dr / alr:.3f} | | | | | | |")
        md += ["", "| inside the 20 | sim | real | ratio |", "|---|---:|---:|---:|"]
        for k, lab in (("trips", "red-zone trips"), ("trip_td", "trips ending in TD"), ("trip_fg", "trips ending in FG made"),
                       ("trip_other", "trips ending otherwise"), ("d4_fg", "4th-down FG attempts"), ("d4_go", "4th-down go"),
                       ("d4_punt", "4th-down punts")):
            md.append(f"| {lab} | {g(S_, k):.3f} | {g(R_, k):.3f} | {g(S_, k) / g(R_, k) if g(R_, k) else np.nan:.2f} |")
        tds = sum(g(S_, f"{z}_{t}_td") for z, _ in ZONES for t, _ in TYPES)
        tdr = sum(g(R_, f"{z}_{t}_td") for z, _ in ZONES for t, _ in TYPES)
        rs = sum(g(S_, f"{z}_{t}_td") for z, _ in ZONES for t in ("run", "qbrun"))
        rr2 = sum(g(R_, f"{z}_{t}_td") for z, _ in ZONES for t in ("run", "qbrun"))
        md += [f"| TDs inside the 20 (all) | {tds:.3f} | {tdr:.3f} | {tds / tdr:.2f} |",
               f"| of which rushing | {rs:.3f} | {rr2:.3f} | {rs / rr2:.2f} |",
               f"| TD per trip | {g(S_, 'trip_td') / g(S_, 'trips'):.3f} | {g(R_, 'trip_td') / g(R_, 'trips'):.3f} | |",
               f"| FG made per trip | {g(S_, 'trip_fg') / g(S_, 'trips'):.3f} | {g(R_, 'trip_fg') / g(R_, 'trips'):.3f} | |", ""]
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
