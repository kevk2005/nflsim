"""QB rushing option for the drive model (plan: docs/qb_rush_fix_plan.md on stage3-qb, user 2026-12-13).

Off by default (`simulate_game(..., qb_rush=None)`): nothing here runs and results are unchanged.

R1, per-QB scramble rate: the drive templates come from any team, so every QB gets about the league scramble rate.
With R1 each simulated team's starter gets m = his walk-forward scramble rate / league rate:
  m < 1: each template scramble he is on the field for is kept with probability m; a dropped one becomes a targeted
         pass with the same yards (complete if the yards are positive, else incomplete; a TD becomes a passing TD).
  m > 1: each of his template passes (not intercepted) becomes a scramble with probability (m - 1) s / (1 - s),
         s = the game's template scramble share of dropbacks (expected share s * m); it keeps the pass's yards if
         complete, else takes yards from the game's own template scrambles; a passing TD becomes a rushing TD.
Drive outcomes, scores and kneels are unchanged.
His rate: scrambles / dropbacks from games before the cutoff, weight 0.5^(games back / 32), this and last season,
shrunk to the league rate (all seasons before the game's season) with K = 50 dropbacks: the constants of the v2.2
engine's [qb_scramble] (fit on 2019-22 starters, config/pbp_stage3.toml on stage3-qb), reused, not refit.

R2 = R1 + a QB-only designed-run yard prior: the yard bins of QB designed runs on <= 1 yard to go (sneaks,
short-yardage keepers) in the last 2 seasons before the cutoff, in place of the QB position average.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .ingest import PROCESSED

K_DB = 50.0          # [qb_scramble] K (dropbacks)
HALFLIFE = 32.0      # [qb_scramble] halflife (games)
CARRY = 1.0          # [qb_scramble] carry (last season's weight)
VARIANTS = (None, "R1", "R2", "R1b", "R2b")
LOW_RUN = 1.5      # R2b: designed carries a game over the last 10 games below this -> sneak prior
TABLE = PROCESSED / "qb_rush_games.parquet"


def build_table(pbp) -> pd.DataFrame:
    """Per QB-game: dropbacks (pass attempts + sacks + scrambles, no spikes), scrambles, and designed QB runs on
    <= 1 yard to go by RUSH_BINS bin (columns sb0..sb5)."""
    import polars as pl

    from .players import NUB, RUSH_BINS
    p = pbp.filter(pl.col("posteam").is_not_null() & (pl.col("two_point_attempt").fill_null(0) == 0)
                   & (pl.col("play_type") != "no_play"))
    p = p.with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32),
                       day=pl.col("game_date").cast(pl.Utf8))
    db = p.filter((pl.col("qb_dropback") == 1) & (pl.col("qb_spike").fill_null(0) == 0)).with_columns(
        qb_id=pl.coalesce("passer_player_id", "rusher_player_id")).drop_nulls("qb_id")
    t = db.group_by("game_id", "season", "day", pl.col("posteam").alias("team"), "qb_id").agg(
        dropbacks=pl.len(), scrambles=(pl.col("qb_scramble").fill_null(0) == 1).sum())
    run = p.filter((pl.col("play_type") == "run") & (pl.col("qb_scramble").fill_null(0) == 0)
                   & (pl.col("qb_kneel").fill_null(0) == 0) & (pl.col("ydstogo") <= 1)
                   & pl.col("rusher_player_id").is_not_null())
    qbs = set(t["qb_id"].to_list())
    run = run.filter(pl.col("rusher_player_id").is_in(list(qbs))).to_pandas()
    run["bin"] = np.digitize(run["yards_gained"].fillna(0), RUSH_BINS[1:-1])
    sb = (run.groupby(["game_id", "posteam", "rusher_player_id", "bin"]).size().unstack(fill_value=0)
          .reindex(columns=range(NUB), fill_value=0))
    sb.columns = [f"sb{i}" for i in range(NUB)]
    sb = sb.reset_index().rename(columns={"posteam": "team", "rusher_player_id": "qb_id"})
    out = t.to_pandas().merge(sb, on=["game_id", "team", "qb_id"], how="left")
    for i in range(NUB):
        out[f"sb{i}"] = out[f"sb{i}"].fillna(0).astype(int)
    out["day"] = pd.to_datetime(out["day"])
    return out.sort_values(["qb_id", "day", "game_id"]).reset_index(drop=True)


def read_table() -> pd.DataFrame:
    return pd.read_parquet(TABLE)


class QBRush:
    """Walk-forward lookups from the qb_rush_games table (only games dated before the cutoff are used)."""

    def __init__(self, table: pd.DataFrame):
        self.t = table
        self.by_qb = {k: v for k, v in table.groupby("qb_id")}
        self._league, self._prior = {}, {}

    def league(self, season: int) -> float:
        if season not in self._league:
            h = self.t[self.t["season"] < season]
            self._league[season] = float(h["scrambles"].sum() / max(h["dropbacks"].sum(), 1))
        return self._league[season]

    def rate(self, qb_id, cutoff, season: int) -> float:
        lg = self.league(season)
        h = self.by_qb.get(qb_id)
        if h is None:
            return lg
        h = h[(h["day"] < pd.Timestamp(cutoff)) & (season - h["season"] <= 1)]
        if h.empty:
            return lg
        age = np.arange(len(h) - 1, -1, -1)
        w = 0.5 ** (age / HALFLIFE) * np.where(h["season"].to_numpy() == season, 1.0, CARRY)
        x, n = float((w * h["scrambles"]).sum()), float((w * h["dropbacks"]).sum())
        return (x + K_DB * lg) / (n + K_DB)

    def league_window(self, cutoff, season: int) -> float:
        """R1b: pooled scrambles / dropbacks of all QB-games this season and last, dated before the cutoff."""
        h = self.t[(self.t["day"] < pd.Timestamp(cutoff)) & (season - self.t["season"] <= 1)]
        return float(h["scrambles"].sum() / max(h["dropbacks"].sum(), 1))

    def ratio(self, qb_id, cutoff, season: int, same_window: bool = False) -> float:
        den = self.league_window(cutoff, season) if same_window else self.league(season)
        return self.rate(qb_id, cutoff, season) / den

    def sneak_prior(self, cutoff, season: int) -> np.ndarray:
        key = (pd.Timestamp(cutoff), int(season))
        if key not in self._prior:
            from .players import NUB
            h = self.t[(self.t["day"] < key[0]) & (self.t["season"] >= season - 2)]
            c = np.array([h[f"sb{i}"].sum() for i in range(NUB)], float)
            self._prior[key] = (c + 1) / (c.sum() + NUB)
        return self._prior[key]


def adjust_plays(sk, sy, sc, si, std, on_field, m: float, rng) -> None:
    """R1 on one team's plays, in place. sk kind, sy yards, sc complete, si intercepted, std TD flag (all int arrays of
    the team's plays); on_field: plays the expected starter is on the field for; m: his scramble ratio."""
    from .players import PASS, PASS_NT, SCRAM
    if m == 1.0 or not on_field.any():
        return
    if m < 1.0:
        cand = np.flatnonzero(on_field & (sk == SCRAM))
        drop = cand[rng.random(cand.size) >= m]
        sk[drop] = PASS
        sc[drop] = (sy[drop] > 0).astype(sc.dtype)
        sy[drop] = np.where(sy[drop] > 0, sy[drop], 0)
        return
    n_scr = int((sk == SCRAM).sum())
    n_db = int(((sk == SCRAM) | (sk == PASS) | (sk == PASS_NT)).sum())
    if n_scr == 0 or n_db == n_scr:
        return
    s = n_scr / n_db
    p_add = min(1.0, (m - 1.0) * s / (1.0 - s))
    cand = np.flatnonzero(on_field & ((sk == PASS) | (sk == PASS_NT)) & (si == 0))
    conv = cand[rng.random(cand.size) < p_add]
    if conv.size == 0:
        return
    pool = sy[sk == SCRAM]
    inc = conv[sc[conv] == 0]
    sy[inc] = rng.choice(pool, inc.size) if inc.size else sy[inc]
    std[inc] = 0
    sk[conv] = SCRAM
    sc[conv] = 0
