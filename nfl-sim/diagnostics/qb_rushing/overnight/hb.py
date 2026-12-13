"""Overnight harness: site drive model walk-forward, independent Mode, 1000 sims, QB exits off.
    python hb.py <root_out> <worker k> <n workers> <job>[,<job>...]
job = name:variant:pass:seasons   variant base|R1b|R2b|R1 ; pass none|P1|P2 ; seasons 2223|2426
Each job writes <root_out>/<name>/rows_<k>.parquet and sims_<k>.npz (arrays per game|team|slot|stat).
Slots: QB1 = expected starter; RB1, RB2, WR1, WR2, WR3, TE1 by pregame depth rank."""
import inspect
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from nflsim import players as PL
from nflsim import pipeline as PP
from nflsim.simulator import PASS_SHOCK_SD
from nflsim.team_model import fit_team_model

src = inspect.getsource(PL.simulate_players)
old = '            addq("rush_att", qr)\n'
assert old in src
src = src.replace(old, old + '            addq("scr_att", sk == SCRAM)\n            addq("scr_yds", sk == SCRAM, sy)\n'
                  '            addq("kn_att", sk == KNEEL)\n            addq("kn_yds", sk == KNEEL, sy)\n')
PL.STATS = list(PL.STATS) + ["scr_att", "scr_yds", "kn_att", "kn_yds"]
exec(compile(src, PL.__file__, "exec"), PL.__dict__)
PP.simulate_players = PL.simulate_players

QB_ST = ["pass_att", "completions", "pass_yards", "pass_td", "rush_att", "rush_yards", "scr_att", "scr_yds", "kn_att", "kn_yds"]
SK_ST = ["rush_att", "rush_yards", "targets", "receptions", "rec_yards"]
SLOTS = {"RB": 2, "WR": 3, "TE": 1}


def weeks_of(g, seasons):
    if seasons == "2223":
        m = g["season"].isin([2022, 2023])
    else:
        m = g["season"].isin([2024, 2025]) | ((g["season"] == 2026) & (g["week"] <= 13))
    g = g[m & g["label_home_score"].notna()]
    return g, sorted(g.groupby(["season", "week"]).groups)


def main():
    root, k, n_w = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    jobs = [j.split(":") for j in sys.argv[4].split(",")]
    ctx = PP.load_context()
    tasks = []
    for name, var, ps, seas in jobs:
        g, wks = weeks_of(ctx.games, seas)
        tasks += [(name, var, ps, g, s, w) for (s, w) in wks]
    tasks = tasks[k::n_w]
    out = {}
    t0 = time.time()
    tm_cache = {}
    for i, (name, var, ps, g, s, w) in enumerate(tasks):
        wk = g[(g["season"] == s) & (g["week"] == w)].sort_values("game_id")
        cutoff = wk["gameday"].min()
        if cutoff not in tm_cache:
            tm_cache.clear()
            tm_cache[cutoff] = fit_team_model(cutoff, ctx.drives, ctx.pat, ctx.gf)
        tm = tm_cache[cutoff]
        rows, arrs = out.setdefault(name, ([], {}))
        for gm in wk.itertuples():
            try:
                sg = PP.simulate_game(ctx, gm.game_id, 1000, seed=0, cutoff=cutoff, team_model=tm, mode="independent",
                                      qb_exits=False, pass_shock=PASS_SHOCK_SD if ps == "P1" else 0.0,
                                      qb_rush=None if var == "base" else var, pass_tilt=ps == "P2")
            except Exception as e:  # noqa: BLE001
                print("FAIL", name, gm.game_id, type(e).__name__, e, flush=True)
                continue
            for side, tp in sg.players.teams.items():
                st = sg.players.stats[side]
                picks = []
                if tp.qb_idx >= 0:
                    picks.append(("QB1", tp.qb_idx, QB_ST))
                for pos, cap in SLOTS.items():
                    idx = sorted([j for j, (p_, r_) in enumerate(zip(tp.position, tp.rank)) if p_ == pos],
                                 key=lambda j: tp.rank[j])[:cap]
                    for n_, j in enumerate(idx, 1):
                        picks.append((f"{pos}{n_}", j, SK_ST))
                for slot, j, stl in picks:
                    key = f"{gm.game_id}|{tp.team}|{slot}"
                    for c in stl:
                        arrs[f"{key}|{c}"] = st[c][:, j].astype(np.int16)
                    rows.append({"game_id": gm.game_id, "season": s, "week": w, "team": tp.team, "slot": slot,
                                 "player_id": tp.ids[j], "scr_mult": float(getattr(tp, "scr_mult", 1.0))})
        print(f"worker {k}: {name} {s} wk {w} done ({i + 1}/{len(tasks)}), {time.time() - t0:.0f}s", flush=True)
    for name, (rows, arrs) in out.items():
        d = root / name
        d.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_parquet(d / f"rows_{k}.parquet", index=False)
        np.savez_compressed(d / f"sims_{k}.npz", **arrs)
    print(f"worker {k} DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
