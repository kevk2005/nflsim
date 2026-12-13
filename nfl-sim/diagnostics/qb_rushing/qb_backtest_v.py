"""QB rushing diagnosis (report only): the site model (nflsim.pipeline, site-atd-lowrel 441f950) walk-forward on
2024-25 + 2026 weeks 1-13, both site Modes, qb_exits off (the site's setting), pass_shock 0. Per game and team,
the expected starting QB's simulated stats per sim, with QB rush attempts split into scrambles / kneels /
designed runs (players.simulate_players patched in memory only).

    python qb_backtest.py <out_dir> <worker k> <n workers> [n_sims]
"""
import inspect
import sys
import time

import numpy as np
import pandas as pd

from nflsim import players as PL
from nflsim import pipeline as PP
from nflsim.team_model import fit_team_model

# ---- patch: count scrambles / kneels separately (diagnostic only, in memory) ----
src = inspect.getsource(PL.simulate_players)
old = '            addq("rush_att", qr)\n'
assert old in src
src = src.replace(old, old + '            addq("scr_att", sk == SCRAM)\n            addq("scr_yds", sk == SCRAM, sy)\n'
                  '            addq("kn_att", sk == KNEEL)\n            addq("kn_yds", sk == KNEEL, sy)\n')
PL.STATS = list(PL.STATS) + ["scr_att", "scr_yds", "kn_att", "kn_yds"]
exec(compile(src, PL.__file__, "exec"), PL.__dict__)
PP.simulate_players = PL.simulate_players

KEEP = ["rush_att", "rush_yards", "scr_att", "scr_yds", "kn_att", "kn_yds", "pass_att", "completions", "pass_yards"]


def main():
    out, k, n_w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    n_sims = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
    variant = None if len(sys.argv) < 6 or sys.argv[5] == "base" else sys.argv[5]
    modes = sys.argv[6].split(",") if len(sys.argv) > 6 else ["independent", "market_anchored"]
    ctx = PP.load_context()
    g = ctx.games
    g = g[(g["season"].isin([2024, 2025]) | ((g["season"] == 2026) & (g["week"] <= 13)))
          & g["label_home_score"].notna()].sort_values(["season", "week", "game_id"])
    weeks = [w for i, w in enumerate(g.groupby(["season", "week"], sort=True).groups) if i % n_w == k]
    rows, arrs = [], {}
    t0 = time.time()
    for (s, w) in weeks:
        wk = g[(g["season"] == s) & (g["week"] == w)]
        cutoff = wk["gameday"].min()
        tm = fit_team_model(cutoff, ctx.drives, ctx.pat, ctx.gf)
        for gm in wk.itertuples():
            for mode in modes:
                try:
                    sg = PP.simulate_game(ctx, gm.game_id, n_sims, seed=0, cutoff=cutoff, team_model=tm, mode=mode,
                                          qb_exits=False, pass_shock=0.0, qb_rush=variant)
                except Exception as e:  # noqa: BLE001
                    print("FAIL", gm.game_id, mode, type(e).__name__, e, flush=True)
                    continue
                for side, tp in sg.players.teams.items():
                    q = tp.qb_idx
                    if q < 0:
                        continue
                    st = sg.players.stats[side]
                    key = f"{gm.game_id}|{tp.team}|{mode}"
                    for c in KEEP:
                        arrs[f"{key}|{c}"] = st[c][:, q].astype(np.int16)
                    rows.append({"game_id": gm.game_id, "season": s, "week": w, "team": tp.team, "qb_id": tp.qb_id,
                                 "mode": mode, "scr_mult": float(getattr(tp, "scr_mult", 1.0)), "qb_car_share": float(tp.car_share[q]),
                                 "fell_back": bool((sg.anchor or {}).get("fell_back", False))})
        print(f"worker {k}: {s} wk {w} done, {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_parquet(f"{out}/rows_{k}.parquet", index=False)
    np.savez_compressed(f"{out}/sims_{k}.npz", **arrs)
    print(f"worker {k} DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
