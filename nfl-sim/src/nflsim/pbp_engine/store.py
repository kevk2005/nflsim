"""Store simulation results compactly and replay any stored sim from its seed.

Per sim (all sims): seed, final score (home, away), every team stat and every player-slot stat line.
Full play logs only for a sample (default 20 per game, set by ``simulate(log_sample=...)``); any other
sim's log is regenerated on demand with ``replay(seed)``, which is exact because each sim's random
stream depends only on its own seed.

Margin and total are derived (home - away, home + away) rather than stored twice.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .engine import ALL_SLOTS, PSTATS, TSTATS, Params, SimResult, simulate


def _compact(a: np.ndarray) -> np.ndarray:
    """int16 when every value is a whole number that fits, else float32."""
    r = np.rint(a)
    if np.allclose(a, r) and np.abs(r).max(initial=0) < 32767:
        return r.astype(np.int16)
    return a.astype(np.float32)


def save(r: SimResult, path: str | Path, meta: dict | None = None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    m = {"tstats": TSTATS, "pstats": PSTATS, "slots": ALL_SLOTS, "fit": Params().c["meta"], **(meta or {})}
    np.savez_compressed(
        path,
        seeds=r.seeds.astype(np.uint64),
        score=r.score.astype(np.int16),
        ot=r.ot,
        team=_compact(r.team),
        player=_compact(r.player),
        logs=np.array(json.dumps({str(k): v for k, v in r.logs.items()})),
        meta=np.array(json.dumps(m, default=str)),
    )
    return path


def load(path: str | Path) -> dict:
    z = np.load(path, allow_pickle=False)
    out = {k: z[k] for k in ("seeds", "score", "ot", "team", "player")}
    out["margin"] = out["score"][:, 0].astype(int) - out["score"][:, 1]
    out["total"] = out["score"].sum(1).astype(int)
    out["logs"] = {int(k): v for k, v in json.loads(str(z["logs"])).items()}
    out["meta"] = json.loads(str(z["meta"]))
    return out


def replay(seed: int, params: Params | None = None, trace: bool = False) -> SimResult:
    """Re-run one sim from its stored seed (identical score, stats and play log)."""
    return simulate(seeds=np.array([seed], np.uint64), params=params, log_sample=1, trace=trace)
