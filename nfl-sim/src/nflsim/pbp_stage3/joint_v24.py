"""Phase B joint fix (docs/joint_completion_yac_plan.md; judged under props rule v2.4). Report only, nothing adopted.

Run with NFLSIM_WF_SEASON=<s> (split s, F = s-3 .. s-1). Every fit reads the split's F screens
(diagnostics/stage3/wf/<s>/fit/screen, control + QB-change games of F) and writes [joint_v24] of the split's Stage 3
config; nothing from season s or later enters a value.

    python -m nflsim.pbp_stage3.joint_v24 step0                 # completion / YPC diagnosis, in sample (F) vs forward (s)
    python -m nflsim.pbp_stage3.joint_v24 fit-b j1|j2 <variant> # completion intercepts from an F run (adds to current)
    python -m nflsim.pbp_stage3.joint_v24 fit-yac j1|j2 <variant>  # slot YAC shift from an F run with the shift off
    python -m nflsim.pbp_stage3.joint_v24 check j1|j2 <variant> # catch rate / yards per reception gaps; exit 2 = refit
    python -m nflsim.pbp_stage3.joint_v24 adjust j1|j2 <variant>   # the one extra round, from the check run

J1 = slot-group completion intercepts b_WR / b_TE / b_RB (engine3 usage["cr"]["b"], the C1 form) + YAC refit.
J2 = J1 with the fit seasons' plays weighted 1 / 2 / 4 (oldest to newest) in both fits.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import walkforward as W

BASE = "plain_av_dir_pm_gs4_cu12_tf"
GROUPS = {"WR": ["WR1", "WR2", "WR3"], "TE": ["TE1"], "RB": ["RB1", "RB2"]}        # catch-rate groups (C1)
YAC_GROUPS = {0: ["WR1"], 1: ["WR2"], 2: ["WR3"], 3: ["TE1"], 5: ["RB1", "RB2"]}  # as ypt_fit (TE2+ not calibrated)
TOL_CR, TOL_YPR = 0.005, 0.05
SEASON = W.SEASON
F = list(W.prior(SEASON)) if SEASON else []
WEIGHTS = {"j1": {s: 1.0 for s in F}, "j2": {s: w for s, w in zip(F, (1.0, 2.0, 4.0))}}
FIT = W.OUT_DIR / str(SEASON) / "fit" / "screen" if SEASON else None
TEST = W.OUT_DIR / str(SEASON) / "screen" if SEASON else None
STATE = W.OUT_DIR / str(SEASON) / "fit" / "joint_v24.json" if SEASON else None


def fit_run(variant: str) -> pl.DataFrame:
    d = pl.concat([pl.read_parquet(FIT / f"usage_{g}_{variant}.parquet") for g in ("ctl", "chg")], how="diagonal_relaxed")
    return d.filter(pl.col("season").is_in(F))


def test_run(variant: str) -> pl.DataFrame:
    return pl.read_parquet(TEST / f"usage_ho_{variant}.parquet")


def _w(d: pl.DataFrame, wts) -> pl.DataFrame:
    return d.with_columns(w=pl.col("season").replace_strict(wts, default=0.0) if wts else pl.lit(1.0))


def played(d, st):
    # as v23_catch_rate.played: players who played (2026 has no participation data: all slot rows with an actual)
    x = d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
    return x if (x["played"] != "none").sum() == 0 else x.filter(pl.col("played") != "none")


def catch(d, slots, wts=None):
    """(sim, real) receptions per target, pooled over the slots; rows weighted by season."""
    r = [_w(played(d, f"{s}_rec"), wts) for s in slots]
    t = [_w(played(d, f"{s}_targets"), wts) for s in slots]
    f = lambda xs, c: sum(float((x[c] * x["w"]).sum()) for x in xs)
    return f(r, "mean") / f(t, "mean"), f(r, "actual") / f(t, "actual")


def ypr(d, slots, wts=None):
    """(sim, real) receiving yards per reception, pooled over the slots."""
    y = [_w(played(d, f"{s}_rec_yds"), wts) for s in slots]
    r = [_w(played(d, f"{s}_rec"), wts) for s in slots]
    f = lambda xs, c: sum(float((x[c] * x["w"]).sum()) for x in xs)
    return f(y, "mean") / f(r, "mean"), f(y, "actual") / f(r, "actual")


def yac_fit(d, wts=None) -> np.ndarray:
    """Slot YAC shift as ypt_fit.fit (real yards minus sim yards per target at the real targets, per real reception),
    on a run with the shift off; rows weighted by season."""
    d = d.filter(pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
    out = np.zeros(6)
    for k, sls in YAC_GROUPS.items():
        num = den = 0.0
        for sl in sls:
            w = d.filter(pl.col("stat").is_in([f"{sl}_targets", f"{sl}_rec", f"{sl}_rec_yds"])).pivot(
                on="stat", index=["group", "game_id", "team", "season"], values=["mean", "actual"]).drop_nulls()
            w = _w(w, wts)
            ypt = w[f"mean_{sl}_rec_yds"] / w[f"mean_{sl}_targets"]
            ok = w[f"mean_{sl}_targets"] > 0
            num += float(((w[f"actual_{sl}_rec_yds"] - ypt * w[f"actual_{sl}_targets"]) * w["w"]).filter(ok).sum())
            den += float((w[f"actual_{sl}_rec"] * w["w"]).filter(ok).sum())
        out[k] = num / den
    return out


def logit(p):
    return np.log(p / (1 - p))


# ---------------------------------------------------------------- state and config
def state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save(st: dict) -> None:
    STATE.write_text(json.dumps(st, indent=1))
    lines = ["[joint_v24]",
             "# Phase B joint fix (docs/joint_completion_yac_plan.md; props rule v2.4; report only, NOT adopted). Fit on",
             "# this split's F screens only (joint_v24.py): J1 = slot-group completion intercepts + slot YAC shift refit on",
             "# a run with the intercepts on and the shift off; J2 = the same with F seasons weighted 1 / 2 / 4.",
             f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {F}", "j2_weights = [1.0, 2.0, 4.0]"]
    for j in ("j1", "j2"):
        x = st.get(j, {})
        if "b" in x:
            lines += [f"{j}_b_{g.lower()} = {x['b'][g]:.4f}" for g in GROUPS]
        if "yac" in x:
            lines.append(f"{j}_yac_shift = [{', '.join(f'{v:.4f}' for v in x['yac'])}]")
        if "rounds" in x:
            lines.append(f"{j}_rounds = {x['rounds']}")
    cfg = W.stage3_cfg()
    raw = cfg.read_text(encoding="utf-8")
    raw = re.sub(r"\n\[joint_v24\]\n(?:(?!\n\[).)*", "", raw, flags=re.S).rstrip("\n")
    import tomllib
    new = raw + "\n\n" + "\n".join(lines) + "\n"
    tomllib.loads(new)
    cfg.write_text(new, encoding="utf-8")


# ---------------------------------------------------------------- commands
def fit_b(j: str, variant: str) -> None:
    st = state()
    d = fit_run(variant)
    cur = st.get(j, {}).get("b", {g: 0.0 for g in GROUPS})
    new, log = {}, {}
    for g, sl in GROUPS.items():
        s, r = catch(d, sl, WEIGHTS[j])
        new[g] = cur[g] + float(logit(r) - logit(s))
        log[g] = {"sim": s, "real": r}
    st.setdefault(j, {})["b"] = new
    st[j].setdefault("log", []).append({"fit": "b", "from": variant, "catch": log})
    save(st)
    print(j, "b", {g: round(v, 4) for g, v in new.items()}, "from", variant, {g: (round(x["sim"], 4), round(x["real"], 4)) for g, x in log.items()})


def fit_yac(j: str, variant: str) -> None:
    st = state()
    y = yac_fit(fit_run(variant), WEIGHTS[j])
    st.setdefault(j, {})["yac"] = [float(v) for v in y]
    st[j].setdefault("log", []).append({"fit": "yac", "from": variant, "yac": st[j]["yac"]})
    save(st)
    print(j, "yac_shift", np.round(y, 4).tolist(), "from", variant)


def gaps(d, wts) -> dict:
    out = {}
    for g, sl in GROUPS.items():
        s, r = catch(d, sl, wts)
        ys, yr = ypr(d, sl, wts)
        out[g] = {"cr_sim": s, "cr_real": r, "ypr_sim": ys, "ypr_real": yr}
    return out


def check(j: str, variant: str) -> int:
    st = state()
    g = gaps(fit_run(variant), WEIGHTS[j])
    bad = [k for k, x in g.items() if abs(x["cr_sim"] - x["cr_real"]) > TOL_CR or abs(x["ypr_sim"] - x["ypr_real"]) > TOL_YPR]
    st.setdefault(j, {}).setdefault("log", []).append({"fit": "check", "from": variant, "gaps": g, "refit": bad})
    st[j]["rounds"] = st[j].get("rounds", 1)
    save(st)
    for k, x in g.items():
        print(f"{j} check {k}: catch rate sim {x['cr_sim']:.4f} real {x['cr_real']:.4f}; yards/rec sim {x['ypr_sim']:.3f} real {x['ypr_real']:.3f}")
    print("refit needed:", bad or "no")
    return 2 if bad else 0


def adjust(j: str, variant: str) -> None:
    """The one extra round (plan: at most one): intercepts += logit(real) - logit(sim) and slot YAC shift += real -
    sim yards per reception per YAC group, both from the check run (both terms on)."""
    st = state()
    d = fit_run(variant)
    b = st[j]["b"]
    for g, sl in GROUPS.items():
        s, r = catch(d, sl, WEIGHTS[j])
        b[g] += float(logit(r) - logit(s))
    yac = np.array(st[j]["yac"])
    for k, sl in YAC_GROUPS.items():
        ys, yr = ypr(d, sl, WEIGHTS[j])
        yac[k] += yr - ys
    st[j]["yac"] = [float(v) for v in yac]
    st[j]["rounds"] = 2
    st[j]["log"].append({"fit": "adjust", "from": variant, "b": b, "yac": st[j]["yac"]})
    save(st)
    print(j, "round 2: b", {g: round(v, 4) for g, v in b.items()}, "yac", np.round(yac, 4).tolist())


def _qb(d):
    x = d.filter(pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
    m = lambda st, c: float(x.filter(pl.col("stat") == st)[c].sum())
    return {k: (m(st, "mean"), m(st, "actual")) for k, st in
            (("att", "team_pass_att"), ("tgt", "team_targets"), ("cmp", "QB1_pass_cmp"), ("qatt", "QB1_pass_att"),
             ("yds", "QB1_pass_yds"))}


def diag(d, wts=None) -> dict:
    out = {"catch": {g: catch(d, sl, wts) for g, sl in GROUPS.items()},
           "ypr": {g: ypr(d, sl, wts) for g, sl in GROUPS.items()}}
    q = _qb(d)
    n = d.filter((pl.col("stat") == "team_pass_att") & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan()).height
    out["cmp_per_att"] = (q["cmp"][0] / q["qatt"][0], q["cmp"][1] / q["qatt"][1])
    out["yds_per_cmp"] = (q["yds"][0] / q["cmp"][0], q["yds"][1] / q["cmp"][1])
    out["untargeted"] = ((q["att"][0] - q["tgt"][0]) / n, (q["att"][1] - q["tgt"][1]) / n)
    return out


def step0() -> None:
    rows = [("in sample F " + f"{F[0]}-{F[-1]}", fit_run(BASE), "v2.2 + V1 (YAC on)"),
            ("in sample F, YAC off", fit_run(BASE + "_noyac"), "v2.2 + V1, YAC shift off"),
            (f"forward {SEASON}", test_run(BASE), "v2.2 + V1 (YAC on)")]
    res = {lab: diag(d) for lab, d, _ in rows}
    (W.OUT_DIR / str(SEASON) / "fit" / "step0.json").write_text(json.dumps(res, indent=1))
    print(f"## Step 0, split {SEASON} (sim / real; diff = sim - real)")
    for lab, d, what in rows:
        x = res[lab]
        print(f"| {SEASON} | {lab} ({what}) | " + " | ".join(
            f"{a:.4f} / {b:.4f} ({a - b:+.4f})" for a, b in
            [x["cmp_per_att"]] + [x["catch"][g] for g in GROUPS]) + " | " + " | ".join(
            f"{a:.2f} / {b:.2f} ({a - b:+.2f})" for a, b in [x["yds_per_cmp"], x["untargeted"]]) + " |")


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    assert SEASON, "set NFLSIM_WF_SEASON"
    if a[0] == "step0":
        step0()
    elif a[0] == "fit-b":
        fit_b(a[1], a[2])
    elif a[0] == "fit-yac":
        fit_yac(a[1], a[2])
    elif a[0] == "check":
        return check(a[1], a[2])
    elif a[0] == "adjust":
        adjust(a[1], a[2])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
