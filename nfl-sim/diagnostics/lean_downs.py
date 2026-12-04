"""4th-down decisions by field position x distance, and 3rd-down conversion by distance: sim vs real 2023-25."""
import datetime as dt
import polars as pl
from nflsim.pbp_engine import data as D

PLAYK = ["run", "complete", "incomplete", "sack", "scramble", "pass", "hail_mary", "kneel", "spike"]
YLB = [10, 20, 30, 40, 50, 60]
TGB = [1, 3, 6, 10]


def bands(df):
    return df.with_columns(ylb=pl.col("yl").cast(pl.Float64).cut(YLB, left_closed=False).cast(pl.Utf8),
                           tgb=pl.col("togo").cast(pl.Float64).cut(TGB).cast(pl.Utf8))


def sim_fourth(s):
    x = s.filter((pl.col("down") == 4) & pl.col("kind").is_in(PLAYK + ["punt", "fg"]))
    return bands(x.with_columns(dec=pl.when(pl.col("kind") == "fg").then(pl.lit("fg")).when(pl.col("kind") == "punt")
                                .then(pl.lit("punt")).otherwise(pl.lit("go"))))


def real_fourth(d):
    k = d["kind"]
    x = d.filter((pl.col("down") == 4) & pl.col("kind").is_in(["pass", "run", "np_pass", "np_run", "punt", "np_punt", "fg", "np_fg"]))
    return bands(x.with_columns(dec=pl.when(pl.col("kind").is_in(["fg", "np_fg"])).then(pl.lit("fg"))
                                .when(pl.col("kind").is_in(["punt", "np_punt"])).then(pl.lit("punt")).otherwise(pl.lit("go"))))


def sim_third(s):
    s = s.sort("g", "i").with_columns(n_down=pl.col("down").shift(-1).over("g"), n_pos=pl.col("pos").shift(-1).over("g"),
                                      n_kind=pl.col("kind").shift(-1).over("g"))
    x = s.filter((pl.col("down") == 3) & pl.col("kind").is_in([k for k in PLAYK if k not in ("kneel", "spike")]))
    conv = ((pl.col("n_down") == 1) & (pl.col("n_pos") == pl.col("pos")) & pl.col("n_kind").is_in(PLAYK + ["penalty", "punt", "fg"])) \
        | pl.col("n_kind").is_in(["xp", "two_pt"]) & ~pl.col("desc").str.contains("INTERCEPTED|FUMBLE LOST")
    return bands(x.with_columns(conv=conv))


def real_third(d):
    x = d.filter((pl.col("down") == 3) & pl.col("kind").is_in(["pass", "run"]) & ~pl.col("two_pt"))
    return bands(x.with_columns(conv=pl.col("third_down_converted").fill_null(0) == 1))


def main():
    s = pl.read_parquet(D.ROOT / "data" / "cache" / "pbp_engine" / "lean_sim_rows.parquet")
    d = D.load_pbp(dt.date(2026, 12, 3), 3)
    n_s, n_r = s["g"].n_unique(), d["game_id"].n_unique()
    cfg = dict(tbl_rows=60, tbl_width_chars=220, float_precision=3, tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True)
    # 4th down, normal time only (excludes last 2:00 of halves, where clock rules dominate)
    late = ((pl.col("qtr") == 2) | (pl.col("qtr") >= 4)) & (pl.col("clock") <= 120)
    for nm, f in (("all", lambda df: df), ("not last 2:00", lambda df: df.filter(~late))):
        a, b = f(sim_fourth(s)), f(real_fourth(d))
        t = (a.group_by("dec").agg(sim_per_team=pl.len() / n_s / 2)
             .join(b.group_by("dec").agg(real_per_team=pl.len() / n_r / 2), on="dec"))
        with pl.Config(**cfg):
            print(f"\n### 4th-down decisions per team ({nm})"); print(t.sort("dec"))
    a, b = sim_fourth(s), real_fourth(d)
    ga = a.group_by("ylb", "tgb").agg(sim_n=pl.len() / n_s, sim_fg=(pl.col("dec") == "fg").mean(), sim_go=(pl.col("dec") == "go").mean())
    gb = b.group_by("ylb", "tgb").agg(real_n=pl.len() / n_r, real_fg=(pl.col("dec") == "fg").mean(), real_go=(pl.col("dec") == "go").mean())
    t = ga.join(gb, on=["ylb", "tgb"], how="full", coalesce=True).with_columns(
        extra_fg_per_game=pl.col("sim_n") * (pl.col("sim_fg") - pl.col("real_fg")),
        n_diff=pl.col("sim_n") - pl.col("real_n")).filter(pl.col("ylb").is_in(["(-inf, 10]", "(10, 20]", "(20, 30]", "(30, 40]", "(40, 50]"]))
    with pl.Config(**cfg):
        print("\n### 4th down by yards from goal x yards to go (per game; shares)"); print(t.sort("ylb", "tgb"))
        print("sum extra FG attempts per game from decision mix:", round(t["extra_fg_per_game"].sum(), 3),
              "| from more 4th downs in range:", round((t["n_diff"] * t["real_fg"]).sum(), 3))
    a, b = sim_third(s), real_third(d)
    t = (a.group_by("tgb").agg(sim_att_per_team=pl.len() / n_s / 2, sim_conv=pl.col("conv").mean())
         .join(b.group_by("tgb").agg(real_att_per_team=pl.len() / n_r / 2, real_conv=pl.col("conv").mean()), on="tgb")
         .with_columns(diff=pl.col("sim_conv") - pl.col("real_conv")))
    with pl.Config(**cfg):
        print("\n### 3rd-down conversion by yards to go"); print(t.sort("tgb"))
        print("overall: sim", round(a["conv"].mean(), 4), "real", round(b["conv"].mean(), 4))


if __name__ == "__main__":
    main()
