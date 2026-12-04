"""Drives and points per team by game segment (by the drive's first snap): sim vs real 2023-25 and 2025."""
import datetime as dt, sys
import polars as pl
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from nflsim.pbp_engine import data as D
from offense_lean import real_drives, sim_drives

SEG = (pl.when((pl.col("qtr") == 2) & (pl.col("clock") <= 120)).then(pl.lit("Q2 last 2:00"))
       .when((pl.col("qtr") == 4) & (pl.col("clock") <= 120)).then(pl.lit("Q4 last 2:00"))
       .when((pl.col("qtr") == 4) & (pl.col("clock") <= 300)).then(pl.lit("Q4 5:00-2:01"))
       .when(pl.col("qtr") >= 5).then(pl.lit("OT")).otherwise(pl.lit("normal")))

s = pl.read_parquet(D.ROOT / "data" / "cache" / "pbp_engine" / "lean_sim_rows.parquet")
d = D.load_pbp(dt.date(2026, 12, 3), 3)
sd = sim_drives(s).with_columns(seg=SEG)
rd = real_drives(d).with_columns(seg=SEG)
n_s = s["g"].n_unique()
out = sd.group_by("seg").agg(sim=pl.len() / n_s / 2)
for nm, f in (("real_3yr", rd), ("real_2025", rd.filter(pl.col("season") == 2025))):
    out = out.join(f.group_by("seg").agg((pl.len() / f["game_id"].n_unique() / 2).alias(nm)), on="seg", how="full", coalesce=True)
out = out.with_columns(diff_vs_3yr=pl.col("sim") - pl.col("real_3yr"), diff_vs_2025=pl.col("sim") - pl.col("real_2025"))
with pl.Config(float_precision=3, tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True):
    print("drives per team by segment (drive's first snap)"); print(out.sort("sim", descending=True))
