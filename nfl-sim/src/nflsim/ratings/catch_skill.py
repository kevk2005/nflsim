"""Phase 2 skill rating: receiver catch skill (completion over expected on targets).

Unit: targets with an nflverse cp. Value per target: complete - cp (garbage time
x0.25). Separate from usage (target share). Prior: position average (WR / TE /
RB), fit on seasons before the holdout.

Use in the sim (option B): when a targeted pass is assigned to a receiver, the
likelihood of the play's result under each receiver is
    complete:   sigmoid(logit(cp_play) + r_i)
    incomplete: 1 - sigmoid(logit(cp_play) + r_i)
instead of the current raw catch rate (which mixes skill with how deep a
player is usually targeted).

Evaluation: log loss of each target's completion, p = sigmoid(logit(cp) +
scale * r / (cbar(1-cbar))), vs the current method's raw shrunk catch rate.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import polars as pl

from ..ingest import RAW
from .engine import RatingConfig, run

GARBAGE_W = 0.25


def targets(seasons=range(2016, 2027)) -> pd.DataFrame:
    out = []
    for s in seasons:
        f = RAW / "pbp" / f"{s}.parquet"
        if not f.exists():
            continue
        p = pl.read_parquet(f).filter(
            (pl.col("pass_attempt") == 1) & (pl.col("sack") == 0) & pl.col("cp").is_not_null()
            & pl.col("receiver_player_id").is_not_null() & (pl.col("two_point_attempt").fill_null(0) == 0)
        ).select(["game_id", "season", "game_date", "posteam", "receiver_player_id", "complete_pass", "cp",
                  "wp", "interception"]).to_pandas()
        out.append(p)
    a = pd.concat(out, ignore_index=True)
    a["gameday"] = pd.to_datetime(a["game_date"])
    a["c"] = a["complete_pass"].astype(float)
    a["w"] = np.where((a["wp"] > .9) | (a["wp"] < .1), GARBAGE_W, 1.0)
    a["resid"] = a["c"] - a["cp"]
    return a.rename(columns={"receiver_player_id": "player_id", "posteam": "team"})


def game_summaries(a: pd.DataFrame) -> pd.DataFrame:
    a = a.assign(wv=a["w"] * a["resid"], vv=a["w"] ** 2 * a["cp"] * (1 - a["cp"]))
    g = a.groupby(["player_id", "game_id", "gameday", "season", "team"]).agg(
        n=("w", "sum"), s=("wv", "sum"), v=("vv", "sum"), tg=("c", "size"), rec=("c", "sum")).reset_index()
    pos = pd.read_parquet(RAW / "players" / "players.parquet").set_index("gsis_id")["position"]
    g["position"] = g["player_id"].map(pos).replace({"FB": "RB"})
    return g.sort_values(["player_id", "gameday"]).reset_index(drop=True)


def fit_prior(g: pd.DataFrame, fit_through: int) -> dict:
    h = g[g["season"] <= fit_through]
    return (h.groupby("position")["s"].sum() / h.groupby("position")["n"].sum()).to_dict()


def rate_all(g: pd.DataFrame, cfg: RatingConfig, prior: dict) -> pd.Series:
    """Rating before each player-game, indexed by (player_id, game_id)."""
    vals, idx = [], []
    for pid, x in g.groupby("player_id", sort=False):
        pr = prior.get(x["position"].iloc[0], 0.0)
        r = run(x["n"], x["s"], x["v"], x["team"].to_numpy(), np.zeros(len(x)), cfg, pr)
        vals.append(r["est"][:-1])
        idx += list(zip([pid] * len(x), x["game_id"]))
    return pd.Series(np.concatenate(vals), index=pd.MultiIndex.from_tuples(idx, names=["player_id", "game_id"]))


def current_catch(g: pd.DataFrame, hl=6.0, season_carry=0.5, k=40.0, max_games=24) -> pd.Series:
    """The sim's current catch rate (raw receptions / targets, shrunk to position)."""
    pos_rate = (g.groupby("position")["rec"].sum() / g.groupby("position")["tg"].sum()).to_dict()
    vals, idx = [], []
    for pid, x in g.groupby("player_id", sort=False):
        tg, rc, se = x["tg"].to_numpy(float), x["rec"].to_numpy(float), x["season"].to_numpy()
        pr = pos_rate.get(x["position"].iloc[0], 0.62)
        for t in range(len(x)):
            k_ = np.arange(max(0, t - max_games), t)
            w = 0.5 ** ((t - 1 - k_) / hl) * season_carry ** (se[t] - se[k_])
            vals.append((np.sum(w * rc[k_]) + k * pr) / (np.sum(w * tg[k_]) + k))
        idx += list(zip([pid] * len(x), x["game_id"]))
    return pd.Series(vals, index=pd.MultiIndex.from_tuples(idx, names=["player_id", "game_id"]))


from functools import lru_cache  # noqa: E402

from ..ingest import PROCESSED  # noqa: E402

TABLE = PROCESSED / "ratings_catch_skill.parquet"


def build_table(verbose: bool = True) -> pd.DataFrame:
    """As-of table: each receiver's rating after each game he played."""
    from . import settings
    s = settings().get("catch_skill", {})
    keys = set(RatingConfig.__dataclass_fields__)
    cfg = RatingConfig(**{k: v for k, v in s.get("engine", {}).items() if k in keys})
    g = game_summaries(targets())
    prior = s.get("prior") or fit_prior(g, int(s.get("fit_through", 2023)))
    rows = []
    for pid, x in g.groupby("player_id", sort=False):
        r = run(x["n"], x["s"], x["v"], x["team"].to_numpy(), np.zeros(len(x)), cfg,
                prior.get(x["position"].iloc[0], 0.0))
        rows.append(pd.DataFrame({"player_id": pid, "after": x["gameday"].to_numpy(), "est": r["est"][1:]}))
    t = pd.concat(rows, ignore_index=True).sort_values(["player_id", "after"])
    t.to_parquet(TABLE, index=False)
    load_lookup.cache_clear()
    if verbose:
        print(f"ratings_catch_skill: {len(t)} rows, {t['player_id'].nunique()} receivers")
    return t


class CatchLookup:
    def __init__(self, t: pd.DataFrame):
        self.by = {k: v for k, v in t.groupby("player_id")}

    def get(self, player_id, cutoff) -> float:
        x = self.by.get(player_id)
        if x is None:
            return np.nan
        x = x[x["after"] < pd.Timestamp(cutoff)]
        return float(x["est"].iloc[-1]) if len(x) else np.nan


@lru_cache(maxsize=1)
def load_lookup() -> CatchLookup:
    return CatchLookup(pd.read_parquet(TABLE))
