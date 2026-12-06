"""Mechanical refits of the hand-set v2.2 values for a walk-forward split (user 2026-12-06: "mechanical refit on F").

    NFLSIM_WF_SEASON=<s> python -m nflsim.pbp_stage3.wf_fits run_shrink | shared_factor | catch_up

Each value is refit on the split's fit seasons F = s-3 .. s-1 (fit screens, diagnostics/stage3/wf/<s>/fit) with the
rule stated where the value was first set; results are merged into config/walkforward/pbp_stage3_<s>.toml.

- run_shrink ([run_ypc_shrink] k; first set 2026-12-05, diagnostics/pbp_stage3_ypc_td_screen.md): control games, sim
  with the run matchup term on (lad4, k = 1) and off (lad4_rk0, k = 0). Per team-game, sim RB ypc (RB1 + RB2 rush
  yards / carries: the screen output has no team designed-run yards; the original used team designed-run ypc), the
  matchup part = ypc(k=1) - ypc(k=0), the rest = ypc(k=0). k = slope of actual RB ypc on the matchup part (weighted
  least squares on actual carries, with the rest and an intercept), clipped to [0, 1].
- shared_factor ([shared_game_factor] sd_backtest; diagnostics/pbp_stage3_shared_factor.md): v2.1 model with the
  shared factor sd in {0, 0.025, 0.04, 0.055} (plain_av_dir_pm_gs0..3, anchors = the split's plain_rs re-solve), all F
  games of both groups. sd = where the sim's total noise (within-game SD of the game total) meets the real total noise
  (SD of game total - closing total line), linear interpolation, clipped to the grid.
- catch_up ([catch_up]; remeasure CU grid notes): one value at a time, the others at their latest values, rz runs
  (50 sims, plays logged) of plain_av_dir_pm_gs4_cu99_rz with the trial values in [catch_up_try]:
    lead_run on {0, 0.5, 1}: leaders' (up 9+) pass share in the last 5:00;
    s_per on {0, 20, 60} (0 = v1's victory rule): leaders' (up 9+) points per drive in the last 5:00;
    go_t9: one logit step, go_t9 + logit(real) - logit(sim), on the go rate of offenses down 9-16 in Q4 before 5:00;
    tr_cmp on {0, 0.1, 0.25}: trailing (down 9+) offenses' yards per drive in Q4.
  Grid values: linear interpolation to the real value, clipped to the grid. Real = pbp of the same F games, pooled
  with equal weight (the original fit weighted 2023-24 up by hand; a split has no such era rule).
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tomllib

import numpy as np
import polars as pl

from . import backtest as B
from . import walkforward as W

PY = [sys.executable, "-m", "nflsim.pbp_stage3.remeasure", "--mode", "screen", "--workers", "6", "--variants"]


def _need_split():
    if not W.SEASON or B.HOLDOUT:
        raise SystemExit("wf_fits: set NFLSIM_WF_SEASON (and not NFLSIM_S3_HOLDOUT): fits use the split's F screens")


def _cfg() -> dict:
    return tomllib.loads(W.stage3_cfg().read_text(encoding="utf-8"))


def set_section(name: str, lines: list[str]) -> None:
    f = W.stage3_cfg()
    f.write_text(W.merge(f.read_text(encoding="utf-8"), "\n".join([f"[{name}]"] + lines) + "\n"), encoding="utf-8")


def _remeasure(variant: str) -> None:
    r = subprocess.run(PY + [variant], stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"remeasure {variant} failed ({r.returncode})")


def _interp(xs, ys, target):
    """x where the (monotone or not) piecewise-linear curve through (xs, ys) meets target; clipped to the grid."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    for i in range(len(xs) - 1):
        a, b = ys[i] - target, ys[i + 1] - target
        if a == 0:
            return float(xs[i]), "inside"
        if a * b < 0:
            return float(xs[i] + (xs[i + 1] - xs[i]) * a / (a - b)), "inside"
    j = int(np.argmin(np.abs(ys - target)))
    return float(xs[j]), "at grid edge"


def _stamp(F):
    return [f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(F)}"]


# --------------------------------------------------------------------------- run shrink
def run_shrink(write=True) -> dict:
    _need_split()
    F = W.prior(W.SEASON)
    for v in ("lad4", "lad4_rk0"):
        _remeasure(v)
    rd = lambda v: pl.read_parquet(B.OUT / "screen" / f"usage_ctl_{v}.parquet")
    st = ["RB1_rush_yds", "RB1_rush_att", "RB2_rush_yds", "RB2_rush_att"]

    def ypc(d, col):
        w = d.filter(pl.col("stat").is_in(st)).pivot(on="stat", index=["game_id", "team"], values=col).drop_nulls()
        return w.select("game_id", "team", ypc=(pl.col("RB1_rush_yds") + pl.col("RB2_rush_yds"))
                        / (pl.col("RB1_rush_att") + pl.col("RB2_rush_att")),
                        att=pl.col("RB1_rush_att") + pl.col("RB2_rush_att"))
    d1, d0 = rd("lad4"), rd("lad4_rk0")
    j = ypc(d1, "mean").rename({"ypc": "s1"}).drop("att").join(ypc(d0, "mean").rename({"ypc": "s0"}).drop("att"),
                                                              on=["game_id", "team"]).join(ypc(d1, "actual"), on=["game_id", "team"])
    j = j.filter((pl.col("att") >= 5) & pl.col("s1").is_finite() & pl.col("s0").is_finite())
    X = np.column_stack([np.ones(j.height), (j["s1"] - j["s0"]).to_numpy(), j["s0"].to_numpy()])
    y, w = j["ypc"].to_numpy(), j["att"].to_numpy()
    XtW = X.T * w
    beta = np.linalg.solve(XtW @ X, XtW @ y)
    res = y - X @ beta
    cov = np.linalg.inv(XtW @ X) * (w * res ** 2).sum() / (w.sum() - 3) * (len(y) / (len(y) - 3))
    k, se = float(np.clip(beta[1], 0, 1)), float(np.sqrt(cov[1, 1]))
    out = {"k": k, "k_raw": float(beta[1]), "k_se": se, "rest_slope": float(beta[2]), "n": j.height,
           "sd_matchup": float(X[:, 1].std()), "sd_rest": float(X[:, 2].std())}
    print(f"run shrink {W.SEASON}: {out}")
    if write:
        set_section("run_ypc_shrink", [f"# walk-forward split {W.SEASON} (stage3/wf_fits.py run_shrink): slope of actual RB "
                                       f"ypc on the sim's run-matchup part, control games of F ({j.height} team-games)."]
                    + _stamp(F) + [f"k = {k:.4f}", f"k_se = {se:.4f}", f"k_raw = {beta[1]:.4f}", f"rest_slope = {beta[2]:.4f}"])
    return out


# --------------------------------------------------------------------------- shared factor
GS_GRID = [0.0, 0.025, 0.04, 0.055]


def shared_factor(write=True) -> dict:
    _need_split()
    from . import spread_diag as SD
    F = W.prior(W.SEASON)
    _remeasure("plain_rs")                          # the anchors the _gs variants read (saved by remeasure in a split)
    for n in range(4):
        _remeasure(f"plain_av_dir_pm_gs{n}")
    sch, sc = SD.real()
    sim = []
    for n in range(4):
        s = SD.step_stats(SD.load("screen", f"plain_av_dir_pm_gs{n}"), sch, sc)
        sim.append(s["total_sd_within"])
        real = s["real"]["total_sd_within"]
    sd, where = _interp(GS_GRID, sim, real)
    out = {"sd": sd, "where": where, "real_total_noise": real, "sim_total_noise": dict(zip(GS_GRID, sim))}
    print(f"shared factor {W.SEASON}: {out}")
    if write:
        set_section("shared_game_factor", [f"# walk-forward split {W.SEASON} (stage3/wf_fits.py shared_factor): sd where the "
                                           f"sim's total noise meets the real {real:.2f} on F ({where}); grid "
                                           + ", ".join(f"{g}: {x:.2f}" for g, x in zip(GS_GRID, sim))]
                    + _stamp(F) + [f"sd_backtest = {sd:.4f}", f"fit_seasons_backtest = {list(F)}"])
    return out


# --------------------------------------------------------------------------- catch-up
CU_VAR = "plain_av_dir_pm_gs4_cu99_rz"


def cu_metrics(T: dict) -> dict:
    g = lambda k: T.get(k, 0.0)
    sm = lambda keys: sum(g(k) for k in keys)
    lead = ("l9", "l17")
    trail = [f"cu:{ph}_{s}" for ph in ("q4a", "q4b") for s in ("t9", "t17")]
    go = sm(["c4:q4a_t9_go", "c4:q4a_t9_punt", "c4:q4a_t9_fg"])
    q = lambda a, b: a / b if b else float("nan")
    return {"lead_pass_share": q(sm([f"cu:q4b_{s}_drop" for s in lead]), sm([f"cu:q4b_{s}_plays" for s in lead])),
            "lead_ppd": q(sm([f"cu:q4b_{s}_pts" for s in lead]), sm([f"cu:q4b_{s}_m" for s in lead])),
            "trail_ypd": q(sm([f"{k}_yds" for k in trail]), sm([f"{k}_n" for k in trail])),
            "go_t9": q(g("c4:q4a_t9_go"), go)}


def catch_up(write=True) -> dict:
    _need_split()
    from . import catchup_diag as CD
    from . import longplay_fit as LF
    F = W.prior(W.SEASON)
    base = {k: float(v) for k, v in _cfg()["catch_up"].items() if k in ("s_per", "lead_run", "go_t9", "tr_cmp")}
    log, real = [], None

    def trial(vals):
        nonlocal real
        set_section("catch_up_try", ["# trial values under wf_fits.catch_up (remeasure CU[99]); the fit is [catch_up]"]
                    + [f"{k} = {v:.4f}" for k, v in vals.items()])
        _remeasure(CU_VAR)
        tg, s = LF.sim_tallies(CU_VAR)
        T = tg.select("game_id", "team")
        if real is None:
            real = cu_metrics(LF.per_game(CD.real(tg["game_id"].unique().to_list()), T, "real"))
        m = cu_metrics(LF.per_game(s, T, "mean"))
        log.append({"values": dict(vals), "sim": m})
        print(f"catch-up trial {vals}: {m} (real {real})")
        return m

    cur = dict(base)
    for key, grid, met in (("lead_run", [0.0, 0.5, 1.0], "lead_pass_share"), ("s_per", [0.0, 20.0, 60.0], "lead_ppd")):
        ys = [trial({**cur, key: x})[met] for x in grid]
        cur[key], where = _interp(grid, ys, real[met])
        log.append({"fit": key, "value": cur[key], "where": where})
    m = trial(cur)
    lg = lambda p: np.log(p / (1 - p))
    cur["go_t9"] = float(cur["go_t9"] + lg(real["go_t9"]) - lg(m["go_t9"]))
    log.append({"fit": "go_t9", "value": cur["go_t9"], "where": "one logit step"})
    grid = [0.0, 0.1, 0.25]
    ys = [trial({**cur, "tr_cmp": x})["trail_ypd"] for x in grid]
    cur["tr_cmp"], where = _interp(grid, ys, real["trail_ypd"])
    log.append({"fit": "tr_cmp", "value": cur["tr_cmp"], "where": where})
    final = trial(cur)
    out = {"values": cur, "real": real, "final_sim": final, "log": log}
    (B.OUT / "catch_up_fit.json").write_text(json.dumps(out, indent=1, default=float))
    if write:
        set_section("catch_up", [f"# walk-forward split {W.SEASON} (stage3/wf_fits.py catch_up): each value matched to its "
                                 "target on F, one at a time; trials in diagnostics/stage3/wf/<s>/fit/catch_up_fit.json"]
                    + _stamp(F) + [f"{k} = {v:.4f}" for k, v in cur.items()])
    print(f"catch-up {W.SEASON}: {cur}")
    return out


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    {"run_shrink": run_shrink, "shared_factor": shared_factor, "catch_up": catch_up}[a[0]]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
