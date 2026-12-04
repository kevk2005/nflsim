"""Out-of-sample test for cells fitted outside the generic helpers: QB exit hazards, end-of-half kick choice,
shot results. Fit on 2023-24, score on 2025; fine cells vs pooled."""
import datetime as dt
import numpy as np
import polars as pl
from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.exits import fit_qb_exits
from nflsim.pbp_engine.situational import _real_endgame

d = D.load_pbp(dt.date(2026, 12, 3), seasons=[2023, 2024, 2025])
part = D.load_participation([2023, 2024, 2025])
roles = pl.read_parquet(D.PROCESSED / "roles.parquet").filter(pl.col("game_id").is_in(d["game_id"].unique().to_list()))
a, b = d.filter(pl.col("season") < 2025), d.filter(pl.col("season") == 2025)
XA = fit_qb_exits(a.join(part, on=["game_id", "play_id"], how="left"), roles)
XB = fit_qb_exits(b.join(part, on=["game_id", "play_id"], how="left"), roles)


def pois(rate, k, n):
    lam = np.clip(rate * n, 1e-9, None)
    return -(k * np.log(lam) - lam).sum()


rows = []
for cause, ex, ex_n in (("rest", "exits", "snaps"), ("bench", "exits", "snaps"), ("injury", "exits", "plays")):
    ka, na = np.asarray(XA[cause][ex], float).ravel(), np.asarray(XA[cause][ex_n], float).ravel()
    kb, nb = np.asarray(XB[cause][ex], float).ravel(), np.asarray(XB[cause][ex_n], float).ravel()
    key = "hazard_per_snap" if cause != "injury" else "hazard_per_play"
    fine = np.asarray(XA[cause][key], float).ravel()
    pooled = np.full_like(fine, ka.sum() / na.sum())
    rows.append({"table": f"QB exit: {cause}", "cells": len(fine), "events_train": int(ka.sum()),
                 "events_2025": int(kb.sum()), "fine_2025": pois(fine, kb, nb), "pooled_2025": pois(pooled, kb, nb),
                 "fine_train": pois(fine, ka, na), "pooled_train": pois(pooled, ka, na)})
EA, EB = _real_endgame(a), _real_endgame(b)


def mll(p, cnt):
    return -(cnt * np.log(np.clip(p, 1e-9, 1))).sum()


ta, tb = EA["late_kick"], EB["late_kick"]
pool_to = ta.sum(1, keepdims=True)
prior = pool_to / pool_to.sum(2, keepdims=True)
fine = (ta + 10 * prior) / (ta.sum(2, keepdims=True) + 10)
pooled = np.broadcast_to(prior, ta.shape)
rows.append({"table": "end-of-half kick/spike/play", "cells": 8, "events_train": int(ta.sum()), "events_2025": int(tb.sum()),
             "fine_2025": mll(fine, tb), "pooled_2025": mll(pooled, tb), "fine_train": mll(fine, ta), "pooled_train": mll(pooled, ta)})
sa, sb = EA["shot"], EB["shot"]   # [state][in range][n, comp, ...]
pf = sa[..., 1] / np.maximum(sa[..., 0], 1)
pp = np.broadcast_to(sa[..., 1].sum(1, keepdims=True) / sa[..., 0].sum(1, keepdims=True), pf.shape)


def bll(p, k, n):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(k * np.log(p) + (n - k) * np.log(1 - p)).sum()


rows.append({"table": "shot completion by field-goal range", "cells": 4, "events_train": int(sa[..., 0].sum()),
             "events_2025": int(sb[..., 0].sum()), "fine_2025": bll(pf, sb[..., 1], sb[..., 0]),
             "pooled_2025": bll(pp, sb[..., 1], sb[..., 0]), "fine_train": bll(pf, sa[..., 1], sa[..., 0]),
             "pooled_train": bll(pp, sa[..., 1], sa[..., 0])})
df = pl.DataFrame(rows).with_columns(gain_2025=pl.col("fine_2025") - pl.col("pooled_2025"),
                                     gain_train=pl.col("fine_train") - pl.col("pooled_train"))
df.write_parquet("custom_eval.parquet")
pl.Config.set_tbl_width_chars(250)
print(df)
print("2025 exits by cause", XB["n_by_cause"], "rest cells 2025", XB["rest"]["exits"])
