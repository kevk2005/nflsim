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
Parallelism: jobs run one after another, each split by games across WORKERS processes. Every sim has its own
seed (S.sim_seeds), and the engine's results don't depend on which sims share a batch (tested), so the split
runs give bit-identical results to the single-process path (S.run_games), anchor included.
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
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.engine import PS, SLOTS, TS, Params, simulate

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
# 2025-26 holdout (user 2026-12-05; report only): NFLSIM_S3_HOLDOUT=<season> runs that season's played games as one
# group (all games, job ho_all) with the Stage 2 holdout prep: that season's holdout config, ratings / tendencies
# walk-forward per game with data before HOLDOUT_AS_OF; outputs in diagnostics/stage3/holdout/<season>.
HOLDOUT = int(os.environ.get("NFLSIM_S3_HOLDOUT", "0")) or None
HOLDOUT_AS_OF = dt.date(2026, 12, 5)
if HOLDOUT:
    # a walk-forward split (below) uses its own engine config: the fixed holdout table only has 2025 / 2026
    CFG = S.HOLDOUT_CFG[HOLDOUT] if not os.environ.get("NFLSIM_WF_SEASON") else CFG
    SEASONS = [HOLDOUT]
    DATA_BEFORE = HOLDOUT_AS_OF
    OUT = ROOT / "diagnostics" / "stage3" / "holdout" / (str(HOLDOUT) + os.environ.get("NFLSIM_S3_HOLDOUT_SUFFIX", ""))
# walk-forward split (props rule v2.1, walkforward.py): NFLSIM_WF_SEASON=<s> uses the split's engine and Stage 3
# configs; fit screens run on F = s-3 .. s-1 (wf/<s>/fit); with NFLSIM_S3_HOLDOUT=<s> the test season (wf/<s>).
from . import walkforward as WF
if WF.SEASON:
    CFG = WF.engine_cfg()
    S3_CFG = WF.stage3_cfg()
    if HOLDOUT:
        assert HOLDOUT == WF.SEASON, "NFLSIM_S3_HOLDOUT must equal NFLSIM_WF_SEASON"
        OUT = WF.OUT_DIR / str(WF.SEASON)
    else:
        SEASONS = list(WF.prior(WF.SEASON))
        DATA_BEFORE = dt.date(WF.SEASON, 3, 1)
        OUT = WF.OUT_DIR / str(WF.SEASON) / "fit"
        if WF.NESTED:   # nested walk-forward (run shrink, user 2026-12-06): fit season f on an engine fit on f-3..f-1
            assert WF.NESTED in WF.prior(WF.SEASON), "NFLSIM_WF_NESTED must be one of the split's fit seasons"
            CFG = WF.CFG_DIR / f"pbp_engine_{WF.NESTED}.toml"
            SEASONS = [WF.NESTED]
            OUT = WF.OUT_DIR / str(WF.SEASON) / "fit" / f"nested_{WF.NESTED}"
CONTROL_GAMES = 400   # fixed random sample of regular-starter games (seed SEED)
# 6 physical cores: measured 2026-12-04, total sims/s 608 (1 process), 1452 (3), 2050 (6), 2229 (9)
WORKERS = 6
MEM_PER_WORKER_GB = 1.0   # peak working set per job was 0.4-0.7 GB
MAX_BLOCK_SIMS = 16000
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
    "ho_all": ("all", True, True, None),          # holdout: every played game, Stage 3 QB term
    "ho_all_s2": ("all", False, True, None),      # same games, Stage 2 QB handling (forward v1; QB-yards ladder 2026-12-06)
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
    c = np.full((G, 2), q["c"])
    cw = tomllib.load(open(S3_CFG, "rb")).get("qb_c_walk", {})
    if cw.get("enabled"):      # walk-forward, recency-weighted c (stage3/walk_c.py)
        from .walk_c import game_c
        keys = {(gid, t) for gid, h, a in zip(games["game_id"], games["home_team"], games["away_team"]) for t in (h, a)}
        gc = game_c(keys)
        for i, (gid, h, a) in enumerate(zip(games["game_id"], games["home_team"], games["away_team"])):
            for k, t in ((0, h), (1, a)):
                if (gid, t) in gc and np.isfinite(gc[(gid, t)]):
                    c[i, k] = gc[(gid, t)]
    return np.where(has, c + q["lam"] * gp, 0.0), np.where(has, gp, 0.0)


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


def anchor_split(P, R, th, ta, gap, rule, n_per, seed, playoff, log=print, iters=S.ANCHOR_ITERS, times=None, ex=None):
    """Stage 2's anchor solver (same iteration, pooled slope, tolerance) with a per-team pass/run split of the
    shift; rule None gives exactly Stage 2's equal split. ``ex``: a worker pool (same results, split by games).
    Returns (d, W)."""
    G = len(R)
    tgt = np.column_stack([th, ta]).astype(float)
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((G, 2))
    slope = np.full((G, 2), S.ANCHOR_SLOPE0)
    prev = None
    for it in range(iters + 1):
        t0 = time.time()
        W = pass_weight(d, gap, rule)
        if ex is None:
            _, _, s = S.run_games(P, apply_shift(R, d, W), n_per, seed, playoff=playoff, keep=False)
        else:
            s = par_scores(ex, apply_shift(R, d, W), n_per, seed, playoff)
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


# --------------------------------------------------------------------------- worker pool (split by games)
_P = None


def _init_worker(cfg_path):
    global _P
    if sys.platform.startswith("linux"):       # die with the parent (no orphans if the runner is killed)
        import signal
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGKILL)     # PR_SET_PDEATHSIG
    _P = Params(cfg_path)


def _w_scores(seeds, Rg, n_per, playoff):
    """Sims of a block of games (one playoff flag): per-sim home points and total."""
    r = simulate(seeds=seeds, params=_P, ratings=np.repeat(Rg, n_per, axis=0), playoff=playoff, log_sample=0,
                 record_snaps=False, record_usage=False)
    return r.score[:, 0].astype(float), r.total.astype(float)


def _blocks(playoff, n_per: int, workers: int):
    """Game index blocks, each with one playoff flag: about one block per worker (the engine runs 360 sims/s in
    2,000-sim batches vs 565 in 16,000), at most MAX_BLOCK_SIMS sims each (memory)."""
    playoff = np.asarray(playoff, bool)
    target = max(n_per, min(MAX_BLOCK_SIMS, -(-len(playoff) * n_per // workers)))
    out = []
    for flag in (False, True):
        g = np.flatnonzero(playoff == flag)
        if len(g):
            out += [(b, flag) for b in np.array_split(g, -(-len(g) * n_per // target)) if len(b)]
    return out


def par_scores(ex, R, n_per, seed, playoff) -> dict:
    """Same per-game home_pts / total as S.run_games(..., keep=False), computed across the pool."""
    G = len(R)
    seeds = S.sim_seeds(seed, G * n_per)
    hp, tot = np.zeros(G * n_per), np.zeros(G * n_per)
    futs = []
    for b, flag in _blocks(playoff, n_per, ex._max_workers):
        sl = (b[:, None] * n_per + np.arange(n_per)).ravel()
        futs.append((sl, ex.submit(_w_scores, seeds[sl], R[b], n_per, flag)))
    for sl, f in futs:
        hp[sl], tot[sl] = f.result()
    return {"home_pts": hp.reshape(G, n_per).mean(1), "total": tot.reshape(G, n_per).mean(1)}


def game_stats(PL: np.ndarray, TM: np.ndarray, side: int) -> dict:
    """Per-sim stats of one team in one game. PL (sims, 2, slots, stats), TM (sims, 2, team stats)."""
    v = {st: PL[:, side, 0, PS[st]] for st in QB_STATS}
    v["rb_carries"] = PL[:, side, RB_SLOTS, PS["rush_att"]].sum(1)
    v["dropbacks"] = TM[:, side, TS["dropbacks"]]
    # the engine never fills TS["designed_runs"]; its team rush_att counts designed runs and
    # scrambles (not kneels), so designed runs = rush_att - scrambles (the real data's definition)
    v["designed_runs"] = TM[:, side, TS["rush_att"]] - TM[:, side, TS["scrambles"]]
    v["pass_rate"] = v["dropbacks"] / np.maximum(v["dropbacks"] + v["designed_runs"], 1)
    return v


def _w_final(items, sims, flag):
    """Final sims for a block of games (one playoff flag); items = [(game row, seeds, Rg)]. Returns per game the
    summary and, per side and stat, the sim mean and percentiles."""
    seeds = np.concatenate([it[1] for it in items])
    Rr = np.concatenate([np.repeat(it[2][None], sims, axis=0) for it in items])
    r = simulate(seeds=seeds, params=_P, ratings=Rr, playoff=flag, log_sample=0, record_snaps=False, record_usage=False)
    out = []
    for k, it in enumerate(items):
        sl = slice(k * sims, (k + 1) * sims)
        M, T_ = r.margin[sl].astype(float), r.total[sl].astype(float)
        summ = {"wp": float((M > 0).mean() + 0.5 * (M == 0).mean()), "margin": float(M.mean()), "total": float(T_.mean())}
        sides = []
        for side in (0, 1):
            v = game_stats(r.player[sl], r.team[sl], side)
            sides.append({st: (float(x.mean()), np.percentile(x, PCT)) for st, x in v.items()})
        out.append((it[0], summ, sides))
    return out


# Each worker is replaced after this many blocks (user 2026-12-05: worker memory grew from about 1.1 to 1.8 GB over
# a 45 min final-mode run). A block is about one worker's share of an anchor iteration or a final pass, so a
# worker lives for about MAX_TASKS_PER_CHILD iterations; results don't depend on which process runs a block.
MAX_TASKS_PER_CHILD = 3
_JOB = None


def _kill_tree_on_exit() -> None:
    """Windows: put this process in a job object that kills every process in it when the last handle closes, so
    the pool workers end with the runner however it stops (kill, crash, Ctrl+C). Linux: see _init_worker."""
    global _JOB
    if os.name != "nt" or _JOB is not None:
        return
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]

    class BASIC(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

    class IO(ctypes.Structure):
        _fields_ = [(k, ctypes.c_uint64) for k in ("r", "w", "o", "rb", "wb", "ob")]

    class EXT(ctypes.Structure):
        _fields_ = [("Basic", BASIC), ("Io", IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    job = k32.CreateJobObjectW(None, None)
    info = EXT()
    info.Basic.LimitFlags = 0x2000          # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not job or not k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))             or not k32.AssignProcessToJobObject(job, k32.GetCurrentProcess()):
        print(f"warning: could not set up the kill-on-exit job object (error {ctypes.get_last_error()})")
        return
    _JOB = job                              # kept open for the life of the process (closing it kills the tree)


def make_pool(workers: int) -> ProcessPoolExecutor:
    os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    _kill_tree_on_exit()
    return ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(CFG,),
                               max_tasks_per_child=MAX_TASKS_PER_CHILD)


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
    sel = chg if which == "change" else (np.ones_like(chg) if which == "all" else ~chg)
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


def anchor_key(games, R, gap, rule, po, mode) -> str:
    """Cache key of a solved anchor shift: every input of the solve."""
    M = MODES[mode]
    sp, tl = games["spread_line"].cast(pl.Float64).to_numpy(), games["total_line"].cast(pl.Float64).to_numpy()
    return _hash("anchor", R, gap, rule, list(games["game_id"]), sp, tl, po, open(CFG, "rb").read(), SEED,
                 M["solve_sims"], M["iters"])


def cached_anchor(name: str, mode: str, full_control: bool = False):
    """(games, R with the QB term, shift, gap, d, W) for a job whose anchor shift is in the cache, else None."""
    _, _, anchored, rule = JOBS[name]
    games, R, shift, gap = select(name, full_control)
    po = (games["game_type"] != "REG").to_numpy()
    cf = OUT / "cache" / f"anchor_{anchor_key(games, R, gap, rule, po, mode)}.npz"
    if not anchored or not cf.exists():
        return None
    z = np.load(cf)
    return games, R, shift, gap, z["d"], z["W"]


def run_job(name: str, mode: str = "final", full_control: bool = False, log=print, ex=None) -> pl.DataFrame | None:
    which, s3, anchored, rule = JOBS[name]
    M = MODES[mode]
    T = {"job": name, "mode": mode}
    t = time.time()
    games, R, shift, gap = select(name, full_control)
    P = Params(CFG)
    po = (games["game_type"] != "REG").to_numpy()
    G = games.height
    sp, tl = games["spread_line"].cast(pl.Float64).to_numpy(), games["total_line"].cast(pl.Float64).to_numpy()
    akey = anchor_key(games, R, gap, rule, po, mode)
    okey = _hash("out", akey, anchored, s3, shift, M["sims"], CHUNK, PCT, STATS, "designed_runs=rush_att-scrambles")
    order = {g: i for i, g in enumerate(games["game_id"])}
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
                                iters=M["iters"], times=T["anchor_iter_s"], ex=ex)
            d = np.where(np.isfinite(d), d, 0.0)
            cf.parent.mkdir(parents=True, exist_ok=True)
            np.savez(cf, d=d, W=W)
    T["anchor_s"] = round(time.time() - t, 1)
    Ra = apply_shift(R, d, W)
    rows = []
    sims = M["sims"]
    t = time.time()
    # each game keeps the seeds S.run_games gave it in chunks of CHUNK games (SEED + chunk start); blocks of
    # games (across chunks) go to the workers
    seeds = np.concatenate([S.sim_seeds(SEED + a, (min(G, a + CHUNK) - a) * sims) for a in range(0, G, CHUNK)])
    futs = []
    for blk, flag in _blocks(po, sims, ex._max_workers if ex else 1):
        items = [(int(k), seeds[k * sims:(k + 1) * sims], Ra[k]) for k in blk]
        futs.append(_w_final(items, sims, flag) if ex is None else ex.submit(_w_final, items, sims, flag))
    done = 0
    for f in futs:
        for gi, summ, sides in (f if ex is None else f.result()):
            for side in (0, 1):
                base = {"game_id": games["game_id"][gi], "side": side,
                        "team": games["home_team" if side == 0 else "away_team"][gi], **summ,
                        "shift": float(d[gi, side]), "w_pass": float(W[gi, side]), "gap": float(gap[gi, side]),
                        "qb_term": float(shift[gi, side]) if s3 else 0.0}
                for st, (mu, q) in sides[side].items():
                    rows.append({**base, "stat": st, "mean": mu, **{f"p{p:02d}": float(y) for p, y in zip(PCT, q)}})
            done += 1
        log(f"  {name}: {done}/{G} games ({time.time() - t:.0f} s)")
    rows.sort(key=lambda r: (order[r["game_id"]], r["side"]))
    T["final_sims_s"] = round(time.time() - t, 1)
    T["games"], T["sims"] = G, sims
    out = pl.DataFrame(rows)
    out.write_parquet(out_dir / f"{name}.parquet")
    kf.write_text(okey)
    (out_dir / f"{name}.timing.json").write_text(json.dumps(T))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", choices=list(JOBS))
    ap.add_argument("--jobs", nargs="+", choices=list(JOBS), help=f"default: {' '.join(DEFAULT_JOBS)}")
    ap.add_argument("--all", action="store_true", help="every job, including the settled split variants")
    ap.add_argument("--mode", choices=list(MODES), default="screen")
    ap.add_argument("--full-control", action="store_true")
    ap.add_argument("--workers", type=int, default=WORKERS)
    a = ap.parse_args(argv)
    todo = [a.job] if a.job else (list(JOBS) if a.all else (a.jobs or DEFAULT_JOBS))
    workers = max(1, min(a.workers, int(free_mem_gb() // MEM_PER_WORKER_GB)))
    if workers < a.workers:
        print(f"only {free_mem_gb():.1f} GB free: {workers} workers instead of {a.workers}", flush=True)
    out_dir = OUT / a.mode
    out_dir.mkdir(parents=True, exist_ok=True)
    wall = {}
    t_all = time.time()
    with make_pool(workers) as ex:
        for j in todo:
            t0 = time.time()
            with open(out_dir / f"{j}.log", "w") as f:
                def log(*x, f=f):
                    print(*x, flush=True)
                    print(*x, file=f, flush=True)
                run_job(j, a.mode, a.full_control, log=log, ex=ex)
            wall[j] = time.time() - t0
    print(f"\nwall time {time.time() - t_all:.0f} s, jobs in sequence, {workers} workers each ({a.mode})")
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
