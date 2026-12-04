"""Overtime and ties: sim vs real. Real split by rule era (2017-2024: 10-min OT, first-possession TD wins;
2025+: both teams possess in regular-season OT)."""
import sys
from pathlib import Path
import numpy as np
import polars as pl
sys.path.insert(0, str(Path(__file__).parent))
from nflsim.pbp_engine import data as D
from offense_lean import sim_drives

SNAP = ["pass", "run", "kneel", "spike", "np_pass", "np_run", "np_pre", "punt", "fg", "np_punt", "np_fg"]


def real_ot(seasons):
    d = D.load_pbp(__import__("datetime").date(2026, 12, 3), seasons=seasons)
    fin = d.group_by("game_id").agg(pl.col("season").first(), h=pl.col("home_score").first(), a=pl.col("away_score").first(),
                                    ot=(pl.col("qtr") >= 5).any())
    o = d.filter(pl.col("qtr") >= 5)
    dr = (o.filter(pl.col("kind").is_in(SNAP) & pl.col("fixed_drive").is_not_null()).group_by("game_id")
          .agg(ot_drives=pl.col("fixed_drive").n_unique(), ot_snaps=pl.len(), ot_secs=600 - pl.col("clock").min(),
               ot_pass=(pl.col("kind") == "pass").mean(), ot_kneel=(pl.col("kind") == "kneel").sum()))
    g = fin.filter(pl.col("ot")).join(dr, on="game_id", how="left").with_columns(tie=pl.col("h") == pl.col("a"))
    return fin, g


def sim_ot(path):
    s = pl.read_parquet(path)
    n = s["g"].n_unique()
    last = s.sort("g", "i").group_by("g").last()
    ot_games = s.filter(pl.col("qtr") >= 5)["g"].unique()
    # final score per game: last row + scoring on the last play isn't in the row; use result ties from SimResult instead
    sd = sim_drives(s).filter(pl.col("qtr") >= 5).group_by("g").agg(ot_drives=pl.len())
    o = s.filter(pl.col("qtr") >= 5)
    snaps = o.filter(pl.col("kind").is_in(["run", "complete", "incomplete", "sack", "scramble", "pass", "kneel", "spike",
                                           "hail_mary", "penalty", "punt", "fg"]))
    st = snaps.group_by("g").agg(ot_snaps=pl.len(), ot_secs=600 - pl.col("clock").min(),
                                 ot_pass=pl.col("kind").is_in(["complete", "incomplete", "sack", "scramble", "pass"]).mean(),
                                 ot_kneel=(pl.col("kind") == "kneel").sum())
    return n, ot_games, sd, st


if __name__ == "__main__":
    from nflsim.pbp_engine.engine import simulate
    r = simulate(20000, seed=2026, log_sample=0)
    ties = (r.score[:, 0] == r.score[:, 1])
    print(f"SIM 20k: OT rate {r.ot.mean():.2%}, tie rate {ties.mean():.2%}, ties per OT game {ties.sum() / r.ot.sum():.1%}")
    n, ot_games, sd, st = sim_ot(D.ROOT / "data" / "cache" / "pbp_engine" / "lean_sim_rows.parquet")
    print(f"SIM logs ({n} games): OT games {len(ot_games)}; per OT game: drives {sd['ot_drives'].mean():.2f}, snaps "
          f"{st['ot_snaps'].mean():.1f}, OT seconds used {st['ot_secs'].mean():.0f}, pass share {st['ot_pass'].mean():.2f}, "
          f"kneels {st['ot_kneel'].mean():.2f}; share of OT games using the full 10:00 {float((st['ot_secs'] >= 595).mean()):.1%}")
    for nm, seasons in (("2017-2024 rule (10 min, 1st-possession TD wins)", list(range(2017, 2025))),
                        ("2025+ rule (both possess)", [2025, 2026])):
        fin, g = real_ot(seasons)
        print(f"REAL {nm}: games {fin.height}, OT games {g.height} ({g.height / fin.height:.2%}), ties {int(g['tie'].sum())} "
              f"({g['tie'].sum() / fin.height:.2%} of games, {g['tie'].mean():.1%} of OT games); per OT game: drives "
              f"{g['ot_drives'].mean():.2f}, snaps {g['ot_snaps'].mean():.1f}, OT seconds {g['ot_secs'].mean():.0f}, "
              f"pass share {g['ot_pass'].mean():.2f}; full 10:00 used {float((g['ot_secs'] >= 595).mean()):.1%}")
    # sim OT drive count distribution vs real 2025+
    fin, g = real_ot([2025, 2026])
    print("real 2025+ OT drives dist:", g["ot_drives"].value_counts().sort("ot_drives").rows())
    print("sim OT drives dist:", sd["ot_drives"].value_counts().sort("ot_drives").with_columns(
        share=pl.col("count") / pl.col("count").sum()).rows())
