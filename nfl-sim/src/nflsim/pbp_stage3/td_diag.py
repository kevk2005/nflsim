"""Anytime-TD diagnosis, report only (user 2026-12-07): why the model spreads TDs too evenly.

    NFLSIM_WF_SEASON=<s> NFLSIM_S3_HOLDOUT=<s> python -m nflsim.pbp_stage3.td_diag run [--capped] [--workers 4]
    python -m nflsim.pbp_stage3.td_diag report

`run` re-runs the rule-v2.4 baseline variant (plain_av_dir_pm_gs4_cu12_tf = v2.2 + V1, the splits' test path, same
anchors, seeds and sims as the stored screen parquet) on the split's test games, with every play logged, and adds per
team-game: P(any TD) and mean TDs for all 14 slots, and carries / targets / TDs inside the opponent's 10 per slot.
The real side (same slot labels: walk-forward snap slots, QB1 = actual starter; players outside the 14 slots =
OTH) comes from player_stats and pbp. --capped rebuilds the touch-share history with the pre-fix cap (snap rows
<= 2024 inside usage.Data only), to measure the active-games fix. Outputs: diagnostics/stage3/td_diag/. Nothing in
config, the engine, the forward jobs or the stored screen parquets changes (the run's own parquet is moved there).
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import time
import types

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.engine import PSTATS, SLOTS

from . import remeasure as RM

OUT = D.ROOT / "diagnostics" / "stage3" / "td_diag"
BASE = "plain_av_dir_pm_gs4_cu12_tf"
PS = {s: i for i, s in enumerate(PSTATS)}
NAN7 = (np.nan,) * 7
_ORIG_W = RM._w
_RE_TGT = re.compile(r" to ([A-Z]{2}\d)")


def w_ext(items, sims, flag):
    """remeasure._w with every play logged (log only, same draws) plus the 14-slot TD and inside-10 tallies."""
    cap = {}
    real = RM.E3.simulate

    def sim(*a, **k):
        if not os.environ.get("TD_DIAG_NOLOG"):          # check mode: no logging (draw-identity check)
            k["log_sample"] = len(k["seeds"])
        cap["r"] = real(*a, **k)
        return cap["r"]

    RM.E3.simulate = sim
    try:
        out = _ORIG_W(items, sims, flag)
    finally:
        RM.E3.simulate = real
    r = cap["r"]
    for k, (gi, sides) in enumerate(out):
        sl = slice(k * sims, (k + 1) * sims)
        tal = [{}, {}]
        for i_ in range(k * sims, (k + 1) * sims):
            for x in r.logs.get(i_, []):
                if x["yl"] > 10:
                    continue
                kd, s, d = x["kind"], x["pos"], x["desc"]
                if kd == "run":
                    sl_ = d.split(" ", 1)[0]
                    key = "car"
                elif kd in ("complete", "incomplete"):
                    m = _RE_TGT.search(d)
                    if not m:
                        continue
                    sl_, key = m.group(1), "tgt"
                else:
                    continue
                t_ = tal[s]
                t_[f"i10_{key}:{sl_}"] = t_.get(f"i10_{key}:{sl_}", 0) + 1
                if x["yl"] <= 5:                      # inside the 5 (user 2026-12-09)
                    t_[f"i5_{key}:{sl_}"] = t_.get(f"i5_{key}:{sl_}", 0) + 1
                if "TOUCHDOWN" in d:
                    t_[f"i10_td:{sl_}"] = t_.get(f"i10_td:{sl_}", 0) + 1
        for side in (0, 1):
            sd = dict(sides[side])
            p = r.player[sl][:, side]
            for j, s_ in enumerate(SLOTS):
                td = p[:, j, PS["rush_td"]] + p[:, j, PS["rec_td"]]
                sd[f"x:{s_}_td"] = (float(td.mean()),) + NAN7
                sd[f"x:{s_}_anytd"] = (float((td >= 1).mean()),) + NAN7
                sd[f"x:{s_}_car"] = (float(p[:, j, PS["rush_att"]].mean()),) + NAN7
                sd[f"x:{s_}_tgt"] = (float(p[:, j, PS["targets"]].mean()),) + NAN7
            for kk, v in tal[side].items():
                sd[f"x:{kk}"] = (v / sims,) + NAN7
            sides[side] = sd
    return out


def real_side(gid: list[str]) -> pl.DataFrame:
    """Per (game_id, team, slot): carries, targets, TDs (all, inside 10), any TD; slot OTH = everyone else."""
    from nflsim.pbp_engine import team_ratings as TR
    from . import usage as U
    seasons = sorted({int(g[:4]) for g in gid})
    sl = U.snap_slot_table(gid).filter(pl.col("slot") != "QB1")
    qb = TR.add_qb_flags(TR.load_team_games()).filter(pl.col("game_id").is_in(gid)).select(
        "game_id", pl.col("posteam").alias("team"), pl.col("starter").alias("player_id"), slot=pl.lit("QB1"))
    sl = pl.concat([sl.filter(~pl.struct("game_id", "player_id").is_in(qb.select("game_id", "player_id").drop_nulls().to_struct())),
                    qb.drop_nulls("player_id")]).unique(["game_id", "player_id"], keep="last")
    ps = pl.concat([pl.read_parquet(D.RAW / "player_stats" / f"{s}.parquet",
                                    columns=["game_id", "player_id", "team", "carries", "targets", "rushing_tds",
                                             "receiving_tds"]) for s in seasons], how="diagonal_relaxed").filter(
        pl.col("game_id").is_in(gid)).fill_null(0)
    pbp = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet",
                                     columns=["game_id", "posteam", "yardline_100", "play_type", "qb_kneel", "qb_scramble",
                                              "td_player_id", "touchdown", "two_point_attempt", "receiver_player_id",
                                              "rusher_player_id"]) for s in seasons], how="diagonal_relaxed").filter(
        pl.col("game_id").is_in(gid) & (pl.col("yardline_100") <= 10) & (pl.col("two_point_attempt").fill_null(0) == 0))
    run = pbp.filter((pl.col("play_type") == "run") & (pl.col("qb_kneel").fill_null(0) == 0) &
                     (pl.col("qb_scramble").fill_null(0) == 0) & pl.col("rusher_player_id").is_not_null())
    pas = pbp.filter((pl.col("play_type") == "pass") & pl.col("receiver_player_id").is_not_null())
    i10 = pl.concat([
        run.group_by("game_id", pl.col("rusher_player_id").alias("player_id")).agg(
            i10_car=pl.len(), i5_car=(pl.col("yardline_100") <= 5).sum(), i10_td_r=((pl.col("touchdown") == 1) & (pl.col("td_player_id") == pl.col("rusher_player_id"))).sum()),
        pas.group_by("game_id", pl.col("receiver_player_id").alias("player_id")).agg(
            i10_tgt=pl.len(), i5_tgt=(pl.col("yardline_100") <= 5).sum(), i10_td_p=((pl.col("touchdown") == 1) & (pl.col("td_player_id") == pl.col("receiver_player_id"))).sum()),
    ], how="diagonal_relaxed").group_by("game_id", "player_id").agg(pl.all().sum())
    a = ps.join(i10, on=["game_id", "player_id"], how="full", coalesce=True).fill_null(0)
    tm = pl.concat([ps.select("game_id", "player_id", "team"),
                    run.select("game_id", pl.col("rusher_player_id").alias("player_id"), pl.col("posteam").alias("team")),
                    pas.select("game_id", pl.col("receiver_player_id").alias("player_id"), pl.col("posteam").alias("team"))]
                   ).unique(["game_id", "player_id"])
    a = a.drop("team").join(tm, on=["game_id", "player_id"], how="left")
    a = a.join(sl.select("game_id", "player_id", "slot", pl.col("team").alias("_st")), on=["game_id", "player_id"], how="full",
               coalesce=True).with_columns(team=pl.coalesce("team", "_st"), slot=pl.col("slot").fill_null("OTH")).drop("_st").fill_null(0)
    a = a.with_columns(td=pl.col("rushing_tds") + pl.col("receiving_tds"), i10_td=pl.col("i10_td_r") + pl.col("i10_td_p"))
    return a.group_by("game_id", "team", "slot").agg(
        car=pl.col("carries").sum(), tgt=pl.col("targets").sum(), td=pl.col("td").sum(),
        anytd=(pl.col("td").max() >= 1).cast(pl.Float64), i10_car=pl.col("i10_car").sum(),
        i10_tgt=pl.col("i10_tgt").sum(), i10_td=pl.col("i10_td").sum(), i5_car=pl.col("i5_car").sum(),
        i5_tgt=pl.col("i5_tgt").sum(), n=pl.len())


def run(capped: bool, workers: int) -> None:
    from . import backtest as B
    from . import usage as U
    assert B.HOLDOUT and B.WF.SEASON, "set NFLSIM_WF_SEASON and NFLSIM_S3_HOLDOUT to the split season"
    s = B.HOLDOUT
    tag = "cap" if capped else "act"
    if os.environ.get("TD_DIAG_NOLOG"):
        tag += "nolog"
    variant = f"{BASE}_td{tag}"                     # token _tdact / _tdcap: parsed by nothing in remeasure
    if capped:                                      # usage.Data only: the 2026-12-04 build's snap rows <= 2024
        SL = U.SL
        proxy = types.SimpleNamespace(**{k: getattr(SL, k) for k in dir(SL) if not k.startswith("__")})
        proxy.snap_rows = lambda: SL.snap_rows().filter(pl.col("season") <= 2024)
        U.SL = proxy
    RM._w = w_ext
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with B.make_pool(workers) as ex:
        df = RM.run_variant("ho", variant, "screen", ex)
    sim_s = time.time() - t0
    for ext in ("parquet", "key"):                  # keep the split's screen folder as it was
        f = B.OUT / "screen" / f"usage_ho_{variant}.{ext}"
        if f.exists():
            shutil.move(str(f), str(OUT / f"{s}_{tag}_sim.{ext}"))
    gid = df["game_id"].unique().to_list()
    real_side(gid).write_parquet(OUT / f"{s}_real.parquet")
    (OUT / f"{s}_{tag}.timing.txt").write_text(f"{sim_s:.0f} s sims+inputs, {time.time() - t0:.0f} s total, {len(gid)} games\n")
    print(f"{s} {tag}: {time.time() - t0:.0f} s, {len(gid)} games")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report", "slots"])
    ap.add_argument("--capped", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a.capped, a.workers)
    elif a.cmd == "slots":
        slot_players()
    else:
        from . import td_diag_report as R
        R.main()
    return 0



def slot_players() -> None:
    """(game_id, team, slot, player_id) of the split's test games (same labels as the run); for the lift check."""
    from . import backtest as B
    from . import usage as U
    s = B.HOLDOUT
    gid = pl.read_parquet(OUT / f"{s}_act_sim.parquet")["game_id"].unique().to_list()
    U.snap_slot_table(gid).write_parquet(OUT / f"{s}_slots.parquet")


if __name__ == "__main__":
    raise SystemExit(main())
