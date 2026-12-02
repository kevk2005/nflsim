"""Milestone 5 item 2 (player layer): keep test for `player_avail`.

For every player on the final injury report (Questionable or Doubtful) who is
on his team's pregame roster in the player layer, 2021+: the player layer's
P(active) without the cap (recent activity shrunk to the role rate) vs with the
cap at his estimated P(plays) (availability.py, earlier seasons only), scored
against whether he actually played (snap counts, availability.label_played).

Keep rule (SPEC.md): keep if Brier and log loss both improve.
Usage (from nfl-sim/):  python scripts/m5_player_avail.py [start_season]
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np
import pandas as pd

from nflsim.features import PROCESSED, read_processed
from nflsim.pipeline import load_context
from nflsim.players import fit_team_players


def main(argv=None):
    argv = argv or sys.argv[1:]
    start = int(argv[0]) if argv else 2021
    ctx = load_context()
    av = read_processed("availability")
    av = av[(av["season"] >= start) & av["status"].isin(["Questionable", "Doubtful"])
            & av["played"].notna()]
    want = set(zip(av["game_id"], av["gsis_id"]))
    lab = dict(zip(zip(av["game_id"], av["gsis_id"]), av["played"]))
    meta = av.set_index(["game_id", "gsis_id"])[["status", "practice", "position"]]
    games = ctx.games[ctx.games["game_id"].isin(av["game_id"].unique())]
    gf = ctx.gf.set_index("game_id")
    rows, t0 = [], time.time()
    for (season, week), wk in games.groupby(["season", "week"], sort=True):
        cutoff = wk["gameday"].min()
        pri = ctx.priors(cutoff, season)
        for g in wk.itertuples():
            r = gf.loc[g.game_id]
            for side in ("home", "away"):
                t = r[f"{side}_team"]
                qb2 = r.get(f"{side}_qb2_id")
                args = (g.game_id, t, r[f"{side}_qb_id"], ctx.player_games, ctx.roles, pri, cutoff,
                        int(season))
                kw = dict(hist_by_player=ctx.hist_by_player,
                          qb2_id=qb2 if isinstance(qb2, str) else None)
                a = fit_team_players(*args, **kw)
                b = fit_team_players(*args, p_play=ctx.p_play, **kw)
                for i, pid in enumerate(a.ids):
                    if (g.game_id, pid) in want and pid != a.qb_id:
                        rows.append({"game_id": g.game_id, "season": season, "player_id": pid,
                                     "p_base": a.p_active[i], "p_cap": b.p_active[i],
                                     "y": lab[(g.game_id, pid)],
                                     **meta.loc[(g.game_id, pid)].to_dict()})
        print(f"{season} wk{week:>2} rows={len(rows)} {time.time() - t0:.0f}s", flush=True)
    d = pd.DataFrame(rows)
    eps = 1e-4

    def score(x, col):
        p = x[col].clip(eps, 1 - eps)
        return {"brier": float(((p - x["y"]) ** 2).mean()),
                "log_loss": float(-(x["y"] * np.log(p) + (1 - x["y"]) * np.log(1 - p)).mean()),
                "mean_p": float(x[col].mean())}

    rng = np.random.default_rng(0)
    gids = d["game_id"].unique()
    boot = []
    by_g = {k: v.index.to_numpy() for k, v in d.groupby("game_id")}
    for _ in range(1000):
        idx = np.concatenate([by_g[k] for k in rng.choice(gids, len(gids))])
        x = d.loc[idx]
        boot.append(((x["p_cap"] - x["y"]) ** 2).mean() - ((x["p_base"] - x["y"]) ** 2).mean())
    res = {"n": int(len(d)), "games": int(len(gids)), "actual_rate": float(d["y"].mean()),
           "baseline": score(d, "p_base"), "capped": score(d, "p_cap"),
           "brier_delta_ci95": [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))],
           "by_status": {s: {"n": int(len(x)), "actual": float(x["y"].mean()),
                             "baseline": score(x, "p_base"), "capped": score(x, "p_cap")}
                         for s, x in d.groupby("status")}}
    res["KEEP"] = bool(res["capped"]["brier"] < res["baseline"]["brier"]
                       and res["capped"]["log_loss"] < res["baseline"]["log_loss"])
    (PROCESSED / "m5").mkdir(exist_ok=True)
    (PROCESSED / "m5" / "player_avail.json").write_text(json.dumps(res, indent=2))
    d.to_parquet(PROCESSED / "m5" / "player_avail_rows.parquet", index=False)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
