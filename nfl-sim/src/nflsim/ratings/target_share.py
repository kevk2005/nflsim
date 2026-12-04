"""Phase 2 usage rating: target share.

Natural unit: share of the team's targets while the player is active. Engine
inputs per player-game: n = team targets, s = player targets (optionally
"vacated-share adjusted": when usual teammates were out, the player's share in
that game is deflated by (1 - their usual combined share), so a fill-in game
doesn't read as a permanent role change; the sim re-inflates shares over the
active players at game time).

Prior: average share for the player's pregame role (position x depth-chart rank,
from the two previous seasons). Event resets (fitted carry-over): team change,
change of the team's expected starting QB.

Evaluation: for every team-game, the players who actually played get shares
est_i / sum(est over them); score = multinomial log loss per target. Baseline =
the sim's current hand-set formula (players.fit_team_players: half-life 6 games,
season carry 0.5, k_share 60, last 24 games).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..ingest import PROCESSED
from ..players import ROLE_CAP, UNLISTED
from .engine import RatingConfig, run_ctx


def _role(pos, rank):
    r = int(rank) if pd.notna(rank) else UNLISTED
    return f"{pos}{min(r, ROLE_CAP.get(pos, 1)) if r != UNLISTED else 'U'}"


def inputs() -> pd.DataFrame:
    pg = pd.read_parquet(PROCESSED / "player_games.parquet")
    pg = pg[pg["position"].isin(["WR", "TE", "RB", "FB"])].copy()
    roles = pd.read_parquet(PROCESSED / "roles.parquet")
    pg = pg.merge(roles[["game_id", "team", "player_id", "rank"]], on=["game_id", "team", "player_id"], how="left")
    pg["role"] = [_role(p, r) for p, r in zip(pg["position"], pg["rank"])]
    gf = pd.read_parquet(PROCESSED / "game_features.parquet")
    qb = pd.concat([gf[["game_id", "home_team", "home_qb_id"]].set_axis(["game_id", "team", "qb"], axis=1),
                    gf[["game_id", "away_team", "away_qb_id"]].set_axis(["game_id", "team", "qb"], axis=1)])
    pg = pg.merge(qb, on=["game_id", "team"], how="left")
    pg["qb"] = pg["qb"].fillna("?")
    pg = pg.sort_values(["gameday", "game_id"]).reset_index(drop=True)
    pg["share"] = pg["targets"] / pg["team_targets"].clip(lower=1)
    pg["missing"] = vacated(pg)
    # role prior per season from the two previous seasons (no leakage)
    pri = {}
    for s in sorted(pg["season"].unique()):
        h = pg[(pg["season"] < s) & (pg["season"] >= s - 2)]
        pri[s] = h.groupby("role")["share"].mean().to_dict() if len(h) else {}
    lg = pg.groupby("role")["share"].mean().to_dict()
    pg["prior"] = [pri[s].get(r, lg.get(r, 0.02)) for s, r in zip(pg["season"], pg["role"])]
    return pg


def vacated(pg: pd.DataFrame, look=4, trail=8) -> np.ndarray:
    """Combined usual target share of teammates who were out this game: players who
    played in 2+ of the team's previous `look` games this season but not this
    one, each at his mean share over his previous `trail` games for the team."""
    out = np.zeros(len(pg))
    for (team, season), x in pg.groupby(["team", "season"], sort=False):
        games = list(dict.fromkeys(x.sort_values("gameday")["game_id"]))
        by_game = {g: x[x["game_id"] == g] for g in games}
        hist = {}
        for i, g in enumerate(games):
            cur = by_game[g]
            prev = games[max(0, i - look):i]
            cnt = {}
            for pg_ in prev:
                for pid in by_game[pg_]["player_id"]:
                    cnt[pid] = cnt.get(pid, 0) + 1
            here = set(cur["player_id"])
            miss = sum(np.mean(hist[p][-trail:]) for p, c in cnt.items()
                       if c >= 2 and p not in here and p in hist)
            out[cur.index.to_numpy()] = min(miss, 0.6)
            for pid, sh in zip(cur["player_id"], cur["share"]):
                hist.setdefault(pid, []).append(sh)
    return out


def rate_all(pg: pd.DataFrame, cfg: RatingConfig, qb_carry=1.0, team_carry=1.0, adjust=True) -> np.ndarray:
    """Estimate before every player-game (aligned with pg rows)."""
    est = np.full(len(pg), np.nan)
    s_col = pg["targets"] * (1 - pg["missing"]) if adjust else pg["targets"]
    for pid, x in pg.groupby("player_id", sort=False):
        n = x["team_targets"].to_numpy(float)
        s = s_col.loc[x.index].to_numpy(float)
        p0 = np.maximum(x["prior"].to_numpy(), 0.05)
        v = n * p0 * (1 - p0)
        team = x["team"].to_numpy()
        qb = x["qb"].to_numpy()
        ctx = [(team, np.concatenate([team, team[-1:]]), team_carry),
               (qb, np.concatenate([qb, qb[-1:]]), qb_carry)]
        prior = np.concatenate([x["prior"].to_numpy(), x["prior"].to_numpy()[-1:]])
        r = run_ctx(n, s, v, ctx, cfg, prior)
        est[x.index.to_numpy()] = r["est"][:-1]
    return est


def current_method(pg: pd.DataFrame, hl=6.0, season_carry=0.5, k=60.0, max_games=24) -> np.ndarray:
    """The sim's current formula, for the baseline."""
    est = np.full(len(pg), np.nan)
    for pid, x in pg.groupby("player_id", sort=False):
        n = x["team_targets"].to_numpy(float)
        tg = x["targets"].to_numpy(float)
        se = x["season"].to_numpy()
        pr = x["prior"].to_numpy()
        for t in range(len(x)):
            lo = max(0, t - max_games)
            k_ = np.arange(lo, t)
            w = 0.5 ** ((t - 1 - k_) / hl) * season_carry ** (se[t] - se[k_])
            est[x.index[t]] = (np.sum(w * tg[k_]) + k * pr[t]) / (np.sum(w * n[k_]) + k)
    return est


def evaluate(pg: pd.DataFrame, est: np.ndarray, mask: np.ndarray) -> float:
    """Multinomial log loss per target over team-games in `mask` (players who played)."""
    d = pd.DataFrame({"g": pg["game_id"], "t": pg["team"], "tg": pg["targets"],
                      "e": np.clip(est, 1e-4, None)})[mask]
    d["p"] = d["e"] / d.groupby(["g", "t"])["e"].transform("sum")
    m = d["tg"] > 0
    return float(-(d.loc[m, "tg"] * np.log(d.loc[m, "p"])).sum() / d["tg"].sum())


INPUTS = PROCESSED / "ratings_target_share_inputs.parquet"


def build_table(verbose: bool = True) -> pd.DataFrame:
    """Precompute per-player-game engine inputs (team targets, vacated-share
    adjusted targets, team, expected QB). The estimate itself is a few vector
    operations over one player's history, done once per game at sim time."""
    pg = inputs()
    t = pg[["player_id", "game_id", "gameday", "team", "qb", "team_targets", "targets", "missing", "prior"]].copy()
    t.to_parquet(INPUTS, index=False)
    load_lookup.cache_clear()
    if verbose:
        print(f"ratings_target_share_inputs: {len(t)} player-games")
    return t


class TargetShareLookup:
    def __init__(self, t: pd.DataFrame, cfg: RatingConfig, adjust: bool, qb_carry: float, team_carry: float):
        self.by = {k: v.sort_values("gameday") for k, v in t.groupby("player_id")}
        self.cfg, self.adjust, self.qb_carry, self.team_carry = cfg, adjust, qb_carry, team_carry

    def get(self, player_id, cutoff, team, qb, prior) -> float:
        x = self.by.get(player_id)
        if x is not None:
            x = x[x["gameday"] < pd.Timestamp(cutoff)]
        if x is None or not len(x):
            return float(prior)
        n = x["team_targets"].to_numpy(float)
        s = (x["targets"] * (1 - x["missing"]) if self.adjust else x["targets"]).to_numpy(float)
        p0 = max(float(prior), 0.05)
        ctx = [(x["team"].to_numpy(), np.concatenate([x["team"].to_numpy(), [team]]), self.team_carry),
               (x["qb"].to_numpy(), np.concatenate([x["qb"].to_numpy(), [qb or "?"]]), self.qb_carry)]
        r = run_ctx(n, s, n * p0 * (1 - p0), ctx, self.cfg, float(prior))
        return float(r["est"][-1])


from functools import lru_cache  # noqa: E402


@lru_cache(maxsize=1)
def load_lookup() -> TargetShareLookup:
    from . import settings
    s = settings().get("target_share", {})
    keys = set(RatingConfig.__dataclass_fields__)
    cfg = RatingConfig(**{k: v for k, v in s.get("engine", {}).items() if k in keys})
    return TargetShareLookup(pd.read_parquet(INPUTS), cfg, bool(s.get("adjust", True)),
                             float(s.get("qb_carry", 1.0)), float(s.get("team_carry", 1.0)))
