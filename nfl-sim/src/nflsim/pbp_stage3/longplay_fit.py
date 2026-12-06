"""v2.2 long-play fix: fit and report (user 2026-12-05).  python -m nflsim.pbp_stage3.longplay_fit [--grid|--final]

Grid (remeasure variants plain_av_dir_pm_gs0[_lp1|_lp2]_rz: v2.1 on Part C's screen anchors, 50 sims, every play
logged): air-yards shift per zone (1-20 / 21-40 / 41-60 yards out) and the run-yards compression for runs 21-40
yards out (engine3._LongQ). Each target responds to its own parameter; the fit interpolates the grid (piecewise
linear, linear beyond it):
  air20 -> end-zone throw share 1-20; air40 / air60 -> deep (20+ air) throw share 21-40 / 41-60;
  run_c -> 20+ run rate and TD share of 20+ runs, 21-40 yards out (least squares on the two relative errors).
Backtest targets: real on the 2019-22 backtest games. Live targets: real, all games of the pooled seasons (2019-25;
the run targets on 2025-26 if their rise is clear, see trend()). Also the field-position diagnosis (3rd-down
conversion, early-down yards per play, explosive plays by zone; drives by deepest point reached, FG made by it).
Writes diagnostics/pbp_stage3_longplay_fit.md.
"""
from __future__ import annotations

import argparse

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import backtest as B
from . import props_check as PC
from . import redzone_diag as RZ
from . import remeasure as RM

MD = D.ROOT / "diagnostics" / "pbp_stage3_longplay_fit.md"
BASE = "plain_av_dir_pm_gs0"
GRID = [BASE + "_rz", BASE + "_lp1_rz", BASE + "_lp2_rz"]
PKEYS = ("air20", "air40", "air60", "run_c")


def sim_tallies(v: str) -> tuple[pl.DataFrame, pl.DataFrame]:
    d = pl.concat([pl.read_parquet(B.OUT / "screen" / f"usage_{g}_{v}.parquet") for g in PC.GROUPS], how="diagonal_relaxed")
    tg = d.select("game_id", "team", "season").unique()
    s = d.filter(pl.col("stat").str.starts_with("rz:")).select("game_id", "team", pl.col("stat").str.slice(3), "mean")
    return tg, s


def real_fp(game_ids) -> pl.DataFrame:
    """Field position from pbp, same definitions as remeasure.lp_tally / rz_counts (fp:..., dr:...)."""
    seasons = sorted({int(g[:4]) for g in game_ids})
    p = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet", columns=[
        "game_id", "posteam", "yardline_100", "down", "ydstogo", "play_type", "qb_scramble", "sack", "complete_pass",
        "yards_gained", "qb_kneel", "two_point_attempt", "interception", "fixed_drive", "field_goal_result",
        "rush_touchdown", "pass_touchdown", "td_team"]) for s in seasons], how="diagonal_relaxed").filter(
        pl.col("game_id").is_in(list(game_ids)) & pl.col("posteam").is_not_null() & (pl.col("two_point_attempt") != 1)
        & pl.col("yardline_100").is_not_null())
    y = pl.col("yardline_100")
    p = p.with_columns(band=pl.when(y <= 20).then(pl.lit("b20")).when(y <= 40).then(pl.lit("b40")).when(y <= 60)
                       .then(pl.lit("b60")).when(y <= 80).then(pl.lit("b80")).otherwise(pl.lit("b99")),
                       g=pl.min_horizontal(pl.col("yards_gained").fill_null(0), y))
    sc = p.filter(pl.col("play_type").is_in(["run", "pass"]) & (pl.col("qb_kneel") != 1))
    rows = []
    e = sc.filter(pl.col("down").cast(pl.Int64).is_in([1, 2])).group_by("game_id", "posteam", "band").agg(n=pl.len(), yds=pl.col("g").sum())
    t3 = sc.filter(pl.col("down") == 3).group_by("game_id", "posteam", "band").agg(
        n=pl.len(), c=((pl.col("g") >= pl.col("ydstogo")) & (pl.col("interception") != 1)).sum())
    xr = sc.with_columns(xrun=(pl.col("play_type") == "run") & (pl.col("qb_scramble") != 1) & (pl.col("g") >= 10),
                         xpass=(pl.col("complete_pass") == 1) & (pl.col("g") >= 20)).group_by("game_id", "posteam", "band").agg(
        xrun=pl.col("xrun").sum(), xpass=pl.col("xpass").sum())
    for df, cols in ((e, {"n": "e_n", "yds": "e_yds"}), (t3, {"n": "3_n", "c": "3_c"}), (xr, {"xrun": "xrun", "xpass": "xpass"})):
        for r in df.iter_rows(named=True):
            for c, nm in cols.items():
                rows.append((r["game_id"], r["posteam"], f"fp:{r['band']}_{nm}", float(r[c])))
    dr = p.filter(pl.col("play_type").is_in(["run", "pass", "field_goal", "punt", "qb_kneel", "qb_spike"])).group_by(
        "game_id", "posteam", "fixed_drive").agg(deep=y.min(), fg=(pl.col("field_goal_result") == "made").any())
    dr = dr.with_columns(b=pl.when(pl.col("deep") <= 20).then(pl.lit("b20")).when(pl.col("deep") <= 40).then(pl.lit("b40"))
                         .when(pl.col("deep") <= 60).then(pl.lit("b60")).when(pl.col("deep") <= 80).then(pl.lit("b80")).otherwise(pl.lit("b99")))
    a = dr.group_by("game_id", "posteam").agg(n=pl.len(), r60=(pl.col("deep") <= 60).sum(), r40=(pl.col("deep") <= 40).sum(),
                                             r20=(pl.col("deep") <= 20).sum())
    for r in a.iter_rows(named=True):
        rows += [(r["game_id"], r["posteam"], "dr:n", float(r["n"]))] + [
            (r["game_id"], r["posteam"], f"dr:reach{k}", float(r[f"r{k}"])) for k in (60, 40, 20)]
    for r in dr.filter(pl.col("fg")).group_by("game_id", "posteam", "b").len().iter_rows(named=True):
        rows.append((r["game_id"], r["posteam"], f"dr:fg_{r['b']}", float(r["len"])))
    return pl.DataFrame(rows, schema=["game_id", "team", "stat", "real"], orient="row")


RUN_BLEND_W = 0.5      # live run targets: weight on 2025-26 vs pooled 2019-25 (2026-12-05)


def per_game(df: pl.DataFrame, t: pl.DataFrame, col: str) -> dict:
    n = t.height
    return dict(df.join(t, on=["game_id", "team"]).group_by("stat").agg(v=pl.col(col).sum() / n).iter_rows())


def metrics(T: dict) -> dict:
    g = lambda k: T.get(k, 0.0)
    q = lambda a, b: a / b if b else np.nan
    return {"ez20": q(g("lp:b20_att_ez"), g("lp:b20_att_n")), "deep40": q(g("lp:b40_att_deep"), g("lp:b40_att_n")),
            "deep60": q(g("lp:b60_att_deep"), g("lp:b60_att_n")), "ez40": q(g("lp:b40_att_ez"), g("lp:b40_att_n")),
            "ezc40": q(g("lp:b40_att_ezc"), g("lp:b40_att_ez")),
            "run20_40": q(g("lp:b40_run_g20"), g("lp:b40_run_n")), "runtd_40": q(g("lp:b40_run_gtd"), g("lp:b40_run_g20")),
            "cmp30_40": q(g("lp:b40_cmp_g30"), g("lp:b40_cmp_n")), "cmp30_60": q(g("lp:b60_cmp_g30"), g("lp:b60_cmp_n")),
            "rtd21": sum(g(f"lp:{b}_run_td") for b in ("b40", "b60", "b80", "b99")),
            "ptd21": sum(g(f"lp:{b}_cmp_td") for b in ("b40", "b60", "b80", "b99"))}


def interp(xs, ys, target):
    """x where the piecewise-linear y(x) through the grid hits target (linear beyond the ends)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    o = np.argsort(xs)
    xs, ys = xs[o], ys[o]
    for k in range(len(xs) - 1):
        lo, hi = sorted((ys[k], ys[k + 1]))
        if lo <= target <= hi and ys[k + 1] != ys[k]:
            return float(xs[k] + (target - ys[k]) * (xs[k + 1] - xs[k]) / (ys[k + 1] - ys[k]))
    k = 0 if abs(target - ys[0]) < abs(target - ys[-1]) else len(xs) - 2
    sl = (ys[k + 1] - ys[k]) / (xs[k + 1] - xs[k])
    return float(xs[k] + (target - ys[k]) / sl) if sl else np.nan


def fit(sim_m: list[dict], tgt: dict) -> dict:
    pv = [RM.LP[k] or {"air20": 0.0, "air40": 0.0, "air60": 0.0, "run_c": 1.0} for k in (0, 1, 2)]
    out = {}
    for pk, mk in (("air20", "ez20"), ("air40", "deep40"), ("air60", "deep60")):
        out[pk] = round(interp([p[pk] for p in pv], [m[mk] for m in sim_m], tgt[mk]), 2)
    cs = np.linspace(0.4, 1.2, 81)
    xs = [p["run_c"] for p in pv]
    f1 = np.interp(cs, xs[::-1], [m["run20_40"] for m in sim_m][::-1])
    f2 = np.interp(cs, xs[::-1], [m["runtd_40"] for m in sim_m][::-1])
    err = ((f1 - tgt["run20_40"]) / tgt["run20_40"]) ** 2 + ((f2 - tgt["runtd_40"]) / tgt["runtd_40"]) ** 2
    out["run_c"] = round(float(cs[np.argmin(err)]), 3)
    out["run_t"] = 10.0
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default="")
    a = ap.parse_args(argv)
    tg, _ = sim_tallies(GRID[0])
    gids = tg["game_id"].unique().to_list()
    real = pl.concat([RZ.real_lp(gids), real_fp(gids)])
    allg = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet", columns=["game_id", "home_score"])
                      for s in range(2019, 2027)]).drop_nulls()["game_id"].to_list()
    real_all = RZ.real_lp(allg)
    tg_all = real_all.select("game_id", "team").unique().with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int64))
    eras = {"2019-22": (2019, 2022), "2023-24": (2023, 2024)}
    T = {e: tg.filter(pl.col("season").is_between(*r)).select("game_id", "team") for e, r in eras.items()}
    R = {e: metrics(per_game(real, T[e], "real")) for e in eras}
    R["live 2019-25"] = metrics(per_game(real_all, tg_all.filter(pl.col("season") <= 2025).select("game_id", "team"), "real"))
    R["2025-26"] = metrics(per_game(real_all, tg_all.filter(pl.col("season") >= 2025).select("game_id", "team"), "real"))
    S = {}
    for v in GRID:
        _, s = sim_tallies(v)
        S[v] = {e: metrics(per_game(s, T[e], "mean")) for e in eras}
        S[v]["all"] = metrics(per_game(s, tg.select("game_id", "team"), "mean"))
    bt = fit([S[v]["2019-22"] for v in GRID], R["2019-22"])
    live_t = dict(R["live 2019-25"])
    # run targets from 2025-26 (user rule: use them if the rise is clear; trend() in the report: long-run TD share
    # 0.26 in 2025-26 vs 0.20 in 2019-24, about 3 SE; 20+ rate 0.021 vs 0.024, about 2.7 SE)
    # user 2026-12-05: blend, don't replace -- half weight on 2025-26, half on pooled 2019-25 (RUN_BLEND_W)
    for k in ("run20_40", "runtd_40"):
        live_t[k] = RUN_BLEND_W * R["2025-26"][k] + (1 - RUN_BLEND_W) * R["live 2019-25"][k]
    live = fit([S[v]["all"] for v in GRID], live_t)
    md = ["# v2.2 long-play fit (2026-12-05)", "", f"Runtime: {a.runtime}.", "",
          "| metric | real 2019-22 | real 2023-24 | real 2019-25 all games | real 2025-26 all games | sim lp0 2019-22 | lp1 | lp2 | sim lp0 2023-24 | lp1 | lp2 |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in R["2019-22"]:
        md.append(f"| {k} | {R['2019-22'][k]:.4f} | {R['2023-24'][k]:.4f} | {R['live 2019-25'][k]:.4f} | {R['2025-26'][k]:.4f} | " +
                  " | ".join(f"{S[v]['2019-22'][k]:.4f}" for v in GRID) + " | " + " | ".join(f"{S[v]['2023-24'][k]:.4f}" for v in GRID) + " |")
    md += ["", f"Grid: lp0 = none, lp1 = {RM.LP[1]}, lp2 = {RM.LP[2]}.", "",
           f"- backtest fit (2019-22 targets): {bt}", f"- live fit (pooled 2019-25 targets, sim response on all 2019-24 games): {live}", ""]
    # field position
    md += ["## Field position (lp0, sim vs real)", "", "| era | zone | early-down yds/play sim | real | 3rd-down conv sim | real | "
           "10+ runs / game sim | real | 20+ completions / game sim | real |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    _, s0 = sim_tallies(GRID[0])
    for e in eras:
        Ss, Rr = per_game(s0, T[e], "mean"), per_game(real, T[e], "real")
        q = lambda D_, a_, b_: D_.get(a_, 0) / D_.get(b_, 1) if D_.get(b_) else np.nan
        for b, bl in (("b99", "81-99"), ("b80", "61-80"), ("b60", "41-60"), ("b40", "21-40"), ("b20", "1-20")):
            md.append(f"| {e} | {bl} | {q(Ss, f'fp:{b}_e_yds', f'fp:{b}_e_n'):.2f} | {q(Rr, f'fp:{b}_e_yds', f'fp:{b}_e_n'):.2f} | "
                      f"{q(Ss, f'fp:{b}_3_c', f'fp:{b}_3_n'):.3f} | {q(Rr, f'fp:{b}_3_c', f'fp:{b}_3_n'):.3f} | "
                      f"{Ss.get(f'fp:{b}_xrun', 0):.2f} | {Rr.get(f'fp:{b}_xrun', 0):.2f} | {Ss.get(f'fp:{b}_xpass', 0):.2f} | {Rr.get(f'fp:{b}_xpass', 0):.2f} |")
        md += [f"| {e} | drives / game | {Ss.get('dr:n', 0):.2f} | {Rr.get('dr:n', 0):.2f} | reach 60 | sim {Ss.get('dr:reach60', 0):.2f} real {Rr.get('dr:reach60', 0):.2f} | "
               f"reach 40: sim {Ss.get('dr:reach40', 0):.2f} real {Rr.get('dr:reach40', 0):.2f} | reach 20: sim {Ss.get('dr:reach20', 0):.2f} real {Rr.get('dr:reach20', 0):.2f} |",
               f"| {e} | FG made by deepest point | 1-20 sim {Ss.get('dr:fg_b20', 0):.3f} real {Rr.get('dr:fg_b20', 0):.3f} | 21-40 sim {Ss.get('dr:fg_b40', 0):.3f} real {Rr.get('dr:fg_b40', 0):.3f} | "
               f"41-60 sim {Ss.get('dr:fg_b60', 0):.3f} real {Rr.get('dr:fg_b60', 0):.3f} | | | | | |"]
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
