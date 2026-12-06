"""Fit every league-average number the play-by-play engine uses -> config/pbp_engine.toml.

    python -m nflsim.pbp_engine.fit [--as-of 2026-12-03]

Walk-forward: only games strictly before ``as_of`` are used (see data.load_pbp). Every section of the
output records its fit date, the seasons used and the sample size.
"""
from __future__ import annotations

import argparse
import os
import datetime as dt
import sys
import warnings
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.linear_model import LogisticRegression

from . import cache
from . import data as D
from . import qtable as _qtable
from .features import (AIR_NAMES, N_SB, N_TB, SCORE_BAND_NAMES, SITU_NAMES, TIME_BAND_NAMES, URG_NAMES, air_feats,
                       N_US, USAGE_SITU_NAMES, onehot, score_band, situation, time_band, urgency, usage_situ)
from .exits import fit_qb_exits
from .qtable import PROBS, fit_table
from .tomlw import dumps

CONFIG = D.ROOT / "config" / "pbp_engine.toml"


def roles_path() -> Path:
    """Depth-chart roles the fit reads. NFLSIM_FIT_ROLES (v2.2 refit, user 2026-12-06) points it at the corrected
    availability table (stage3/roster_status.py --build-holdout: 2025-26 players with roster status != ACT or Out /
    Doubtful removed); unset = processed/roles.parquet as before."""
    return Path(os.environ["NFLSIM_FIT_ROLES"]) if os.environ.get("NFLSIM_FIT_ROLES") else D.PROCESSED / "roles.parquet"

# Skill slots every simulated team has (Stage 1: all league-average).
SLOTS = ["QB1", "QB2", "RB1", "RB2", "RB3", "FB", "WR1", "WR2", "WR3", "WR4", "WR5", "TE1", "TE2", "TE3"]
SLOT_IDX = {s: i for i, s in enumerate(SLOTS)}
POS_SLOTS = {"RB": [2, 3, 4, 5], "WR": [6, 7, 8, 9, 10], "TE": [11, 12, 13]}  # RB group includes FB
# slot -> slot group for air yards / YAC tables: WR1, WR2, WR3+, TE1, TE2+, RB/FB
SLOT_GROUP = np.array([5, 5, 5, 5, 5, 5, 0, 1, 2, 2, 2, 3, 4, 4])
N_SG = 6
PASS_TYPES = ["std", "play_action", "screen", "rpo"]
RUN_TYPES = ["rb", "qb_designed", "qb_sneak", "wr_te"]
DROPBACK = ["throw", "sack", "scramble", "throwaway"]
THROW = ["complete", "incomplete", "interception"]
FOURTH = ["go", "punt", "fg"]
# between-snap tempo: time band x score band (features.TIME_BAND_NAMES x SCORE_BAND_NAMES)


def slot_of(position: str | None, rank) -> int:
    if position is None:
        return -1
    r = int(rank) if rank is not None else 9
    if position == "QB":
        return 0 if r <= 1 else 1
    if position == "FB":
        return 5
    if position == "RB":
        return [2, 3, 4][min(r, 3) - 1]
    if position == "WR":
        return [6, 7, 8, 9, 10][min(r, 5) - 1]
    if position == "TE":
        return [11, 12, 13][min(r, 3) - 1]
    return -1


MIN_ONFIELD = 300   # plays in a (situation, position count) cell before it gets its own on-field weights
MIN_TARGET = 300    # targets / carries in a situation before it gets its own weights


def slot_ranks(roles: pl.DataFrame) -> dict:
    """(game_id, player_id) -> slot, from pregame depth charts with ranks closed up within team-game and
    position (a player ruled out leaves a gap in the chart: the next man up takes his rank)."""
    r = roles.sort(["game_id", "team", "position", "rank"]).with_columns(
        rk=pl.col("rank").rank("ordinal").over(["game_id", "team", "position"]))
    return {(g, p): slot_of(pos, k) for g, p, pos, k in zip(r["game_id"], r["player_id"], r["position"], r["rk"])}


def zone6(yl):
    yl = np.asarray(yl)
    return np.digitize(yl, [3, 6, 11, 21, 51])  # 1-2, 3-5, 6-10, 11-20, 21-50, 51-99


def zone7(yl):
    return np.digitize(np.asarray(yl), [3, 6, 11, 21, 51, 90])  # 1-2, 3-5, 6-10, 11-20, 21-50, 51-89, 90-99


def need_bucket(down, togo):
    """Distance to the line to gain on 3rd/4th down: 0 not 3rd/4th, 1: 1-3, 2: 4-6, 3: 7-9, 4: 10+."""
    down, togo = np.asarray(down), np.asarray(togo)
    return np.where(down >= 3, np.digitize(togo, [4, 7, 10]) + 1, 0)


def dist_bucket(d):
    """Returner's distance to the goal line: <=20, 21-40, 41-60, 61-80, 81+."""
    return np.digitize(np.asarray(d), [21, 41, 61, 81])


def zone4(yl):
    return np.digitize(np.asarray(yl), [6, 11, 21])  # <=5, 6-10, 11-20, 21+


def zone3(yl):
    return np.digitize(np.asarray(yl), [11, 21])


def ay_bucket(ay):
    return np.digitize(np.asarray(ay), [1, 6, 11, 21])  # <=0, 1-5, 6-10, 11-20, 21+


def tempo(qtr, clock, sd):
    """Tempo bucket after a play (offense perspective): (time band, score band). Same rule in the engine."""
    return time_band(qtr, clock), score_band(sd)


def hurry(qtr, clock, sd):
    """Two-minute / end-of-game hurry-up (used by the out-of-bounds model)."""
    qtr, clock, sd = map(np.asarray, (qtr, clock, sd))
    return (((qtr == 2) & (clock <= 120)) | ((qtr >= 4) & (clock <= 300) & (sd <= 0))).astype(int)


def to_time_bucket(qtr, clock):
    """Timeout table time bucket: 0 <=30s, 1 31-60, 2 61-120, 3 121-300 (Q4/OT only), 4 otherwise."""
    qtr, clock = np.asarray(qtr), np.asarray(clock)
    b = np.full(qtr.shape, 4)
    late_half = (qtr == 2) | (qtr >= 4)
    b[late_half & (clock <= 120)] = 2
    b[late_half & (clock <= 60)] = 1
    b[late_half & (clock <= 30)] = 0
    b[(qtr >= 4) & (clock > 120) & (clock <= 300)] = 3
    return b


def score_state(sd):
    return np.digitize(np.asarray(sd), [-8, 0, 1, 9])  # trail9+, trail1-8, tied, lead1-8, lead9+


def _np(df: pl.DataFrame, col, fill=0.0):
    return df[col].fill_null(fill).to_numpy().astype(float)


def situ_of(df: pl.DataFrame) -> np.ndarray:
    return situation(_np(df, "down", 1), _np(df, "togo", 10), _np(df, "yl", 75), _np(df, "sd"),
                     _np(df, "hsecs", 900), _np(df, "qtr", 1), _np(df, "gsecs", 1800),
                     _np(df, "to_off", 3), _np(df, "to_def", 3))


def logit(X: np.ndarray, y: np.ndarray, names: list[str], classes: list[str], C: float = 4.0) -> dict:
    keep = np.isfinite(X).all(axis=1)
    X, y = X[keep], np.asarray(y)[keep]
    m = LogisticRegression(C=C, fit_intercept=False, max_iter=4000)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m.fit(X, y)
    coef = m.coef_
    if len(classes) == 2:  # store as (1, F) for class 1
        coef = coef.reshape(1, -1)
    p = m.predict_proba(X)
    obs = np.bincount(y.astype(int), minlength=len(classes)) / len(y)
    return {"classes": classes, "features": names, "coef": np.round(coef, 5).tolist(), "n": int(len(y)),
            "observed_share": np.round(obs, 5).tolist(), "fitted_share": np.round(p.mean(0), 5).tolist()}


def luce(choice_sets: list[np.ndarray], chosen: np.ndarray, k: int, iters: int = 60) -> np.ndarray:
    """Conditional-logit (Luce) weights for k options from (on-field set, chosen) observations."""
    w = np.ones(k)
    wins = np.bincount(chosen, minlength=k).astype(float)
    M = np.zeros((len(choice_sets), k))
    for i, s in enumerate(choice_sets):
        M[i, s] = 1
    for _ in range(iters):
        denom = M @ w
        exp = (M / denom[:, None]).sum(0)
        w = np.where(exp > 0, (wins + 0.5) / np.maximum(exp, 1e-9), w)
        w /= w.max()
    return w


def _pl_calibrate(p_incl: np.ndarray, n: int, iters: int = 40, m: int = 40000) -> np.ndarray:
    """Plackett-Luce weights whose top-n inclusion probabilities match the observed ones."""
    g = np.random.default_rng(0).gumbel(size=(m, len(p_incl)))
    target = p_incl * n / p_incl.sum()  # inclusion probabilities must sum to n
    w = np.log(np.clip(target, 1e-4, None))
    for _ in range(iters):
        top = np.argsort(-(w[None, :] + g), axis=1)[:, :n]
        sim = np.bincount(top.ravel(), minlength=len(w)) / m
        w += 0.8 * (np.log(np.clip(target, 1e-4, None)) - np.log(np.clip(sim, 1e-4, None)))
    return np.exp(w - w.max())


# Slow pure helpers are cached on disk by (source code, inputs): a refit after a change re-runs only the
# models whose inputs or code changed (see cache.py). Results are identical to an uncached fit.
logit = cache.memo()(logit)
luce = cache.memo()(luce)
_pl_calibrate = cache.memo()(_pl_calibrate)
fit_table = cache.memo(_qtable)(fit_table)


def smooth_rate(k, n, prior, a=20.0):
    return (k + a * prior) / (n + a)


def prepare(as_of: dt.date, n_seasons: int = 3) -> pl.DataFrame:
    """Labeled plays joined with FTN charting, participation and depth-chart slots (cached on disk)."""
    if getattr(D.load_pbp, "__module__", None) != D.__name__ or D.load_pbp.__name__ != "load_pbp":
        return _prepare(as_of, n_seasons)  # a test or diagnostic swapped in its own loader: never use the cache
    raw = [f for sub in ("pbp", "ftn", "participation") for f in (D.RAW / sub).glob("*.parquet")]
    raw += [roles_path(), D.PROCESSED / "player_games.parquet"]
    key = cache.value_key(str(as_of), n_seasons, cache.files_key(raw),
                          cache.src_key(_prepare, slot_ranks, slot_of, sys.modules[D.__name__]))
    return cache.get_or_make("fit_prepared", key, lambda: _prepare(as_of, n_seasons), kind="parquet")


def prepare_season(season: int, as_of: dt.date) -> pl.DataFrame:
    """One season of labeled plays (games before ``as_of``) joined like ``prepare`` (cached on disk)."""
    raw = [D.RAW / sub / f"{season}.parquet" for sub in ("pbp", "ftn", "participation")]
    raw = [f for f in raw if f.exists()] + [roles_path(), D.PROCESSED / "player_games.parquet"]
    key = cache.value_key(str(as_of), season, cache.files_key(raw),
                          cache.src_key(_prepare, slot_ranks, slot_of, sys.modules[D.__name__]))
    return cache.get_or_make("fit_prepared_season", key, lambda: _prepare(as_of, 1, seasons=[season]), kind="parquet")


def _prepare(as_of: dt.date, n_seasons: int, seasons=None) -> pl.DataFrame:
    d = D.load_pbp(as_of, n_seasons) if seasons is None else D.load_pbp(as_of, seasons=seasons)
    seasons = sorted(d["season"].unique().to_list())
    d = d.sort(["game_id", "play_id"])
    ftn = D.load_ftn(seasons)
    part = D.load_participation(seasons)
    d = d.join(ftn, on=["game_id", "play_id"], how="left").join(part, on=["game_id", "play_id"], how="left")
    roles = pl.read_parquet(roles_path()).filter(pl.col("game_id").is_in(d["game_id"].unique().to_list()))
    rk = slot_ranks(roles)
    # players not on the pregame depth chart: last slot of their position
    pg = pl.read_parquet(D.PROCESSED / "player_games.parquet").select("player_id", "position").drop_nulls().unique("player_id")
    pos_of = dict(zip(pg["player_id"], pg["position"]))

    def slot_col(col):
        return np.array([rk.get((g, p), slot_of(pos_of.get(p), 9)) if p is not None else -1
                         for g, p in zip(d["game_id"], d[col])])

    return d.with_columns(rec_slot=pl.Series(slot_col("receiver_player_id")),
                          rush_slot=pl.Series(slot_col("rusher_player_id")))


def build(as_of: dt.date, n_seasons: int = 3, verbose: bool = True, kickoff_before: dt.date | None = None) -> dict:
    """Fit every league-average table from games before ``as_of``.

    ``kickoff_before`` (holdout fits only): the kickoff tables may use games before this later date. The
    2025 kickoff rules have no earlier data, so a fit for the 2025 holdout uses 2025 kickoffs (user
    decision 2026-12-03); the config records it under [kickoff].data_before."""
    log = print if verbose else (lambda *a, **k: None)
    d = prepare(as_of, n_seasons)
    seasons = sorted(d["season"].unique().to_list())
    log(f"plays {d.height} seasons {seasons}")
    roles = pl.read_parquet(roles_path()).filter(pl.col("game_id").is_in(d["game_id"].unique().to_list()))
    rk = slot_ranks(roles)   # depth-slot ranks for the on-field fit (lost in the cache rework, 0537d60)
    meta = {"fit_date": dt.date.today().isoformat(), "as_of": as_of.isoformat(), "seasons": seasons,
            "n_plays": int(d.height), "n_games": int(d["game_id"].n_unique())}
    cfg: dict = {"meta": meta}
    # Stage 2: walk-forward team ratings for every training play (each game's ratings use earlier games only)
    from . import team_ratings as TR
    tuned = TR.tune_all(as_of, log=lambda *a: None)

    # ---------------- play call: pass vs run --------------------------------------------------
    calls = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                     & (pl.col("aborted_play").fill_null(0) == 0))
    is_db = np.where(calls["kind"].is_in(["np_pass"]).to_numpy(), 1,
                     np.where(calls["kind"].is_in(["np_run"]).to_numpy(), 0, _np(calls, "qb_dropback")))
    Xc = np.column_stack([situ_of(calls), urgency(_np(calls, "sd"), _np(calls, "qtr"), _np(calls, "clock"),
                                                  _np(calls, "down"))])
    cfg["call_pass"] = logit(Xc, is_db.astype(int), SITU_NAMES + URG_NAMES, ["run", "pass"])
    log("call_pass", cfg["call_pass"]["observed_share"])

    # ---------------- 4th down: go / punt / fg -----------------------------------------------
    f4 = d.filter((pl.col("down") == 4) & pl.col("kind").is_in(
        ["pass", "run", "np_pass", "np_run", "punt", "np_punt", "fg", "np_fg"]))
    k4 = f4["kind"].to_numpy()
    y4 = np.where(np.isin(k4, ["punt", "np_punt"]), 1, np.where(np.isin(k4, ["fg", "np_fg"]), 2, 0))
    X4 = situ_of(f4)
    fg_dist = _np(f4, "yl") + 18
    X4 = np.column_stack([X4, np.clip(fg_dist - 50, 0, None) / 10, fg_dist >= 60])
    cfg["fourth_down"] = logit(X4, y4, SITU_NAMES + ["fg_over50", "fg_60plus"], FOURTH, C=2.0)
    # fakes: 4th-down run/pass from punt or FG formation
    desc4 = f4["desc"].fill_null("")
    fake_p = int(((y4 == 0) & desc4.str.contains("(?i)punt formation|punter").to_numpy()).sum())
    fake_f = int(((y4 == 0) & desc4.str.contains("(?i)field goal formation").to_numpy()).sum())
    cfg["fakes"] = {"fake_punt_rate": round(fake_p / max((y4 == 1).sum() + fake_p, 1), 5),
                    "fake_fg_rate": round(fake_f / max((y4 == 2).sum() + fake_f, 1), 5),
                    "n_fake_punt": fake_p, "n_fake_fg": fake_f}
    log("4th", cfg["fourth_down"]["observed_share"], cfg["fakes"])

    # ---------------- personnel ---------------------------------------------------------------
    pp = calls.filter(pl.col("n_rb").is_not_null() & ((pl.col("n_rb") + pl.col("n_te") + pl.col("n_wr")) == 5))
    grp = D.personnel_group(pp["n_rb"].to_numpy(), pp["n_te"].to_numpy(), pp["n_wr"].to_numpy())
    is_db_p = np.where(pp["kind"].is_in(["np_pass"]).to_numpy(), 1,
                       np.where(pp["kind"].is_in(["np_run"]).to_numpy(), 0, _np(pp, "qb_dropback")))
    us_p = usage_situ(*(pp[c].to_numpy() for c in ("qtr", "clock", "sd", "down", "togo", "yl")))
    Xp = np.column_stack([situ_of(pp), is_db_p, onehot(us_p, N_US)[:, 1:]])
    cfg["personnel"] = logit(Xp, grp, SITU_NAMES + ["is_pass"] + [f"us_{k}" for k in range(1, N_US)],
                             D.PERSONNEL_NAMES, C=2.0)
    cfg["personnel"]["counts"] = [list(x) for x in D.PERSONNEL]
    log("personnel", cfg["personnel"]["observed_share"])

    # on-field slot weights per usage situation, position and count (Plackett-Luce odds weights);
    # a situation's cell with fewer than MIN_ONFIELD plays uses the all-situation weights
    pp2 = pp.select("game_id", "posteam", "offense_players", "n_rb", "n_te", "n_wr")
    slot_lists = []
    for g, ids in zip(pp2["game_id"], pp2["offense_players"]):
        slot_lists.append([rk.get((g, p), -1) for p in (ids or "").split(";")])
    us_pp = usage_situ(*(pp[c].to_numpy() for c in ("qtr", "clock", "sd", "down", "togo", "yl")))

    def onfield_w(sl, rows, n):
        freq = np.zeros(len(sl))
        for r in rows:
            for x in slot_lists[r]:
                if x in sl:
                    freq[sl.index(x)] += 1
        p = np.clip(freq / max(len(rows), 1), 0.002, 0.998)
        return np.round(_pl_calibrate(p, n), 5).tolist()

    on_field = {}
    for pos, sl in POS_SLOTS.items():
        nv = pp2[{"RB": "n_rb", "TE": "n_te", "WR": "n_wr"}[pos]].to_numpy()
        tab = {}
        for n in sorted(set(nv.tolist())):
            if n <= 0 or n >= len(sl):
                continue
            pooled = onfield_w(sl, np.where(nv == n)[0], n)
            tab[str(n)] = [onfield_w(sl, np.where((nv == n) & (us_pp == k))[0], n)
                           if ((nv == n) & (us_pp == k)).sum() >= MIN_ONFIELD else pooled for k in range(N_US)]
        on_field[pos] = tab
    cfg["on_field"] = {"slots": {k: [SLOTS[i] for i in v] for k, v in POS_SLOTS.items()}, "odds_weights": on_field,
                       "key": "position -> count on the field -> [usage situation] -> slot weights",
                       "situations": USAGE_SITU_NAMES}

    # ---------------- dropbacks: pass type, defensive call, pressure, outcome -----------------
    db = d.filter((pl.col("qb_dropback") == 1) & pl.col("kind").is_in(["pass", "run"]) & pl.col("down").is_not_null()
                  & ~pl.col("two_pt"))
    dbf = db.filter(pl.col("is_screen_pass").is_not_null())
    ptype = np.where(dbf["is_screen_pass"].fill_null(False).to_numpy(), 2,
                     np.where(dbf["is_rpo"].fill_null(False).to_numpy(), 3,
                              np.where(dbf["is_play_action"].fill_null(False).to_numpy(), 1, 0)))
    pgrp_f = D.personnel_group(dbf["n_rb"].fill_null(1).to_numpy(), dbf["n_te"].fill_null(1).to_numpy(),
                               dbf["n_wr"].fill_null(3).to_numpy())
    Xs = situ_of(dbf)
    P_names = [f"pers_{n}" for n in D.PERSONNEL_NAMES[1:]]
    cfg["pass_type"] = logit(np.column_stack([Xs, onehot(pgrp_f, 7)]), ptype, SITU_NAMES + P_names, PASS_TYPES, C=2.0)
    blitz = (dbf["n_blitzers"].fill_null(0).to_numpy() > 0).astype(int)
    cfg["blitz"] = logit(np.column_stack([Xs, onehot(pgrp_f, 7)]), blitz, SITU_NAMES + P_names, ["no", "blitz"], C=2.0)
    mz = dbf["defense_man_zone_type"].fill_null("").to_numpy()
    cov = dbf["defense_coverage_type"].fill_null("").to_numpy()
    has_mz = np.isin(mz, ["MAN_COVERAGE", "ZONE_COVERAGE"])
    man = (mz == "MAN_COVERAGE").astype(int)
    cfg["man"] = logit(np.column_stack([Xs, onehot(pgrp_f, 7), blitz])[has_mz], man[has_mz],
                       SITU_NAMES + P_names + ["blitz"], ["zone", "man"], C=2.0)
    has_sh = np.isin(cov, list(D.SINGLE_HIGH | D.TWO_HIGH))
    sh = np.isin(cov, list(D.SINGLE_HIGH)).astype(int)
    cfg["single_high"] = logit(np.column_stack([Xs, blitz, man])[has_sh], sh[has_sh],
                               SITU_NAMES + ["blitz", "man"], ["two_high", "single_high"], C=2.0)
    log("pass_type", cfg["pass_type"]["observed_share"], "blitz", cfg["blitz"]["observed_share"],
        "man", cfg["man"]["observed_share"], "1-high", cfg["single_high"]["observed_share"])

    # Seasons whose participation data leaves was_pressure empty on sacks and scrambles (2022: every one of
    # them) would teach the pressure and dropback models that sacks almost never happen: leave them out.
    sk_ = dbf.filter(pl.col("sack") == 1).group_by("season").agg(ok=pl.col("was_pressure").is_not_null().mean())
    bad_pr = sk_.filter(pl.col("ok") < 0.5)["season"].to_list()
    if bad_pr:
        log("pressure/dropback: seasons left out (was_pressure missing on sacks):", bad_pr)
    cfg.setdefault("data_notes", {})["pressure_seasons_left_out"] = bad_pr
    has_cov_t = dbf["was_pressure"].is_not_null().to_numpy() & has_mz & has_sh   # throws: pressure known
    has_pr = has_cov_t & ~dbf["season"].is_in(bad_pr).to_numpy()
    pres = dbf["was_pressure"].fill_null(False).to_numpy().astype(int)
    PT_names = ["pt_play_action", "pt_screen", "pt_rpo"]
    Xpr = np.column_stack([Xs, blitz, man, sh, onehot(ptype, 4)])
    cfg["pressure"] = logit(Xpr[has_pr], pres[has_pr], SITU_NAMES + ["blitz", "man", "single_high"] + PT_names,
                            ["no", "pressure"], C=2.0)
    # dropback outcome
    sack = _np(dbf, "sack") == 1
    scr = _np(dbf, "qb_scramble") == 1
    # no intended receiver: throwaways and batted/uncatchable balls with no target (always incomplete)
    no_tgt = (dbf["receiver_player_id"].is_null().to_numpy() & (dbf["kind"] == "pass").to_numpy()
              & (_np(dbf, "incomplete_pass") == 1))
    taway = (dbf["is_throw_away"].fill_null(False).to_numpy() | no_tgt) & ~sack & ~scr
    yo = np.where(sack, 1, np.where(scr, 2, np.where(taway, 3, 0)))
    Xo = np.column_stack([Xs, pres, blitz, man, onehot(ptype, 4)])
    cfg["dropback"] = logit(Xo[has_pr], yo[has_pr], SITU_NAMES + ["pressure", "blitz", "man"] + PT_names, DROPBACK, C=2.0)
    log("pressure", cfg["pressure"]["observed_share"], "dropback", cfg["dropback"]["observed_share"])

    # ---------------- targets: Luce weights over on-field slots -------------------------------
    thr = dbf.with_columns(ptype=pl.Series(ptype), pres=pl.Series(pres), blitz=pl.Series(blitz),
                           man=pl.Series(man), sh=pl.Series(sh), has_cov=pl.Series(has_cov_t))
    thr = thr.filter((pl.col("sack") == 0) & (pl.col("qb_scramble") == 0) & ~pl.Series(taway)
                     & pl.col("air_yards").is_not_null() & (pl.col("rec_slot") >= 2))
    tgt = {}
    us_thr = usage_situ(*(thr[c].to_numpy() for c in ("qtr", "clock", "sd", "down", "togo", "yl")))
    gids, ids, rs = thr["game_id"].to_list(), thr["offense_players"].to_list(), thr["rec_slot"].to_numpy()

    def target_w(mask):
        sets, ch = [], []
        for r in np.where(mask)[0]:
            ss = sorted({rk.get((gids[r], p), -1) for p in (ids[r] or "").split(";")} - {-1, 0, 1})
            if rs[r] in ss:
                sets.append(np.array(ss))
                ch.append(rs[r])
        return luce(sets, np.array(ch, int), len(SLOTS)), len(ch)

    for nm, cond in [("screen", thr["ptype"].to_numpy() == 2), ("other", thr["ptype"].to_numpy() != 2)]:
        wp, npool = target_w(cond)
        ws, ns = [], []
        for k in range(N_US):
            w, n_ = target_w(cond & (us_thr == k)) if (cond & (us_thr == k)).sum() >= MIN_TARGET else (wp, 0)
            ws.append(np.round(w if n_ >= MIN_TARGET else wp, 5).tolist())
            ns.append(n_)
        tgt[nm] = {"weights": ws, "n": ns, "n_pooled": npool}
    cfg["target"] = {"slots": SLOTS, "key": "screen/other -> [usage situation] -> slot weights (Luce, among "
                     "on-field receivers)", "situations": USAGE_SITU_NAMES, **tgt}

    # ---------------- air yards, throw result, YAC --------------------------------------------
    ay = _np(thr, "air_yards")
    sgrp = SLOT_GROUP[thr["rec_slot"].to_numpy()]
    need = need_bucket(_np(thr, "down"), _np(thr, "togo"))
    pt = thr["ptype"].to_numpy()
    cfg["air_yards"] = fit_table(ay, np.column_stack([sgrp, pt, zone4(_np(thr, "yl")), need]), [N_SG, 4, 4, 5], 120)
    cfg["air_yards"]["key"] = ("slot_group(WR1,WR2,WR3+,TE1,TE2+,RB) x pass_type x zone(<=5,6-10,11-20,21+) x "
                               "3rd/4th-down distance (not 3rd/4th, 1-3, 4-6, 7-9, 10+)")
    yt = np.where(_np(thr, "interception") == 1, 2, np.where(_np(thr, "complete_pass") == 1, 0, 1))
    hc = thr["has_cov"].to_numpy()
    Xt = np.column_stack([situ_of(thr), air_feats(ay, _np(thr, "yl")), thr["pres"].to_numpy(), thr["blitz"].to_numpy(),
                          thr["man"].to_numpy(), thr["sh"].to_numpy(), onehot(pt, 4), onehot(sgrp, N_SG)])
    SG_names = ["sg_WR2", "sg_WR3p", "sg_TE1", "sg_TE2p", "sg_RB"]
    cfg["throw"] = logit(Xt[hc], yt[hc], SITU_NAMES + AIR_NAMES + ["pressure", "blitz", "man", "single_high"]
                         + PT_names + SG_names, THROW, C=2.0)
    log("throw", cfg["throw"]["observed_share"])
    comp = thr.filter(pl.col("complete_pass") == 1)
    cay = _np(comp, "air_yards")
    yac = _np(comp, "yards_after_catch")
    yac_td = (_np(comp, "touchdown") == 1) & (cay < _np(comp, "yl"))
    cfg["yac"] = fit_table(yac, np.column_stack([SLOT_GROUP[comp["rec_slot"].to_numpy()], comp["ptype"].to_numpy(),
                                                 ay_bucket(cay)]), [N_SG, 4, 5], 120, censored=yac_td)
    cfg["yac"]["censoring"] = "TD catches: YAC is a lower bound (Kaplan-Meier)"
    cfg["yac"]["key"] = "slot_group x pass_type x air_yards(<=0,1-5,6-10,11-20,21+)"

    # ---------------- runs --------------------------------------------------------------------
    runs = d.filter((pl.col("kind") == "run") & (pl.col("qb_scramble") == 0) & pl.col("down").is_not_null()
                    & (pl.col("aborted_play").fill_null(0) == 0))
    rs_ = runs["rush_slot"].to_numpy()
    sneak = runs["is_qb_sneak"].fill_null(False).to_numpy()
    rtype = np.where(sneak, 2, np.where(np.isin(rs_, [0, 1]), 1, np.where(rs_ >= 6, 3, 0)))
    rpg = D.personnel_group(runs["n_rb"].fill_null(1).to_numpy(), runs["n_te"].fill_null(1).to_numpy(),
                            runs["n_wr"].fill_null(3).to_numpy())
    cfg["run_type"] = logit(np.column_stack([situ_of(runs), onehot(rpg, 7)]), rtype, SITU_NAMES + P_names, RUN_TYPES, C=2.0)
    ry = _np(runs, "yards_gained")
    short = (_np(runs, "togo") <= 2).astype(int)
    run_td = (_np(runs, "touchdown") == 1) & (runs["td_team"] == runs["posteam"]).fill_null(False).to_numpy() & (ry >= _np(runs, "yl"))
    cfg["run_yards"] = fit_table(ry, np.column_stack([rtype, zone7(_np(runs, "yl")), short]), [4, 7, 2], 150, censored=run_td)
    cfg["run_yards"]["key"] = "run_type(rb,qb,sneak,wr_te) x zone(1-2,3-5,6-10,11-20,21-50,51-89,90-99) x togo<=2"
    log("run_type", cfg["run_type"]["observed_share"])
    # carrier weights: RB-type runs among on-field RB/FB; WR/TE runs among on-field WR/TE
    carr = {}
    gids, ids = runs["game_id"].to_list(), runs["offense_players"].to_list()
    ylr = _np(runs, "yl")
    us_r = usage_situ(*(runs[c].to_numpy() for c in ("qtr", "clock", "sd", "down", "togo", "yl")))
    for nm, tmask, allowed in ([(f"rb_{k}", (rtype == 0) & (us_r == k), POS_SLOTS["RB"]) for k in range(N_US)]
                               + [("rb", rtype == 0, POS_SLOTS["RB"]),
                                  ("wr_te", rtype == 3, POS_SLOTS["WR"] + POS_SLOTS["TE"])]):
        sets, ch = [], []
        for r in np.where(tmask)[0]:
            s = sorted({rk.get((gids[r], p), -1) for p in (ids[r] or "").split(";")} & set(allowed))
            if rs_[r] in s:
                sets.append(np.array(s))
                ch.append(rs_[r])
        carr[nm] = {"weights": np.round(luce(sets, np.array(ch, int), len(SLOTS)), 5).tolist(), "n": len(ch)}
    for k in range(N_US):  # thin situations fall back to all RB runs
        if carr[f"rb_{k}"]["n"] < MIN_TARGET:
            carr[f"rb_{k}"]["weights"] = carr["rb"]["weights"]
    carr["key"] = "rb_<usage situation 0-5> (see on_field.situations); wr_te pooled"
    cfg["carrier"] = carr

    # ---------------- sacks, scrambles, fumbles, returns --------------------------------------
    sk = db.filter(pl.col("sack") == 1)
    cfg["sack_yards"] = fit_table(_np(sk, "yards_gained"), (_np(sk, "yl") >= 90).astype(int)[:, None], [2], 50)
    cfg["sack_yards"]["key"] = "backed up (yl >= 90)"
    sc = db.filter(pl.col("qb_scramble") == 1)
    sc_td = (_np(sc, "touchdown") == 1) & (_np(sc, "yards_gained") >= _np(sc, "yl"))
    cfg["scramble_yards"] = fit_table(_np(sc, "yards_gained"), zone3(_np(sc, "yl"))[:, None], [3], 150, censored=sc_td)
    fam = {
        "rb_run": runs.filter(pl.Series(rtype == 0)), "qb_run": runs.filter(pl.Series(np.isin(rtype, [1, 2]))),
        "wr_te_run": runs.filter(pl.Series(rtype == 3)), "scramble": sc, "sack": sk,
        "completion": d.filter((pl.col("complete_pass") == 1) & ~pl.col("two_pt")),
    }
    fum = {}
    lost_rows = []
    for k, f in fam.items():
        n = f.height
        nf = int((_np(f, "fumble") == 1).sum())
        nl = int((_np(f, "fumble_lost") == 1).sum())
        ntd = int(((_np(f, "fumble_lost") == 1) & (_np(f, "return_touchdown") == 1)).sum())
        fum[k] = {"fumble_rate": round(nf / n, 6), "lost_given_fumble": round(nl / max(nf, 1), 5),
                  "n": n, "n_fumbles": nf, "n_lost": nl, "n_def_td": ntd}
        lost_rows.append(f.filter(pl.col("fumble_lost") == 1).with_columns(is_sack=pl.lit(int(k == "sack"))))
    lr = pl.concat(lost_rows, how="diagonal_relaxed")
    cfg["fumble"] = fum
    # aborted snaps (fumbled exchange, etc.)
    ab = d.filter((pl.col("aborted_play").fill_null(0) == 1) & pl.col("kind").is_in(["pass", "run"]) & ~pl.col("two_pt"))
    n_snaps = d.filter(pl.col("kind").is_in(["pass", "run"]) & ~pl.col("two_pt")).height
    cfg["aborted_snap"] = {"rate": round(ab.height / n_snaps, 6), "lost_rate": round(float((_np(ab, "fumble_lost") == 1).mean()), 4),
                           "yards": fit_table(_np(ab, "yards_gained"), np.zeros((ab.height, 0)), [], 20), "n": ab.height}
    # return yards keyed by the recovering team's distance to the goal line at the recovery spot
    spot = 100 - (_np(lr, "yl") - _np(lr, "yards_gained"))
    ftd = _np(lr, "return_touchdown") == 1
    fsk = lr["is_sack"].to_numpy()
    fb = dist_bucket(spot)
    cfg["fumble_return"] = fit_table(lr["fumble_recovery_1_yards"].fill_null(0).to_numpy().astype(float)[~ftd],
                                     np.column_stack([fsk, fb])[~ftd], [2, 5], 40)
    cfg["fumble_return"]["key"] = "strip sack x recovering team's distance to goal (<=20,21-40,41-60,61-80,81+); non-TD returns"
    cfg["fumble_return"]["td_rate"] = [[round(smooth_rate(ftd[(fsk == a) & (fb == b)].sum(), ((fsk == a) & (fb == b)).sum(),
                                                          ftd[fsk == a].mean(), 10), 5) for b in range(5)] for a in range(2)]
    ints = d.filter((pl.col("interception") == 1) & ~pl.col("two_pt"))
    ez = (_np(ints, "air_yards", 0) >= _np(ints, "yl"))
    tb = _np(ints, "touchback") == 1
    ni = ints.filter(pl.Series(~tb))
    idist = 100 - np.maximum(_np(ni, "yl") - _np(ni, "air_yards", 0), 0)
    ib = dist_bucket(idist)
    itd = _np(ni, "return_touchdown") == 1
    cfg["int_return"] = fit_table(_np(ni, "return_yards")[~itd], ib[~itd][:, None], [5], 60)
    cfg["int_return"]["key"] = "intercepting team's distance to goal at the catch (<=20,21-40,41-60,61-80,81+); non-TD returns"
    cfg["int_return"]["td_rate"] = [round(smooth_rate(itd[ib == b].sum(), (ib == b).sum(), itd.mean(), 10), 5) for b in range(5)]
    cfg["int_return"]["endzone_touchback_rate"] = round(float(tb[ez].mean()) if ez.any() else 0.6, 4)
    cfg["int_return"]["n_endzone"] = int(ez.sum())

    # ---------------- penalties (occurrence = accepted + declined) ---------------------------
    pen = {}
    run_den = d.filter(pl.col("kind").is_in(["run", "np_run"]) & (pl.col("qb_scramble") == 0) & ~pl.col("two_pt"))
    pass_den = d.filter((pl.col("kind").is_in(["pass", "np_pass"]) | (pl.col("qb_scramble") == 1)) & ~pl.col("two_pt"))
    pre_den = d.filter(pl.col("kind").is_in(["run", "pass", "np_run", "np_pass", "np_pre"]) & ~pl.col("two_pt"))

    def count_cls(f: pl.DataFrame) -> dict:
        c = {k: 0 for k in D.PEN_CLASSES}
        for v in f["pen_cls"].drop_nulls().to_list():
            c[v] += 1
        for t, team, off in zip(f["declined_type"], f["declined_team"], f["posteam"]):
            if t is not None:
                v = D.pen_class(t.strip(), team == off)
                if v:
                    c[v] += 1
        return c

    pre = {k: 0 for k in D.PEN_CLASSES}  # accepted pre-snap fouls only (a declined one leaves the play standing)
    for v in pre_den["pen_cls"].drop_nulls().to_list():
        pre[v] += 1
    pen["pre_snap"] = {"off_rate": round(pre["pre_off"] / pre_den.height, 6),
                       "def_rate": round(pre["pre_def"] / pre_den.height, 6), "n_snaps": pre_den.height}
    for nm, den in [("pass", pass_den), ("run", run_den)]:
        c = count_cls(den)
        pen[nm] = {k: round(c[k] / den.height, 6) for k in ["def_dpi", "def_5_auto", "def_15", "off_10", "off_5", "grounding"]}
        pen[nm]["n_plays"] = den.height
    n_dpi = count_cls(pass_den)["def_dpi"]
    inc_int = pass_den.filter(((pl.col("incomplete_pass") == 1) | (pl.col("interception") == 1))).height
    pen["dpi_given_incomplete_or_int"] = round(n_dpi / (inc_int + n_dpi), 5)
    dpi = d.filter(pl.col("penalty_type") == "Defensive Pass Interference")
    pen["dpi_yards"] = fit_table(dpi["penalty_yards"].fill_null(15).to_numpy().astype(float), np.zeros((dpi.height, 0)), [], 30)
    cfg["penalty"] = pen
    log("penalties", pen["pre_snap"], pen["pass"], pen["run"])

    # ---------------- kicking: FG, XP, 2pt ---------------------------------------------------
    fg = d.filter(pl.col("kind") == "fg")
    dist = _np(fg, "kick_distance", 40)
    blocked = (fg["field_goal_result"] == "blocked").to_numpy()
    made = (fg["field_goal_result"] == "made").to_numpy().astype(int)
    Xf = np.column_stack([np.ones(len(dist)), dist / 10, (dist / 10) ** 2])
    cfg["fg"] = logit(Xf[~blocked], made[~blocked], ["const", "d10", "d10sq"], ["miss", "make"], C=50.0)
    cfg["fg"]["block_rate"] = round(float(blocked.mean()), 5)
    cfg["fg"]["block_td_rate"] = round(float((_np(fg, "return_touchdown")[blocked] == 1).mean()) if blocked.any() else 0, 4)
    cfg["fg"]["n_blocked"] = int(blocked.sum())
    xp = d.filter(pl.col("kind") == "xp")
    res = xp["extra_point_result"].fill_null("failed").to_numpy()
    tp = d.filter(pl.col("two_pt"))
    tpr = tp["two_point_conv_result"].fill_null("failure").to_numpy()
    defret = int((_np(d, "defensive_two_point_conv") == 1).sum())
    cfg["pat"] = {"xp_make": round(float((res == "good").mean()), 5), "xp_block": round(float((res == "blocked").mean()), 5),
                  "two_pt_success": round(float((tpr == "success").mean()), 5), "n_xp": int(len(res)), "n_2pt": int(len(tpr)),
                  "def_return_rate": round(defret / max(len(res) + len(tpr), 1), 6), "n_def_return": defret}
    # go-for-two by score diff after the TD (scoring team), early vs Q4
    tries = d.filter(pl.col("kind").is_in(["xp", "two_pt"]))
    diff = np.clip(_np(tries, "sd"), -20, 20).astype(int) + 20
    q4 = (_np(tries, "qtr") >= 4).astype(int)
    go2 = (tries["kind"] == "two_pt").to_numpy().astype(float)
    base = go2.mean()
    tab = np.zeros((41, 2))
    for i in range(41):
        for j in range(2):
            m = (diff == i) & (q4 == j)
            tab[i, j] = smooth_rate(go2[m].sum(), m.sum(), base, 10)
    cfg["pat"]["go_for_two"] = np.round(tab, 4).tolist()
    cfg["pat"]["go_for_two_key"] = "rows: scoring team's lead after the TD, -20..+20; cols: before Q4, Q4/OT"

    # ---------------- punts -----------------------------------------------------------------
    nxt = _next_possession(d)
    pu = nxt.filter(pl.col("kind") == "punt")
    pyl = _np(pu, "yl")
    pb = np.digitize(pyl, [40, 50, 60, 70, 80, 90])  # <40, 40s, 50s, 60s, 70s, 80s, 90+
    blk = _np(pu, "punt_blocked") == 1
    rtd = (_np(pu, "return_touchdown") == 1) & (pu["td_team"] == pu["defteam"]).fill_null(False).to_numpy()
    keep = (pu["next_pos"] == pu["posteam"]).fill_null(False).to_numpy() & ~rtd
    cat = np.where(rtd, 2, np.where(blk, 3, np.where(keep, 1, 0)))
    cats = ["receiving_ball", "kicking_team_keeps", "return_td", "blocked"]
    rate = np.zeros((7, 4))
    for b in range(7):
        m = pb == b
        for c in range(4):
            rate[b, c] = smooth_rate(((cat == c) & m).sum(), m.sum(), (cat == c).mean(), 30)
    rate /= rate.sum(1, keepdims=True)
    nyl = _np(pu, "next_yl", 80)
    norm = cat == 0
    cfg["punt"] = {"categories": cats, "bucket": "punt from yl <40,40s,50s,60s,70s,80s,90+",
                   "category_rate": np.round(rate, 5).tolist(),
                   "receiving_yl": fit_table(nyl[norm], pb[norm][:, None], [7], 80),
                   "keeps_yl": fit_table(nyl[cat == 1], np.zeros(((cat == 1).sum(), 0)), [], 10),
                   "blocked_yl": fit_table(nyl[cat == 3], np.zeros(((cat == 3).sum(), 0)), [], 10),
                   "n": int(len(cat)), "n_blocked": int(blk.sum()), "n_return_td": int(rtd.sum())}

    # ---------------- kickoffs (current rules: seasons since the 2025 kickoff change) --------
    k_as_of = max(as_of, kickoff_before) if kickoff_before else as_of
    kd = _load_cols(k_as_of, range(2025, k_as_of.year + 1), KICK_COLS)
    k_events = kd
    kd = _next_possession(kd.sort(["game_id", "play_id"]))
    prev_safety = kd["safety"].shift(1).fill_null(0).to_numpy() == 1
    ko = kd.filter((pl.col("kind") == "kickoff") & ~pl.Series(prev_safety))
    onside = ko["desc"].fill_null("").str.contains("(?i)onside").to_numpy()
    rtd = (_np(ko, "return_touchdown") == 1) & (ko["td_team"] == ko["posteam"]).fill_null(False).to_numpy()
    lostk = (ko["next_pos"] != ko["posteam"]).fill_null(False).to_numpy() & ~rtd
    reg = ~onside
    nyl = _np(ko, "next_yl", 65)
    ok = reg & ~rtd & ~lostk
    cfg["kickoff"] = {
        "seasons": sorted(kd["season"].unique().to_list()),
        "return_td_rate": round(float(rtd[reg].mean()), 5),
        "kicking_team_recovers_rate": round(float(lostk[reg].mean()), 5),
        "receiving_yl": fit_table(nyl[ok], np.zeros((ok.sum(), 0)), [], 50),
        "touchback_rate_info": round(float(_np(ko, "touchback")[reg].mean()), 4),
        "n": int(reg.sum()), "n_return_td": int(rtd[reg].sum()), "data_before": k_as_of.isoformat(),
    }
    # onside kicks: older seasons too (rate tables need volume)
    od = _next_possession(_load_cols(as_of, range(as_of.year - 3, as_of.year + 1), KICK_COLS).sort(["game_id", "play_id"]))
    ok_all = od.filter(pl.col("kind") == "kickoff")
    ons = ok_all["desc"].fill_null("").str.contains("(?i)onside").to_numpy()
    ksd = -_np(ok_all, "sd")  # kicking team's lead (posteam on kickoffs = receiving team)
    ktrail = np.digitize(-ksd, [1, 9, 17])  # 0: not trailing, 1: 1-8, 2: 9-16, 3: 17+
    tb_ = np.where((_np(ok_all, "qtr") >= 4) & (_np(ok_all, "clock") <= 120), 0,
                   np.where((_np(ok_all, "qtr") >= 4) & (_np(ok_all, "clock") <= 300), 1,
                            np.where((_np(ok_all, "qtr") >= 4) & (_np(ok_all, "clock") <= 600), 2, 3)))
    otab = np.zeros((4, 4))
    for a in range(4):
        for b in range(4):
            m = (ktrail == a) & (tb_ == b)
            otab[a, b] = smooth_rate(ons[m].sum(), m.sum(), ons.mean(), 5)
    rec = (ok_all["next_pos"] != ok_all["posteam"]).fill_null(False).to_numpy()
    on_rows = ok_all.filter(pl.Series(ons & rec))
    cfg["onside"] = {"attempt_rate": np.round(otab, 5).tolist(),
                     "key": "rows: kicking team trailing by 0(not),1-8,9-16,17+; cols: Q4 <=2min, 2-5, 5-10, other",
                     "recovery_rate": round(float(rec[ons].mean()) if ons.any() else 0.1, 4), "n_onside": int(ons.sum()),
                     "recovered_kicking_yl": fit_table(_np(on_rows, "next_yl", 50), np.zeros((on_rows.height, 0)), [], 5),
                     "failed_receiving_yl": fit_table(_np(ok_all.filter(pl.Series(ons & ~rec)), "next_yl", 50),
                                                      np.zeros(((ons & ~rec).sum(), 0)), [], 5),
                     "seasons": sorted(od["season"].unique().to_list())}
    # free kicks after a safety (all seasons on disk; rare)
    # one season at a time (all seasons at once can exhaust memory); only the free-kick rows are kept
    fks = []
    for s_ in range(2016, as_of.year + 1):
        fd = D.load_pbp(as_of, seasons=[s_])
        if fd.height == 0:
            continue
        fd = _next_possession(fd.sort(["game_id", "play_id"]))
        ps = fd["safety"].shift(1).fill_null(0).to_numpy() == 1
        fks.append(fd.filter(pl.Series(ps) & (pl.col("kind").is_in(["kickoff", "punt"]))).select("next_yl"))
        del fd
    fk = pl.concat(fks)
    cfg["free_kick"] = {"receiving_yl": fit_table(_np(fk, "next_yl", 60), np.zeros((fk.height, 0)), [], 5), "n": fk.height}
    log("kickoff", {k: v for k, v in cfg["kickoff"].items() if not isinstance(v, dict)}, "onside rec", cfg["onside"]["recovery_rate"])

    # ---------------- clock -----------------------------------------------------------------
    cfg["out_of_bounds"] = _fit_oob(d)
    cfg["clock"] = _fit_clock(d)
    if kickoff_before:   # holdout fits: kickoff clock time from the same 2025+ kickoffs as the kickoff tables
        cfg["clock"]["duration"]["kickoff"] = _event_duration(k_events, "kickoff")
        cfg["clock"]["duration"]["kickoff"]["data_before"] = k_as_of.isoformat()
    d = d.sort(["game_id", "play_id"])
    cfg["timeouts"] = _fit_timeouts(d)
    cfg["endgame"] = _fit_endgame(d)
    cfg["end_of_half"] = _fit_end_half(d)
    cfg["qb_exit"] = fit_qb_exits(d, roles)
    # ---------------- Stage 2: team ratings settings (tuned on 2019-2024 only) and terms ----
    cfg["team_ratings"] = TR.config_section(tuned, as_of)
    # ---------------- Stage 2: team tendencies (play calling, 4th downs, pace; head-coach resets) ---
    from . import team_tendencies as TN
    tobs = TN.load_observations(as_of, cfg)
    ttuned = TN.tune_all(tobs, log=lambda *a: None)
    cfg["team_tendencies"] = TN.config_section(ttuned)
    # ---------------- Stage 2: team terms, fitted on 2019-2024 plays (team_fit.py) -------------------
    from . import team_fit as TF
    cfg["team_terms"] = TF.fit_terms(cfg, log=log)
    log("team terms", {k: v.get("beta", v.get("gamma")) for k, v in cfg["team_terms"].items()
                       if isinstance(v, dict) and "n" in v})
    log("team ratings", cfg["team_ratings"]["pass"], cfg["team_ratings"]["run"])
    return cfg


KICK_COLS = ["game_id", "play_id", "season", "kind", "posteam", "yl", "safety", "desc", "return_touchdown", "td_team",
             "touchback", "sd", "qtr", "clock"]


def _load_cols(as_of: dt.date, seasons, cols) -> pl.DataFrame:
    """Labeled plays for several seasons, loaded one season at a time with only ``cols`` kept (memory)."""
    parts = []
    for s_ in seasons:
        x = D.load_pbp(as_of, seasons=[s_])
        if x.height:
            parts.append(x.select(cols))
        del x
    return pl.concat(parts)


def _next_possession(d: pl.DataFrame) -> pl.DataFrame:
    """For every row: team and yard line (from that team's view) at the next scrimmage snap in the game."""
    snap = pl.col("kind").is_in(["pass", "run", "kneel", "spike", "punt", "fg", "np_pass", "np_run", "np_pre",
                                 "np_punt", "np_fg"])
    d = d.sort(["game_id", "play_id"])  # sequence-based: never trust row order after joins
    d = d.with_columns(
        _np_pos=pl.when(snap).then(pl.col("posteam")),
        _np_yl=pl.when(snap).then(pl.col("yl")),
    )
    d = d.with_columns(
        next_pos=pl.col("_np_pos").shift(-1).backward_fill().over("game_id"),
        next_yl=pl.col("_np_yl").shift(-1).backward_fill().over("game_id"),
    )
    return d.drop("_np_pos", "_np_yl")


SNAP_KINDS = ["pass", "run", "kneel", "spike", "punt", "fg", "np_pass", "np_run", "np_pre", "np_punt", "np_fg"]


def _snaps_with_next(d: pl.DataFrame) -> pl.DataFrame:
    """Snaps with the clock at the next snap in the same quarter and whether a timeout came in between."""
    d = d.sort(["game_id", "play_id"]).with_columns(is_snap=pl.col("kind").is_in(SNAP_KINDS))
    d = d.with_columns(sidx=pl.col("is_snap").cast(pl.Int32).cum_sum().over(["game_id", "qtr"]))
    tos = (d.filter(pl.col("kind") == "timeout")
           .group_by(["game_id", "qtr", "sidx"])
           .agg(to_any=pl.len(), to_team=pl.col("timeout_team").first()))
    s = d.filter(pl.col("is_snap")).join(tos, on=["game_id", "qtr", "sidx"], how="left")
    s = s.with_columns(to_by_off=(pl.col("to_team") == pl.col("posteam")).fill_null(False))
    late_oob = (((pl.col("qtr") == 2) & (pl.col("clock") <= 115)) | ((pl.col("qtr") >= 4) & (pl.col("clock") <= 295)))
    stop = (pl.col("kind").is_in(["spike", "punt", "fg"]) | (pl.col("incomplete_pass") == 1)
            | ((pl.col("out_of_bounds") == 1) & late_oob) | (pl.col("touchdown") == 1) | (pl.col("interception") == 1)
            | (pl.col("fumble_lost") == 1) | (pl.col("penalty") == 1)).fill_null(False)
    s = s.with_columns(running_after=~stop & pl.col("kind").is_in(["run", "pass", "kneel"]) & (pl.col("to_any").fill_null(0) == 0))
    s = s.with_columns(prev_running=pl.col("running_after").shift(1).over(["game_id", "qtr"]))
    s = s.with_columns(
        next_clock=pl.col("clock").shift(-1).over(["game_id", "qtr"]),
        next_kind=pl.col("kind").shift(-1).over(["game_id", "qtr"]),
        next_pos=pl.col("posteam").shift(-1).over(["game_id", "qtr"]),
        prev_kind=pl.col("kind").shift(1).over(["game_id", "qtr"]),
        to_any=pl.col("to_any").fill_null(0),
    )
    return s


def stops_clock(kind, incomplete, oob, qtr, clock_after, td, turnover, penalty, sack=None) -> np.ndarray:
    """Engine rule: does the clock stop after this play (until the next snap)?"""
    late_oob = ((qtr == 2) & (clock_after <= 120)) | ((qtr >= 4) & (clock_after <= 300))
    return (np.isin(kind, ["spike", "punt", "fg", "kickoff"]) | (incomplete == 1) | ((oob == 1) & late_oob)
            | (td == 1) | (turnover == 1) | (penalty == 1))


MAX_PLAY_SECS = 15  # no real scrimmage play lasts longer; snap-to-snap gaps above this on stopped-clock plays are glitches
RUNOFF_GROUPS = ["run_or_scramble", "complete", "sack", "kneel"]


def _event_duration(d: pl.DataFrame, kind: str) -> dict:
    """Seconds from a field goal or kickoff to the next event (kickoff or snap) in the same quarter.
    Kickoffs: 2025+ rules only."""
    ev = d.filter(pl.col("kind").is_in(SNAP_KINDS + ["kickoff"])).sort(["game_id", "play_id"]).with_columns(
        nclock=pl.col("clock").shift(-1).over(["game_id", "qtr"]))
    ev = ev.filter(pl.col("nclock").is_not_null())
    gap = _np(ev, "clock") - _np(ev, "nclock")
    m = (gap >= 0) & (gap < 60) & (ev["kind"].to_numpy() == kind)
    if kind == "kickoff":
        m &= _np(ev, "season") >= 2025
    out = fit_table(gap[m], np.zeros((m.sum(), 0)), [], 30)
    if kind == "kickoff":
        out["note"] = "2025+ kickoff rules"
    return out


def _fit_clock(d: pl.DataFrame) -> dict:
    s = _snaps_with_next(d)
    s = s.filter(pl.col("next_clock").is_not_null())
    dt_ = (_np(s, "clock") - _np(s, "next_clock"))
    kind = s["kind"].to_numpy()
    inc = _np(s, "incomplete_pass")
    oob = _np(s, "out_of_bounds")
    qtr = _np(s, "qtr")
    cl = _np(s, "next_clock")
    clock_now = _np(s, "clock")
    td = _np(s, "touchdown")
    tov = ((_np(s, "interception") == 1) | (_np(s, "fumble_lost") == 1)).astype(float)
    pen = _np(s, "penalty")
    sack = _np(s, "sack")
    scr = _np(s, "qb_scramble")
    comp = _np(s, "complete_pass")
    has_to = s["to_any"].to_numpy() > 0
    cross2 = (((qtr == 2) | (qtr >= 4)) & (clock_now > 120) & (cl <= 120))
    ok = ~cross2 & (dt_ >= 0) & (dt_ < 100)
    clean = ok & ~has_to
    stops = stops_clock(kind, inc, oob, qtr, cl, td, tov, pen)
    # play started inside the window where out of bounds stops the clock until the snap
    late_oob = (oob == 1) & (((qtr == 2) & (clock_now <= 115)) | ((qtr >= 4) & (clock_now <= 295)))
    late = ((qtr == 2) & (clock_now <= 120)) | ((qtr >= 4) & (clock_now <= 300))
    # play durations from plays followed by a stopped clock
    dur = {}
    for nm, m in [("incomplete", (kind == "pass") & (inc == 1) & (pen == 0)),
                  ("run", (kind == "run") & late_oob & (scr == 0) & (pen == 0)),
                  ("complete", (kind == "pass") & (comp == 1) & late_oob & (pen == 0)),
                  ("scramble", (scr == 1) & late_oob & (pen == 0)),
                  ("spike", kind == "spike"), ("punt", kind == "punt")]:
        mm = m & clean & (dt_ <= MAX_PLAY_SECS)  # longer gaps are clock-log glitches (reviews, stoppages)
        dur[nm] = fit_table(dt_[mm], np.zeros((mm.sum(), 0)), [], 30)
        dur[nm]["n"] = int(mm.sum())
        dur[nm]["mean"] = round(float(dt_[mm].mean()), 3)
    mean_dur = {k: v["mean"] for k, v in dur.items()}
    # time from a penalty no-play to the next snap (foul, enforcement, ready signal), by late window
    for nm, m in [("pre_snap_penalty", kind == "np_pre"), ("live_penalty_no_play", np.isin(kind, ["np_pass", "np_run"]))]:
        mm = m & clean
        dur[nm] = fit_table(dt_[mm], late[mm].astype(int)[:, None], [2], 30)
        dur[nm]["key"] = "late window (Q2 last 2:00 / Q4 last 5:00)"
    # runoff (snap-to-snap gap minus play duration) on running-clock plays: tempo x previous play
    grp = np.where(kind == "kneel", 3, np.where(sack == 1, 2, np.where((kind == "pass") & (comp == 1), 1, 0)))
    kd = np.where(kind == "kneel", 1.0, np.where(sack == 1, mean_dur["complete"],
                  np.where((kind == "pass") & (comp == 1), mean_dur["complete"],
                           np.where(scr == 1, mean_dur["scramble"], mean_dur["run"]))))
    runoff = np.clip(dt_ - kd, 0, None)
    # tempo bands from the clock when the play ended (snap clock minus the play's typical duration),
    # which is what the engine knows when it draws the runoff
    tband, sband = tempo(qtr, np.maximum(clock_now - kd, 0), _np(s, "sd"))
    run_m = clean & ~stops & np.isin(kind, ["run", "pass", "kneel"]) & (oob == 0)
    # Stage 2 (stage plan item 8): time between snaps drifts by season, so the runoff tables weight each
    # season RECENCY_R ** (seasons before the latest); RECENCY_R was tuned on 2021-2024 (next-season error)
    season = _np(s, "season")
    rw = RECENCY_R ** (season.max() - season)
    t_run = fit_table(runoff[run_m], np.column_stack([tband, sband, grp])[run_m], [N_TB, N_SB, 4], 60, weights=rw[run_m])
    t_run["key"] = "time band x score band x previous play (run/scramble, completion, sack, kneel)"
    # out of bounds outside the late windows: clock restarts on the ready signal
    oob_m = clean & (oob == 1) & ~stops & np.isin(kind, ["run", "pass"])
    t_oob = fit_table(runoff[oob_m], np.column_stack([tband, sband])[oob_m], [N_TB, N_SB], 80, weights=rw[oob_m])
    # end of half when the offense needs the clock: runoff by seconds left and field-goal range.
    # When the half expired before another snap, the runoff is only known to be >= the time left
    # (censored), so the fit reproduces how often real teams run out of time.
    t_end = _fit_end_half_runoff(d, mean_dur)
    # seconds that run off between a running-clock play and a timeout
    # by who calls it: the defense stops the clock at once (2022-24 Q4 1:01-5:00: median 6 s), an offense
    # that leads lets the play clock run down first (44 s)
    pre_m = ok & has_to & ~stops & np.isin(kind, ["run", "pass", "kneel"])
    by_off = s["to_by_off"].fill_null(False).to_numpy()
    caller = np.where(by_off, np.where(_np(s, "sd") >= 1, 2, 1), 0)
    t_pre = fit_table(runoff[pre_m], np.column_stack([to_time_bucket(qtr, cl), caller])[pre_m], [5, 3], 40)
    t_pre["key"] = ("timeout time bucket (<=30s, 31-60, 61-120, 121-300 Q4/OT, other) x caller (defense, "
                    "offense tied or trailing, offense leading)")
    # field goals and kickoffs: time to the next event (kickoff or snap)
    dur["fg"] = _event_duration(d, "fg")
    dur["kickoff"] = _event_duration(d, "kickoff")
    return {"duration": dur, "runoff": t_run, "runoff_oob": t_oob, "runoff_before_timeout": t_pre,
            "runoff_end_half": t_end,
            "recency": {"r": RECENCY_R, "applies_to": ["runoff", "runoff_oob"],
                        "season_weights": {int(x): round(RECENCY_R ** (season.max() - x), 4) for x in np.unique(season)},
                        "tuned": "2021-2024: mean squared error of next season's runoff cell means, r in 1/0.8/0.6/0.4/0.2/0 "
                                 "-> 0.4 (2.49 vs 2.78 equal weights); holdout 2025-26 1.50 vs 1.53"},
            "time_bands": TIME_BAND_NAMES, "score_bands": SCORE_BAND_NAMES, "runoff_groups": RUNOFF_GROUPS, "kneel_duration": 1.0,
            "note": "durations: snap-to-next-snap gaps on plays that stop the clock; runoff: snap-to-snap gap minus "
                    "mean duration on running-clock plays"}


RECENCY_R = 0.4        # season weight ratio for the runoff tables (diagnostics/stage2_recency.py)
END_HALF_SECS = 35      # the end-of-half tables apply when the clock after the play is at or below this
FG_RANGE_YL = 40        # ball at or inside the opponent 40 (a 57-yard try or shorter)


def needs_clock(qtr, sd):
    """Offense wants to stop the clock and score: end of the 1st half (any score) or Q4/OT trailing by 16 or
    less or tied (down 17+ late, real teams mostly concede and let the clock run)."""
    qtr, sd = np.asarray(qtr), np.asarray(sd)
    return (qtr == 2) | ((qtr >= 4) & (sd <= 0) & (sd >= -16))


def end_half_bucket(clock_after):
    return np.digitize(np.asarray(clock_after, float), [5.5, 15.5])  # <=5s, 6-15s, 16-35s


def _fit_end_half_runoff(d: pl.DataFrame, mean_dur: dict) -> dict:
    s = _snaps_with_next(d).filter(pl.col("kind").is_in(["run", "pass"]))
    kind = s["kind"].to_numpy()
    qtr = _np(s, "qtr")
    nc = s["next_clock"].to_numpy().astype(float)
    ended = np.isnan(nc)
    stops = stops_clock(kind, _np(s, "incomplete_pass"), _np(s, "out_of_bounds"), qtr, np.nan_to_num(nc),
                        _np(s, "touchdown"), ((_np(s, "interception") == 1) | (_np(s, "fumble_lost") == 1)).astype(float),
                        _np(s, "penalty"))
    comp = _np(s, "complete_pass") == 1
    scr = _np(s, "qb_scramble") == 1
    kd = np.where(comp | (_np(s, "sack") == 1), mean_dur["complete"], np.where(scr, mean_dur["scramble"], mean_dur["run"]))
    after = np.maximum(_np(s, "clock") - kd, 0)
    yl_after = _np(s, "yl") - _np(s, "yards_gained")
    m = (~stops & needs_clock(qtr, _np(s, "sd")) & (after <= END_HALF_SECS) & (s["to_any"].to_numpy() == 0)
         & (_np(s, "out_of_bounds") == 0))
    # runoff as a share of the time left: teams pace to the clock (with 7 s left they snap with ~3 s left,
    # with 30 s left they use more of it). Ran out of time = share of at least 1 (censored).
    m &= after >= 1
    share = np.where(ended, 1.0, np.clip(np.nan_to_num(_np(s, "clock") - nc) - kd, 0, None) / np.maximum(after, 1))
    share = np.minimum(share, 1.0)
    keys = np.column_stack([end_half_bucket(after), (yl_after <= FG_RANGE_YL).astype(int),
                            (_np(s, "to_off") > 0).astype(int)])
    t = fit_table(share[m], keys[m], [3, 2, 2], 25, censored=ended[m], km={"top": 9.0, "step": 1e-3, "integer": False})
    # values are shares of the clock left after the play; the top (9) means "never snapped again"
    t["key"] = (f"share of the remaining clock used before the next snap: [clock after the play <=5s, 6-15s, "
                f"16-{END_HALF_SECS}s][field-goal range: ball inside opp {FG_RANGE_YL}][offense still has a timeout]; Q2 any score or Q4/OT trailing "
                "by 16 or less/tied, running clock, no timeout. Censored (>= 1) when the period ended first.")
    t["ran_out_share"] = [round(float(ended[m & (keys[:, 0] == b)].mean()), 4) if (m & (keys[:, 0] == b)).any() else None
                          for b in range(3)]
    t["ran_out_share_with_timeout"] = [round(float(ended[m & (keys[:, 0] == b) & (keys[:, 2] == 1)].mean()), 4)
                                       if (m & (keys[:, 0] == b) & (keys[:, 2] == 1)).any() else None for b in range(3)]
    return t


LATE_SECS = 20          # "final seconds": end-of-half kick / shot-play window


def need_fg(qtr, sd):
    """A field goal helps: end of the 1st half (any score), or Q4/OT trailing by 3 or less or tied."""
    qtr, sd = np.asarray(qtr), np.asarray(sd)
    return (qtr == 2) | ((qtr >= 4) & (sd <= 0) & (sd >= -3))


def kick_now_bucket(clock):
    return np.digitize(np.asarray(clock, float), [4, 8, 13])  # 1-3s, 4-7s, 8-12s, 13-20s


def shot_state(qtr, sd, clock, to_off):
    """End-of-half/game shot play: the offense needs the clock and either one play is left (<=6 s)
    or it has no timeout with 20 s or less. Returns 0 none, 1 last play, 2 no timeout 7-20 s."""
    qtr, clock, to_off = map(np.asarray, (qtr, clock, to_off))
    nc = needs_clock(qtr, sd)
    st = np.zeros(qtr.shape, int)
    st[nc & (clock > 6) & (clock <= LATE_SECS) & (to_off <= 0)] = 2
    st[nc & (clock <= 6)] = 1
    return st


def _fit_endgame(d: pl.DataFrame) -> dict:
    """Final-seconds decisions and shot throws (Q2, or Q4/OT when the offense needs the clock)."""
    s = d.filter(pl.col("kind").is_in(["pass", "run", "spike", "fg"]) & ~pl.col("two_pt") & pl.col("down").is_not_null())
    q, c, sd, yl = _np(s, "qtr"), _np(s, "clock"), _np(s, "sd"), _np(s, "yl")
    k, dn, to = s["kind"].to_numpy(), _np(s, "down"), _np(s, "to_off")
    out = {}
    # 1) kick now / spike / run a play, on 1st-3rd down in field-goal range in the last 20 s
    m = need_fg(q, sd) & (dn <= 3) & (yl <= FG_RANGE_YL) & (c <= LATE_SECS)
    cls = np.where(k == "fg", 0, np.where(k == "spike", 1, 2))
    cb = kick_now_bucket(c)
    tab = np.zeros((4, 2, 3))
    for b in range(4):
        for t in range(2):
            mm = m & (cb == b) & ((to > 0) == t)
            prior = np.bincount(cls[m & (cb == b)], minlength=3) / max((m & (cb == b)).sum(), 1)
            tab[b, t] = (np.bincount(cls[mm], minlength=3) + 10 * prior) / (mm.sum() + 10)
    out["kick_now"] = {"classes": ["kick", "spike", "play"], "p": np.round(tab, 5).tolist(),
                       "key": f"[clock at the snap 1-3s, 4-7s, 8-12s, 13-20s][offense has a timeout]; 1st-3rd down, "
                              f"ball inside opp {FG_RANGE_YL}, Q2 any score or Q4/OT down 3 or less/tied",
                       "n": int(m.sum())}
    # 2) shot throws: depth and out-of-bounds rate
    st = shot_state(q, sd, c, to)
    thr = (k == "pass") & (_np(s, "sack") == 0) & s["air_yards"].is_not_null().to_numpy() & (st > 0)
    ay = _np(s, "air_yards")
    zone = np.digitize(yl, [21, 41])  # <=20, 21-40, 41+
    out["shot_air_yards"] = fit_table(ay[thr], np.column_stack([st[thr] - 1, zone[thr]]), [2, 3], 40)
    out["shot_air_yards"]["key"] = "[last play <=6s, no timeout 7-20s][ball at opp <=20, 21-40, 41+]"
    cp = _np(s, "complete_pass") == 1
    it = _np(s, "interception") == 1
    comp = cp & (_np(s, "touchdown") == 0) & thr
    oob = _np(s, "out_of_bounds") == 1
    inr = yl <= FG_RANGE_YL
    res = np.zeros((2, 2, 3))   # [state][in range]: P(complete), P(interception), P(out of bounds | non-TD catch)
    for a in (1, 2):
        for z in (0, 1):
            mm = thr & (st == a) & (inr == z)
            res[a - 1, z] = [cp[mm].mean(), it[mm].mean(), oob[comp & (st == a) & (inr == z)].mean()]
    out["shot_result"] = {"p": np.round(res, 5).tolist(),
                          "key": "[last play <=6s, no timeout 7-20s][ball outside / inside opp 40]: "
                                 "[P(complete), P(interception), P(out of bounds | caught short of the goal line)]",
                          "n": [[int((thr & (st == a) & (inr == z)).sum()) for z in (0, 1)] for a in (1, 2)]}
    return out


def gain_bucket(g):
    return np.digitize(np.asarray(g), [1, 6, 11, 21])  # <=0, 1-5, 6-10, 11-20, 21+


def _fit_oob(d: pl.DataFrame) -> dict:
    """P(play ends out of bounds) by family (rb/qb/wr run, completion, scramble) x gain bucket x hurry-up."""
    s = d.filter(pl.col("kind").is_in(["run", "pass"]) & ~pl.col("two_pt") & (pl.col("touchdown") == 0)
                 & (pl.col("sack") == 0) & (pl.col("interception") == 0))
    scr = _np(s, "qb_scramble") == 1
    comp = _np(s, "complete_pass") == 1
    run = (s["kind"] == "run").to_numpy() & ~scr
    fam = np.where(scr, 2, np.where(comp, 1, np.where(run, 0, -1)))
    gb = gain_bucket(_np(s, "yards_gained"))
    hur = hurry(_np(s, "qtr"), _np(s, "clock"), _np(s, "sd"))
    oob = _np(s, "out_of_bounds") == 1
    tab = np.zeros((3, 5, 2))
    for f in range(3):
        for g in range(5):
            for h in range(2):
                m = (fam == f) & (gb == g) & (hur == h)
                parent = oob[(fam == f) & (gb == g)].mean()
                # thin cells (< 300 plays) use the play-type x gain rate (overfitting check, Dec 2026)
                tab[f, g, h] = parent if m.sum() < 300 else smooth_rate(oob[m].sum(), m.sum(), parent, 30)
    # protecting a lead: Q4, last 5:00 (where going out of bounds stops the clock), offense up 1-16. Ball carriers
    # stay in bounds: observed / table-expected out-of-bounds count on those plays.
    lead = (fam >= 0) & (_np(s, "qtr") == 4) & (_np(s, "clock") <= 300) & (_np(s, "sd") >= 1) & (_np(s, "sd") <= 16)
    exp = tab[fam[lead], gb[lead], hur[lead]].sum()
    obs = oob[lead].sum()
    return {"rate": np.round(tab, 5).tolist(),
            "key": "[run, completion, scramble][gain <=0,1-5,6-10,11-20,21+][hurry-up no/yes] (non-TD plays)",
            "protect_lead_ratio": round(float(obs / exp), 4), "protect_lead_se": round(float(np.sqrt(obs) / exp), 4),
            "protect_lead_n": int(lead.sum()),
            "protect_lead_key": "multiplier on the rate when the offense is up 1-16 in Q4 with 5:00 or less"}


def _fit_timeouts(d: pl.DataFrame) -> dict:
    """Timeout called before the next snap of the same drive, by clock state, half, time and score."""
    s = _snaps_with_next(d).filter(pl.col("next_clock").is_not_null() & (pl.col("next_pos") == pl.col("posteam"))
                                   & ~pl.col("kind").is_in(["punt", "fg"]))
    kind = s["kind"].to_numpy()
    qtr = _np(s, "qtr")
    cl = _np(s, "next_clock")
    stops = stops_clock(kind, _np(s, "incomplete_pass"), _np(s, "out_of_bounds"), qtr, cl, _np(s, "touchdown"),
                        ((_np(s, "interception") == 1) | (_np(s, "fumble_lost") == 1)).astype(float), _np(s, "penalty"))
    running = (~stops & np.isin(kind, ["run", "pass", "kneel"])).astype(int)
    tb = to_time_bucket(qtr, np.maximum(_np(s, "clock") - 6, 0))
    ss = score_band(_np(s, "sd"))
    to_by_off = s["to_by_off"].fill_null(False).to_numpy()
    has_to = s["to_any"].to_numpy() > 0
    q2 = (qtr == 2).astype(int)
    out = {}
    # thin cells shrink toward the same side of the clock: score bands where the offense leads (up 1+) and
    # where it trails or is tied need the clock in opposite ways, and the two halves differ (a prior pooled
    # over both gave a leading offense in Q4 with 30 s left a 66% timeout rate from 4 real plays)
    lead_band = np.arange(N_SB) >= 4
    # plays that ran into the two-minute warning: the warning stopped the clock, nobody chose not to call one
    c0 = _np(s, "clock")
    warn = ((qtr == 2) | (qtr == 4)) & (c0 > 120) & (c0 - 6 <= 120)
    kneel = kind == "kneel"
    def_called = has_to & ~to_by_off
    # the engine draws the defense's timeout first (it calls it at once; an offense lets the play clock run
    # down first), so the offense's rate is among snaps where the defense did not call one; kneels have
    # their own defense table (after a kneel the defense often concedes)
    for who, called, avail in [("offense", has_to & to_by_off, (_np(s, "to_off") > 0) & ~warn & ~def_called),
                               ("defense", def_called, (_np(s, "to_def") > 0) & ~warn & ~kneel)]:
        tab = np.zeros((2, 2, 5, N_SB))
        for r in range(2):
            for h in range(2):
                for b in range(5):
                    base = avail & (running == r) & (tb == b) & (q2 == h)   # same half: end-of-half timeouts differ
                    for c in range(N_SB):
                        side = base & (lead_band[ss] == lead_band[c])
                        # no decisions at all on this side (e.g. a leading offense, Q4, <=30 s, running clock:
                        # the defense called every real timeout first) -> none in the sim either
                        prior = called[side].mean() if side.any() else 0.0
                        m = base & (ss == c)
                        tab[r, h, b, c] = smooth_rate(called[m].sum(), m.sum(), prior, 15)
        out[who] = np.round(tab, 5).tolist()
    km = (_np(s, "to_def") > 0) & ~warn & kneel & (running == 1)
    tab = np.zeros((2, 5))
    for h in range(2):
        for b in range(5):
            m = km & (q2 == h) & (tb == b)
            tab[h, b] = smooth_rate(def_called[m].sum(), m.sum(), def_called[km & (tb == b)].mean() if (km & (tb == b)).any()
                                    else def_called[km].mean(), 15)
    out["defense_after_kneel"] = np.round(tab, 5).tolist()
    out["defense_after_kneel_key"] = "[half: Q1/Q3/Q4/OT=0, Q2=1][time bucket]: P(defense timeout) after a kneel, clock running"
    # timeouts between a change of possession (punt, FG, score, turnover) and the new drive's first snap
    a = _snaps_with_next(d).filter(pl.col("next_clock").is_not_null()
                                   & ((pl.col("next_pos") != pl.col("posteam")) | pl.col("kind").is_in(["punt", "fg"])))
    qa = _np(a, "qtr")
    ha = (qa == 2).astype(int)
    tba = to_time_bucket(qa, _np(a, "next_clock"))
    hasa = a["to_any"].to_numpy() > 0
    by_new_off = (a["to_team"] == a["next_pos"]).fill_null(False).to_numpy()
    for who, called in [("fresh_offense", hasa & by_new_off), ("fresh_defense", hasa & ~by_new_off)]:
        tab = np.zeros((2, 5))
        for h in range(2):
            for b in range(5):
                m = (ha == h) & (tba == b)
                tab[h, b] = smooth_rate(called[m].sum(), m.sum(), called[tba == b].mean() if (tba == b).any() else 0, 15)
        out[who] = np.round(tab, 5).tolist()
    # end of half: the offense needs the clock, it was running after the play, the offense has a timeout
    yl_after = _np(s, "yl") - _np(s, "yards_gained")
    after = np.maximum(_np(s, "clock") - 6, 0)
    lc = ((running == 1) & needs_clock(qtr, _np(s, "sd")) & (after <= END_HALF_SECS) & (_np(s, "to_off") > 0)
          & (_np(s, "touchdown") == 0))
    off_called = has_to & to_by_off
    eb, fr = end_half_bucket(after), (yl_after <= FG_RANGE_YL).astype(int)
    tab = np.zeros((2, 3, 2))
    for h in range(2):
        for b in range(3):
            for f in range(2):
                mm = lc & (q2 == h) & (eb == b) & (fr == f)
                prior = off_called[lc & (eb == b) & (fr == f)].mean()
                tab[h, b, f] = smooth_rate(off_called[mm].sum(), mm.sum(), prior, 15)
    out["end_half_offense"] = np.round(tab, 5).tolist()
    out["end_half_key"] = (f"[half: Q4/OT=0, Q2=1][clock after the play <=5s, 6-15s, 16-{END_HALF_SECS}s][field-goal "
                           "range]: P(offense timeout) when it needs the clock (Q2, or Q4/OT trailing/tied), the clock "
                           "is running and it has a timeout")
    s_all = _snaps_with_next(d)
    n_to = s_all["to_any"].to_numpy()
    out["second_timeout_rate"] = round(float((n_to >= 2).sum() / max((n_to >= 1).sum(), 1)), 5)
    out["fresh_key"] = "[half: Q1/Q3/Q4/OT=0, Q2=1][time bucket]: P(timeout before a new drive's first snap)"
    out["key"] = ("[clock after the play: stopped=0, running=1][half: Q1/Q3/Q4/OT=0, Q2=1]"
                  "[time: <=30s, 31-60, 61-120, 121-300 (Q4/OT), other][offense score band: down 17+, 9-16, 1-8, tied, up 1-8, 9-16, 17+]; "
                  "same drive only (not after punts/FGs/changes of possession)")
    return out


def _fit_end_half(d: pl.DataFrame) -> dict:
    s = _snaps_with_next(d)
    kind = s["kind"].to_numpy()
    qtr = _np(s, "qtr")
    cl = _np(s, "clock")
    yl = _np(s, "yl")
    sd = _np(s, "sd")
    down = _np(s, "down", 1)
    # kneel at end of Q2 (or Q4 tied): by clock at snap and field position
    m = ((qtr == 2) | ((qtr == 4) & (sd == 0))) & (cl <= 120) & np.isin(kind, ["run", "pass", "kneel", "spike"])
    cb = np.digitize(cl, [21, 41, 61])
    yb = np.digitize(yl, [50, 75])
    kn = kind == "kneel"
    tab = np.zeros((4, 3))
    for a in range(4):
        for b in range(3):
            mm = m & (cb == a) & (yb == b)
            tab[a, b] = smooth_rate(kn[mm].sum(), mm.sum(), kn[m].mean(), 40)  # 40: borrow more (overfitting check)
    # spikes: clock running at the snap in hurry-up windows
    prev_run = s["prev_running"].fill_null(False).to_numpy()
    hurry = ((qtr == 2) | ((qtr >= 4) & (sd <= 0))) & (cl <= 120) & (down <= 3)
    spk = kind == "spike"
    sm = hurry & np.isin(kind, ["run", "pass", "spike"]) & prev_run
    stab = np.zeros((3, 2))
    cb2 = np.digitize(cl, [31, 61])
    t0 = (_np(s, "to_off") > 0).astype(int)
    for a in range(3):
        for b in range(2):
            mm = sm & (cb2 == a) & (t0 == b)
            stab[a, b] = smooth_rate(spk[mm].sum(), mm.sum(), spk[sm].mean(), 10)
    # desperation: last snap of a half from beyond FG range
    last = (cl <= 6) & ((qtr == 2) | (qtr >= 4)) & (yl >= 35) & np.isin(kind, ["pass", "run"])
    hm = last & (kind == "pass") & (_np(s, "air_yards", 0) >= 35)
    lat = last & s["desc"].fill_null("").str.contains("(?i)lateral").to_numpy()
    return {
        "kneel_rate": np.round(tab, 4).tolist(),
        "kneel_key": "Q2 (or Q4 tied), clock at snap <=20,21-40,41-60,61-120 x yl <50, 50-74, 75+",
        "spike_rate": np.round(stab, 4).tolist(),
        "spike_key": "hurry-up, clock running, downs 1-3: clock <=30,31-60,61-120 x offense timeouts 0, >0 "
                     "(applied only when the clock is running)",
        "hail_mary": {"td": round(float(_np(s, "touchdown")[hm].mean()), 4), "int": round(float(_np(s, "interception")[hm].mean()), 4),
                      "n": int(hm.sum())},
        "lateral": {"td": round(float(_np(s, "touchdown")[lat].mean()) if lat.any() else 0.02, 4), "n": int(lat.sum())},
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--as-of", default=dt.date.today().isoformat())
    ap.add_argument("--seasons", type=int, default=3)
    ap.add_argument("--out", default=str(CONFIG))
    ap.add_argument("--kickoff-before", default=None, help="holdout fits: kickoff tables may use games before this date")
    a = ap.parse_args(argv)
    as_of = dt.date.fromisoformat(a.as_of)
    kb = dt.date.fromisoformat(a.kickoff_before) if a.kickoff_before else None
    with cache.step("data load + labeling"):
        prepare(as_of, a.seasons)
    with cache.step("fit"):
        cfg = build(as_of, a.seasons, kickoff_before=kb)
    Path(a.out).write_text(
        "# Play-by-play engine: every fitted league-average number (generated by nflsim.pbp_engine.fit).\n"
        f"# fit_date {cfg['meta']['fit_date']}, data before {cfg['meta']['as_of']}, seasons {cfg['meta']['seasons']}.\n"
        "# Do not hand-edit: re-run the fitter. Hand-set rules live in engine.py RULES.\n\n" + dumps(cfg))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
