"""Model fixes from the under-bias study (diagnostics/under_bias_report.md, step 3).

Every fix is OFF by default, and with all of them off the model is exactly the
earlier one. Switch them on with `simulate_game(..., fixes=Fixes(...))`, the
`--fixes` option of `diagnostics/fix_backtest.py`, or config/model_fixes.toml
(read by the app; every entry is false until the results are approved).

None of them uses sportsbook information: every input is nflverse data from
games strictly before the one simulated.

  shrink       Looser shrinkage of player usage and efficiency toward the role
               average (PlayerParams prior strengths cut, see SHRINK_PARAMS).
  pass_volume  Team pass tendency: each offense's drive templates are tilted
               toward pass-heavier or run-heavier real drives (the same lever as
               the M2.7 passing shock, but fixed per team) by its trailing pass
               rate over expected (nflverse xpass), shrunk.
  qb_rush      QB rushing personalized: template scrambles are kept or turned
               into dropbacks in proportion to the QB's own trailing scramble rate,
               and the QB's designed-run share leans on his own history
               (QB_K_SHARE instead of the shared prior strength).
  practice     Last practice participation for players without a game status
               (DNP / Limited with no designation, or a midweek report before
               statuses exist): P(active) is capped at the historical play rate
               for that practice bucket. Teammates absorb the usage through the
               existing re-normalization.
  low_tail     Starting-QB early exits (blowout pulls, injury/benching) back on:
               the simulator mechanism that produces short QB games.
  pace         Team tempo: each offense's simulated drive durations are scaled by
               its trailing seconds per play relative to the league, shrunk.
  role_shift   Role changes: when a player's last ROLE_RECENT games of snap share or
               target/carry share differ sharply from his longer history, his
               usage is fit with a short half-life (recent games dominate). The
               pregame depth chart is already the latest one published before
               kickoff (players.build_roles).
  center       Evaluation-only: a pooled per-stat shift learned from earlier
               weeks' errors (diagnostics/fix_backtest.py). Not used by the model.
"""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from .ingest import PROCESSED, load

CONFIG = Path(__file__).resolve().parents[2] / "config" / "model_fixes.toml"


@dataclass(frozen=True)
class Fixes:
    shrink: bool = False
    pass_volume: bool = False
    qb_rush: bool = False
    practice: bool = False
    low_tail: bool = False
    pace: bool = False
    role_shift: bool = False

    def any(self) -> bool:
        return any(getattr(self, f.name) for f in fields(self))

    def tag(self) -> str:
        return "+".join(f.name for f in fields(self) if getattr(self, f.name)) or "none"

    @classmethod
    def parse(cls, spec: str | None) -> "Fixes":
        """"shrink,pass_volume" -> Fixes; None / "" / "none" -> all off."""
        names = [x.strip() for x in (spec or "").replace("+", ",").split(",") if x.strip()]
        names = [x for x in names if x != "none"]
        valid = {f.name for f in fields(cls)}
        bad = [x for x in names if x not in valid]
        if bad:
            raise ValueError(f"unknown fix(es) {bad}; valid: {sorted(valid)}")
        return cls(**{x: True for x in names})


def load_fixes(path: Path | None = None) -> Fixes:
    """Fixes switched on in config/model_fixes.toml (all off if the file is missing)."""
    p = path or CONFIG
    if not p.exists():
        return Fixes()
    cfg = tomllib.loads(p.read_text()).get("fixes", {})
    return Fixes(**{f.name: bool(cfg.get(f.name, False)) for f in fields(Fixes)})


# --------------------------------------------------------------------------- #
# Fix settings. Shrinkage chosen on seasons 2022-2023 (before every backtest game) from
# 3 candidates (diagnostics/fix_backtest.py --shrink-params). Not tuned on 2024-2026.
# --------------------------------------------------------------------------- #
SHRINK_PARAMS = {"k_share": 30.0, "k_catch": 20.0, "k_bins": 15.0, "k_td": 30.0}   # was 60 / 40 / 30 / 30
TREND = {"halflife_games": 6.0, "season_carry": 0.5, "max_games": 24}
K_PROE = 150.0         # prior strength (plays) pulling a team's pass rate over expected to 0
PROE_TO_TILT = 5.8     # tilt per unit of pass rate over expected: 1 tilt unit moves the simulated
                       # dropback share by 0.171 (2023 week 8 game, tilt -0.5..0.5); 1/0.171 = 5.8
K_SCRAMBLE = 50.0      # prior strength (dropbacks) pulling a QB's scramble rate to the league's
K_PACE = 300.0         # prior strength (plays) pulling a team's seconds/play to the league's
PACE_CLIP = (0.85, 1.15)
QB_K_SHARE = 10.0     # qb_rush: prior strength (team carries) for the QB's designed-run share
ROLE_RECENT = 3        # games in the "recent" window
ROLE_SNAP_JUMP = 0.30  # |recent - longer snap share| that counts as a role change
ROLE_SHARE_JUMP = 0.12 # |recent - longer target or carry share| that counts as one
ROLE_HALFLIFE = 1.5    # half-life (games) used once a role change is detected


# --------------------------------------------------------------------------- #
# Per team-game and QB-game rates from play-by-play (cached to disk)
# --------------------------------------------------------------------------- #
RATES = PROCESSED / "fix_rates.parquet"
QB_RATES = PROCESSED / "fix_qb_rates.parquet"


def build_rates(verbose: bool = True):
    """Team-game pass rate over expected / seconds per play, QB-game scrambles."""
    import polars as pl
    p = load("pbp").select(["game_id", "season", "posteam", "pass", "rush", "xpass", "qb_dropback",
                            "qb_scramble", "passer_player_id", "rusher_player_id", "yards_gained",
                            "play_type", "two_point_attempt"]).to_pandas()
    p = p[p["posteam"].notna() & (p["two_point_attempt"].fillna(0) == 0)]
    pr = p[p["play_type"].isin(["pass", "run"]) & p["xpass"].notna()]
    team = (pr.assign(oe=pr["pass"].astype(float) - pr["xpass"])
            .groupby(["game_id", "posteam"]).agg(n_plays=("oe", "size"), oe_sum=("oe", "sum"))
            .reset_index().rename(columns={"posteam": "team"}))
    d = pd.read_parquet(PROCESSED / "drives.parquet")
    d = d[d["result"] != "End of half"] if "result" in d else d
    sp = (d.groupby(["game_id", "posteam"]).agg(secs=("duration", "sum"), d_plays=("plays", "sum"))
          .reset_index().rename(columns={"posteam": "team"}))
    team = team.merge(sp, on=["game_id", "team"], how="left")
    db = p[p["qb_dropback"] == 1].copy()
    db["qb_id"] = db["passer_player_id"].fillna(db["rusher_player_id"])
    db = db.dropna(subset=["qb_id"])
    db["scr"] = (db["qb_scramble"] == 1).astype(int)
    db["scr_yds"] = np.where(db["scr"] == 1, db["yards_gained"].fillna(0), 0.0)
    qb = (db.groupby(["game_id", "posteam", "qb_id"]).agg(dropbacks=("scr", "size"), scrambles=("scr", "sum"),
                                                          scr_yards=("scr_yds", "sum"))
          .reset_index().rename(columns={"posteam": "team"}))
    games = pd.read_parquet(PROCESSED / "games.parquet")[["game_id", "season", "gameday"]]
    team = team.merge(games, on="game_id")
    qb = qb.merge(games, on="game_id")
    team.to_parquet(RATES, index=False)
    qb.to_parquet(QB_RATES, index=False)
    if verbose:
        print(f"fix rates: {len(team)} team-games, {len(qb)} QB-games")
    return team, qb


@lru_cache(maxsize=1)
def _tables():
    if not RATES.exists() or not QB_RATES.exists():
        build_rates(verbose=False)
    t = pd.read_parquet(RATES)
    q = pd.read_parquet(QB_RATES)
    t["gameday"] = pd.to_datetime(t["gameday"])
    q["gameday"] = pd.to_datetime(q["gameday"])
    return ({k: v.sort_values("gameday") for k, v in t.groupby("team")},
            {k: v.sort_values("gameday") for k, v in q.groupby("qb_id")},
            t, q)


def _weights(h: pd.DataFrame, season: int) -> np.ndarray:
    n = len(h)
    return (0.5 ** (np.arange(n - 1, -1, -1) / TREND["halflife_games"])
            * TREND["season_carry"] ** (season - h["season"].to_numpy()))


@lru_cache(maxsize=4096)
def team_pass_tilt(team: str, cutoff, season: int) -> float:
    """Pass-share tilt for an offense: shrunk trailing pass rate over expected
    (games strictly before `cutoff`) times PROE_TO_TILT."""
    by_team = _tables()[0]
    h = by_team.get(team)
    if h is None:
        return 0.0
    h = h[h["gameday"] < pd.Timestamp(cutoff)].tail(TREND["max_games"])
    if h.empty:
        return 0.0
    w = _weights(h, season)
    proe = float((w * h["oe_sum"]).sum() / ((w * h["n_plays"]).sum() + K_PROE))
    return PROE_TO_TILT * proe


@lru_cache(maxsize=64)
def _league_secs_per_play(cutoff) -> float:
    t = _tables()[2]
    h = t[(t["gameday"] < pd.Timestamp(cutoff)) & (t["gameday"] >= pd.Timestamp(cutoff) - pd.Timedelta(days=730))]
    return float(h["secs"].sum() / max(h["d_plays"].sum(), 1))


@lru_cache(maxsize=4096)
def team_pace_mult(team: str, cutoff, season: int) -> float:
    """Drive-duration multiplier: shrunk trailing seconds per play / league's."""
    by_team = _tables()[0]
    h = by_team.get(team)
    lg = _league_secs_per_play(cutoff)
    if h is None or not np.isfinite(lg):
        return 1.0
    h = h[(h["gameday"] < pd.Timestamp(cutoff)) & h["secs"].notna()].tail(TREND["max_games"])
    if h.empty:
        return 1.0
    w = _weights(h, season)
    spp = float(((w * h["secs"]).sum() + K_PACE * lg) / ((w * h["d_plays"]).sum() + K_PACE))
    return float(np.clip(spp / lg, *PACE_CLIP))


@lru_cache(maxsize=64)
def _league_scramble_rate(cutoff) -> float:
    q = _tables()[3]
    h = q[(q["gameday"] < pd.Timestamp(cutoff)) & (q["gameday"] >= pd.Timestamp(cutoff) - pd.Timedelta(days=730))]
    return float(h["scrambles"].sum() / max(h["dropbacks"].sum(), 1))


@lru_cache(maxsize=8192)
def qb_scramble_mult(qb_id: str, cutoff, season: int) -> float:
    """QB's shrunk trailing scramble rate per dropback / league rate."""
    by_qb = _tables()[1]
    lg = _league_scramble_rate(cutoff)
    h = by_qb.get(qb_id)
    if h is None or lg <= 0:
        return 1.0
    h = h[h["gameday"] < pd.Timestamp(cutoff)].tail(TREND["max_games"])
    if h.empty:
        return 1.0
    w = _weights(h, season)
    rate = float(((w * h["scrambles"]).sum() + K_SCRAMBLE * lg) / ((w * h["dropbacks"]).sum() + K_SCRAMBLE))
    return rate / lg


def adjust_scrambles(sk, sy, sc, std, is_starter, mult, rng, PASS, PASS_NT, SACK, SCRAM):
    """Personalize the starter's scrambles in one team's template plays (copies returned).
    mult < 1: each non-TD scramble by the starter becomes an incomplete dropback with
    probability 1 - mult. mult > 1: the starter's sacks, throwaways and incompletions
    become scrambles with the probability that scales expected scrambles by mult;
    their yards are drawn from the same team's template scrambles."""
    sk, sy, sc = sk.copy(), sy.copy(), sc.copy()
    if mult < 1.0:
        m = (sk == SCRAM) & (std == 0) & is_starter & (rng.random(len(sk)) < 1.0 - mult)
        sk[m] = PASS_NT
        sy[m] = 0
    elif mult > 1.0:
        scr = (sk == SCRAM) & is_starter
        elig = is_starter & ((sk == SACK) | (sk == PASS_NT) | ((sk == PASS) & (sc == 0)))
        n_scr, n_el = int(scr.sum()), int(elig.sum())
        if n_scr and n_el:
            q = min(1.0, (mult - 1.0) * n_scr / n_el)
            m = elig & (rng.random(len(sk)) < q)
            pool = sy[scr]
            sk[m] = SCRAM
            sy[m] = rng.choice(pool, int(m.sum()))
            sc[m] = 0
    return sk, sy, sc


# --------------------------------------------------------------------------- #
# Practice participation without a game status
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=1)
def practice_rows() -> pd.DataFrame:
    """Final-report rows (any status) with practice bucket and a played label."""
    from .availability import _game_key, label_played, practice_bucket
    games = pd.read_parquet(PROCESSED / "games.parquet")
    seasons = sorted(games["season"].unique())
    inj = load("injuries", seasons).to_pandas()
    inj = inj[inj["gsis_id"].notna()].copy()
    inj = inj.sort_values("date_modified").drop_duplicates(["season", "week", "team", "gsis_id"], keep="last")
    gk = _game_key(games)
    inj["game_id"] = [gk.get((int(s), int(w), t)) for s, w, t in zip(inj["season"], inj["week"], inj["team"])]
    inj = inj.dropna(subset=["game_id"])
    inj["practice"] = inj["practice_status"].map(practice_bucket)
    inj["nostatus"] = ~inj["report_status"].isin(["Questionable", "Doubtful", "Out"])
    played_known = inj["game_id"].isin(set(games.loc[games["label_home_score"].notna(), "game_id"]))
    inj["played"] = np.where(played_known, label_played(inj, seasons), np.nan)
    inj["season"] = inj["season"].astype(int)
    return inj[["season", "week", "team", "game_id", "gsis_id", "position", "practice", "nostatus",
                "report_status", "played"]].reset_index(drop=True)


K_PRACTICE = 20.0
WINDOW = 3


@lru_cache(maxsize=32)
def practice_rates(season: int) -> dict:
    """P(plays | practice bucket) for (a) rows with no game status, (b) every row
    with that last-practice bucket (the midweek proxy), from the WINDOW seasons
    before `season`."""
    r = practice_rows()
    r = r[(r["season"] < season) & (r["season"] >= season - WINDOW) & r["played"].notna()]
    out = {}
    for pr in ("dnp", "limited"):
        a = r[r["nostatus"] & (r["practice"] == pr)]["played"]
        b = r[r["practice"] == pr]["played"]
        base = float(b.mean()) if len(b) else 0.7
        out[("nostatus", pr)] = float((a.sum() + K_PRACTICE * base) / (len(a) + K_PRACTICE))
        out[("midweek", pr)] = base
        out[("n", pr)] = (int(len(a)), int(len(b)))
    return out


def practice_p_play(game_id: str, season: int, week: int) -> dict:
    """{player_id: cap on P(active)} for one game from last practice status.
    Rows with a game status are left to availability.py. A team whose report has
    practice rows but no game statuses at all (a midweek report) uses the
    midweek rates for every DNP / Limited player."""
    r = practice_rows()
    x = r[r["game_id"] == game_id]
    if x.empty:
        return {}
    rates = practice_rates(int(season))
    out = {}
    unplayed = bool(x["played"].isna().all())
    for team, xt in x.groupby("team"):
        midweek = unplayed and bool(xt["nostatus"].all())
        for row in xt.itertuples():
            if not row.nostatus or row.practice not in ("dnp", "limited"):
                continue
            out[row.gsis_id] = rates[("midweek" if midweek else "nostatus", row.practice)]
    return out


def role_changed(h: pd.DataFrame) -> bool:
    """True when the last ROLE_RECENT games differ sharply from the games before
    them in snap share or target/carry share (h: the player's history, oldest first)."""
    if h is None or len(h) < ROLE_RECENT + 2:
        return False
    rec, old = h.tail(ROLE_RECENT), h.iloc[:-ROLE_RECENT].tail(8)

    def share(x, a, b):
        return float(x[a].sum() / max(x[b].sum(), 1))
    if "offense_pct" in h:
        if abs(float(rec["offense_pct"].mean()) - float(old["offense_pct"].mean())) >= ROLE_SNAP_JUMP:
            return True
    for a, b in (("targets", "team_targets"), ("carries", "team_carries")):
        if abs(share(rec, a, b) - share(old, a, b)) >= ROLE_SHARE_JUMP:
            return True
    return False
