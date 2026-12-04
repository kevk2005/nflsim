"""Stage 2 step 5: tune the season recency weight for the runoff (time between snaps) tables.
Train on 3 seasons with weights r ** (seasons before the latest), score the next season's cell means.
Run from nfl-sim/: python diagnostics/stage2_recency.py"""
import datetime as dt, tomllib, numpy as np, polars as pl
from nflsim.pbp_engine import data as D, team_tendencies as TN
cfg = tomllib.load(open("config/pbp_engine.toml", "rb"))
data = {}
for s in range(2018, 2027):
    d = D.load_pbp(dt.date(2026, 12, 3), seasons=[s])
    f, keys, ro = TN.pace_frame(d, cfg)
    cell = keys[:, 0] * 100 + keys[:, 1] * 10 + keys[:, 2]
    snaps = d.filter(pl.col("kind").is_in(["pass", "run"]) & pl.col("down").is_not_null()).height / d["game_id"].n_unique()
    data[s] = (cell, ro, snaps)
def pred_cells(train, r):
    last = max(train)
    acc = {}
    for s in train:
        w = r ** (last - s)
        cell, ro, _ = data[s]
        for c in np.unique(cell):
            m = cell == c
            a = acc.setdefault(c, [0.0, 0.0]); a[0] += w * ro[m].sum(); a[1] += w * m.sum()
    return {c: a[0] / a[1] for c, a in acc.items()}
print("loss = mean squared error of next season's cell means (weighted by snaps); lower is better")
for name, folds in (("tuning (test 2021-24)", [2021, 2022, 2023, 2024]), ("holdout (test 2025, 2026)", [2025, 2026])):
    for r in (1.0, 0.8, 0.6, 0.4, 0.2, 0.0):
        tot = 0; n = 0; bias = []
        for t in folds:
            pc = pred_cells([t - 3, t - 2, t - 1], r if r > 0 else 1e-9)
            cell, ro, _ = data[t]
            for c in np.unique(cell):
                m = cell == c
                if c in pc:
                    tot += m.sum() * (ro[m].mean() - pc[c]) ** 2; n += m.sum()
            bias.append(np.mean([ro[cell == c].mean() - pc[c] for c in np.unique(cell) if c in pc and (cell == c).sum() > 200]))
        print(f"{name:26s} r={r:.1f} loss {tot / n:.4f}  mean cell bias by fold {np.round(bias, 2)}")
print("plays per team-game by season:", {s: round(v[2] / 2, 1) for s, v in data.items()})
