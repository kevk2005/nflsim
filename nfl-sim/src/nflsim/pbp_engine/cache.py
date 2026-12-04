"""Disk cache and step timing for the fit -> simulate -> check cycle (workflow speed only; results are identical).

Cache keys always include the source code of the function that produces the value (and of the helpers it
names) plus, for data, the size and modification time of every raw file read. So a cached value is reused
only when neither the data nor the code that makes it has changed. Set PBP_NO_CACHE=1 to bypass.

Cache directory: data/cache/pbp_engine (git-ignored; safe to delete at any time).
Timing log:      data/cache/pbp_engine/timing_log.csv (one row per step; see ``python -m nflsim.pbp_engine.cache``).
"""
from __future__ import annotations

import csv
import datetime as dt
import functools
import hashlib
import inspect
import os
import pickle
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "data" / "cache" / "pbp_engine"
TIMING = DIR / "timing_log.csv"
RUN_ID = dt.datetime.now().strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}"


def enabled() -> bool:
    return os.environ.get("PBP_NO_CACHE", "") != "1"


def _h() -> "hashlib._Hash":
    return hashlib.blake2b(digest_size=16)


def src_key(*objs) -> str:
    """Hash of the source code of functions / modules."""
    h = _h()
    for o in objs:
        h.update(inspect.getsource(o).encode())
    return h.hexdigest()


def files_key(paths) -> str:
    h = _h()
    for p in sorted(map(Path, paths)):
        if p.exists():
            st = p.stat()
            h.update(f"{p.name}:{st.st_size}:{st.st_mtime_ns};".encode())
        else:
            h.update(f"{p.name}:missing;".encode())
    return h.hexdigest()


def value_key(*vals) -> str:
    """Hash of argument values (arrays by bytes, everything else by repr)."""
    h = _h()
    for v in vals:
        if isinstance(v, np.ndarray):
            a = np.ascontiguousarray(v)
            h.update(f"{a.dtype}{a.shape}".encode())
            h.update(a.data if a.dtype != object else repr(a.tolist()).encode())
        elif isinstance(v, (list, tuple)) and v and isinstance(v[0], np.ndarray):
            for x in v:
                h.update(value_key(x).encode())
        else:
            h.update(repr(v).encode())
    return h.hexdigest()


def _path(name: str, key: str, ext: str) -> Path:
    return DIR / name / f"{key}.{ext}"


def get_or_make(name: str, key: str, make, kind: str = "pickle"):
    """Return the cached value for (name, key), computing and storing it on a miss."""
    if not enabled():
        return make()
    p = _path(name, key, "parquet" if kind == "parquet" else "pkl")
    if p.exists():
        try:
            if kind == "parquet":
                import polars as pl
                return pl.read_parquet(p)
            with open(p, "rb") as f:
                return pickle.load(f)
        except Exception:
            pass
    out = make()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    if kind == "parquet":
        out.write_parquet(tmp)
    else:
        with open(tmp, "wb") as f:
            pickle.dump(out, f, protocol=pickle.HIGHEST_PROTOCOL)
    os.replace(tmp, p)
    return out


def memo(*deps):
    """Decorator: cache a pure fitting helper's result on disk by (its source, deps' source, argument values)."""
    def deco(fn):
        code = src_key(fn, *deps)

        @functools.wraps(fn)
        def w(*a, **kw):
            if not enabled():
                return fn(*a, **kw)
            key = value_key(code, *a, *sorted(kw.items()))
            return get_or_make(fn.__name__, key, lambda: fn(*a, **kw))
        w.__wrapped__ = fn
        return w
    return deco


# ------------------------------------------------------------------ timing
@contextmanager
def step(name: str, **info):
    """Time a step and append it to the timing log."""
    t0 = time.time()
    start = dt.datetime.now()
    try:
        yield
    finally:
        secs = time.time() - t0
        try:
            DIR.mkdir(parents=True, exist_ok=True)
            new = not TIMING.exists()
            with open(TIMING, "a", newline="") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["run", "command", "step", "start", "end", "seconds", "info"])
                w.writerow([RUN_ID, Path(sys.argv[0]).stem if sys.argv and sys.argv[0] else "", name,
                            start.isoformat(timespec="seconds"), dt.datetime.now().isoformat(timespec="seconds"),
                            round(secs, 2), ";".join(f"{k}={v}" for k, v in info.items())])
        except OSError:
            pass


def report(n_runs: int = 12) -> str:
    """Per-run step breakdown for the most recent runs, plus the idle gap before each run."""
    import polars as pl
    if not TIMING.exists():
        return "no timing log yet"
    t = pl.read_csv(TIMING, try_parse_dates=True)
    runs = (t.group_by("run").agg(pl.col("start").min(), pl.col("end").max(), pl.col("seconds").sum(),
                                  pl.col("command").first(), pl.col("info").first())
            .sort("start").tail(n_runs))
    lines = ["| Run start | Command | Steps (s) | Total (s) | Idle since previous run |", "|---|---|---|---:|---:|"]
    prev_end = None
    for r in runs.iter_rows(named=True):
        st = t.filter(pl.col("run") == r["run"])
        steps = ", ".join(f"{s} {v:.0f}" for s, v in zip(st["step"], st["seconds"]))
        idle = "" if prev_end is None else f"{(r['start'] - prev_end).total_seconds() / 60:.1f} min"
        lines.append(f"| {r['start']:%m-%d %H:%M:%S} | {r['command']} {r['info'] or ''} | {steps} | {r['seconds']:.0f} | {idle} |")
        prev_end = r["end"]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(int(sys.argv[1]) if len(sys.argv) > 1 else 12))
