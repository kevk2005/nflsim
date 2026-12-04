"""Weighted player / team ratings (rating-system task). All off by default.

Switches and fitted settings live in config/ratings.toml. The sim only reads
precomputed tables (data/processed/ratings_*.parquet), built by build_tables()
in the daily refresh and the backtests.
"""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from functools import lru_cache
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[3] / "config" / "ratings.toml"


@dataclass(frozen=True)
class Ratings:
    qb_accuracy: bool = False
    target_share: bool = False
    catch_skill: bool = False

    def any(self) -> bool:
        return any(getattr(self, f.name) for f in fields(self))

    def tag(self) -> str:
        return "+".join(f.name for f in fields(self) if getattr(self, f.name)) or "none"

    @classmethod
    def parse(cls, spec: str | None) -> "Ratings":
        if not spec or spec == "none":
            return cls()
        names = {f.name for f in fields(cls)}
        on = [x.strip() for x in spec.split(",") if x.strip()]
        bad = [x for x in on if x not in names]
        if bad:
            raise ValueError(f"unknown ratings {bad}; known: {sorted(names)}")
        return cls(**{x: True for x in on})


@lru_cache(maxsize=1)
def settings() -> dict:
    return tomllib.loads(CONFIG.read_text()) if CONFIG.exists() else {}


def load_ratings() -> Ratings:
    sw = settings().get("ratings", {})
    return Ratings(**{f.name: bool(sw.get(f.name, False)) for f in fields(Ratings)})


def override(section: str, **kw) -> None:
    """Backtests only: change fitted settings in memory (e.g. sim_mode, sim_mult)."""
    settings().setdefault(section, {}).update(kw)


def qb_accuracy_value(player_id, cutoff, team) -> float:
    """Scaled rating (completion over expected, probability units) as of a cutoff."""
    if not player_id:
        return 0.0
    import numpy as np
    from .qb_accuracy import draft_group, load_lookup
    s = settings().get("qb_accuracy", {})
    r = load_lookup().get(player_id, cutoff, team)
    if not np.isfinite(r):
        r = float(s.get("prior", {}).get(draft_group([player_id]).iloc[0], 0.0))
    return float(s.get("scale", 1.0)) * float(s.get("sim_mult", 1.0)) * r


def qb_accuracy_shift(player_id, cutoff, team) -> float:
    """Completion log-odds shift for a QB as of a cutoff (0 if not rated)."""
    cbar = float(settings().get("qb_accuracy", {}).get("cbar", 0.65))
    return qb_accuracy_value(player_id, cutoff, team) / (cbar * (1 - cbar))


def qb_accuracy_mode() -> str:
    """additive: add the rating on top of the borrowed drives; target: add only the
    gap between the rating and what the drives already give (no double count)."""
    return settings().get("qb_accuracy", {}).get("sim_mode", "additive")


def catch_skill_shift(player_id, cutoff, position) -> float:
    """Receiver catch skill as a completion log-odds shift (prior if unrated)."""
    import numpy as np
    from .catch_skill import load_lookup
    s = settings().get("catch_skill", {})
    r = load_lookup().get(player_id, cutoff)
    if not np.isfinite(r):
        r = float(s.get("prior", {}).get("RB" if position == "FB" else position, 0.0))
    cbar = float(s.get("cbar", 0.65))
    return float(s.get("scale", 1.0)) * r / (cbar * (1 - cbar))


def build_tables(verbose: bool = True) -> None:
    """Rebuild the precomputed rating tables from config/ratings.toml settings."""
    from . import catch_skill, qb_accuracy, target_share
    qb_accuracy.build_table(verbose=verbose)
    target_share.build_table(verbose=verbose)
    catch_skill.build_table(verbose=verbose)
