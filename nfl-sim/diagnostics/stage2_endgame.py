"""End-game clock package: development check on 2022-2024 games (2025 holdout config; never the 2025-26 holdout).

    python diagnostics/stage2_endgame.py [--config config/holdout/pbp_engine_2025.toml] [--per 20] [--tag name]

Real vs sim on the same 816 games:
  1. outcomes: final margins at the key numbers, games tied with 5:00 left ending at 3 / 7, overtime, ties
  2. leading offense (up 1-8) in the Q4 last 2:00: next snap within 8 s of game clock, and the trailing
     defense's timeouts (left at the snap, used before the next snap)
  3. close games late (offense tied or down 1-3, Q4): dropback rate, time to the next snap and offense timeouts,
     by clock (last 2:00 / 5:00-2:00) and field-goal range (ball inside the opp 40)
  4. spikes and timeouts per team-game, 4th-down kick rate when a FG decides it (fix 3 check)
  5. SD of team pass attempts; RB3 share of carries in blowouts
Results are appended to diagnostics/out/stage2_endgame.jsonl under --tag.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine import usage as U
from nflsim.pbp_engine.engine import SNAP_COLS, TS, Params
from nflsim.pbp_engine.features import USAGE_SITU_NAMES

SEASONS = [2022, 2023, 2024]
BEFORE = dt.date(2025, 3, 1)
OUT = D.ROOT / "diagnostics" / "out" / "stage2_endgame.jsonl"
KEY = [0, 1, 2, 3, 4, 6, 7, 8, 10, 14, 17]
LATE_STATES = ["down 1-3", "tied", "down 4-8", "up 1-3"]   # must match engine diag["fourth_late"] rows
RB3 = 4


def snap_frame(game, q, c, sd, down, pos, isp, yl, drv, to_off, to_def) -> pl.DataFrame:
    """One row per run/pass snap, sorted by game and time; next-snap fields within the same drive."""
    f = pl.DataFrame({"g": np.asarray(game, float), "q": np.asarray(q, float), "c": np.asarray(c, float),
                      "sd": np.asarray(sd, float), "down": np.asarray(down, float), "pos": np.asarray(pos, float),
                      "p": np.asarray(isp, float), "yl": np.asarray(yl, float), "drv": np.asarray(drv, float),
                      "too": np.asarray(to_off, float), "tod": np.asarray(to_def, float)})
    same = ((pl.col("g").shift(-1) == pl.col("g")) & (pl.col("q").shift(-1) == pl.col("q"))
            & (pl.col("pos").shift(-1) == pl.col("pos")) & (pl.col("drv").shift(-1) == pl.col("drv")))
    return f.with_columns(gap=pl.when(same).then(pl.col("c") - pl.col("c").shift(-1)),
                          to_off_used=pl.when(same).then(pl.col("too") > pl.col("too").shift(-1)),
                          to_def_used=pl.when(same).then(pl.col("tod") > pl.col("tod").shift(-1)))


def real_frames(g: pl.DataFrame):
    d = D.load_pbp(BEFORE, seasons=SEASONS).filter(pl.col("game_id").is_in(g["game_id"].to_list())).sort(["game_id", "play_id"])
    d = d.with_columns(hm=(pl.col("total_home_score") - pl.col("total_away_score")).cast(pl.Float64))
    at5 = d.filter((pl.col("qtr") == 4) & (pl.col("clock") <= 300)).group_by("game_id").agg(pl.col("hm").first().alias("m5"))
    j = g.select("game_id", "home_score", "away_score", "overtime").join(at5, on="game_id", how="left")
    fin = (j["home_score"] - j["away_score"]).to_numpy().astype(float)
    r = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                 & (pl.col("aborted_play").fill_null(0) == 0) & ~pl.col("two_pt"))
    k = r["kind"].to_numpy()
    isp = np.where(k == "np_pass", 1, np.where(k == "np_run", 0, r["qb_dropback"].fill_null(0).to_numpy()))
    # timeouts left at each snap (needs the loader's timeout-order fix: data._fix_timeout_order)
    home = (r["posteam"] == r["home_team"]).to_numpy()
    to_o = r["posteam_timeouts_remaining"].fill_null(0).to_numpy()
    to_d = r["defteam_timeouts_remaining"].fill_null(0).to_numpy()
    sn = snap_frame(r["game_id"].rank("dense").to_numpy(), r["qtr"].to_numpy(), r["clock"].to_numpy(), r["sd"].to_numpy(),
                    r["down"].to_numpy(), home.astype(int), isp, r["yl"].to_numpy(),
                    r["fixed_drive"].fill_null(-1).to_numpy(), to_o, to_d)
    tg = g.height * 2
    counts = {"spikes_per_team": d.filter(pl.col("kind") == "spike").height / tg,
              "timeouts_per_team": d.filter(pl.col("kind") == "timeout").height / tg,
              "q4_timeouts_per_team": d.filter((pl.col("kind") == "timeout") & (pl.col("qtr") == 4)).height / tg}
    att = (d.filter(pl.col("kind").is_in(["pass", "spike"]) & ~pl.col("two_pt") & (pl.col("sack").fill_null(0) == 0))
           .group_by("game_id", "posteam").len()["len"].to_numpy())
    counts["pass_att_sd"] = float(np.std(att))
    f4 = d.filter((pl.col("qtr") == 4) & (pl.col("clock") <= 120) & (pl.col("down") == 4) & (pl.col("yl") <= 40)
                  & pl.col("kind").is_in(["pass", "run", "np_pass", "np_run", "fg", "np_fg", "punt", "np_punt"]))
    kick = {}
    for nm, lo, hi in zip(LATE_STATES, (-3, 0, -8, 1), (-1, 0, -4, 3)):
        x = f4.filter((pl.col("sd") >= lo) & (pl.col("sd") <= hi))["kind"].to_numpy()
        kick[nm] = (float(np.isin(x, ["fg", "np_fg"]).mean()) if len(x) else np.nan, int(len(x)))
    return fin, j["m5"].to_numpy(), j["overtime"].to_numpy().astype(bool), sn, counts, kick


def sim_frames(r):
    c = {k: j for j, k in enumerate(SNAP_COLS)}
    a = r.snaps
    a = a[np.lexsort((-a[:, c["clock"]], a[:, c["qtr"]], a[:, c["sim"]]))]
    sn = snap_frame(*(a[:, c[k]] for k in ("sim", "qtr", "clock", "sd", "down", "pos", "dropback", "yl", "drive", "to_off", "to_def")))
    n = len(r.margin)
    hm = np.where(a[:, c["pos"]] == 0, a[:, c["sd"]], -a[:, c["sd"]])
    sim = a[:, c["sim"]].astype(int)
    sel = (a[:, c["qtr"]] == 4) & (a[:, c["clock"]] <= 300)
    m5 = np.full(n, np.nan)
    u, first = np.unique(sim[sel], return_index=True)
    m5[u] = hm[sel][first]
    tg = n * 2
    t = r.team
    counts = {"spikes_per_team": t[:, :, TS["spikes"]].sum() / tg, "timeouts_per_team": t[:, :, TS["timeouts"]].sum() / tg,
              "q4_timeouts_per_team": np.nan, "pass_att_sd": float(t[:, :, TS["pass_att"]].ravel().std())}
    fl = r.diag["fourth_late"]
    kick = {nm: (float(fl[k, 2] / max(fl[k].sum(), 1)), int(fl[k].sum())) for k, nm in enumerate(LATE_STATES)}
    return r.margin.astype(float), m5, r.ot.astype(bool), sn, counts, kick


def outcomes(fin, m5, ot):
    a = np.abs(fin)
    ok = np.isfinite(m5)
    tied5 = ok & (m5 == 0)
    close5 = ok & (np.abs(m5) >= 1) & (np.abs(m5) <= 3)
    return {"dist": {k: float((a == k).mean()) for k in KEY},
            "tied5_share": float(tied5.mean()), "tied5_end3": float((a[tied5] == 3).mean()), "tied5_end7": float((a[tied5] == 7).mean()),
            "close5_end3": float((a[close5] == 3).mean()), "ot_rate": float(ot.mean()), "tie_rate": float((fin == 0).mean())}


def lead_timing(sn):
    x = sn.filter((pl.col("q") == 4) & (pl.col("c") <= 120) & (pl.col("sd") >= 1) & (pl.col("sd") <= 8)
                  & pl.col("gap").is_not_null() & (pl.col("gap") >= 0) & (pl.col("gap") < 90))
    gap = x["gap"].to_numpy()
    has = x["tod"].to_numpy() > 0
    used = x["to_def_used"].to_numpy().astype(bool)
    return {"n": int(len(gap)), "within8": float((gap <= 8).mean()), "mean_gap": float(gap.mean()),
            "def_to_left_mean": float(x["tod"].mean()), "def_has_to": float(has.mean()),
            "def_to_used_if_has": float(used[has].mean()) if has.any() else np.nan,
            "within8_if_def_has_to": float((gap[has] <= 8).mean()) if has.any() else np.nan,
            "within8_if_def_no_to": float((gap[~has] <= 8).mean()) if (~has).any() else np.nan}


def close_late(sn):
    out = {}
    base = sn.filter((pl.col("q") == 4) & (pl.col("sd") >= -3) & (pl.col("sd") <= 0))
    for tl, lo, hi in (("last 2:00", 0, 120), ("5:00-2:01", 121, 300)):
        for rl, rng in (("FG range", pl.col("yl") <= 40), ("outside", pl.col("yl") > 40)):
            x = base.filter((pl.col("c") >= lo) & (pl.col("c") <= hi) & rng)
            gp = x.filter(pl.col("gap").is_not_null() & (pl.col("gap") >= 0) & (pl.col("gap") < 90))
            has = gp["too"].to_numpy() > 0
            out[f"{tl}, {rl}"] = {"n": x.height, "dropback": float(x["p"].mean()) if x.height else np.nan,
                                  "mean_gap": float(gp["gap"].mean()) if gp.height else np.nan,
                                  "off_to_used_if_has": float(gp["to_off_used"].to_numpy()[has].mean()) if has.any() else np.nan}
    return out


def rb3_blowout(R, Sx):
    k = USAGE_SITU_NAMES.index("blowout")
    return [float(X["carries"][k, RB3] / max(X["carries"][k].sum(), 1)) for X in (R, Sx)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(S.HOLDOUT_CFG[2025]))
    ap.add_argument("--per", type=int, default=20)
    ap.add_argument("--tag", default="dev")
    a = ap.parse_args(argv)
    P = Params(a.config)
    g = S.schedule(SEASONS, before=BEFORE)
    R, _ = S.game_inputs(g, P.c, BEFORE)
    r, _, _ = S.run_games(P, R, a.per, 31, snaps=True, usage=True)
    real, sim = real_frames(g), sim_frames(r)
    res = {"tag": a.tag, "config": a.config, "per": a.per, "games": g.height}
    for nm, (fin, m5, ot, sn, counts, kick) in (("real", real), ("sim", sim)):
        res[nm] = {"outcomes": outcomes(fin, m5, ot), "lead_timing": lead_timing(sn), "close_late": close_late(sn),
                   "counts": counts, "kick_4th_fg_range_2min": kick}
    su = U.sim_usage(r.usage)
    ru = U.real_usage(BEFORE, 3)
    res["real"]["rb3_blowout"], res["sim"]["rb3_blowout"] = rb3_blowout(ru, su)
    Rr, Ss = res["real"], res["sim"]
    print("final |margin|  " + "  ".join(f"{k:>5d}" for k in KEY))
    for nm in ("real", "sim"):
        print(f"  {nm:12s}  " + "  ".join(f"{res[nm]['outcomes']['dist'][k]:5.1%}" for k in KEY))
    for k_, lab in (("tied5_share", "tied at 5:00 (share)"), ("tied5_end3", "tied at 5:00 -> ends at 3"),
                    ("tied5_end7", "tied at 5:00 -> ends at 7"), ("close5_end3", "1-3 at 5:00 -> ends at 3"),
                    ("ot_rate", "overtime"), ("tie_rate", "ties")):
        print(f"{lab:28s} real {Rr['outcomes'][k_]:6.2%}  sim {Ss['outcomes'][k_]:6.2%}")
    print("\nleading offense up 1-8, Q4 last 2:00:")
    for k_ in ("n", "within8", "mean_gap", "def_has_to", "def_to_left_mean", "def_to_used_if_has", "within8_if_def_has_to",
               "within8_if_def_no_to"):
        print(f"  {k_:24s} real {Rr['lead_timing'][k_]:8.3f}  sim {Ss['lead_timing'][k_]:8.3f}")
    print("\noffense tied or down 1-3, Q4: dropback rate / mean gap to next snap / offense TO used (if it has one), real | sim")
    for cell in Rr["close_late"]:
        x, y = Rr["close_late"][cell], Ss["close_late"][cell]
        print(f"  {cell:22s} n {x['n']:5d}  {x['dropback']:5.1%} | {y['dropback']:5.1%}   {x['mean_gap']:5.1f} | {y['mean_gap']:5.1f} s"
              f"   {x['off_to_used_if_has']:5.1%} | {y['off_to_used_if_has']:5.1%}")
    print("\ncounts per team-game:")
    for k_ in Rr["counts"]:
        print(f"  {k_:22s} real {Rr['counts'][k_]:7.3f}  sim {Ss['counts'][k_]:7.3f}")
    print("4th-down kick rate in FG range, Q4 last 2:00:",
          {nm: (round(Rr['kick_4th_fg_range_2min'][nm][0], 3), round(Ss['kick_4th_fg_range_2min'][nm][0], 3)) for nm in LATE_STATES})
    print(f"RB3 share of carries in blowouts: real {Rr['rb3_blowout']:.1%}  sim {Ss['rb3_blowout']:.1%}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "a") as f:
        f.write(json.dumps(res, default=float) + "\n")


if __name__ == "__main__":
    sys.exit(main())
