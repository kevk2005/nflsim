"""Counter-based random numbers: one independent stream per simulated game.

Draw k for sim i is a hash of (seed_i, k). A sim's draws depend only on its own seed and on how
many draws it has made, never on which other sims share the batch. So any sim replays exactly from
its recorded seed, alone or in any batch.
"""
from __future__ import annotations

import numpy as np

_M1 = np.uint64(0xBF58476D1CE4E5B9)
_M2 = np.uint64(0x94D049BB133111EB)
_G = np.uint64(0x9E3779B97F4A7C15)
_S30, _S27, _S31 = np.uint64(30), np.uint64(27), np.uint64(31)
_INV53 = 1.0 / (1 << 53)


def _mix(z: np.ndarray) -> np.ndarray:
    z = (z ^ (z >> _S30)) * _M1
    z = (z ^ (z >> _S27)) * _M2
    return z ^ (z >> _S31)


def sim_seeds(master_seed: int, n: int, offset: int = 0) -> np.ndarray:
    """Per-sim seeds derived from a master seed (sim i of a run always gets the same seed)."""
    with np.errstate(over="ignore"):
        idx = np.arange(offset, offset + n, dtype=np.uint64)
        return _mix(np.uint64(master_seed & 0xFFFFFFFFFFFFFFFF) * _G + idx * _M2 + _G)


class StreamRNG:
    def __init__(self, seeds: np.ndarray):
        self.seeds = np.asarray(seeds, dtype=np.uint64)
        self.ctr = np.zeros(len(self.seeds), dtype=np.uint64)

    def uniform(self, idx: np.ndarray, k: int = 1) -> np.ndarray:
        """k uniforms in (0,1) for each sim in idx -> shape (len(idx),) if k==1 else (len(idx), k)."""
        idx = np.asarray(idx)
        with np.errstate(over="ignore"):
            base = self.ctr[idx]
            ks = base[:, None] + np.arange(k, dtype=np.uint64)[None, :]
            z = _mix(self.seeds[idx][:, None] ^ _mix(ks * _G + _G))
            self.ctr[idx] = base + np.uint64(k)
        u = ((z >> np.uint64(11)).astype(np.float64) + 0.5) * _INV53
        return u[:, 0] if k == 1 else u
