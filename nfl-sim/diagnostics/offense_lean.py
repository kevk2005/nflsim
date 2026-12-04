"""Offense-lean diagnosis: where do the extra drives / points come from? Sim (full play logs) vs real.

    PYTHONPATH=src python diagnostics/offense_lean.py [--sims 4000] [--only onside,starts,kicks,pace,fourth,third]

Real = 2023-25 regular season (kickoffs: 2025 only, new rules). Sim = league-average teams, current config.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.engine import simulate

SNAP = {"run", "complete", "incomplete", "sack", "scramble", "pass", "kneel", "spike", "hail_mary", "penalty"}
PLAY = SNAP - {"penalty"}
AS_OF = dt.date(2026, 12, 3)


# ------------------------------------------------------------------ sim
def sim_rows(n: int, seed: int = 11) -> pl.DataFrame:
    r = simulate(n, seed=seed, log_sample=n)
    rows = []
    for g, lg in r.logs.items():
        for i, x in enumerate(lg):
            sd = (x["home"] - x["away"]) * (1 if x["pos"] == 0 else -1)
            rows.append((int(g), i, x["qtr"], x["clock"], x["pos"], x["down"], x["togo"], x["yl"], sd, x["kind"], x["desc"]))
    return pl.DataFrame(rows, schema=["g", "i", "qtr", "clock", "pos", "down", "togo", "yl", "sd", "kind", "desc"],
                        orient="row")


def sim_drives(s: pl.DataFrame) -> pl.DataFrame:
    """One row per drive: how it began, start yl, qtr, clock."""
    out = []
    for (g,), x in s.group_by(["g"], maintain_order=True):
        how, prev_pos, prev_q = "game start", None, None
        for k, desc, pos, yl, q, cl in zip(x["kind"], x["desc"], x["pos"], x["yl"], x["qtr"], x["clock"]):
            if k in ("kickoff", "onside", "free_kick", "punt", "downs"):
                if k == "onside":
                    how = "onside, kicking team recovers" if "RECOVERED" in desc else "onside, receiving team recovers"
                elif k == "kickoff":
                    how = "kickoff, kicking team recovers" if "muffed" in desc else "kickoff"
                elif k == "punt":
                    how = "punt, kicking team keeps" if "kept" in desc else "punt"
                else:
                    how = {"free_kick": "free kick", "downs": "downs"}[k]
                continue
            if k == "fg":
                if "GOOD" not in desc:
                    how = "missed/blocked FG"
                continue
            if k in ("xp", "two_pt", "qb_exit"):
                continue
            if k in SNAP:
                if how is not None or pos != prev_pos or q != prev_q and q in (3, 5):
                    out.append((g, how or "other", yl, q, cl))
                how = None
                prev_pos, prev_q = pos, q
                if "INTERCEPTED" in desc:
                    how = "interception"
                elif "FUMBLE LOST" in desc:
                    how = "fumble"
    return pl.DataFrame(out, schema=["g", "how", "yl", "qtr", "clock"], orient="row")


# ------------------------------------------------------------------ real
HOW = {"KICKOFF": "kickoff", "PUNT": "punt", "INTERCEPTION": "interception", "FUMBLE": "fumble", "DOWNS": "downs",
       "MISSED_FG": "missed/blocked FG", "BLOCKED_FG": "missed/blocked FG", "BLOCKED_FG,_DOWNS": "missed/blocked FG",
       "ONSIDE_KICK": "onside, receiving team recovers", "MUFFED_PUNT": "punt, kicking team keeps",
       "BLOCKED_PUNT": "blocked punt", "BLOCKED_PUNT,_DOWNS": "blocked punt", "MUFFED_KICKOFF": "kickoff, kicking team recovers",
       "OWN_KICKOFF": "onside, kicking team recovers"}


def real_drives(d: pl.DataFrame) -> pl.DataFrame:
    x = d.filter(pl.col("posteam").is_not_null() & pl.col("fixed_drive").is_not_null()
                 & pl.col("kind").is_in(["pass", "run", "kneel", "spike", "np_pass", "np_run", "np_pre", "punt", "fg",
                                         "np_punt", "np_fg"]))
    first = x.sort(["game_id", "play_id"]).group_by(["game_id", "fixed_drive"], maintain_order=True).first()
    return first.select("game_id", "season", pl.col("drive_start_transition").replace_strict(HOW, default="other").alias("how"),
                        "yl", "qtr", "clock")


# ------------------------------------------------------------------ reports
def table(title, df):
    print(f"\n### {title}\n")
    with pl.Config(tbl_rows=60, tbl_width_chars=200, float_precision=2, tbl_hide_dataframe_shape=True,
                   tbl_hide_column_data_types=True):
        print(df)


def starts(sd, rd, n_sim, n_real, n_real25):
    a = sd.group_by("how").agg(sim_per_game=pl.len() / n_sim, sim_start_yl=pl.col("yl").mean())
    rr = rd.with_columns(w=pl.when(pl.col("how").str.starts_with("kickoff") | pl.col("how").str.starts_with("onside"))
                         .then(pl.col("season") == 2025).otherwise(True))
    b = rr.filter(pl.col("w")).group_by("how").agg(
        real_per_game=pl.len(), real_start_yl=pl.col("yl").mean(), kick=pl.col("how").str.starts_with("kickoff").first()
        | pl.col("how").str.starts_with("onside").first())
    b = b.with_columns(real_per_game=pl.col("real_per_game") / pl.when(pl.col("kick")).then(n_real25).otherwise(n_real)).drop("kick")
    t = a.join(b, on="how", how="full", coalesce=True).with_columns(
        diff_yl=pl.col("sim_start_yl") - pl.col("real_start_yl")).sort("sim_per_game", descending=True, nulls_last=True)
    table("Drive start by how the drive began (yl = yards from the opponent's goal; lower = better field position)", t)
    # overall, weighted
    for nm, df, ng in (("sim", sd, n_sim), ("real 2023-25", rd, n_real)):
        print(f"{nm}: drives per team {df.height / ng / 2:.2f}, mean start yl {df['yl'].mean():.2f}")
    # counterfactual: sim mix with real start yl per type
    m = t.drop_nulls(["sim_per_game", "real_start_yl"])
    print("sim mix x real start yl:", round(float((m["sim_per_game"] * m["real_start_yl"]).sum() / m["sim_per_game"].sum()), 2),
          "| real mix x sim start yl:", round(float((m["real_per_game"].fill_null(0) * m["sim_start_yl"]).sum()
                                                     / m["real_per_game"].fill_null(0).sum()), 2))


def kicks(s, d):
    ko = s.filter(pl.col("kind") == "kickoff")
    ret = ko["desc"].str.extract(r"own (\d+)", 1).cast(pl.Int32, strict=False)
    sk = pl.DataFrame({"start": ret}).drop_nulls()
    r25 = d.filter((pl.col("kind") == "kickoff") & (pl.col("season") == 2025) & (pl.col("onside_attempt" if "onside_attempt" in d.columns else "kind") != "x"))
    nxt = r25["end_yard_line"] if "end_yard_line" in r25.columns else None
    print("\n### Kickoffs (2025 rules)\n")
    print(f"sim kickoffs: touchback (own 35) share {float((sk['start'] == 35).mean()):.3f}, mean start own {sk['start'].mean():.2f}")
    print(f"real 2025: touchback share {float(r25['touchback'].fill_null(0).mean()):.3f}")
    pu = s.filter((pl.col("kind") == "punt"))
    rec = pu["desc"].str.extract(r"own (\d+)", 1).cast(pl.Int32, strict=False)
    pyl = pu["yl"]
    net = (pyl - (100 - rec)).drop_nulls()
    print("\n### Punts\n")
    print(f"sim: punts/game {pu.height / s['g'].n_unique():.2f}, mean punt-from yl {pyl.mean():.1f}, mean net {net.mean():.2f}, "
          f"receiving start own {rec.mean():.2f}")
    rp = d.filter(pl.col("kind") == "punt")
    print(f"real: punts/game {rp.height / d['game_id'].n_unique():.2f}, mean punt-from yl {rp['yl'].mean():.1f}")
    return nxt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--only", default="onside,starts,kicks,pace,fourth,third,ot")
    a = ap.parse_args()
    only = set(a.only.split(","))
    s = sim_rows(a.sims)
    s.write_parquet(D.ROOT / "data" / "cache" / "pbp_engine" / "lean_sim_rows.parquet")
    d = D.load_pbp(AS_OF, 3)
    n_real = d["game_id"].n_unique()
    n_real25 = d.filter(pl.col("season") == 2025)["game_id"].n_unique()
    sd, rd = sim_drives(s), real_drives(d)
    if "onside" in only:
        print("\n### Onside kicks")
        o = sd.filter(pl.col("how").str.starts_with("onside"))
        print(o.group_by("how").agg(n_per_1000_games=pl.len() / a.sims * 1000, start_yl=pl.col("yl").mean()))
        ro = rd.filter(pl.col("how").str.starts_with("onside"))
        print("real (all seasons on file, 2023-25):")
        print(ro.group_by("how").agg(n_per_1000_games=pl.len() / n_real * 1000, start_yl=pl.col("yl").mean()))
        ok = s.filter(pl.col("kind") == "onside")
        print("sim onside attempts by quarter / clock / kicking-team margin:")
        print(ok.with_columns(kick_sd=-pl.col("sd")).select("qtr", "clock", "kick_sd").describe())
    if "starts" in only:
        starts(sd, rd, a.sims, n_real, n_real25)
    if "kicks" in only:
        kicks(s, d)


if __name__ == "__main__":
    main()
