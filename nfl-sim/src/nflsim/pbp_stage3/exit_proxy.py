"""Snap-count stand-in for injury exits (item 1c in 2026, where no participation data exists): python -m nflsim.pbp_stage3.exit_proxy

Participation-based exit (availability.slot_games, all_players): an RB / FB / WR / TE on the pregame list whose
last on-field play comes before 60% of the team's offensive plays, with injury evidence (listed for an injury
the next week, or missed the team's next game).

Stand-in: the same evidence, and his PFR offensive snap share that game below C x his walk-forward snap
estimate (slots.estimate, history without exit games dropped, so no circularity). C is chosen on 2019-22 by
F1 against the participation exits from a fixed grid; 2023-25 is the check.

Decision rule (set 2026-12-05 before looking at results; user: "use it only if it matches closely"):
use the stand-in for 2026 only if, on 2023-25 at the chosen C,
  (a) it catches at least 80% of the participation exits and at least 80% of its flags are participation exits,
  (b) slots built with stand-in exits agree with the participation-based slots on at least 99% of the modelled
      slot assignments (RB1-2, WR1-3, TE1 per team-game), and
  (c) it keeps at least 80% of item 1c's reduction in mis-slotted returning starters.
Otherwise v2.1 runs without item 1c for 2026 games.
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.engine import SLOTS
from nflsim.pbp_engine.fit import slot_ranks

from . import availability as AV
from . import slots as SL

GRID = (0.4, 0.5, 0.6, 0.7, 0.8)
FIT, CHECK = (2019, 2020, 2021, 2022), (2023, 2024, 2025)
SCRATCH = D.ROOT / "diagnostics" / "stage3" / "exit_proxy"
POS = ("RB", "FB", "WR", "TE")


def evidence(x: pl.DataFrame, seasons) -> pl.DataFrame:
    """Adds evid (listed for an injury the next week, or missed the team's next game) to rows with game_id, team,
    player_id, season; the same rule as availability.slot_games, without the participation data. A next game
    with no snap counts yet (not played) gives no 'missed' evidence."""
    seasons = list(seasons)
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet") for s in seasons + [max(seasons) + 1]
                     if (D.RAW / "schedules" / f"{s}.parquet").exists()], how="diagonal_relaxed").filter(pl.col("game_type") == "REG")
    tg = pl.concat([sch.select("game_id", "season", "week", "gameday", team="home_team"),
                    sch.select("game_id", "season", "week", "gameday", team="away_team")]).sort("team", "gameday")
    tg = tg.with_columns(next_gid=pl.col("game_id").shift(-1).over("team", "season"),
                         next_week=pl.col("week").shift(-1).over("team", "season"))
    x = x.join(tg.select("game_id", "team", pl.col("week").cast(pl.Int32), "next_gid", pl.col("next_week").cast(pl.Int32)),
               on=["game_id", "team"], how="left")
    inj = AV._injuries(seasons)
    injury = inj.filter(~pl.coalesce("report_primary_injury", "practice_primary_injury", pl.lit("")).str.starts_with("Not injury"))
    listed = injury.filter(pl.col("report_status").is_not_null() | (pl.col("practice_status").is_not_null()
                                                                    & ~pl.col("practice_status").str.starts_with("Full")))
    lk = listed.select("player_id", "season", pl.col("week").alias("next_week")).unique().with_columns(listed=pl.lit(True))
    snaps = SL.snap_rows()
    played_games = snaps.select(pl.col("game_id").alias("next_gid")).unique().with_columns(next_played=pl.lit(True))
    sc = snaps.select("player_id", pl.col("game_id").alias("next_gid")).with_columns(played_next=pl.lit(True))
    x = x.join(lk, on=["player_id", "season", "next_week"], how="left").join(sc, on=["player_id", "next_gid"], how="left")
    x = x.join(played_games, on="next_gid", how="left")
    return x.with_columns(evid=pl.col("listed").fill_null(False)
                          | (~pl.col("played_next").fill_null(False) & pl.col("next_played").fill_null(False)))


def base(seasons, est_roles: pl.DataFrame) -> pl.DataFrame:
    """Active RB / FB / WR / TE player-games (pregame list + a snap row): pct, snap_est, evid."""
    roles = pl.read_parquet(D.PROCESSED / "roles.parquet").with_columns(
        season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32)).filter(
        pl.col("season").is_in(list(seasons)) & pl.col("position").is_in(list(POS)))
    sc = SL.snap_rows().select("player_id", "game_id", "pct")
    x = roles.select("game_id", "team", "player_id", "season").join(sc, on=["game_id", "player_id"], how="inner")
    x = x.join(est_roles.select("game_id", "player_id", "snap_est"), on=["game_id", "player_id"], how="left")
    return evidence(x, seasons).filter(pl.col("pct") > 0)


def flags(b: pl.DataFrame, c: float) -> pl.DataFrame:
    return b.filter(pl.col("evid") & (pl.col("pct") < c * pl.col("snap_est"))).select("player_id", "game_id")


def part_games(seasons) -> pl.Series:
    return pl.concat([pl.read_parquet(D.RAW / "participation" / f"{s}.parquet", columns=["nflverse_game_id"])
                      for s in seasons if (D.RAW / "participation" / f"{s}.parquet").exists()])["nflverse_game_id"].unique()


def score(b: pl.DataFrame, truth: pl.DataFrame, c: float, seasons) -> dict:
    """Among player-games with participation data (seasons): true exits, caught, missed, false flags."""
    bb = b.filter(pl.col("season").is_in(list(seasons)) & pl.col("game_id").is_in(part_games(seasons).to_list()))
    f = flags(bb, c).with_columns(f=pl.lit(True))
    t = truth.filter(pl.col("game_id").str.slice(0, 4).cast(pl.Int32).is_in(list(seasons))).with_columns(t=pl.lit(True))
    j = bb.select("player_id", "game_id").join(f, on=["player_id", "game_id"], how="left").join(
        t, on=["player_id", "game_id"], how="left").with_columns(pl.col("f").fill_null(False), pl.col("t").fill_null(False))
    tp, fn, fp = int((j["f"] & j["t"]).sum()), int((~j["f"] & j["t"]).sum()), int((j["f"] & ~j["t"]).sum())
    rec, prec = tp / max(tp + fn, 1), tp / max(tp + fp, 1)
    return {"true": tp + fn, "caught": tp, "missed": fn, "false": fp, "recall": rec, "precision": prec,
            "f1": 2 * rec * prec / max(rec + prec, 1e-12), "player_games": j.height}


def slot_table(roles: pl.DataFrame, seasons) -> pl.DataFrame:
    r = roles.with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32)).filter(
        pl.col("season").is_in(list(seasons)) & pl.col("position").is_in(list(POS)))
    rk = slot_ranks(r.select("game_id", "team", "player_id", "position", "rank"))
    r = r.with_columns(slot=pl.Series([SLOTS[rk[(g, p)]] if rk.get((g, p), -1) >= 0 else None
                                       for g, p in zip(r["game_id"], r["player_id"])], dtype=pl.Utf8))
    return r.filter(pl.col("slot").is_in(AV.AV_SLOTS)).select("game_id", "team", "season", "slot", "player_id")


def agreement(a: pl.DataFrame, b: pl.DataFrame, seasons) -> dict:
    ta, tb = slot_table(a, seasons), slot_table(b, seasons)
    j = ta.join(tb, on=["game_id", "team", "slot"], how="full", suffix="_b", coalesce=True)
    same = (j["player_id"] == j["player_id_b"]).fill_null(False)
    tg = j.with_columns(same=same).group_by("game_id", "team").agg(pl.col("same").all())
    return {"assignments": j.height, "same": int(same.sum()), "team_games": tg.height, "tg_same": int(tg["same"].sum())}


def returning(roles: dict, exits: pl.DataFrame, seasons) -> dict:
    """Mis-slotted returning starters (as slots.exit_history_report): players in RB1 / WR1-3 / TE1 (no-drop build)
    when they had a participation exit; their next active game the same season; walk-forward rank vs actual
    snap rank within position. roles: name -> roles table."""
    from nflsim.pbp_engine.engine import SLOTS as SL_
    before = roles["none"]
    sc = SL.snap_rows()
    bp = before.filter(pl.col("position").is_in(list(POS)))
    rk = slot_ranks(bp.select("game_id", "team", "player_id", "position", "rank"))
    ex = exits.join(bp.select("game_id", "player_id", "rank"), on=["game_id", "player_id"], how="inner")
    ex = ex.with_columns(slot=pl.Series([SL_[rk[(g, p)]] if rk.get((g, p), -1) >= 0 else None
                                         for g, p in zip(ex["game_id"], ex["player_id"])], dtype=pl.Utf8))
    ex = ex.filter(pl.col("slot").is_in(["RB1", "WR1", "WR2", "WR3", "TE1"]))
    s2 = sc.select("player_id", "game_id", "gameday", "season").sort("player_id", "gameday").with_columns(
        next_gid=pl.col("game_id").shift(-1).over("player_id", "season"))
    ex = ex.join(s2.select("player_id", "game_id", "next_gid"), on=["player_id", "game_id"], how="left").drop_nulls("next_gid")
    ex = ex.filter(pl.col("next_gid").str.slice(0, 4).cast(pl.Int32).is_in(list(seasons)))
    act = bp.select("game_id", "team", "player_id", "position").join(sc.select("game_id", "player_id", "pct"),
                                                                    on=["game_id", "player_id"], how="left")
    act = act.with_columns(pct=pl.col("pct").fill_null(0.0)).with_columns(
        arank=pl.col("pct").rank("ordinal", descending=True).over("game_id", "team", "position"))
    q = ex.select("player_id", pl.col("next_gid").alias("game_id")).join(
        act.select("game_id", "player_id", "arank"), on=["game_id", "player_id"], how="inner")
    out = {"return_games": q.height}
    for nm, r in roles.items():
        z = q.join(r.select("game_id", "player_id", "rank"), on=["game_id", "player_id"], how="inner")
        out[nm] = int((z["rank"] != z["arank"]).sum())
    return out


def run(log=print) -> dict:
    t0 = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    seasons = list(range(2016, 2027))
    none = SL.build(log=lambda *a: None, out=SCRATCH / "roles_none.parquet", drop_exits=False)
    part = SL.build(log=lambda *a: None, out=SCRATCH / "roles_part.parquet", drop_exits=True)
    psea = [s for s in seasons if (D.RAW / "participation" / f"{s}.parquet").exists()]
    truth = AV.exit_games(psea, roles_path=D.PROCESSED / "roles.parquet")
    b = base(seasons, none)
    log(f"setup {time.time() - t0:.0f} s; participation exits {truth.height} ({min(psea)}-{max(psea)})")
    grid = {c: {"fit": score(b, truth, c, FIT), "check": score(b, truth, c, CHECK)} for c in GRID}
    c = max(GRID, key=lambda c_: grid[c_]["fit"]["f1"])
    prox = flags(b, c)
    proxy = SL.build(log=lambda *a: None, out=SCRATCH / "roles_proxy.parquet", exits=prox)
    roles = {"none": none, "part": part, "proxy": proxy}
    agr = {lab: {"proxy_vs_part": agreement(proxy, part, ss), "none_vs_part": agreement(none, part, ss)}
           for lab, ss in (("2019-22", FIT), ("2023-25", CHECK))}
    ret = {lab: returning(roles, truth, ss) for lab, ss in (("2019-22", FIT), ("2023-25", CHECK))}
    n26 = flags(b.filter(pl.col("season") == 2026), c).height
    return {"grid": grid, "c": c, "agree": agr, "returning": ret, "flags_2026": n26, "runtime": time.time() - t0}


def decide(r: dict) -> tuple[bool, dict]:
    ch = r["grid"][r["c"]]["check"]
    a = r["agree"]["2023-25"]["proxy_vs_part"]
    rt = r["returning"]["2023-25"]
    gain_part, gain_proxy = rt["none"] - rt["part"], rt["none"] - rt["proxy"]
    kept = gain_proxy / gain_part if gain_part > 0 else float("nan")
    tests = {"recall >= 0.80": ch["recall"] >= 0.80, "precision >= 0.80": ch["precision"] >= 0.80,
             "slot agreement >= 99%": a["same"] / a["assignments"] >= 0.99, "keeps >= 80% of the mis-slot reduction": kept >= 0.80}
    return all(tests.values()), tests | {"_kept": kept}


def report(r: dict) -> list[str]:
    ok, tests = decide(r)
    md = ["# Item 1c in 2026: snap-count stand-in for injury exits (2026-12-05)", "",
          f"stage3/exit_proxy.py. Stand-in exit = injury evidence (as the participation rule) and offensive snap share below "
          f"C x his walk-forward snap estimate; C from {list(GRID)} by F1 on 2019-22 -> **C = {r['c']}**; 2023-25 checked. "
          f"Universe: active RB / FB / WR / TE on the pregame list. Runtime {r['runtime']:.0f} s.", "",
          "## Exits caught / false flags vs participation-based exits", "",
          "| C | seasons | participation exits | caught | missed | false flags | recall | precision |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    for c, g in r["grid"].items():
        for lab, k in (("2019-22", "fit"), ("2023-25", "check")):
            s = g[k]
            mk = " **" if c == r["c"] else ""
            md.append(f"| {c}{mk} | {lab} | {s['true']} | {s['caught']} | {s['missed']} | {s['false']} | "
                      f"{s['recall']:.2f} | {s['precision']:.2f} |")
    md += ["", "## Effect on slot rankings (RB1-2, WR1-3, TE1 assignments per team-game)", "",
           "| seasons | build | assignments | same as participation-based | team-games all same |", "|---|---|---:|---:|---:|"]
    for lab, v in r["agree"].items():
        for nm, a in (("stand-in", v["proxy_vs_part"]), ("no exits dropped", v["none_vs_part"])):
            md.append(f"| {lab} | {nm} | {a['assignments']} | {a['same']} ({a['same'] / a['assignments']:.2%}) | "
                      f"{a['tg_same']} of {a['team_games']} ({a['tg_same'] / a['team_games']:.2%}) |")
    md += ["", "Returning starters (in RB1, WR1-3 or TE1 at a participation exit; next active game; rank vs actual snap rank):", "",
           "| seasons | return games | mis-slotted: no exits dropped | participation exits dropped | stand-in exits dropped |",
           "|---|---:|---:|---:|---:|"]
    for lab, v in r["returning"].items():
        md.append(f"| {lab} | {v['return_games']} | {v['none']} | {v['part']} | {v['proxy']} |")
    md += ["", f"Stand-in exits flagged in 2026 so far: {r['flags_2026']}.", "",
           "## Decision (rule set before the results)", ""]
    md += [f"- {k}: {'pass' if v else 'FAIL'}" for k, v in tests.items() if not k.startswith("_")]
    md += [f"- share of item 1c's mis-slot reduction kept (2023-25): {tests['_kept']:.0%}", "",
           f"**{'Use the stand-in for 2026 games.' if ok else 'Does not match closely: v2.1 runs without item 1c for 2026 games.'}**"]
    return md


def main(argv=None) -> int:
    argparse.ArgumentParser().parse_args(argv)
    r = run()
    md = report(r)
    out = D.ROOT / "diagnostics" / "pbp_stage3_exit_proxy.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
