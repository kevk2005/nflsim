"""Stage 3 item 1 simulation checks on 2019-24 (fit 2019-22, check 2023-24): python -m nflsim.pbp_stage3.backtest

Jobs (each writes diagnostics/stage3/<job>.parquet; ``--all`` runs them as parallel processes):
  off_s2 / off_s3          anchor off, QB-change games: Stage 2 ratings / plus the Stage 3 QB term
  on_s2 / on_s3            anchor on (equal pass/run split), QB-change games
  on_s3_bin                anchor on, Stage 3, all of the shift on pass when it has the QB gap's sign
  on_s3_g05/_g10/_g20      anchor on, Stage 3, pass weight w = 0.5 + 0.5 min(1, |gap| / g0) (same sign rule)
  ctl_s2                   anchor on, regular-starter games (control; Stage 3 is identical there)
Engine and Stage 2 settings: config/holdout/pbp_engine_2025.toml (as in Stage 2 dev checks). Ratings and the
QB term are walk-forward; the Stage 3 settings come from config/pbp_stage3.toml (fit 2019-22).
Rows: one per (game, side) with the game summary, the anchor shift and pass weight, and percentiles p01-p99 of
the starting QB's (QB1 slot) attempts, completions, yards, TDs, interceptions, RB carries (RB1-3 + FB), team
dropbacks, designed runs and pass rate.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import subprocess
import sys
import time
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.engine import PS, SLOTS, TS, Params

from . import qb_ratings as Q

CFG = S.HOLDOUT_CFG[2025]
S3_CFG = ROOT / "config" / "pbp_stage3.toml"
OUT = ROOT / "diagnostics" / "stage3"
SEASONS = list(range(2019, 2025))
DATA_BEFORE = dt.date(2025, 3, 1)
SIMS = 500
SEED = 3301
CHUNK = 60
PCT = np.arange(1, 100)
QB_STATS = ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int"]
RB_SLOTS = [SLOTS.index(s) for s in ("RB1", "RB2", "RB3", "FB")]
STATS = QB_STATS + ["rb_carries", "dropbacks", "designed_runs", "pass_rate"]

JOBS = {   # name: (games, stage3 QB term, anchored, split rule)
    "off_s2": ("change", False, False, None), "off_s3": ("change", True, False, None),
    "on_s2": ("change", False, True, None), "on_s3": ("change", True, True, None),
    "on_s3_bin": ("change", True, True, "bin"), "on_s3_g05": ("change", True, True, 0.05),
    "on_s3_g10": ("change", True, True, 0.10), "on_s3_g20": ("change", True, True, 0.20),
    "ctl_s2": ("regular", False, True, None),
}


def inputs():
    cfg = tomllib.load(open(CFG, "rb"))
    games = S.schedule(SEASONS, types=("REG", "WC", "DIV", "CON", "SB"), before=DATA_BEFORE)
    R, info = S.game_inputs(games, cfg, DATA_BEFORE)
    return cfg, games, R, info


def qb_term(games: pl.DataFrame, cfg: dict) -> tuple[np.ndarray, np.ndarray]:
    """(G, 2) Stage 3 pass-offense shift c + lam x gap (0 outside QB-change team-games) and the gap."""
    q = tomllib.load(open(S3_CFG, "rb"))["qb_ratings"]
    p = Q.QBParams(K=q["K"], halflife=None if q["halflife_none"] else q["halflife"], season_carry=q["season_carry"],
                   garbage_w=q["garbage_w"], prior=q["prior"])
    ctx = Q.team_context(S._side_params(cfg)["pass"])
    prep = Q.Prep(Q.load_qb_games(), ctx)
    ch = Q.change_rows(prep, ctx, p, np.array(q["prior_coef"]), tuple(SEASONS))
    gap = {(g, t): x for g, t, x in zip(ch["game_id"], ch["team"], ch["gap"])}
    G = games.height
    gp = np.zeros((G, 2))
    for i, (gid, h, a) in enumerate(zip(games["game_id"], games["home_team"], games["away_team"])):
        for k, t in ((0, h), (1, a)):
            if (gid, t) in gap:
                gp[i, k] = gap[(gid, t)]
    has = np.zeros((G, 2), bool)
    for i, (gid, h, a) in enumerate(zip(games["game_id"], games["home_team"], games["away_team"])):
        has[i] = [(gid, h) in gap, (gid, a) in gap]
    return np.where(has, q["c"] + q["lam"] * gp, 0.0), np.where(has, gp, 0.0)


def pass_weight(d: np.ndarray, gap: np.ndarray, rule) -> np.ndarray:
    """Pass share of the anchor shift per team: 0.5 (equal) unless the team has a QB gap and the shift has its sign."""
    if rule is None:
        return np.full(d.shape, 0.5)
    agree = (np.sign(d) == np.sign(gap)) & (gap != 0)
    w = np.ones(d.shape) if rule == "bin" else 0.5 + 0.5 * np.minimum(1.0, np.abs(gap) / rule)
    return np.where(agree, w, 0.5)


def apply_shift(R, d, W):
    io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
    Ra = R.copy()
    Ra[:, :, io] += 2 * W * d
    Ra[:, :, ir] += 2 * (1 - W) * d
    return Ra


def anchor_split(P, R, th, ta, gap, rule, n_per, seed, playoff, log=print):
    """Stage 2's anchor solver (same iteration, pooled slope, tolerance) with a per-team pass/run split of the
    shift; rule None gives exactly Stage 2's equal split. Returns (d, W)."""
    G = len(R)
    tgt = np.column_stack([th, ta]).astype(float)
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((G, 2))
    slope = np.full((G, 2), S.ANCHOR_SLOPE0)
    prev = None
    for it in range(S.ANCHOR_ITERS + 1):
        W = pass_weight(d, gap, rule)
        _, _, s = S.run_games(P, apply_shift(R, d, W), n_per, seed, playoff=playoff, keep=False)
        pts = np.column_stack([s["home_pts"], s["total"] - s["home_pts"]])
        err = np.where(ok[:, None], tgt - pts, 0.0)
        if prev is not None:
            dd, dp = d - prev[0], pts - prev[1]
            if (dd ** 2).sum() > 0:
                slope[:] = np.clip((dp * dd).sum() / (dd ** 2).sum(), 15.0, 150.0)
        log(f"    anchor iteration {it}: max |error| {np.abs(err).max():.2f}, mean |error| {np.abs(err).mean():.3f}")
        if np.abs(err).max() < S.ANCHOR_TOL or it == S.ANCHOR_ITERS:
            break
        prev = (d.copy(), pts.copy())
        d = d + err / slope
    return d, pass_weight(d, gap, rule)


def stored_shift(name: str, games: pl.DataFrame):
    """(d, W) from an earlier run's output (same games, same seed), so a rerun can skip the anchor solve."""
    old = pl.read_parquet(OUT / f"{name}.parquet").filter(pl.col("stat") == "pass_att")
    m = {(g, s): (x, w) for g, s, x, w in zip(old["game_id"], old["side"], old["shift"], old["w_pass"])}
    d, W = np.zeros((games.height, 2)), np.full((games.height, 2), 0.5)
    for i, gid in enumerate(games["game_id"]):
        for side in (0, 1):
            d[i, side], W[i, side] = m[(gid, side)]
    return d, W


def run_job(name: str, log=print, reuse_shift: bool = False) -> pl.DataFrame:
    which, s3, anchored, rule = JOBS[name]
    cfg, games, R, info = inputs()
    chg = (info["qb_change_home"] | info["qb_change_away"]).to_numpy()
    sel = chg if which == "change" else ~chg
    games, R = games.filter(pl.Series(sel)), R[sel]
    shift, gap = qb_term(games, cfg)
    if s3:
        R = R.copy()
        R[:, :, S.RCOLS.index("off_pass")] += shift
    P = Params(CFG)
    po = (games["game_type"] != "REG").to_numpy()
    G = games.height
    log(f"{name}: {G} games, Stage 3 term {'on' if s3 else 'off'}, anchor {'on' if anchored else 'off'}, split {rule}")
    d, W = np.zeros((G, 2)), np.full((G, 2), 0.5)
    if anchored and reuse_shift:
        d, W = stored_shift(name, games)
        log(f"  reusing the stored anchor shift and pass weight from {name}.parquet")
    elif anchored:
        sp, tl = games["spread_line"].cast(pl.Float64).to_numpy(), games["total_line"].cast(pl.Float64).to_numpy()
        d, W = anchor_split(P, R, (tl + sp) / 2, (tl - sp) / 2, gap, rule, S.ANCHOR_SOLVE_SIMS, SEED, po, log)
        d = np.where(np.isfinite(d), d, 0.0)
    Ra = apply_shift(R, d, W)
    rows = []
    t0 = time.time()
    for a in range(0, G, CHUNK):
        idx = np.arange(a, min(G, a + CHUNK))
        r, _, s = S.run_games(P, Ra[idx], SIMS, SEED + a, playoff=po[idx], keep=True)
        n = len(idx)
        PL = r.player.reshape(n, SIMS, 2, r.player.shape[2], r.player.shape[3])
        TM = r.team.reshape(n, SIMS, 2, r.team.shape[2])
        for k, gi in enumerate(idx):
            for side in (0, 1):
                v = {st: PL[k, :, side, 0, PS[st]] for st in QB_STATS}
                v["rb_carries"] = PL[k, :, side, RB_SLOTS, PS["rush_att"]].sum(0)
                v["dropbacks"] = TM[k, :, side, TS["dropbacks"]]
                # the engine never fills TS["designed_runs"]; its team rush_att counts designed runs and
                # scrambles (not kneels), so designed runs = rush_att - scrambles (the real data's definition)
                v["designed_runs"] = TM[k, :, side, TS["rush_att"]] - TM[k, :, side, TS["scrambles"]]
                v["pass_rate"] = v["dropbacks"] / np.maximum(v["dropbacks"] + v["designed_runs"], 1)
                base = {"game_id": games["game_id"][int(gi)], "side": side,
                        "team": games["home_team" if side == 0 else "away_team"][int(gi)],
                        "wp": float(s["wp"][k]), "margin": float(s["margin"][k]), "total": float(s["total"][k]),
                        "shift": float(d[gi, side]), "w_pass": float(W[gi, side]), "gap": float(gap[gi, side]),
                        "qb_term": float(shift[gi, side]) if s3 else 0.0}
                for st, x in v.items():
                    q = np.percentile(x, PCT)
                    rows.append({**base, "stat": st, "mean": float(x.mean()), **{f"p{p:02d}": float(y) for p, y in zip(PCT, q)}})
        log(f"  {name}: {min(G, a + CHUNK)}/{G} games ({time.time() - t0:.0f} s)")
    out = pl.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    out.write_parquet(OUT / f"{name}.parquet")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", choices=list(JOBS))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--reuse-shift", action="store_true", help="rerun from each job's stored anchor shift")
    a = ap.parse_args(argv)
    if a.job:
        run_job(a.job, reuse_shift=a.reuse_shift)
        return 0
    todo = list(JOBS) if a.reuse_shift else [j for j in JOBS if not (OUT / f"{j}.parquet").exists()]
    OUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    running = []
    while todo or running:
        while todo and len(running) < a.workers:
            j = todo.pop(0)
            f = open(OUT / f"{j}.log", "w")
            running.append((j, subprocess.Popen([sys.executable, "-u", "-m", "nflsim.pbp_stage3.backtest", "--job", j]
                                                + (["--reuse-shift"] if a.reuse_shift else []),
                                                stdout=f, stderr=subprocess.STDOUT, env=env), f))
            print(f"started {j}", flush=True)
        time.sleep(10)
        for item in list(running):
            j, p, f = item
            if p.poll() is not None:
                f.close()
                running.remove(item)
                print(f"finished {j}: exit {p.returncode}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
