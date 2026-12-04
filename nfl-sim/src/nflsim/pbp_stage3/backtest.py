"""Stage 3 item 1 simulation checks on 2019-24 (fit 2019-22, check 2023-24): python -m nflsim.pbp_stage3.backtest

Jobs (each writes diagnostics/stage3/<job>.parquet; ``--all`` runs them as parallel processes):
  off_s2 / off_s3          anchor off, QB-change games: Stage 2 ratings / plus the Stage 3 QB term
  on_s2 / on_s3            anchor on (equal pass/run split), QB-change games
  on_s3_bin                anchor on, Stage 3, all of the shift on pass when it has the QB gap's sign
  on_s3_g05/_g10/_g20      anchor on, Stage 3, pass weight w = 0.5 + 0.5 min(1, |gap| / g0) (same sign rule)
  ctl_s2                   anchor on, regular-starter games (control; Stage 3 is identical there)
Engine and Stage 2 settings: config/holdout/pbp_engine_2025.toml (as in Stage 2 dev checks). Ratings and the
QB term are walk-forward; the Stage 3 settings come from config/pbp_stage3.toml.

Modes (``--mode``): "final" = 500 sims per game, anchor solved exactly as Stage 2 (300 sims, up to 8 updates);
"screen" = 200 sims, anchor 150 sims and up to 4 updates, for quick comparisons only. The control is a fixed
sample of CONTROL_GAMES regular-starter games (``--full-control`` for all). Outputs go to
diagnostics/stage3/<mode>/; a job whose inputs (ratings, QB term, games, settings, code mode) are unchanged is
skipped, and solved anchor shifts are cached by a hash of their exact inputs (diagnostics/stage3/cache/).
Each job writes <job>.timing.json; the runner prints a timing table.
Rows: one per (game, side) with the game summary, the anchor shift and pass weight, and percentiles p01-p99 of
the starting QB's (QB1 slot) attempts, completions, yards, TDs, interceptions, RB carries (RB1-3 + FB), team
dropbacks, designed runs and pass rate.
"""
from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import hashlib
import json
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
SEED = 3301
CHUNK = 60
MODES = {"final": {"sims": 500, "solve_sims": S.ANCHOR_SOLVE_SIMS, "iters": S.ANCHOR_ITERS},
         "screen": {"sims": 200, "solve_sims": 150, "iters": 4}}
CONTROL_GAMES = 400   # fixed random sample of regular-starter games (seed SEED)
# 6 physical cores: measured 2026-12-04, total sims/s 608 (1 process), 1452 (3), 2050 (6), 2229 (9)
WORKERS = 6
MEM_PER_WORKER_GB = 1.0   # peak working set per job was 0.4-0.7 GB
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
DEFAULT_JOBS = ["off_s2", "off_s3", "on_s2", "on_s3", "ctl_s2"]   # the split jobs were settled 2026-12-04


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


def anchor_split(P, R, th, ta, gap, rule, n_per, seed, playoff, log=print, iters=S.ANCHOR_ITERS, times=None):
    """Stage 2's anchor solver (same iteration, pooled slope, tolerance) with a per-team pass/run split of the
    shift; rule None gives exactly Stage 2's equal split. Returns (d, W)."""
    G = len(R)
    tgt = np.column_stack([th, ta]).astype(float)
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((G, 2))
    slope = np.full((G, 2), S.ANCHOR_SLOPE0)
    prev = None
    for it in range(iters + 1):
        t0 = time.time()
        W = pass_weight(d, gap, rule)
        _, _, s = S.run_games(P, apply_shift(R, d, W), n_per, seed, playoff=playoff, keep=False)
        pts = np.column_stack([s["home_pts"], s["total"] - s["home_pts"]])
        err = np.where(ok[:, None], tgt - pts, 0.0)
        if prev is not None:
            dd, dp = d - prev[0], pts - prev[1]
            if (dd ** 2).sum() > 0:
                slope[:] = np.clip((dp * dd).sum() / (dd ** 2).sum(), 15.0, 150.0)
        log(f"    anchor iteration {it}: max |error| {np.abs(err).max():.2f}, mean |error| {np.abs(err).mean():.3f}")
        if times is not None:
            times.append(round(time.time() - t0, 1))
        if np.abs(err).max() < S.ANCHOR_TOL or it == iters:
            break
        prev = (d.copy(), pts.copy())
        d = d + err / slope
    return d, pass_weight(d, gap, rule)


def _hash(*parts) -> str:
    h = hashlib.sha256()
    for x in parts:
        h.update(x.tobytes() if isinstance(x, np.ndarray) else repr(x).encode())
    return h.hexdigest()[:20]


def free_mem_gb() -> float:
    if os.name == "nt":
        class MS(ctypes.Structure):
            _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in
                        ("total", "avail", "ptotal", "pavail", "vtotal", "vavail", "xavail")]
        m = MS()
        m.len = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.avail / 2 ** 30
    with open("/proc/meminfo") as f:
        return next(int(x.split()[1]) for x in f if x.startswith("MemAvailable")) / 2 ** 20


def select(name: str, full_control: bool = False):
    """The job's games and rating matrix (Stage 3 QB term added when the job uses it)."""
    which, s3, _, _ = JOBS[name]
    cfg, games, R, info = inputs()
    chg = (info["qb_change_home"] | info["qb_change_away"]).to_numpy()
    sel = chg if which == "change" else ~chg
    if which == "regular" and not full_control:
        idx = np.flatnonzero(sel)
        keep = np.sort(np.random.default_rng(SEED).choice(idx, size=min(CONTROL_GAMES, len(idx)), replace=False))
        sel = np.zeros_like(sel)
        sel[keep] = True
    games, R = games.filter(pl.Series(sel)), R[sel]
    shift, gap = qb_term(games, cfg)
    if s3:
        R = R.copy()
        R[:, :, S.RCOLS.index("off_pass")] += shift
    return games, R, shift, gap


def run_job(name: str, mode: str = "final", full_control: bool = False, log=print) -> pl.DataFrame | None:
    which, s3, anchored, rule = JOBS[name]
    M = MODES[mode]
    T = {"job": name, "mode": mode}
    t = time.time()
    games, R, shift, gap = select(name, full_control)
    P = Params(CFG)
    po = (games["game_type"] != "REG").to_numpy()
    G = games.height
    sp, tl = games["spread_line"].cast(pl.Float64).to_numpy(), games["total_line"].cast(pl.Float64).to_numpy()
    cfg_bytes = open(CFG, "rb").read()
    akey = _hash("anchor", R, gap, rule, list(games["game_id"]), sp, tl, po, cfg_bytes, SEED, M["solve_sims"], M["iters"])
    okey = _hash("out", akey, anchored, s3, shift, M["sims"], CHUNK, PCT, STATS, "designed_runs=rush_att-scrambles")
    T["setup_s"] = round(time.time() - t, 1)
    out_dir = OUT / mode
    out_dir.mkdir(parents=True, exist_ok=True)
    kf = out_dir / f"{name}.key"
    if kf.exists() and kf.read_text() == okey and (out_dir / f"{name}.parquet").exists():
        log(f"{name}: inputs unchanged, skipped")
        return None
    log(f"{name} ({mode}): {G} games, Stage 3 term {'on' if s3 else 'off'}, anchor {'on' if anchored else 'off'}, split {rule}")
    d, W = np.zeros((G, 2)), np.full((G, 2), 0.5)
    t = time.time()
    if anchored:
        cf = OUT / "cache" / f"anchor_{akey}.npz"
        if cf.exists():
            z = np.load(cf)
            d, W = z["d"], z["W"]
            T["anchor_cached"] = True
            log("  anchor shift from cache")
        else:
            T["anchor_iter_s"] = []
            d, W = anchor_split(P, R, (tl + sp) / 2, (tl - sp) / 2, gap, rule, M["solve_sims"], SEED, po, log,
                                iters=M["iters"], times=T["anchor_iter_s"])
            d = np.where(np.isfinite(d), d, 0.0)
            cf.parent.mkdir(parents=True, exist_ok=True)
            np.savez(cf, d=d, W=W)
    T["anchor_s"] = round(time.time() - t, 1)
    Ra = apply_shift(R, d, W)
    rows = []
    sims = M["sims"]
    t = time.time()
    for a in range(0, G, CHUNK):
        idx = np.arange(a, min(G, a + CHUNK))
        r, _, s = S.run_games(P, Ra[idx], sims, SEED + a, playoff=po[idx], keep=True)
        n = len(idx)
        PL = r.player.reshape(n, sims, 2, r.player.shape[2], r.player.shape[3])
        TM = r.team.reshape(n, sims, 2, r.team.shape[2])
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
        log(f"  {name}: {min(G, a + CHUNK)}/{G} games ({time.time() - t:.0f} s)")
    T["final_sims_s"] = round(time.time() - t, 1)
    T["games"], T["sims"] = G, sims
    out = pl.DataFrame(rows)
    out.write_parquet(out_dir / f"{name}.parquet")
    kf.write_text(okey)
    (out_dir / f"{name}.timing.json").write_text(json.dumps(T))
    return out


def _cost(name: str) -> float:
    """Rough relative cost for longest-first scheduling."""
    which, _, anchored, _ = JOBS[name]
    return (CONTROL_GAMES if which == "regular" else 600) * (6 if anchored else 1)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", choices=list(JOBS))
    ap.add_argument("--jobs", nargs="+", choices=list(JOBS), help=f"default: {' '.join(DEFAULT_JOBS)}")
    ap.add_argument("--all", action="store_true", help="every job, including the settled split variants")
    ap.add_argument("--mode", choices=list(MODES), default="final")
    ap.add_argument("--full-control", action="store_true")
    ap.add_argument("--workers", type=int, default=WORKERS)
    a = ap.parse_args(argv)
    if a.job:
        run_job(a.job, a.mode, a.full_control)
        return 0
    todo = sorted(list(JOBS) if a.all else (a.jobs or DEFAULT_JOBS), key=_cost, reverse=True)
    workers = max(1, min(a.workers, int(free_mem_gb() // MEM_PER_WORKER_GB)))
    if workers < a.workers:
        print(f"only {free_mem_gb():.1f} GB free: {workers} workers instead of {a.workers}", flush=True)
    out_dir = OUT / a.mode
    out_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    running, wall = [], {}
    t_all = time.time()
    while todo or running:
        while todo and len(running) < workers:
            j = todo.pop(0)
            f = open(out_dir / f"{j}.log", "w")
            cmd = [sys.executable, "-u", "-m", "nflsim.pbp_stage3.backtest", "--job", j, "--mode", a.mode]
            running.append((j, subprocess.Popen(cmd + (["--full-control"] if a.full_control else []),
                                                stdout=f, stderr=subprocess.STDOUT, env=env), f, time.time()))
            print(f"started {j}", flush=True)
        time.sleep(5)
        for item in list(running):
            j, p, f, t0 = item
            if p.poll() is not None:
                f.close()
                running.remove(item)
                wall[j] = time.time() - t0
                print(f"finished {j}: exit {p.returncode}", flush=True)
    print(f"\nwall time {time.time() - t_all:.0f} s with {workers} workers ({a.mode})")
    print("| job | games | setup s | anchor s | anchor iterations | final sims s | job wall s |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for j, w in wall.items():
        tf = out_dir / f"{j}.timing.json"
        T = json.loads(tf.read_text()) if tf.exists() and tf.stat().st_mtime >= t_all else None
        if T is None:
            print(f"| {j} | skipped (inputs unchanged) | | | | | {w:.0f} |")
            continue
        it = "cached" if T.get("anchor_cached") else len(T.get("anchor_iter_s", []))
        print(f"| {j} | {T['games']} | {T['setup_s']} | {T['anchor_s']} | {it} | {T['final_sims_s']} | {w:.0f} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
