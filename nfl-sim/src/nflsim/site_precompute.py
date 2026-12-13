"""Server job: simulate every game on the slate in both Modes at a fixed sim count and seed, price
the configured books' markets on those simulations, and save it all for the website (site_results).

    python -m nflsim.site_precompute                 # what the cron runs: only what changed
    python -m nflsim.site_precompute --plan          # print what would run, change nothing
    python -m nflsim.site_precompute --force         # re-simulate the whole slate
    python -m nflsim.site_precompute --games 2026_14_PIT_JAX --force

What re-runs:
  * both Modes, every game, when the model data changes (the daily 11:00 UTC refresh writes
    data/processed/refresh_log.json), or when n_sims / seed / JOB_VERSION change;
  * market_anchored for a game whose anchor line moved (median spread or total of the configured
    books' latest snapshots);
  * repricing only (no simulation) for a game whose configured books' prices changed.
Games that have kicked off are never touched again: their last pre-kickoff results stay.

Guards: quiet windows and the memory floor from config/site.toml [job]; a lock so two runs never
overlap. A run that is deferred by a guard does the work on the next run (the cron repeats).
Reads saved odds snapshots only (never The Odds API). One JSON line per run in
<results>/runs.jsonl: seconds, peak memory, what ran and what was deferred.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import site_odds as SO
from . import site_results as SR
from .ingest import PROCESSED

JOB_VERSION = 1           # bump when the simulation code changes in a way that needs a full re-run
ODDS_DIR = Path(os.environ.get("NFLSIM_SITE_ODDS_DIR", SR.ROOT / "data" / "forward_odds"))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ── guards ────────────────────────────────────────────────────────────────────
def quiet_state(now: pd.Timestamp, windows: list[dict]) -> str:
    """'full' inside a window with no light work allowed, 'light' inside one that allows repricing,
    '' outside every window."""
    state = ""
    hm = now.hour * 60 + now.minute
    for w in windows:
        if "days" in w and DAYS[now.weekday()] not in w["days"]:
            continue
        a, b = w["time"].split("-")
        lo = int(a[:2]) * 60 + int(a[3:]); hi = int(b[:2]) * 60 + int(b[3:])
        if lo <= hm < hi:
            if not w.get("light"):
                return "full"
            state = "light"
    return state


def free_gb() -> float | None:
    """MemAvailable + SwapFree (Linux); None where /proc/meminfo doesn't exist."""
    try:
        kv = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
    except OSError:
        return None
    return (kv.get("MemAvailable", 0) + kv.get("SwapFree", 0)) / 2**20


def peak_gb() -> float:
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20     # KB on Linux
    except ImportError:
        import ctypes
        import ctypes.wintypes as w

        class PMC(ctypes.Structure):
            _fields_ = [("cb", w.DWORD), ("f", w.DWORD), ("peak", ctypes.c_size_t)] + \
                       [(f"x{i}", ctypes.c_size_t) for i in range(7)]
        k, p = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        k.GetCurrentProcess.restype = ctypes.c_void_p
        p.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), w.DWORD]
        m = PMC(); m.cb = ctypes.sizeof(m)
        p.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(m), m.cb)
        return m.peak / 2**30


class Lock:
    def __init__(self, path: Path):
        self.path, self.f = path, None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.path, "w")
        try:
            import fcntl
            fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except ImportError:
            pass
        except BlockingIOError:
            self.f.close()
            raise RuntimeError("another site_precompute run holds the lock")
        return self

    def __exit__(self, *a):
        self.f.close()


# ── inputs ────────────────────────────────────────────────────────────────────
def load_games() -> pd.DataFrame:
    from .app_support import kickoff_utc
    g = pd.read_parquet(PROCESSED / "games.parquet")
    g["kickoff"] = [kickoff_utc(a, b) for a, b in zip(g["gameday"], g["gametime"])]
    return g


def slate(games: pd.DataFrame, now: pd.Timestamp, only: list[str] | None = None) -> pd.DataFrame:
    """Games not yet kicked off in the week of the next kickoff (or the games asked for)."""
    if only:
        return games[games["game_id"].isin(only)]
    up = games[games["kickoff"].notna() & (games["kickoff"] > now)]
    if up.empty:
        return up
    nxt = up.sort_values("kickoff").iloc[0]
    return up[(up["season"] == nxt["season"]) & (up["week"] == nxt["week"])].sort_values(["kickoff", "game_id"])


def load_odds(odds_dir: Path, seasons: set[int]) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Saved snapshots: the server's odds collection (<odds_dir>/<season>/market_lines|props.parquet,
    every book) plus the older processed snapshots. Props get player ids (exact name match on the
    game's two teams, odds_feed.PlayerMapper). Returns lines, props, latest pull time."""
    from .app_support import load_snapshots
    lines, props = load_snapshots()
    L, P = [lines] if len(lines) else [], [props] if len(props) else []
    for s in sorted(seasons):
        lp, pp = odds_dir / str(s) / "market_lines.parquet", odds_dir / str(s) / "market_props.parquet"
        if lp.exists():
            L.append(pd.read_parquet(lp))
        if pp.exists():
            P.append(_map_props(pd.read_parquet(pp)))
    lines = pd.concat(L, ignore_index=True) if L else pd.DataFrame()
    props = pd.concat(P, ignore_index=True) if P else pd.DataFrame()
    for d in (lines, props):
        if len(d):
            d["commence_time"] = pd.to_datetime(d["commence_time"], utc=True)
            d["pulled_at"] = pd.to_datetime(d["pulled_at"], utc=True)
    if len(lines):
        lines = lines.drop_duplicates(["pull_id", "event_id", "book", "market", "outcome", "point"], keep="last")
    if len(props):
        props = props.drop_duplicates(["pull_id", "event_id", "book", "market_key", "player_raw", "side", "point"],
                                      keep="last")
    last = max([d["pulled_at"].max() for d in (lines, props) if len(d)], default=pd.NaT)
    return lines, props, ("" if pd.isna(last) else pd.Timestamp(last).isoformat())


def _map_props(p: pd.DataFrame) -> pd.DataFrame:
    """Collection-format props (no player ids) -> the site's snapshot format."""
    from .odds_feed import PlayerMapper, load_schedule
    p = p.copy()
    p["market"] = p["stat"] if "stat" in p else p["market_key"].map(SO._base_key)
    p["source"] = p.get("source", "live")
    p["snapshot_ts"] = pd.NaT
    sched = load_schedule().set_index("game_id")
    mapper = PlayerMapper()
    ids = {}
    for (gid, raw, mkt), _ in p.groupby(["game_id", "player_raw", "market"]):
        if gid in sched.index:
            g = sched.loc[gid]
            ids[(gid, raw, mkt)] = mapper.match(raw, gid, int(g["season"]), (g["home_team"], g["away_team"]), mkt)[0]
    p["player_id"] = [ids.get(k) for k in zip(p["game_id"], p["player_raw"], p["market"])]
    return p


def data_stamp() -> str:
    from .refresh import last_refresh
    lr = last_refresh()
    return (lr or {}).get("finished_at", "")


def best_qb_exits() -> bool:
    p = PROCESSED / "prop_wf_best.json"
    best = json.loads(p.read_text()) if p.exists() else {}
    return best.get("qb_exits", "on") == "on"


# ── the run ───────────────────────────────────────────────────────────────────
def plan(manifest: dict, games: pd.DataFrame, boards: dict, cfg: dict, dstamp: str, force: bool) -> list[dict]:
    """One item per (game, mode) that needs a simulation, and per game whose prices changed."""
    sim = cfg.get("sim", {})
    n, seed = int(sim.get("n_sims", 10000)), int(sim.get("seed", 0))
    out = []
    for r in games.itertuples():
        e = manifest["games"].get(r.game_id, {})
        cons = SO.consensus(boards[r.game_id], r.home_team, r.away_team)
        line = [cons["home_spread"], cons["total"]]
        for mode in sim.get("modes", ["independent", "market_anchored"]):
            prev = e.get("modes", {}).get(mode)
            why = ("forced" if force else "new" if prev is None
                   else "settings" if (prev.get("n_sims"), prev.get("seed"), prev.get("job_version")) != (n, seed, JOB_VERSION)
                   else "data refresh" if prev.get("data_refreshed_at") != dstamp
                   else "line moved" if mode == "market_anchored" and prev.get("anchor_line") != line
                   else "")
            if why:
                out.append({"game_id": r.game_id, "mode": mode, "kind": "sim", "why": why, "line": line})
        if SR.board_fingerprint(boards[r.game_id]) != e.get("board_fp"):
            out.append({"game_id": r.game_id, "mode": None, "kind": "price", "why": "odds changed", "line": line})
    return out


def run(args) -> dict:
    t0 = time.time()
    cfg = SO.load_config()
    if args.n_sims:
        cfg.setdefault("sim", {})["n_sims"] = int(args.n_sims)
    bks = SO.books(cfg)
    sim_cfg, job_cfg = cfg.get("sim", {}), cfg.get("job", {})
    n, seed = int(sim_cfg.get("n_sims", 10000)), int(sim_cfg.get("seed", 0))
    pshock = float(sim_cfg.get("pass_shock", 0.0))   # per-game passing shock sd; 0 = off (overnight P1)
    modes = list(sim_cfg.get("modes", ["independent", "market_anchored"]))
    now = pd.Timestamp(args.now) if args.now else pd.Timestamp.now(tz="UTC")
    root = Path(args.out) if args.out else SR.RESULTS
    log = {"started_at": now.isoformat(), "sims": [], "priced": [], "deferred": "", "books": bks}

    qs = "" if args.no_guard else quiet_state(now, job_cfg.get("quiet", []))
    if qs == "full":
        log["deferred"] = "quiet window"
        return _finish(log, t0, root, args)

    manifest = SR.load_manifest(root)
    games = load_games()
    sl = slate(games, now, args.games)
    if sl.empty:
        log["deferred"] = "no upcoming games"
        return _finish(log, t0, root, args)
    lines, props, odds_last = load_odds(Path(args.odds_dir) if args.odds_dir else ODDS_DIR, set(sl["season"].astype(int)))
    boards = {r.game_id: SO.site_board(r.game_id, lines, props, r.home_team, r.away_team, bks, as_of=now)
              for r in sl.itertuples()}
    del lines, props
    dstamp = data_stamp()
    todo = plan(manifest, sl, boards, cfg, dstamp, args.force)
    log["plan"] = [{k: v for k, v in t.items() if k != "line"} for t in todo]
    if args.plan:
        print(json.dumps(log["plan"], indent=1))
        return log

    sims = [t for t in todo if t["kind"] == "sim"]
    if sims and qs == "light":
        log["deferred"] = f"{len(sims)} simulations: quiet window (repricing only)"
        sims = []
    fg = None if args.no_guard else free_gb()
    if sims and fg is not None and fg < float(job_cfg.get("min_free_gb", 1.5)):
        log["deferred"] = f"{len(sims)} simulations: only {fg:.2f} GB RAM+swap free"
        sims = []

    ctx = names = None
    if sims:
        from .pipeline import load_context, player_names, simulate_game
        ctx, names = load_context(), player_names()
        qbx = best_qb_exits()
    reprice = {t["game_id"] for t in todo if t["kind"] == "price"}
    for k, t in enumerate(sims):
        gid, mode = t["game_id"], t["mode"]
        if not args.no_guard and not args.now and quiet_state(pd.Timestamp.now(tz="UTC"), job_cfg.get("quiet", [])):
            log["deferred"] = f"{len(sims) - k} simulations: a quiet window started during the run"
            break
        ts = time.time()
        sp, tot = t["line"]
        kw = {"home_spread": sp, "total": tot} if mode == "market_anchored" else {}
        g = simulate_game(ctx, gid, n, seed=seed, mode=mode, qb_exits=qbx, pass_shock=pshock, **kw)
        if mode == "market_anchored":
            _label_anchor(g, bks, boards[gid])
        SR.save_sim(g, mode, root)
        SR.save_summary(gid, mode, SR.summary(g, names, {"run_at": SR.now_iso(), "mode": mode}), root)
        e = manifest["games"].setdefault(gid, {})
        e.setdefault("modes", {})[mode] = {
            "run_at": SR.now_iso(), "n_sims": n, "seed": seed, "job_version": JOB_VERSION,
            "data_refreshed_at": dstamp, "anchor_line": t["line"], "qb_exits": qbx,
            "fell_back": (g.anchor or {}).get("mode") != mode}
        _price(gid, mode, g, boards[gid], manifest, root, odds_last)
        log["sims"].append({"game_id": gid, "mode": mode, "why": t["why"], "s": round(time.time() - ts, 1)})
        del g
        reprice.add(gid)
        _write_manifest(manifest, sl, gid, boards, bks, odds_last, root, n, seed)   # progress visible as it goes

    for gid in sorted(reprice):
        for mode in modes:
            if any(s["game_id"] == gid and s["mode"] == mode for s in log["sims"]):
                continue
            g = SR.load_sim(gid, mode, root)
            if g is None:
                continue
            _price(gid, mode, g, boards[gid], manifest, root, odds_last)
            log["priced"].append({"game_id": gid, "mode": mode})
        _write_manifest(manifest, sl, gid, boards, bks, odds_last, root, n, seed)
    return _finish(log, t0, root, args)


def _label_anchor(g, bks, board) -> None:
    """simulate_game calls an explicitly passed line 'from user'; say where it came from."""
    t = pd.to_datetime(board["snapshot_time"], utc=True).max() if len(board) else None
    src = f"median line of {SO.books_text(bks)}" + (f" (odds as of {t:%Y-%m-%d %H:%M} UTC)" if t is not None else "")
    if g.anchor and "source" in g.anchor:
        g.anchor["source"] = g.anchor["source"].replace("from user", "from " + src)
    g.missing[:] = [m.replace("from user", "from " + src) for m in g.missing]


def _price(gid, mode, g, board, manifest, root, odds_last) -> None:
    priced = SR.price_board(g, board) if len(board) else board
    cons = SO.consensus(board, g.home_team, g.away_team)
    tot = cons["total"]
    meta = {"priced_at": SR.now_iso(), "odds_pulled_at": odds_last,
            "odds_as_of": (pd.to_datetime(board["snapshot_time"], utc=True).max().isoformat() if len(board) else None),
            "book_total": tot, "p_over_book_total": float((g.sim.total > tot).mean()) if tot is not None else None}
    SR.save_priced(gid, mode, priced, meta, root)


def _write_manifest(manifest, sl, gid, boards, bks, odds_last, root, n, seed) -> None:
    r = sl.set_index("game_id").loc[gid]
    board = boards[gid]
    SR.save_board(gid, board, root) if len(board) else None
    e = manifest["games"].setdefault(gid, {})
    e.update({"season": int(r["season"]), "week": int(r["week"]), "home": r["home_team"], "away": r["away_team"],
              "kickoff": r["kickoff"].isoformat() if r["kickoff"] is not None else None,
              "board_fp": SR.board_fingerprint(board), "priced_at": SR.now_iso(),
              "odds_as_of": (pd.to_datetime(board["snapshot_time"], utc=True).max().isoformat() if len(board) else None),
              "lines": SO.consensus(board, r["home_team"], r["away_team"])})
    manifest.update({"books": bks, "n_sims": n, "seed": seed, "odds_pulled_at": odds_last,
                     "data_refreshed_at": data_stamp()})
    SR.save_manifest(manifest, root)


def _finish(log, t0, root, args) -> dict:
    log["seconds"] = round(time.time() - t0, 1)
    log["peak_gb"] = round(peak_gb(), 2)
    if not args.plan:
        p = Path(root) / "runs.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a") as f:
            f.write(json.dumps(log, default=str) + "\n")
    print(json.dumps({k: v for k, v in log.items() if k != "plan"}, default=str))
    return log


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Precompute the website's simulations and prices")
    ap.add_argument("--plan", action="store_true", help="print what would run; change nothing")
    ap.add_argument("--force", action="store_true", help="re-simulate every slate game in every Mode")
    ap.add_argument("--games", nargs="*", help="only these game ids (still skips nothing that changed)")
    ap.add_argument("--no-guard", action="store_true", help="ignore quiet windows and the memory floor")
    ap.add_argument("--odds-dir", help=f"saved odds collection (default {ODDS_DIR})")
    ap.add_argument("--out", help=f"results folder (default {SR.RESULTS})")
    ap.add_argument("--now", help="pretend it is this UTC time (testing)")
    ap.add_argument("--n-sims", type=int, help="override config/site.toml [sim] n_sims (testing)")
    a = ap.parse_args(argv)
    root = Path(a.out) if a.out else SR.RESULTS
    try:
        with Lock(root / ".lock"):
            run(a)
    except RuntimeError as e:
        print(f"[site_precompute] {e}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
