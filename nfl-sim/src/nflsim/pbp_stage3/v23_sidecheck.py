"""Report-only check (user 2026-12-06): receiving props weeks 1-7, model side win rates vs base rates; results in
docs/v23_catch_rate_plan.md. python -m nflsim.pbp_stage3.v23_sidecheck"""
import numpy as np, contextlib, io
from nflsim.pbp_stage3 import blind_eval as BE
sets = {"v1": BE.BT_V1["v1"], "v2.1": BE.BT["v2.1"], **BE.BT_V23}
for lab, lk in sets.items():
    BE.LOCK, BE.SUFFIX = lk, "_v2"
    with contextlib.redirect_stdout(io.StringIO()):
        BE.props_report()
    R = BE.LAST["R"]
    for mkt in ("receiving_yards", "receptions"):
        x = R[R.market == mkt]
        y = x.y.values.astype(float); pm = x.p_market.values; pmod = x.p_model.values
        base_o = y.mean(); n = len(y)
        over = pmod > pm
        no, nu = over.sum(), (~over).sum()
        won_o, won_u = y[over].mean(), 1 - y[~over].mean()
        mk_o, mk_u = pm[over].mean(), 1 - pm[~over].mean()
        tot = (y[over].sum() + (1 - y[~over]).sum()) / n
        exp_base = (no * base_o + nu * (1 - base_o)) / n           # same mix of sides, picked at random
        exp_mkt = (pm[over].sum() + (1 - pm[~over]).sum()) / n      # what the market priced for those picks
        se = np.sqrt(tot * (1 - tot) / n)
        print(f"{lab:16s} {mkt:15s} n {n} | base over {base_o:.1%} under {1-base_o:.1%} | mkt mean P(over) {pm.mean():.1%} | "
              f"over picks {no} won {won_o:.1%} (mkt {mk_o:.1%}) | under picks {nu} won {won_u:.1%} (mkt {mk_u:.1%}) | "
              f"all picks won {tot:.1%} vs random-same-mix {exp_base:.1%} vs market-implied {exp_mkt:.1%}, SE {se:.1%}")
