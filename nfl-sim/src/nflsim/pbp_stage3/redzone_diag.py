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



# --------------------------------------------------------------------------- long plays (user 2026-12-05)
LP_MD = D.ROOT / "diagnostics" / "pbp_stage3_long_plays.md"
BANDS = (("b40", "21-40"), ("b60", "41-60"), ("b80", "61-80"), ("b99", "81-99"))


def real_lp(game_ids) -> pl.DataFrame:
    """Per (game_id, team): the long-play tallies from pbp (same definitions as remeasure.lp_tally)."""
    seasons = sorted({int(g[:4]) for g in game_ids})
    p = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet", columns=[
        "game_id", "posteam", "yardline_100", "play_type", "qb_scramble", "sack", "rush_touchdown", "pass_touchdown",
        "td_team", "complete_pass", "yards_gained", "qb_kneel", "two_point_attempt", "air_yards", "pass_attempt"])
        for s in seasons],
        how="diagonal_relaxed").filter(pl.col("game_id").is_in(list(game_ids)) & pl.col("posteam").is_not_null()
                                       & (pl.col("two_point_attempt") != 1) & pl.col("yardline_100").is_not_null())
    y = pl.col("yardline_100")
    p = p.with_columns(
        band=pl.when(y <= 20).then(pl.lit("b20")).when(y <= 40).then(pl.lit("b40")).when(y <= 60).then(pl.lit("b60"))
        .when(y <= 80).then(pl.lit("b80")).otherwise(pl.lit("b99")),
        td=((pl.col("rush_touchdown") == 1) | (pl.col("pass_touchdown") == 1)) & (pl.col("td_team") == pl.col("posteam")),
        g=pl.min_horizontal(pl.col("yards_gained").fill_null(0), y))
    drop = (pl.col("play_type") == "pass") | (pl.col("qb_scramble") == 1) | (pl.col("sack") == 1)
    kinds = {"run": (pl.col("play_type") == "run") & (pl.col("qb_scramble") != 1) & (pl.col("qb_kneel") != 1),
             "scr": pl.col("qb_scramble") == 1, "cmp": (pl.col("complete_pass") == 1) & (pl.col("sack") != 1)}
    rows = []
    for t, cond in list(kinds.items()) + [("drop", drop)]:
        thr = 30 if t == "cmp" else 20
        a = p.filter(cond).group_by("game_id", "posteam", "band").agg(
            n=pl.len(), td=pl.col("td").sum(), gl=(pl.col("g") >= thr).sum(), gtd=((pl.col("g") >= thr) & pl.col("td")).sum())
        for r in a.iter_rows(named=True):
            rows += [(r["game_id"], r["posteam"], f"lp:{r['band']}_{t}_n", float(r["n"])),
                     (r["game_id"], r["posteam"], f"lp:{r['band']}_{t}_td", float(r["td"]))]
            if t != "drop":
                rows += [(r["game_id"], r["posteam"], f"lp:{r['band']}_{t}_g{thr}", float(r["gl"])),
                         (r["game_id"], r["posteam"], f"lp:{r['band']}_{t}_gtd", float(r["gtd"]))]
    th = p.filter((pl.col("pass_attempt") == 1) & (pl.col("sack") != 1) & pl.col("air_yards").is_not_null())
    a = th.group_by("game_id", "posteam", "band").agg(
        n=pl.len(), deep=(pl.col("air_yards") >= 20).sum(), deepc=((pl.col("air_yards") >= 20) & (pl.col("complete_pass") == 1)).sum(),
        ez=(pl.col("air_yards") >= y).sum(), ezc=((pl.col("air_yards") >= y) & (pl.col("complete_pass") == 1)).sum())
    for r in a.iter_rows(named=True):
        for k in ("n", "deep", "deepc", "ez", "ezc"):
            rows.append((r["game_id"], r["posteam"], f"lp:{r['band']}_att_{k}", float(r[k])))
    return pl.DataFrame(rows, schema=["game_id", "team", "stat", "real"], orient="row")


def lp_main() -> int:
    sim = pl.concat([pl.read_parquet(B.OUT / "screen" / f"usage_{g}_{VAR}.parquet") for g in PC.GROUPS], how="diagonal_relaxed")
    tg = sim.select("game_id", "team", "season").unique()
    # remeasure saves the long-play tallies under "rz:lp:..." (they ride along with the red-zone counts)
    s = sim.filter(pl.col("stat").str.starts_with("rz:lp:")).select(
        "game_id", "team", pl.col("stat").str.slice(3), "mean")
    r = real_lp(tg["game_id"].unique().to_list())
    md = ["# Long plays, sim vs real (2026-12-05)", "",
          "v2.1 on Part C's screen anchors, 50 sims per game, every play logged; real = pbp for the same games, per "
          "team-game. Gains capped at the distance to the goal. 'long' = 20+ yards for runs and scrambles, 30+ for "
          "completions. Rate of long plays splits 'too many long plays'; TD share of long plays splits 'long plays "
          "score too often'.", ""]
    for era, (a, b) in (("2019-22", (2019, 2022)), ("2023-24", (2023, 2024))):
        t = tg.filter(pl.col("season").is_between(a, b)).select("game_id", "team")
        n = t.height
        S_ = dict(s.join(t, on=["game_id", "team"]).group_by("stat").agg(v=pl.col("mean").sum() / n).iter_rows())
        R_ = dict(r.join(t, on=["game_id", "team"]).group_by("stat").agg(v=pl.col("real").sum() / n).iter_rows())
        g = lambda dct, k: dct.get(f"lp:{k}", 0.0)
        md += [f"## {era} ({n} team-games)", "",
               "| from | play | plays / game sim | real | long rate sim | real | ratio | TD share of long sim | real | TDs / game sim | real | ratio |",
               "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        tot = {"sim": {}, "real": {}}
        for bk, bl in BANDS:
            for ty, tl, thr in (("run", "designed run", 20), ("scr", "scramble", 20), ("cmp", "completion", 30)):
                ns, nr = g(S_, f"{bk}_{ty}_n"), g(R_, f"{bk}_{ty}_n")
                ls, lr = g(S_, f"{bk}_{ty}_g{thr}"), g(R_, f"{bk}_{ty}_g{thr}")
                ts, tr_ = g(S_, f"{bk}_{ty}_td"), g(R_, f"{bk}_{ty}_td")
                gs_, gr = g(S_, f"{bk}_{ty}_gtd"), g(R_, f"{bk}_{ty}_gtd")
                q = lambda a_, b_: a_ / b_ if b_ else np.nan
                md.append(f"| {bl} | {tl} | {ns:.2f} | {nr:.2f} | {q(ls, ns):.4f} | {q(lr, nr):.4f} | {q(q(ls, ns), q(lr, nr)):.2f} | "
                          f"{q(gs_, ls):.3f} | {q(gr, lr):.3f} | {ts:.3f} | {tr_:.3f} | {q(ts, tr_):.2f} |")
                for who, val in (("sim", ts), ("real", tr_)):
                    tot[who][ty] = tot[who].get(ty, 0.0) + val
        md += ["", "Throws (attempts with air yards; sacks and Hail Marys out):", "",
               "| from | attempts / game sim | real | deep (20+ air) share sim | real | deep completion % sim | real | "
               "end-zone throw share sim | real | end-zone completion % sim | real |", "|---|" + "---:|" * 10]
        q = lambda a_, b_: a_ / b_ if b_ else np.nan
        for bk, bl in (("b20", "1-20"),) + BANDS:
            v = {w: [g(D_, f"{bk}_att_{k}") for k in ("n", "deep", "deepc", "ez", "ezc")] for w, D_ in (("s", S_), ("r", R_))}
            md.append(f"| {bl} | {v['s'][0]:.2f} | {v['r'][0]:.2f} | {q(v['s'][1], v['s'][0]):.3f} | {q(v['r'][1], v['r'][0]):.3f} | "
                      f"{q(v['s'][2], v['s'][1]):.3f} | {q(v['r'][2], v['r'][1]):.3f} | {q(v['s'][3], v['s'][0]):.3f} | "
                      f"{q(v['r'][3], v['r'][0]):.3f} | {q(v['s'][4], v['s'][3]):.3f} | {q(v['r'][4], v['r'][3]):.3f} |")
        md += ["", "| TDs from 21+ yards / team-game | sim | real | ratio |", "|---|---:|---:|---:|"]
        for ty, tl in (("run", "designed runs"), ("scr", "scrambles"), ("cmp", "completions")):
            md.append(f"| {tl} | {tot['sim'][ty]:.3f} | {tot['real'][ty]:.3f} | {tot['sim'][ty] / tot['real'][ty]:.2f} |")
        md.append("")
    LP_MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(lp_main() if "--long" in sys.argv else main())
