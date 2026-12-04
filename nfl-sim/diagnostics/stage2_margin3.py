"""Key-number margins (3, 6, 7, 10, 14) and how games end: real vs sim on 2022-2024 games.

    python diagnostics/stage2_margin3.py [--config config/holdout/pbp_engine_2025.toml] [--per 30]

Uses the 2025 holdout config (Stage 1 fit 2022-24) and the dev games only (no 2025-26 holdout). Writes
diagnostics/out/stage2_margin3.json and prints:
  1. final-margin distribution at the key numbers
  2. where 3-point finishes come from: the margin with 5:00 left in Q4 (state) x final margin
  3. the last score: final margin minus the margin at the last run/pass snap (FG after the last snap = +-3)
  4. late-game decisions: trailing by 1-3 or tied, Q4 last 2:00, 4th down in field-goal range (kick vs go),
     (sim side from the engine's diag["fourth_late"] counter)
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
from nflsim.pbp_engine.engine import SNAP_COLS, Params

SEASONS = [2022, 2023, 2024]
BEFORE = dt.date(2025, 3, 1)
KEY = [0, 1, 2, 3, 4, 6, 7, 8, 10, 14, 17, 21]
STATES = ["tied", "1-3", "4-8", "9-16", "17+"]
LATE_STATES = ["down 1-3", "tied", "down 4-8", "up 1-3"]   # must match engine diag["fourth_late"] rows


def state_of(m):
    a = np.abs(m)
    return np.digitize(a, [1, 4, 9, 17])


def real_frames(g: pl.DataFrame):
    d = D.load_pbp(BEFORE, seasons=SEASONS).filter(pl.col("game_id").is_in(g["game_id"].to_list()))
    d = d.sort(["game_id", "play_id"]).with_columns(
        hm=(pl.col("total_home_score") - pl.col("total_away_score")).cast(pl.Float64))
    # margin (home) at the first play with <= 5:00 left in Q4
    at5 = (d.filter((pl.col("qtr") == 4) & (pl.col("clock") <= 300)).group_by("game_id").agg(pl.col("hm").first().alias("m5")))
    # margin at the last run/pass snap of the game (before that play's result)
    snaps = d.filter(pl.col("kind").is_in(["pass", "run"]) & pl.col("down").is_not_null())
    last = snaps.group_by("game_id").agg(pl.col("hm").last().alias("mlast"))
    j = g.select("game_id", "home_score", "away_score", "overtime").join(at5, on="game_id", how="left").join(last, on="game_id", how="left")
    fin = (j["home_score"] - j["away_score"]).to_numpy().astype(float)
    return d, fin, j["m5"].to_numpy(), j["mlast"].to_numpy(), j["overtime"].to_numpy().astype(bool)


def sim_frames(r, n):
    c = {k: j for j, k in enumerate(SNAP_COLS)}
    sn = r.snaps
    sim = sn[:, c["sim"]].astype(int)
    # home margin at a snap: sd is from the offense's view; pos 0 = home
    hm = np.where(sn[:, c["pos"]] == 0, sn[:, c["sd"]], -sn[:, c["sd"]])
    order = np.lexsort((-sn[:, c["clock"]], sn[:, c["qtr"]], sim))
    sim, hm, q, clk = sim[order], hm[order], sn[order, c["qtr"]], sn[order, c["clock"]]
    m5 = np.full(n, np.nan)
    sel = (q == 4) & (clk <= 300)
    first = np.unique(sim[sel], return_index=True)
    m5[first[0]] = hm[sel][first[1]]
    rev = np.unique(sim[::-1], return_index=True)
    mlast = np.full(n, np.nan)
    mlast[rev[0]] = hm[::-1][rev[1]]
    fin = r.margin.astype(float)
    return fin, m5, mlast, r.ot.astype(bool)


def dist(fin):
    a = np.abs(fin)
    return {k: float((a == k).mean()) for k in KEY}


def by_state(fin, m5):
    out = {}
    ok = np.isfinite(m5)
    st = state_of(m5[ok])
    a = np.abs(fin[ok])
    for s_, nm in enumerate(STATES):
        m = st == s_
        out[nm] = {"share": float(m.mean()), "final3": float((a[m] == 3).mean()) if m.any() else np.nan,
                   "final7": float((a[m] == 7).mean()) if m.any() else np.nan,
                   "contrib3": float(((a == 3) & m).mean())}
    return out


def last_score(fin, mlast, ot):
    ok = np.isfinite(mlast)
    ch = np.abs(fin[ok] - mlast[ok])
    a = np.abs(fin[ok])
    return {"final3_after_FG_at_end": float(((a == 3) & (ch == 3)).mean()),
            "final3_other": float(((a == 3) & (ch != 3)).mean()),
            "final3_in_OT": float(((np.abs(fin) == 3) & ot).mean()),
            "ot_rate": float(ot.mean()), "ot_ending_3": float((np.abs(fin[ot]) == 3).mean()) if ot.any() else np.nan}


def real_decisions(d: pl.DataFrame) -> dict:
    """4th down in field-goal range (ball inside the opp 40), Q4 last 2:00, offense down 1-3 or tied."""
    f4 = d.filter((pl.col("qtr") == 4) & (pl.col("clock") <= 120) & (pl.col("down") == 4) & (pl.col("yl") <= 40)
                  & pl.col("kind").is_in(["pass", "run", "np_pass", "np_run", "fg", "np_fg", "punt", "np_punt"]))
    out = {}
    for nm, lo, hi in zip(LATE_STATES, (-3, 0, -8, 1), (-1, 0, -4, 3)):
        x = f4.filter((pl.col("sd") >= lo) & (pl.col("sd") <= hi))
        k = x["kind"].to_numpy()
        out[nm] = {"n": int(len(k)), "kick": float(np.isin(k, ["fg", "np_fg"]).mean()) if len(k) else np.nan}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(S.HOLDOUT_CFG[2025]))
    ap.add_argument("--per", type=int, default=30)
    a = ap.parse_args(argv)
    P = Params(a.config)
    g = S.schedule(SEASONS, before=BEFORE)
    R, _ = S.game_inputs(g, P.c, BEFORE)
    r, gidx, _ = S.run_games(P, R, a.per, 31, snaps=True)
    d, rf, r5, rl, rot = real_frames(g)
    sf, s5, sl, sot = sim_frames(r, len(r.margin))
    res = {"games": g.height, "per": a.per,
           "dist": {"real": dist(rf), "sim": dist(sf)},
           "by_state": {"real": by_state(rf, r5), "sim": by_state(sf, s5)},
           "last": {"real": last_score(rf, rl, rot), "sim": last_score(sf, sl, sot)},
           "real_4th_fg_range_q4_2min": real_decisions(d),
           "sim_4th_fg_range_q4_2min": {nm: {"n": int(r.diag["fourth_late"][k].sum()),
                                             "kick": float(r.diag["fourth_late"][k, 2] / max(r.diag["fourth_late"][k].sum(), 1)),
                                             "go": float(r.diag["fourth_late"][k, 0] / max(r.diag["fourth_late"][k].sum(), 1))}
                                        for k, nm in enumerate(LATE_STATES)}}
    print("final |margin|   real    sim")
    for k in KEY:
        print(f"  {k:3d}         {res['dist']['real'][k]:6.1%} {res['dist']['sim'][k]:6.1%}")
    print("\nstate with 5:00 left in Q4: share real/sim, then P(final 3) real/sim, P(final 7), contribution to all 3s")
    for nm in STATES:
        x, y = res["by_state"]["real"][nm], res["by_state"]["sim"][nm]
        print(f"  {nm:5s} share {x['share']:5.1%}/{y['share']:5.1%}  P(3) {x['final3']:5.1%}/{y['final3']:5.1%}  "
              f"P(7) {x['final7']:5.1%}/{y['final7']:5.1%}  contrib {x['contrib3']:5.2%}/{y['contrib3']:5.2%}")
    print("\nlast score:", json.dumps(res["last"], indent=1))
    print("\n4th down in FG range, Q4 last 2:00: kick rate real (n) / sim (n)")
    for nm in LATE_STATES:
        x, y = res["real_4th_fg_range_q4_2min"][nm], res["sim_4th_fg_range_q4_2min"][nm]
        print(f"  {nm:9s} {x['kick']:5.1%} ({x['n']}) / {y['kick']:5.1%} ({y['n']})")
    out = D.ROOT / "diagnostics" / "out" / "stage2_margin3.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    sys.exit(main())
