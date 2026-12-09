"""Saved website results: written by nflsim.site_precompute (the server job), read by the site.

The site never simulates and never calls The Odds API: it reads only these files.

Layout (NFLSIM_SITE_RESULTS, default nfl-sim/site_results):
  manifest.json                     what is saved, when, with which settings (written last, atomically)
  games/<game_id>/board.parquet     odds board of the configured books (site_odds)
  games/<game_id>/<mode>.sim.pkl.z  the simulated game (zlib), trimmed (per-simulation scores and player stats;
                                    used only to price a parlay slip; no model objects)
  games/<game_id>/<mode>.summary.json   numbers and charts of the Matchup tab
  games/<game_id>/<mode>.priced.parquet board rows with the model's chances (Props tab)
Every file is replaced atomically (written to a temp name, then renamed), so a reader never sees a
half-written file.
"""
from __future__ import annotations

import json
import os
import pickle
import zlib
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from . import app_support as A
from . import odds as O
from .markets import LOSS, PUSH, VOID, WIN, grade

ROOT = Path(__file__).resolve().parents[2]
RESULTS = Path(os.environ.get("NFLSIM_SITE_RESULTS", ROOT / "site_results"))
SCHEMA = 1


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def game_dir(game_id: str, root: Path | None = None) -> Path:
    return (root or RESULTS) / "games" / game_id


def _atomic_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def write_json(path: Path, obj) -> None:
    _atomic_bytes(path, json.dumps(obj, indent=1, default=_json_default).encode())


def _json_default(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (pd.Timestamp, datetime)):
        return x.isoformat()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


def read_json(path: Path):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, ValueError):
        return None


def load_manifest(root: Path | None = None) -> dict:
    m = read_json((root or RESULTS) / "manifest.json")
    return m or {"schema": SCHEMA, "games": {}}


def save_manifest(m: dict, root: Path | None = None) -> None:
    m["schema"] = SCHEMA
    m["updated_at"] = now_iso()
    write_json((root or RESULTS) / "manifest.json", m)


def manifest_stamp(root: Path | None = None) -> float:
    """Changes whenever the job writes: the site's cache key."""
    try:
        return ((root or RESULTS) / "manifest.json").stat().st_mtime
    except FileNotFoundError:
        return 0.0


# ── the simulated game, trimmed ───────────────────────────────────────────────
def _small_int(a: np.ndarray) -> np.ndarray:
    if a.dtype.kind in "iu" and a.size and a.min() >= np.iinfo(np.int16).min and a.max() <= np.iinfo(np.int16).max:
        return a.astype(np.int16)
    return a


def trim(g):
    """Drop what pricing a slip never reads (fitted models, per-drive logs); shrink int arrays."""
    sim = replace(g.sim, drive_log=None, drives=None,
                  home_score=_small_int(g.sim.home_score), away_score=_small_int(g.sim.away_score))
    ps = g.players
    stats = {side: {k: _small_int(v) for k, v in d.items()} for side, d in ps.stats.items()}
    players = replace(ps, stats=stats)
    return replace(g, sim=sim, players=players, team_model=None)


def save_sim(g, mode: str, root: Path | None = None) -> Path:
    p = game_dir(g.game_id, root) / f"{mode}.sim.pkl.z"
    _atomic_bytes(p, zlib.compress(pickle.dumps(trim(g), protocol=pickle.HIGHEST_PROTOCOL), 3))
    return p


def load_sim(game_id: str, mode: str, root: Path | None = None):
    """Our own job's file (trusted, never user input)."""
    p = game_dir(game_id, root) / f"{mode}.sim.pkl.z"
    if not p.exists():
        return None
    return pickle.loads(zlib.decompress(p.read_bytes()))


# ── Matchup-tab summary ───────────────────────────────────────────────────────
def _hist(x: np.ndarray, step: int = 3) -> dict:
    b = (np.floor(np.asarray(x, float) / step) * step).astype(int)
    v, c = np.unique(b, return_counts=True)
    return {int(k): int(n) for k, n in zip(v, c)}


def summary(g, names: dict | None = None, extra: dict | None = None) -> dict:
    s = g.sim
    m, t = s.margin.astype(float), s.total.astype(float)
    home, away = g.home_team, g.away_team
    winner = np.where(m > 0, home, np.where(m < 0, away, "Tie"))
    fr = g.feature_row
    names = names or {}
    pteam = {pid: tp.team for tp in g.players.teams.values() for pid in tp.ids}
    ppos = {pid: pos for tp in g.players.teams.values() for pid, pos in zip(tp.ids, tp.position)}
    out = {
        "game_id": g.game_id, "home": home, "away": away, "n_sims": int(g.n_sims),
        "home_wp": s.home_win_prob(), "home_pts": float(s.home_score.mean()),
        "away_pts": float(s.away_score.mean()), "margin": float(m.mean()), "total": float(t.mean()),
        "one_score": float((np.abs(m) <= 8).mean()), "blowout": float((np.abs(m) >= 17).mean()),
        "overtime": float(np.asarray(s.overtime).mean()), "drives": float(s.n_drives.mean()),
        "margin_hist": {w: _hist(m[winner == w]) for w in (home, away, "Tie")},
        "score_hist": {home: _hist(s.home_score), away: _hist(s.away_score)},
        "qb": {side: {"id": fr.get(f"{side}_qb_id"), "source": fr.get(f"{side}_qb_source"),
                      "name": names.get(fr.get(f"{side}_qb_id"), fr.get(f"{side}_qb_id"))}
               for side in ("home", "away")},
        "pteam": pteam, "ppos": ppos, "pslot": A.starter_slots(g.players.teams),
        "anchor": g.anchor, "missing": list(g.missing),
    }
    out.update(extra or {})
    return out


def save_summary(game_id: str, mode: str, s: dict, root: Path | None = None) -> None:
    write_json(game_dir(game_id, root) / f"{mode}.summary.json", s)


def load_summary(game_id: str, mode: str, root: Path | None = None) -> dict | None:
    return read_json(game_dir(game_id, root) / f"{mode}.summary.json")


# ── pricing the board on saved simulations ───────────────────────────────────
def leg_rates(g, leg) -> dict:
    x = grade(leg, g)
    w, p, v, l = ((x == k).mean() for k in (WIN, PUSH, VOID, LOSS))
    dec = 1 - p - v
    return {"p_win": float(w), "p_push": float(p), "p_void": float(v), "p_loss": float(l),
            "p_win_given_decided": float(w / dec) if dec > 0 else np.nan}


def price_board(g, board: pd.DataFrame) -> pd.DataFrame:
    """Board rows with the model's chance for every offered, priceable leg. Gap = model's chance
    minus the book's no-vig chance (book_p)."""
    b = board.copy()
    for c in ("p_win", "p_push", "p_void", "fair_american", "edge"):
        b[c] = np.nan
    ok = b["offered"] & b["priceable"]
    for i in b.index[ok]:
        r = leg_rates(g, b.at[i, "leg"])
        b.at[i, "p_win"], b.at[i, "p_push"], b.at[i, "p_void"] = r["p_win"], r["p_push"], r["p_void"]
        pd_ = r["p_win_given_decided"]
        b.at[i, "fair_american"] = float(O.fair_odds(pd_)["american"]) if 0 < pd_ < 1 else np.nan
        b.at[i, "edge"] = r["p_win"] - b.at[i, "book_p"]
    return b


def save_priced(game_id: str, mode: str, priced: pd.DataFrame, meta: dict, root: Path | None = None) -> None:
    from .site_odds import to_parquet
    d = game_dir(game_id, root)
    d.mkdir(parents=True, exist_ok=True)
    to_parquet(priced, d / f"{mode}.priced.parquet")
    write_json(d / f"{mode}.priced.json", meta)


def load_priced(game_id: str, mode: str, root: Path | None = None) -> tuple[pd.DataFrame, dict]:
    from .site_odds import from_parquet
    d = game_dir(game_id, root)
    p = d / f"{mode}.priced.parquet"
    if not p.exists():
        return pd.DataFrame(), {}
    return from_parquet(p), read_json(d / f"{mode}.priced.json") or {}


def save_board(game_id: str, board: pd.DataFrame, root: Path | None = None) -> None:
    from .site_odds import to_parquet
    d = game_dir(game_id, root)
    d.mkdir(parents=True, exist_ok=True)
    to_parquet(board, d / "board.parquet")


def load_board(game_id: str, root: Path | None = None) -> pd.DataFrame:
    from .site_odds import from_parquet
    p = game_dir(game_id, root) / "board.parquet"
    return from_parquet(p) if p.exists() else pd.DataFrame()


def board_fingerprint(board: pd.DataFrame) -> str:
    """Changes when any configured book's price or line changes."""
    import hashlib
    if board is None or board.empty:
        return ""
    cols = ["rid", "price", "book_p"] + sorted(c for c in board.columns if c.startswith("bk_"))
    s = board[cols].astype(str).sort_values("rid").to_csv(index=False)
    return hashlib.sha1(s.encode()).hexdigest()[:16]
