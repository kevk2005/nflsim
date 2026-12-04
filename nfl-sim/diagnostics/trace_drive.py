"""Trace ONE simulated drive play by play, then the 10,000-sim win probability.

Shows what the simulator actually computes (option B): the drive-model outcome
probabilities, the borrowed historical drive, each play's copied type, the
completion redraw (cp + QB accuracy), the receiver / ball-carrier choice
probabilities, and the ratings loaded for the players involved.

  python diagnostics/trace_drive.py [game_id] [seed]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nflsim.pipeline import load_context, simulate_game  # noqa: E402
from nflsim.players import (KNEEL, NRB, NUB, PASS, PASS_NT, REC_BINS, RUN, RUSH_BINS, SACK, SCRAM,  # noqa: E402
                            AIR_BINS)
from nflsim.ratings import Ratings, catch_skill_shift, qb_accuracy_value, settings  # noqa: E402
from nflsim.simulator import matchup_from_features  # noqa: E402
from nflsim.team_model import OUTCOMES, STATES, dynamic_features, start_bucket  # noqa: E402

KIND = {PASS: "PASS (targeted)", PASS_NT: "PASS (no target: throwaway/spike)", SACK: "SACK", RUN: "RUN",
        SCRAM: "QB SCRAMBLE", KNEEL: "KNEEL"}


def sig(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return np.log(p / (1 - p))


def original_plays(uid, drives):
    d = drives.loc[drives["drive_uid"] == uid].iloc[0]
    p = pl.read_parquet(ROOT / "data" / "raw" / "pbp" / f"{int(d['season'])}.parquet").filter(
        (pl.col("game_id") == d["game_id"]) & (pl.col("fixed_drive") == d["fixed_drive"])
        & pl.col("play_type").is_in(["pass", "run", "qb_kneel", "qb_spike"])
        & (pl.col("two_point_attempt").fill_null(0) == 0)
    ).sort("play_id").select(["down", "ydstogo", "yardline_100", "posteam", "desc"]).to_pandas()
    return d, p


def main(gid="2026_13_MIA_DEN", seed=2026):
    ctx = load_context()
    names = pd.read_parquet(ROOT / "data" / "raw" / "players" / "players.parquet").set_index("gsis_id")["display_name"]
    nm = lambda i: names.get(i, i)  # noqa: E731
    R = Ratings(qb_accuracy=True, target_share=True, catch_skill=True)
    print(f"Game {gid}. Mode: independent (no book input), model fixes OFF, QB early exits OFF.")
    print("Ratings switched ON for this trace (all are OFF in config): qb_accuracy, target_share, catch_skill.\n")
    sg = simulate_game(ctx, gid, 10000, seed=0, mode="independent", qb_exits=False, ratings=R)
    sg0 = simulate_game(ctx, gid, 10000, seed=0, mode="independent", qb_exits=False, ratings=None)
    tm, row = sg.team_model, sg.feature_row
    mu = matchup_from_features(row, tm)
    rng = np.random.default_rng(seed)

    # ---- one drive: the opening possession -------------------------------------------------
    recv = int(rng.integers(0, 2))
    side_team = row["home_team"] if recv == 0 else row["away_team"]
    yl = tm.fieldpos.sample_kick(rng, 1)
    static = np.asarray(mu.home_static if recv == 0 else mu.away_static, float)
    X, st = dynamic_features(static[None, :], tm.static_cols, yl, np.array([1]), np.array([1800.0]), np.array([0.0]))
    P = tm.drive.predict_proba(X)[0]
    u0 = rng.random()
    out = int(min((P.cumsum() < u0).sum(), len(OUTCOMES) - 1))
    print(f"OPENING DRIVE: {side_team} receives (coin toss), ball at own {100 - int(yl[0])} "
          f"(kickoff draw), 1st half, 30:00, score 0-0, state '{STATES[int(st[0])]}'.")
    print("Drive-model inputs for this offense:", ", ".join(f"{c}={v:+.3f}" for c, v in zip(tm.static_cols, static)))
    print("Drive outcome probabilities (drive model):")
    print("   " + "  ".join(f"{o} {p:.1%}" for o, p in zip(OUTCOMES, P)))
    print(f"   uniform {u0:.3f} -> outcome: {OUTCOMES[out]}")
    pace, uid = tm.pace.sample(rng, np.array([out]), st, yl)
    uid = int(uid[0])
    cell = tm.pace.cells[(out, int(st[0]), int(start_bucket(yl)[0]))]
    share = tm.pace.arr[cell, 3] / np.maximum(tm.pace.arr[cell, 2], 1)
    d, orig = original_plays(uid, ctx.drives)
    print(f"Borrowed drive: #{uid} from {d['game_id']} ({d['posteam'] if 'posteam' in d else ''}), "
          f"picked at random from {len(cell)} real {OUTCOMES[out]} drives in this cell "
          f"(their dropback share averages {share.mean():.0%}; this one {pace[0, 3] / max(pace[0, 2], 1):.0%}).")
    print("NOTE: there is no per-play run/pass decision or probability in this sim. The sequence of play types,\n"
          "      sacks and base yards is copied from the borrowed drive; only completions (QB accuracy), who gets\n"
          "      the ball, and yards scaling to the simulated field position are decided here.\n")

    T = ctx.tmpl
    a, b = T.offsets[uid], T.offsets[uid + 1]
    kind, yards = T.kind[a:b].copy(), T.yards[a:b].copy()
    comp, intc, td = T.complete[a:b].copy(), T.intercept[a:b], T.td[a:b].copy()
    cp, air = T.cp[a:b], T.air[a:b]
    if out != 0:
        td[:] = 0
    tp, tp0 = sg.players.teams[recv], sg0.players.teams[recv]
    qb = tp.qb_id
    qb_r = qb_accuracy_value(qb, sg.gameday, side_team)
    shift = tp.qb_acc
    print(f"QB {nm(qb)}: qb_accuracy rating {100 * qb_r / settings()['qb_accuracy'].get('scale', 1):+.1f} pts "
          f"completion over expected (scaled {100 * qb_r:+.1f}) -> log-odds shift {shift:+.3f} on every targeted pass.")
    # completion redraw (same rule as players.redraw_completions), printed per play
    flips = {}
    for i in range(len(kind)):
        if kind[i] == PASS and intc[i] == 0 and td[i] == 0 and np.isfinite(cp[i]) and shift:
            p0, p1, uu = float(cp[i]), float(sig(logit(cp[i]) + shift)), rng.random()
            new = comp[i]
            if p1 > p0 and comp[i] == 0 and uu < (p1 - p0) / (1 - p0) and np.isfinite(air[i]):
                new = 1
                pool = T.yac_pool[int(np.digitize(air[i], AIR_BINS))]
                yards[i] = np.round(air[i] + pool[rng.integers(0, len(pool))])
            elif p1 < p0 and comp[i] == 1 and uu < (p0 - p1) / p0:
                new, yards[i] = 0, 0.0
            flips[i] = (p0, p1, uu, comp[i], new)
            comp[i] = new
    # rescale to the simulated field position
    Rr, S = float(yl[0]), float(yards.sum())
    f = Rr / S if (out == 0 and S > 0) else (max(Rr - 1, 0) / S if (S > Rr - 1 and S > 0) else 1.0)
    ys = np.round(yards * f)
    if out == 0 and td.any():
        ys[np.flatnonzero(td)[-1]] += Rr - ys.sum()
    print(f"Yard scaling: borrowed drive gained {S:.0f} yds from its own start; simulated start needs "
          f"{'exactly ' + str(int(Rr)) + ' (TD)' if out == 0 else 'at most ' + str(int(Rr - 1))} -> factor {f:.2f}.\n")

    share_e = tp.tgt_share * tp.p_active
    share_e = share_e / share_e.sum()
    car_e = tp.car_share * tp.p_active
    car_e = car_e / max(car_e.sum(), 1e-9)
    involved = set()
    ball, down, togo = Rr, 1, 10
    for i in range(len(kind)):
        o = orig.iloc[i] if i < len(orig) else None
        k = int(kind[i])
        line = f"{down}&{int(togo) if togo < ball else 'Goal'} at opp {int(ball)} | {KIND[k]}"
        print(line)
        if o is not None:
            print(f"   original play: {o['down']:.0f}&{o['ydstogo']:.0f} at opp {o['yardline_100']:.0f}: {str(o['desc'])[:120]}")
        if k == PASS:
            p0, p1, uu, c0, c1 = flips.get(i, (cp[i], cp[i], np.nan, comp[i], comp[i]))
            res = "COMPLETE" if comp[i] else ("INTERCEPTED" if intc[i] else "incomplete")
            print(f"   air yards {air[i]:.0f}; P(complete): cp {p0:.3f} -> with QB shift {p1:.3f}; "
                  f"borrowed result {'complete' if c0 else 'incomplete'}"
                  + (f", redraw uniform {uu:.3f} -> {'FLIPPED' if c1 != c0 else 'kept'}" if np.isfinite(uu) else
                     " (INT/TD plays are never redrawn)"))
            # receiver choice
            bn = int(np.digitize(ys[i], REC_BINS[1:-1]))
            c_ = float(np.clip(cp[i] if np.isfinite(cp[i]) else .65, 1e-3, 1 - 1e-3))
            pc = sig(logit(c_) + tp.catch_r)
            lik = np.where(comp[i] == 1, pc * tp.rec_bins[:, bn] * (tp.rec_td_ratio if td[i] else 1), 1 - pc)
            w = share_e * lik
            w = w / w.sum()
            pick = int(np.minimum((np.cumsum(w) < rng.random()).sum(), len(w) - 1))
            top = np.argsort(-w)[:4]
            print("   receiver P: " + ", ".join(f"{nm(tp.ids[j])} {w[j]:.0%}" for j in top) + f" -> {nm(tp.ids[pick])}")
            involved |= {pick}
            print(f"   result: {res}, {int(ys[i]) if comp[i] else 0} yds" + (" TOUCHDOWN" if td[i] else ""))
            gain = ys[i] if comp[i] else 0
        elif k == RUN:
            bn = int(np.digitize(ys[i], RUSH_BINS[1:-1]))
            w = car_e * tp.rush_bins[:, bn] * (tp.rush_td_ratio if td[i] else 1)
            w = w / w.sum()
            pick = int(np.minimum((np.cumsum(w) < rng.random()).sum(), len(w) - 1))
            top = np.argsort(-w)[:3]
            print("   ball carrier P: " + ", ".join(f"{nm(tp.ids[j])} {w[j]:.0%}" for j in top) + f" -> {nm(tp.ids[pick])}")
            print(f"   result: {int(ys[i])} yds (copied, scaled)" + (" TOUCHDOWN" if td[i] else ""))
            gain = ys[i]
        else:
            print(f"   {nm(qb)}: {int(ys[i])} yds (copied, scaled)" + (" TOUCHDOWN" if td[i] else ""))
            gain = ys[i]
        ball -= gain
        if gain >= togo:
            down, togo = 1, min(10, ball)
        else:
            down, togo = down + 1, togo - gain
    print(f"\nDrive result: {OUTCOMES[out]} (set by the drive model before any play was chosen).")

    # ---- ratings loaded for the players involved -------------------------------------------
    print("\nRatings loaded (this trace) vs the current model's numbers:")
    rows = []
    for j in sorted(involved | {int(np.argmax(share_e))}):
        pid = tp.ids[j]
        rows.append({"player": nm(pid), "pos": tp.position[j],
                     "target_share_rating": round(float(tp.tgt_share[j]), 3),
                     "target_share_current_formula": round(float(tp0.tgt_share[j]), 3),
                     "catch_skill_pts": round(100 * catch_skill_shift(pid, sg.gameday, tp.position[j])
                                              * .6626 * .3374 / settings()["catch_skill"].get("scale", 1), 1),
                     "catch_rate_current": round(float(tp0.catch[j]), 3), "P_active": round(float(tp.p_active[j]), 2)})
    print(pd.DataFrame(rows).to_string(index=False))

    # ---- 10,000 sims -----------------------------------------------------------------------------
    from nflsim.odds_feed import latest_consensus, load_schedule
    sch = load_schedule()
    ko = sch.loc[sch["game_id"] == gid, "kickoff_utc"].iloc[0]
    cons = latest_consensus(gid, ko)
    hw, hw0 = sg.sim.home_win_prob(), sg0.sim.home_win_prob()
    g = ctx.games.set_index("game_id").loc[gid]
    ml_h, ml_a = g["mkt_home_moneyline"], g["mkt_away_moneyline"]
    imp = lambda m: 100 / (m + 100) if m > 0 else -m / (-m + 100)  # noqa: E731
    nv = imp(ml_h) / (imp(ml_h) + imp(ml_a))
    print(f"\n10,000 simulations ({row['away_team']} @ {row['home_team']}):")
    print(f"   model P({row['home_team']} win): {hw:.1%}  (ratings OFF: {hw0:.1%}; option B ratings don't change scores)")
    print(f"   model mean margin {sg.sim.margin.mean():+.1f}, mean total {sg.sim.total.mean():.1f}")
    if cons:
        print(f"   market (odds feed, {cons['n_books']} books, pulled {cons['pulled_at']}): "
              f"no-vig P({row['home_team']} win) {cons['p_home_ml']:.1%}, spread {row['home_team']} "
              f"{cons['home_spread']:+.1f}, total {cons['total']:.1f}")
    print(f"   market (nflverse schedule moneyline {ml_h:+.0f}/{ml_a:+.0f}): no-vig {nv:.1%}")


if __name__ == "__main__":
    main(*(sys.argv[1:2] or ["2026_13_MIA_DEN"]), *(int(x) for x in sys.argv[2:3]))
