"""Snap-to-snap gaps (same offense, same drive, same quarter) by previous play outcome: sim vs real.
Normal-time only: Q1, Q3, Q2 before 2:00, Q4 before 5:00 (no hurry-up, no clock-killing)."""
import datetime as dt
import polars as pl
from nflsim.pbp_engine import data as D

PLAYK = ["run", "complete", "incomplete", "sack", "scramble", "pass", "penalty"]


def sim_gaps(s):
    s = s.sort("g", "i").with_columns(
        n_clock=pl.col("clock").shift(-1).over("g"), n_kind=pl.col("kind").shift(-1).over("g"),
        n_pos=pl.col("pos").shift(-1).over("g"), n_qtr=pl.col("qtr").shift(-1).over("g"),
        n_down=pl.col("down").shift(-1).over("g"))
    x = s.filter(pl.col("kind").is_in(PLAYK) & pl.col("n_kind").is_in(PLAYK) & (pl.col("pos") == pl.col("n_pos"))
                 & (pl.col("qtr") == pl.col("n_qtr")) & ~pl.col("desc").str.contains("INTERCEPTED|FUMBLE LOST"))
    oob = pl.col("desc").str.contains(r"\(out of bounds\)")
    cat = (pl.when(pl.col("kind") == "penalty").then(pl.lit("pre-snap penalty"))
           .when(pl.col("desc").str.contains("PENALTY")).then(pl.lit("play + penalty"))
           .when(pl.col("kind") == "incomplete").then(pl.lit("incomplete"))
           .when(oob).then(pl.lit("out of bounds"))
           .when(pl.col("kind") == "sack").then(pl.lit("sack"))
           .when(pl.col("n_down") == 1).then(pl.lit("in-bounds, first down"))
           .otherwise(pl.lit("in-bounds, no first down")))
    return x.with_columns(cat=cat, gap=pl.col("clock") - pl.col("n_clock"))


def real_gaps(d):
    k = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run", "np_pre"]) & pl.col("down").is_not_null()
                 & ~pl.col("two_pt")).sort("game_id", "play_id")
    k = k.with_columns(n_clock=pl.col("clock").shift(-1).over("game_id"), n_drive=pl.col("fixed_drive").shift(-1).over("game_id"),
                       n_qtr=pl.col("qtr").shift(-1).over("game_id"), n_down=pl.col("down").shift(-1).over("game_id"))
    x = k.filter((pl.col("fixed_drive") == pl.col("n_drive")) & (pl.col("qtr") == pl.col("n_qtr")))
    inc = (pl.col("incomplete_pass") == 1) & (pl.col("sack") == 0)
    cat = (pl.when(pl.col("kind") == "np_pre").then(pl.lit("pre-snap penalty"))
           .when(pl.col("kind").is_in(["np_pass", "np_run"]) | (pl.col("penalty") == 1)).then(pl.lit("play + penalty"))
           .when(inc).then(pl.lit("incomplete"))
           .when(pl.col("out_of_bounds") == 1).then(pl.lit("out of bounds"))
           .when(pl.col("sack") == 1).then(pl.lit("sack"))
           .when(pl.col("n_down") == 1).then(pl.lit("in-bounds, first down"))
           .otherwise(pl.lit("in-bounds, no first down")))
    return x.with_columns(cat=cat, gap=pl.col("clock") - pl.col("n_clock"))


def normal(df):
    return df.filter(pl.col("qtr").cast(pl.Int64).is_in([1, 3]) | ((pl.col("qtr") == 2) & (pl.col("clock") > 120))
                     | ((pl.col("qtr") == 4) & (pl.col("clock") > 300)))


if __name__ == "__main__":
    s = pl.read_parquet(D.ROOT / "data" / "cache" / "pbp_engine" / "lean_sim_rows.parquet")
    d = D.load_pbp(dt.date(2026, 12, 3), 3)
    S, R = normal(sim_gaps(s)), normal(real_gaps(d))
    n_s, n_r = s["g"].n_unique(), d["game_id"].n_unique()
    a = S.group_by("cat").agg(sim_per_game=pl.len() / n_s, sim_gap=pl.col("gap").mean())
    b = R.group_by("cat").agg(real_per_game=pl.len() / n_r, real_gap=pl.col("gap").mean())
    t = a.join(b, on="cat", how="full", coalesce=True).with_columns(
        diff=pl.col("sim_gap") - pl.col("real_gap"),
        secs_per_game=(pl.col("sim_gap") - pl.col("real_gap")) * pl.col("sim_per_game")).sort("real_per_game", descending=True)
    with pl.Config(tbl_width_chars=200, float_precision=2, tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True):
        print(t)
    print("total game seconds from gap differences:", round(t["secs_per_game"].sum(), 1),
          "| all normal-time gaps: sim", round(S["gap"].mean(), 2), "real", round(R["gap"].mean(), 2))
    for nm, df in (("2025", R.filter(pl.col("season") == 2025)), ("2023", R.filter(pl.col("season") == 2023))):
        print(nm, df.group_by("cat").agg(pl.col("gap").mean().round(2)).sort("cat").rows())
