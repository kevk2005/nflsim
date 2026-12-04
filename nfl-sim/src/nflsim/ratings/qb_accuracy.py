"""Phase 1 rating: QB accuracy (completion probability over expected).

Unit: pass attempts with an nflverse expected completion (cp). Value per attempt:
    complete - cp - opp_cov        (opp_cov: the defense's completion-over-
                                    expected allowed, rated as of before the game)
Garbage time (win probability > 90% or < 10%) counts GARBAGE_W of an attempt.

Second / third sources for the blend (fitted weights, fall back when missing):
    PFR bad-throw rate (2018+): -(bad throws / attempts - league rate)
    FTN catchable-ball rate (2022+): catchable - league rate at that air-yard depth

Prior (shrinkage target): average first-season value of QBs from the same
draft group (r1 / r2_3 / r4_7 / undrafted), fit on seasons before the holdout.

Sim use (option B): each targeted pass in a borrowed drive has its completion
re-drawn with log-odds logit(cp) + scale * rating / (cbar * (1 - cbar)); see
players.redraw_completions. Ratings are precomputed; the sim only looks up.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl

from ..ingest import PROCESSED, RAW
from .engine import RatingConfig, run

GARBAGE_W = 0.25
AIR_BINS = [-100, 0, 5, 10, 20, 200]
TABLE = PROCESSED / "ratings_qb_accuracy.parquet"
GAMES_TABLE = PROCESSED / "ratings_qb_accuracy_games.parquet"
DEF_CFG = RatingConfig(K=600.0, halflife=17.0)         # defense coverage (cpoe allowed), team unit


def _logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


# --------------------------------------------------------------------------- #
# Inputs
# --------------------------------------------------------------------------- #
def attempts(seasons=range(2016, 2027)) -> pd.DataFrame:
    """Per-attempt table (regular + post season) with cp and context."""
    out = []
    for s in seasons:
        f = RAW / "pbp" / f"{s}.parquet"
        if not f.exists():
            continue
        p = pl.read_parquet(f).filter(
            (pl.col("pass_attempt") == 1) & (pl.col("sack") == 0) & pl.col("cp").is_not_null()
            & pl.col("passer_player_id").is_not_null() & (pl.col("two_point_attempt").fill_null(0) == 0)
        ).select(["game_id", "play_id", "season", "game_date", "posteam", "defteam", "passer_player_id",
                  "complete_pass", "cp", "wp", "air_yards"]).to_pandas()
        ft = RAW / "ftn" / f"{s}.parquet"
        if ft.exists():
            x = pl.read_parquet(ft).select(["nflverse_game_id", "nflverse_play_id", "is_catchable_ball",
                                            "is_throw_away"]).to_pandas()
            x.columns = ["game_id", "play_id", "catchable", "throw_away"]
            p = p.merge(x, on=["game_id", "play_id"], how="left")
        else:
            p["catchable"], p["throw_away"] = np.nan, np.nan
        out.append(p)
    a = pd.concat(out, ignore_index=True)
    a["gameday"] = pd.to_datetime(a["game_date"])
    a["c"] = a["complete_pass"].astype(float)
    a["w"] = np.where((a["wp"] > .9) | (a["wp"] < .1), GARBAGE_W, 1.0)
    a["resid"] = a["c"] - a["cp"]
    a["abin"] = np.digitize(a["air_yards"].fillna(0), AIR_BINS[1:-1])
    ok = a["catchable"].notna() & (a["throw_away"] != True)  # noqa: E712
    a["catch_v"] = np.nan
    lg = a[ok].groupby(["season", "abin"])["catchable"].transform("mean")
    a.loc[ok, "catch_v"] = a.loc[ok, "catchable"].astype(float) - lg
    return a


def defense_ratings(a: pd.DataFrame) -> pd.Series:
    """(game_id, defteam) -> defense's cpoe allowed, rated from earlier games only."""
    g = a.groupby(["defteam", "game_id", "gameday"]).apply(
        lambda t: pd.Series({"n": t["w"].sum(), "s": (t["w"] * t["resid"]).sum(),
                             "v": (t["w"] ** 2 * t["cp"] * (1 - t["cp"])).sum()}), include_groups=False
    ).reset_index().sort_values(["defteam", "gameday"])
    res = []
    for tm, x in g.groupby("defteam"):
        r = run(x["n"], x["s"], x["v"], np.zeros(len(x)), np.zeros(len(x)), DEF_CFG, 0.0)
        res.append(pd.Series(r["est"][:-1], index=pd.MultiIndex.from_arrays(
            [x["game_id"], np.full(len(x), tm)], names=["game_id", "defteam"])))
    return pd.concat(res)


def pfr_bad_throws() -> pd.DataFrame:
    fs = sorted((RAW / "pfr_pass").glob("*.parquet"))
    if not fs:
        return pd.DataFrame(columns=["game_id", "player_id", "bad", "att_pfr"])
    p = pl.concat([pl.read_parquet(f).select(["game_id", "pfr_player_id", "passing_bad_throws",
                                              "passing_bad_throw_pct"]) for f in fs]).to_pandas()
    ids = players_table()[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id")
    p = p.merge(ids, left_on="pfr_player_id", right_on="pfr_id", how="inner")
    p["att_pfr"] = np.where(p["passing_bad_throw_pct"] > 0,
                            p["passing_bad_throws"] / p["passing_bad_throw_pct"], np.nan)
    return p.rename(columns={"gsis_id": "player_id", "passing_bad_throws": "bad"})[
        ["game_id", "player_id", "bad", "att_pfr"]]


@lru_cache(maxsize=1)
def players_table() -> pd.DataFrame:
    return pd.read_parquet(RAW / "players" / "players.parquet")


def draft_group(pids) -> pd.Series:
    p = players_table().set_index("gsis_id")
    pick = pd.to_numeric(p["draft_pick"], errors="coerce").reindex(pids)
    return pd.Series(np.select([pick <= 32, pick <= 96, pick.notna()], ["r1", "r2_3", "r4_7"], "undrafted"),
                     index=pids)


def birthdates(pids) -> pd.Series:
    return pd.to_datetime(players_table().set_index("gsis_id")["birth_date"], errors="coerce").reindex(pids)


def game_summaries(a: pd.DataFrame, opp_adjust: bool = True) -> pd.DataFrame:
    """Per QB-game sums for the engine, plus the blend sources."""
    a = a.copy()
    if opp_adjust:
        dr = defense_ratings(a)
        a["opp"] = dr.reindex(pd.MultiIndex.from_arrays([a["game_id"], a["defteam"]])).to_numpy()
        a["opp"] = a["opp"].fillna(0.0)
    else:
        a["opp"] = 0.0
    a["val"] = a["resid"] - a["opp"]
    a["wv"] = a["w"] * a["val"]
    a["vv"] = a["w"] ** 2 * a["cp"] * (1 - a["cp"])
    a["wc"] = np.where(a["catch_v"].notna(), a["w"], 0.0)
    a["wcv"] = a["wc"] * a["catch_v"].fillna(0)
    g = a.groupby(["passer_player_id", "game_id", "gameday", "season", "posteam"]).agg(
        n=("w", "sum"), s=("wv", "sum"), v=("vv", "sum"), att=("c", "size"),
        n_ftn=("wc", "sum"), s_ftn=("wcv", "sum")).reset_index()
    g = g.rename(columns={"passer_player_id": "player_id", "posteam": "team"})
    b = pfr_bad_throws()
    g = g.merge(b, on=["game_id", "player_id"], how="left")
    lg = (g.groupby("season")["bad"].sum() / g.groupby("season")["att_pfr"].sum()).rename("lg_bad")
    g = g.merge(lg, left_on="season", right_index=True, how="left")
    has = g["bad"].notna() & (g["att_pfr"] > 0)
    # bad-throw value per attempt (sign: fewer bad throws = more accurate)
    g["n_bad"] = np.where(has, g["att"], 0.0)
    g["s_bad"] = np.where(has, -(g["bad"] - g["att_pfr"] * g["lg_bad"]) * g["att"] / g["att_pfr"].where(has, 1), 0.0)
    g = g.sort_values(["player_id", "gameday"]).reset_index(drop=True)
    bd = birthdates(g["player_id"].unique())
    g["age"] = (g["gameday"] - g["player_id"].map(bd)).dt.days / 365.25
    g["group"] = g["player_id"].map(draft_group(g["player_id"].unique()))
    return g


# --------------------------------------------------------------------------- #
# Prior and age curve (fit on seasons <= fit_through only)
# --------------------------------------------------------------------------- #
def fit_prior(g: pd.DataFrame, fit_through: int) -> dict:
    """Draft-group mean value over each QB's first NFL season in the data."""
    first = g.groupby("player_id")["season"].transform("min")
    rook = g[(g["season"] == first) & (g["season"] <= fit_through) & (g["season"] > 2016)]
    m = rook.groupby("group").apply(lambda t: t["s"].sum() / max(t["n"].sum(), 1), include_groups=False)
    return m.to_dict()


def fit_age_curve(fit_through: int, min_att: int = 200) -> pd.DataFrame:
    """Delta method: change in season cpoe (garbage time excluded) for the same QB
    between consecutive seasons, by age at the first season (Sept 1). Pairs need
    min_att attempts in both seasons. 2010+ (pbp_hist + pbp)."""
    rows = []
    for s in range(2010, fit_through + 1):
        f = (RAW / "pbp_hist" / f"{s}.parquet") if s < 2016 else (RAW / "pbp" / f"{s}.parquet")
        p = pl.read_parquet(f).filter(
            (pl.col("pass_attempt") == 1) & (pl.col("sack") == 0) & pl.col("cp").is_not_null()
            & (pl.col("season_type") == "REG") & (pl.col("wp") >= .1) & (pl.col("wp") <= .9)
        ).select(["passer_player_id", "complete_pass", "cp"]).to_pandas()
        p["r"] = p["complete_pass"] - p["cp"]
        x = p.groupby("passer_player_id")["r"].agg(["mean", "size"]).reset_index()
        x["season"] = s
        rows.append(x)
    q = pd.concat(rows).rename(columns={"passer_player_id": "player_id"})
    q = q[q["size"] >= min_att]
    bd = birthdates(q["player_id"].unique())
    q["age"] = ((pd.to_datetime(q["season"].astype(str) + "-09-01") - q["player_id"].map(bd)).dt.days / 365.25)
    nx = q.assign(season=q["season"] - 1)[["player_id", "season", "mean", "size"]]
    j = q.merge(nx, on=["player_id", "season"], suffixes=("", "_1")).dropna(subset=["age"])
    j["delta"] = j["mean_1"] - j["mean"]
    j["w"] = 2 / (1 / j["size"] + 1 / j["size_1"])
    j["a"] = np.floor(j["age"]).astype(int).clip(22, 38)
    t = j.groupby("a").apply(lambda z: pd.Series({"delta": np.average(z["delta"], weights=z["w"]),
                                                  "pairs": len(z)}), include_groups=False)
    return t


def age_curve_fn(table: pd.DataFrame, min_pairs: int = 8):
    """Smoothed cumulative curve C(age) from per-age deltas (3-age weighted moving
    average; ages with few pairs borrow the neighbours; flat outside the data)."""
    ages = np.arange(21, 41)
    d = table["delta"].reindex(ages)
    n = table["pairs"].reindex(ages).fillna(0)
    sm = []
    for a_ in ages:
        k = [b for b in (a_ - 1, a_, a_ + 1) if b in d.index and n[b] > 0]
        w = np.array([n[b] for b in k])
        sm.append(np.average([d[b] for b in k], weights=w) if w.sum() >= min_pairs else 0.0)
    sm = np.array(sm)
    C = np.concatenate([[0], np.cumsum(sm)])[:-1]     # C(21) = 0; C(a+1) = C(a) + delta(a)

    def f(age):
        age = np.asarray(age, float)
        return np.interp(np.nan_to_num(age, nan=27.0), ages, C)
    f.deltas = pd.Series(sm, index=ages)
    return f


# --------------------------------------------------------------------------- #
# Ratings for every QB before every game
# --------------------------------------------------------------------------- #
def rate_all(g: pd.DataFrame, cfg: RatingConfig, prior: dict, curve=None, source: str = "cpoe") -> pd.DataFrame:
    """One row per QB-game: the rating before that game (columns est, est_new,
    n_eff, trust), plus one 'after last game' row per QB (game_id = None)."""
    ns, ss = {"cpoe": ("n", "s"), "bad": ("n_bad", "s_bad"), "ftn": ("n_ftn", "s_ftn")}[source]
    out = []
    for pid, x in g.groupby("player_id", sort=False):
        pr = prior.get(x["group"].iloc[0], 0.0) if source == "cpoe" else 0.0
        ac = curve(x["age"].to_numpy()) if (curve is not None and cfg.age) else np.zeros(len(x))
        tc = np.concatenate([ac, ac[-1:]])
        v = x["v"].to_numpy() if source == "cpoe" else x[ns].to_numpy() * 0.2
        r = run(x[ns].to_numpy(), x[ss].to_numpy(), v, x["team"].to_numpy(), ac, cfg, pr, tc)
        out.append(pd.DataFrame({"player_id": pid, "game_id": list(x["game_id"]) + [None],
                                 "gameday": list(x["gameday"]) + [pd.NaT],
                                 "after": [pd.NaT] + list(x["gameday"]),
                                 "team_last": [None] + list(x["team"]),
                                 "est": r["est"], "est_new": r["est_new"],
                                 "n_eff": r["n_eff"], "trust": r["trust"], "z": r["z"]}))
    return pd.concat(out, ignore_index=True)


# --------------------------------------------------------------------------- #
# Evaluation: how well does the rating before game X predict X's completions?
# --------------------------------------------------------------------------- #
class Evaluator:
    """Log loss of completions with p = sigmoid(logit(cp) + delta), delta from the
    rating before the game (scale fitted on the tuning seasons)."""

    def __init__(self, a: pd.DataFrame, g: pd.DataFrame):
        self.a = a
        self.key = pd.MultiIndex.from_arrays([a["passer_player_id"], a["game_id"]])
        self.lcp = _logit(a["cp"].to_numpy())
        self.c = a["c"].to_numpy()
        self.season = a["season"].to_numpy()
        self.cbar = float(a["cp"].mean())
        self.team = a["posteam"].to_numpy()
        self.g = g

    def ratings_per_attempt(self, rt: pd.DataFrame) -> np.ndarray:
        r = rt.dropna(subset=["game_id"])
        # team change: the game's team differs from the last team played -> est_new
        team_g = self.g.set_index(["player_id", "game_id"])["team"]
        tg = team_g.reindex(pd.MultiIndex.from_arrays([r["player_id"], r["game_id"]])).to_numpy()
        val = np.where((r["team_last"].to_numpy() != None) & (r["team_last"].to_numpy() != tg),  # noqa: E711
                       r["est_new"].to_numpy(), r["est"].to_numpy())
        s = pd.Series(val, index=pd.MultiIndex.from_arrays([r["player_id"], r["game_id"]]))
        return s.reindex(self.key).to_numpy()

    def loss(self, delta, mask):
        l_ = self.lcp[mask] + delta[mask]
        p = 1 / (1 + np.exp(-l_))
        p = np.clip(p, 1e-6, 1 - 1e-6)
        c = self.c[mask]
        return float(-(c * np.log(p) + (1 - c) * np.log(1 - p)).mean())

    def fit_scale(self, R, mask):
        from scipy.optimize import minimize_scalar
        x = R / (self.cbar * (1 - self.cbar))
        res = minimize_scalar(lambda b: self.loss(b * x, mask), bounds=(0, 3), method="bounded")
        return float(res.x)

    def score(self, R, tune_mask, hold_mask, scale=None):
        R = np.nan_to_num(R)
        x = R / (self.cbar * (1 - self.cbar))
        b = self.fit_scale(R, tune_mask) if scale is None else scale
        base_t, base_h = self.loss(np.zeros_like(x), tune_mask), self.loss(np.zeros_like(x), hold_mask)
        return {"scale": b, "tune_ll": self.loss(b * x, tune_mask), "hold_ll": self.loss(b * x, hold_mask),
                "tune_gain_x1000": 1000 * (base_t - self.loss(b * x, tune_mask)),
                "hold_gain_x1000": 1000 * (base_h - self.loss(b * x, hold_mask)),
                "hold_gain_scale1_x1000": 1000 * (base_h - self.loss(x, hold_mask))}


def lookup_table(rt: pd.DataFrame, scale: float) -> pd.DataFrame:
    """Precomputed as-of table: for each QB, the rating valid after each game he
    played (valid for any game strictly after `after`)."""
    t = rt.dropna(subset=["after"])[["player_id", "after", "team_last", "est", "est_new", "n_eff", "trust"]].copy()
    t["scale"] = scale
    return t.sort_values(["player_id", "after"]).reset_index(drop=True)


class QBAccuracy:
    """Sim-time lookup: rating of a QB as of a cutoff, for the team he plays for."""

    def __init__(self, table: pd.DataFrame):
        self.by = {k: v for k, v in table.groupby("player_id")}

    def get(self, player_id, cutoff, team) -> float:
        x = self.by.get(player_id)
        if x is None:
            return np.nan
        x = x[x["after"] < pd.Timestamp(cutoff)]
        if not len(x):
            return np.nan
        r = x.iloc[-1]
        return float(r["est_new"] if (r["team_last"] is not None and r["team_last"] != team) else r["est"])


@lru_cache(maxsize=1)
def load_lookup() -> QBAccuracy:
    return QBAccuracy(pd.read_parquet(TABLE))


def build_table(verbose: bool = True) -> pd.DataFrame:
    """Precompute the as-of table with the fitted settings in config/ratings.toml."""
    from . import settings
    s = settings().get("qb_accuracy", {})
    keys = {f for f in RatingConfig.__dataclass_fields__}
    cfg = RatingConfig(**{k: v for k, v in s.get("engine", {}).items() if k in keys})
    if isinstance(cfg.halflife, (int, float)) and cfg.halflife <= 0:
        cfg = cfg.with_(halflife=None)
    a = attempts()
    g = game_summaries(a, opp_adjust=bool(s.get("opp_adjust", True)))
    prior = s.get("prior") or fit_prior(g, int(s.get("fit_through", 2023)))
    curve = age_curve_fn(fit_age_curve(int(s.get("fit_through", 2023)))) if cfg.age else None
    t = lookup_table(rate_all(g, cfg, prior, curve), float(s.get("scale", 1.0)))
    t.to_parquet(TABLE, index=False)
    load_lookup.cache_clear()
    if verbose:
        print(f"ratings_qb_accuracy: {len(t)} rows, {t['player_id'].nunique()} QBs, {cfg}")
    return t
