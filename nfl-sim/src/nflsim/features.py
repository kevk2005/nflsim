"""Pregame feature construction. Everything here is strictly as-of.

Outputs (data/processed/):
  drives.parquet         one row per offensive drive (training data for the drive model)
  team_games.parquet     per team-game offensive/defensive EPA + success totals
  qb_games.parquet       per QB-game dropbacks / EPA
  games.parquet          schedule rows: identifiers, pregame-known context, and
                         clearly separated postgame labels (prefixed `label_`)
  game_features.parquet  one row per game: home_*/away_* pregame features with
                         `asof_date` = date of the latest game whose data was used

Rule: a feature for a game played on date D only uses games with date < D.
Weather (schedules temp/wind) is *actual game-time conditions*, so it is never
used as a feature. Schedules' starting-QB columns are postgame facts and are only
used to measure how often our pregame QB guess was right.

Milestone 5 adds (see README "Milestone 5"): a QB / non-QB split of the offense
(run EPA rating and a non-QB passing residual), a data-driven prior for QBs
with little history (draft round), P(expected starter plays) and key-injury
features from the final injury report (availability.py), travel distance and
time-zone shift (travel.py), and two optional rating variants (opponent
adjustment with the opponents' current ratings; fumble-recovery luck removed).
Which of these the drive model uses is set in team_model.M5Options.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np
import pandas as pd
import polars as pl

from .ingest import PROCESSED, load

DRIVE_RESULT_MAP = {
    "Touchdown": "TD",
    "Field goal": "FG",
    "Missed field goal": "MISSED_FG",
    "Punt": "PUNT",
    "Turnover": "TURNOVER",
    "Turnover on downs": "DOWNS",
    "End of half": "END_HALF",
    "Safety": "SAFETY",
    "Opp touchdown": "OPP_TD",
}

PBP_COLS = [
    "game_id", "season", "season_type", "week", "game_date", "home_team", "away_team",
    "posteam", "defteam", "fixed_drive", "fixed_drive_result", "drive_play_count",
    "drive_time_of_possession", "qtr", "down", "game_seconds_remaining",
    "half_seconds_remaining", "yardline_100", "score_differential", "posteam_score",
    "defteam_score", "play_type", "pass", "rush", "epa", "success", "qb_dropback",
    "qb_epa", "id", "qb_kneel", "qb_spike", "extra_point_attempt", "extra_point_result",
    "two_point_attempt", "two_point_conv_result", "fumble", "fumble_lost",
]


# --------------------------------------------------------------------------- #
# Raw -> processed tables
# --------------------------------------------------------------------------- #
def load_pbp(seasons=None) -> pd.DataFrame:
    df = load("pbp", seasons)
    return df.select([c for c in PBP_COLS if c in df.columns]).to_pandas()


def load_games(seasons=None) -> pd.DataFrame:
    s = load("schedules", seasons).to_pandas()
    s["gameday"] = pd.to_datetime(s["gameday"])
    s["neutral"] = (s["location"] == "Neutral").astype(int)
    out = s[["game_id", "season", "game_type", "week", "gameday", "gametime", "home_team",
             "away_team", "neutral", "home_rest", "away_rest", "div_game", "roof",
             "stadium", "stadium_id"]].copy()
    # Market lines: closing numbers, used only as a comparison benchmark.
    for c in ["spread_line", "total_line", "home_moneyline", "away_moneyline"]:
        out["mkt_" + c] = s[c]
    # Postgame labels. Never used as features.
    out["label_home_score"] = s["home_score"]
    out["label_away_score"] = s["away_score"]
    out["label_home_qb_id"] = s["home_qb_id"]
    out["label_away_qb_id"] = s["away_qb_id"]
    out["label_overtime"] = s["overtime"]
    return out.sort_values(["gameday", "game_id"]).reset_index(drop=True)


def _mmss_to_sec(x) -> float:
    if not isinstance(x, str) or ":" not in x:
        return np.nan
    m, s = x.split(":")
    return int(m) * 60 + int(s)


def build_drives(pbp: pd.DataFrame) -> pd.DataFrame:
    """One row per offensive drive with its starting state and outcome."""
    p = pbp[pbp["posteam"].notna() & pbp["fixed_drive"].notna()].copy()
    p["is_scrim"] = p["down"].notna() | p["play_type"].isin(["pass", "run", "punt", "field_goal"])
    p["is_pr"] = p["play_type"].isin(["pass", "run"]) & (p["qb_kneel"] != 1) & (p["qb_spike"] != 1)
    key = ["game_id", "fixed_drive"]
    # First scrimmage play gives the starting state; fall back to the first play.
    first_scrim = p[p["is_scrim"]].groupby(key, sort=False).head(1).set_index(key)
    first_any = p.groupby(key, sort=False).head(1).set_index(key)
    start = first_scrim.reindex(first_any.index)
    for c in ["yardline_100", "game_seconds_remaining", "half_seconds_remaining", "qtr",
              "score_differential", "posteam", "defteam"]:
        start[c] = start[c].fillna(first_any[c]) if c in start else first_any[c]
    agg = p.groupby(key, sort=False).agg(n_pr=("is_pr", "sum"))
    pr = p[p["is_pr"]]
    agg["n_pass_pr"] = pr.groupby(key)["pass"].sum().reindex(agg.index).fillna(0)
    d = first_any[["season", "season_type", "week", "game_date", "home_team", "away_team",
                   "fixed_drive_result", "drive_play_count", "drive_time_of_possession"]].copy()
    for c in ["yardline_100", "game_seconds_remaining", "half_seconds_remaining", "qtr",
              "score_differential", "posteam", "defteam"]:
        d[c] = start[c]
    d["n_plays_pr"] = agg["n_pr"]
    d["n_pass_pr"] = agg["n_pass_pr"]
    d = d.reset_index()
    d["result"] = d["fixed_drive_result"].map(DRIVE_RESULT_MAP)
    d["duration"] = d["drive_time_of_possession"].map(_mmss_to_sec)
    d["plays"] = d["drive_play_count"]
    d["is_home"] = (d["posteam"] == d["home_team"]).astype(int)
    d = d.dropna(subset=["result", "yardline_100", "half_seconds_remaining"])
    d = d.sort_values(["game_id", "fixed_drive"]).reset_index(drop=True)
    d["drive_uid"] = np.arange(len(d))
    # Next drive's start (same game, same half) -> field-position transition table.
    d["half"] = np.where(d["qtr"] <= 2, 1, np.where(d["qtr"] <= 4, 2, 3))
    nxt = d.groupby("game_id")[["yardline_100", "half"]].shift(-1)
    d["next_start_yl"] = np.where(nxt["half"] == d["half"], nxt["yardline_100"], np.nan)
    d["game_date"] = pd.to_datetime(d["game_date"])
    keep = ["drive_uid", "game_id", "season", "season_type", "week", "game_date", "fixed_drive", "posteam",
            "defteam", "is_home", "qtr", "half", "game_seconds_remaining",
            "half_seconds_remaining", "yardline_100", "score_differential", "result",
            "plays", "duration", "n_plays_pr", "n_pass_pr", "next_start_yl"]
    return d[keep]


def build_pat_table(pbp: pd.DataFrame) -> pd.DataFrame:
    """PAT / 2-pt attempts with score state (score_differential is pre-attempt, +6 applied)."""
    x = pbp[(pbp["extra_point_attempt"] == 1) | (pbp["two_point_attempt"] == 1)].copy()
    x["go2"] = (x["two_point_attempt"] == 1).astype(int)
    x["good"] = np.where(x["go2"] == 1, x["two_point_conv_result"] == "success",
                         x["extra_point_result"] == "good").astype(int)
    x["game_date"] = pd.to_datetime(x["game_date"])
    return x[["game_id", "season", "game_date", "qtr", "game_seconds_remaining",
              "score_differential", "go2", "good"]]


def fumble_neutral_epa(p: pd.DataFrame) -> pd.Series:
    """EPA with fumble-recovery luck removed (M5 item 5): on plays with a fumble,
    EPA is replaced by the mean EPA of fumble plays of the same type (pass/run)
    in earlier seasons (the first season on file uses its own mean). Who
    recovers a fumble is close to a coin flip and does not repeat."""
    f = p["fumble"].fillna(0) == 1
    e = p["epa"].astype(float).copy()
    if not f.any():
        return e
    fx = p.loc[f, ["season", "play_type", "epa"]]
    by = fx.groupby(["season", "play_type"])["epa"].agg(["sum", "size"])
    first = int(p["season"].min())
    for s in sorted(p["season"].unique()):
        for pt in ("pass", "run"):
            prev = by[(by.index.get_level_values(0) < s) & (by.index.get_level_values(1) == pt)]
            if s == first or prev.empty:
                prev = by[(by.index.get_level_values(0) == s) & (by.index.get_level_values(1) == pt)]
            if prev.empty:
                continue
            m = f & (p["season"] == s) & (p["play_type"] == pt)
            e[m] = prev["sum"].sum() / prev["size"].sum()
    return e


def build_team_games(pbp: pd.DataFrame) -> pd.DataFrame:
    """Per team-game offensive and defensive EPA/success over pass+run plays,
    plus run-only totals (QB / non-QB split) and fumble-luck-neutral EPA."""
    p = pbp[pbp["play_type"].isin(["pass", "run"]) & pbp["epa"].notna()
            & (pbp["qb_kneel"] != 1) & (pbp["qb_spike"] != 1)].copy()
    p["epa_fl"] = fumble_neutral_epa(p) if "fumble" in p else p["epa"]
    p["is_run"] = (p["play_type"] == "run") & (p["qb_dropback"] != 1)
    p["run_epa"] = np.where(p["is_run"], p["epa"], 0.0)
    p["run_succ"] = np.where(p["is_run"], p["success"], 0.0)
    g = p.groupby(["game_id", "posteam", "defteam"]).agg(
        plays=("epa", "size"), epa=("epa", "sum"), succ=("success", "sum"),
        epa_fl=("epa_fl", "sum"), run_plays=("is_run", "sum"), run_epa=("run_epa", "sum"),
        run_succ=("run_succ", "sum")).reset_index()
    return g


def build_qb_games(pbp: pd.DataFrame) -> pd.DataFrame:
    p = pbp[(pbp["qb_dropback"] == 1) & pbp["id"].notna() & pbp["qb_epa"].notna()]
    g = p.groupby(["game_id", "posteam", "id"]).agg(
        dropbacks=("qb_epa", "size"), qb_epa=("qb_epa", "sum")).reset_index()
    return g.rename(columns={"id": "qb_id", "posteam": "team"})


# --------------------------------------------------------------------------- #
# Sequential as-of team ratings
# --------------------------------------------------------------------------- #
@dataclass
class RatingParams:
    halflife_games: float = 8.0     # exponential recency weighting, in team games
    season_carry: float = 0.5       # extra weight multiplier per season boundary
    prior_plays: float = 400.0      # shrinkage strength toward league average, in plays
    qb_halflife_games: float = 12.0
    qb_prior_dropbacks: float = 250.0
    qb_prior_offset: float = -0.10  # unknown/new QBs are shrunk below league average
    # Milestone 5 rating variants (each kept only if the walk-forward shows it helps;
    # see README "Milestone 5" for the results behind these defaults).
    qb_prior_mode: str = "fixed"    # "fixed" (qb_prior_offset) | "draft" (data-driven by draft round)
    sos_current: bool = False       # opponent adjustment with opponents' current ratings
    fumble_luck: bool = False       # fumble-recovery luck removed from EPA

    def tag(self) -> str:
        """Short suffix naming the non-default settings (for variant feature files)."""
        d = RatingParams()
        parts = []
        for k, v in self.__dict__.items():
            if v != getattr(d, k):
                parts.append(f"{k}={v}")
        return ",".join(parts)


def _weighted(obs: list, cur_season: int, p: RatingParams, n_idx: int, val_idx: list[int],
              halflife: float, prior_n: float, prior_vals: list[float]) -> list[float]:
    """Shrunk, recency-weighted per-unit averages from a list of observation tuples.

    obs entries: (season, n, v1_sum, v2_sum, ...). Most recent last.
    """
    if not obs:
        return list(prior_vals)
    k = len(obs)
    arr = np.asarray(obs, dtype=float)
    games_ago = np.arange(k - 1, -1, -1)
    w = 0.5 ** (games_ago / halflife) * p.season_carry ** (cur_season - arr[:, 0])
    n = arr[:, n_idx]
    wn = (w * n).sum()
    out = []
    for vi, pv in zip(val_idx, prior_vals):
        out.append(((w * arr[:, vi]).sum() + prior_n * pv) / (wn + prior_n))
    return out


def compute_team_ratings(games: pd.DataFrame, team_games: pd.DataFrame,
                         p: RatingParams | None = None, max_obs: int = 60) -> pd.DataFrame:
    """For every game and both teams, ratings using only games strictly before it.

    Opponent adjustment: each past game's offensive EPA/play is adjusted by the
    opponent's *pregame* defensive rating at that time (and vice versa), relative
    to league average. Ratings are then a recency-weighted average of those
    adjusted values, shrunk toward the league average with `prior_plays`.
    """
    p = p or RatingParams()
    tg = team_games.set_index(["game_id", "posteam"])
    ecol = "epa_fl" if (p.fumble_luck and "epa_fl" in team_games) else "epa"
    obs_off = defaultdict(list)   # team -> [(season, plays, adj_epa_sum, adj_succ_sum)]
    obs_def = defaultdict(list)
    raw_off = defaultdict(list)   # team -> [(season, plays, epa_sum, succ_sum, opp)] (sos_current)
    raw_def = defaultdict(list)
    obs_run = defaultdict(list)   # team -> [(season, run plays, run epa_sum, run succ_sum)]
    last_date = {}
    league_hist = []              # (date, plays, epa_sum, succ_sum) for league averages
    league_run = []               # (date, run plays, run epa_sum, run succ_sum)
    rows = []

    def std_rating(team, season, lg):
        off = _weighted(obs_off[team][-max_obs:], season, p, 1, [2, 3],
                        p.halflife_games, p.prior_plays, lg)
        de = _weighted(obs_def[team][-max_obs:], season, p, 1, [2, 3],
                       p.halflife_games, p.prior_plays, lg)
        return off, de

    def sos_rating(obs_raw, team, season, lg, cur, idx):
        """Recency-weighted rating with each past game re-adjusted by the
        opponent's *current* rating (cur[opp][idx]) instead of its rating then."""
        adj = []
        for s_, n_, e_, sr_, opp in obs_raw[team][-max_obs:]:
            o = cur.get(opp)
            if o is None:
                o = ([lg[0], lg[1]], [lg[0], lg[1]])
            adj.append((s_, n_, e_ - n_ * (o[idx][0] - lg[0]), sr_ - n_ * (o[idx][1] - lg[1])))
        return _weighted(adj, season, p, 1, [2, 3], p.halflife_games, p.prior_plays, lg)

    for day, day_games in games.groupby("gameday", sort=True):
        # League average from the trailing ~1 year of plays, strictly before today.
        lo = day - pd.Timedelta(days=380)
        recent = [x for x in league_hist if lo <= x[0] < day]
        if recent:
            n = sum(x[1] for x in recent)
            lg_epa = sum(x[2] for x in recent) / n
            lg_sr = sum(x[3] for x in recent) / n
        else:
            lg_epa, lg_sr = 0.0, 0.43
        recent_run = [x for x in league_run if lo <= x[0] < day]
        n_run = sum(x[1] for x in recent_run)
        lg_run = sum(x[2] for x in recent_run) / n_run if n_run else 0.0
        lg = [lg_epa, lg_sr]
        season_now = int(day_games["season"].iloc[0])
        cur = {}
        if p.sos_current:
            # every team's standard rating as of today (all from games before today)
            for t in set(obs_off) | set(obs_def):
                cur[t] = std_rating(t, season_now, lg)
        pre = {}
        for _, g in day_games.iterrows():
            for side, team in (("home", g.home_team), ("away", g.away_team)):
                off, de = std_rating(team, g.season, lg)
                pre[(g.game_id, team)] = (off, de)   # used for today's adjustments
                if p.sos_current:
                    off = sos_rating(raw_off, team, g.season, lg, cur, 1)
                    de = sos_rating(raw_def, team, g.season, lg, cur, 0)
                run = _weighted(obs_run[team][-max_obs:], g.season, p, 1, [2],
                                p.halflife_games, p.prior_plays, [lg_run])
                rows.append({
                    "game_id": g.game_id, "team": team, "side": side,
                    "off_epa": off[0], "off_sr": off[1], "def_epa": de[0], "def_sr": de[1],
                    "lg_epa": lg_epa, "lg_sr": lg_sr,
                    "off_run_epa": run[0], "lg_run_epa": lg_run,
                    "n_obs": len(obs_off[team]),
                    "asof_date": last_date.get(team, pd.NaT),
                })
        # After all of today's pregame features are recorded, ingest today's results.
        for _, g in day_games.iterrows():
            if pd.isna(g.label_home_score):
                continue
            for team, opp in ((g.home_team, g.away_team), (g.away_team, g.home_team)):
                if (g.game_id, team) not in tg.index:
                    continue
                r = tg.loc[(g.game_id, team)]
                opp_off, opp_def = pre[(g.game_id, opp)]
                n = r["plays"]
                adj_off_epa = r[ecol] - n * (opp_def[0] - lg_epa)
                adj_off_sr = r["succ"] - n * (opp_def[1] - lg_sr)
                obs_off[team].append((g.season, n, adj_off_epa, adj_off_sr))
                raw_off[team].append((g.season, n, r[ecol], r["succ"], opp))
                # Run-only offense (designed runs; raw, not opponent-adjusted)
                n_run = float(r.get("run_plays", 0) or 0)
                if n_run > 0:
                    obs_run[team].append((g.season, n_run, float(r["run_epa"]), float(r["run_succ"])))
                    league_run.append((day, n_run, float(r["run_epa"]), float(r["run_succ"])))
                # Defense: plays faced by `opp` offense against `team`.
                if (g.game_id, opp) in tg.index:
                    ro = tg.loc[(g.game_id, opp)]
                    m = ro["plays"]
                    adj_def_epa = ro[ecol] - m * (opp_off[0] - lg_epa)
                    adj_def_sr = ro["succ"] - m * (opp_off[1] - lg_sr)
                    obs_def[team].append((g.season, m, adj_def_epa, adj_def_sr))
                    raw_def[team].append((g.season, m, ro[ecol], ro["succ"], opp))
                last_date[team] = day
                league_hist.append((day, n, r[ecol], r["succ"]))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Starting QB (pregame estimate) and QB ratings
# --------------------------------------------------------------------------- #
def _depth_chart_qbs(games: pd.DataFrame) -> dict:
    """(game_id, team) -> ordered list of depth-chart QBs known before the game."""
    out = {}
    seasons = sorted(games["season"].unique())
    old = [s for s in seasons if s <= 2024]
    new = [s for s in seasons if s >= 2025]
    if old:
        dc = load("depth_charts", old).to_pandas()
        dc = dc[(dc["position"] == "QB") & (dc["formation"] == "Offense") & dc["week"].notna()]
        dc["rank"] = pd.to_numeric(dc["depth_team"], errors="coerce")
        dc = dc.sort_values("rank")
        lookup = dc.groupby(["season", "week", "club_code"])["gsis_id"].apply(list).to_dict()
        for g in games[games["season"] <= 2024].itertuples():
            for t in (g.home_team, g.away_team):
                lst = lookup.get((g.season, g.week, t))
                if lst:
                    out[(g.game_id, t)] = list(dict.fromkeys(x for x in lst if isinstance(x, str)))
    if new:
        try:
            dc = load("depth_charts", new).to_pandas()
        except FileNotFoundError:
            dc = None
        if dc is not None:
            dc = dc[dc["pos_abb"] == "QB"].copy()
            dc["ts"] = pd.to_datetime(dc["dt"], utc=True).dt.tz_localize(None)
            dc = dc.sort_values(["ts", "pos_rank"])
            by_team = {t: x for t, x in dc.groupby("team")}
            for g in games[games["season"] >= 2025].itertuples():
                for t in (g.home_team, g.away_team):
                    x = by_team.get(t)
                    if x is None:
                        continue
                    # Snapshots taken before the game day (conservative: before 00:00 that day).
                    x = x[x["ts"] < g.gameday]
                    if x.empty:
                        continue
                    snap = x[x["ts"] == x["ts"].max()].sort_values("pos_rank")
                    ids = [i for i in snap["gsis_id"] if isinstance(i, str)]
                    if ids:
                        out[(g.game_id, t)] = list(dict.fromkeys(ids))
    return out


def _injury_out(games: pd.DataFrame) -> set:
    """(season, week, team, gsis_id) for players whose final weekly status is Out.

    Assumption (documented): the final weekly injury report status is known before kickoff.
    """
    try:
        inj = load("injuries", sorted(games["season"].unique())).to_pandas()
    except FileNotFoundError:
        return set()
    inj = inj[inj["report_status"] == "Out"]
    return set(zip(inj["season"], inj["week"], inj["team"], inj["gsis_id"]))


DRAFT_GROUPS = ("r1", "r2_3", "r4_7", "undrafted")
K_DRAFT = 1000.0        # dropbacks: shrink each draft group toward the pooled early-career mean
EARLY_DROPBACKS = 500   # a QB's games count as "early career" until he has this many dropbacks


def _qb_draft_info(seasons) -> dict:
    """gsis_id -> (draft group, first NFL season) from nflverse rosters."""
    try:
        r = load("rosters", list(seasons)).to_pandas()
    except FileNotFoundError:
        return {}
    r = r[(r["position"] == "QB") & r["gsis_id"].notna()].copy()
    r["pick"] = pd.to_numeric(r.get("draft_number"), errors="coerce")
    first = pd.to_numeric(r.get("rookie_year"), errors="coerce").fillna(
        pd.to_numeric(r.get("entry_year"), errors="coerce"))
    r["first"] = first
    r = r.sort_values("season").drop_duplicates("gsis_id", keep="last")
    grp = np.select([r["pick"] <= 32, r["pick"] <= 96, r["pick"].notna()],
                    ["r1", "r2_3", "r4_7"], "undrafted")
    return {pid: (g_, f_) for pid, g_, f_ in zip(r["gsis_id"], grp, r["first"])}


def draft_prior_offsets(games: pd.DataFrame, qb_games: pd.DataFrame,
                        team_ratings: pd.DataFrame, p: RatingParams) -> dict:
    """{season: {group: offset}} -- data-driven prior for QBs with little history.

    For season S: dropback-weighted mean of (EPA/dropback - league EPA/play) over
    the early-career games (first EARLY_DROPBACKS dropbacks) of QBs whose whole
    career is on file (first NFL season >= first season on file), in seasons < S,
    by draft round. Each group is shrunk toward the pooled early-career mean
    (K_DRAFT dropbacks), and the pooled mean toward the old hand-set
    qb_prior_offset (K_DRAFT dropbacks), so seasons with little data stay near it.
    """
    info = _qb_draft_info(sorted(games["season"].unique()))
    first_season = int(games["season"].min())
    lg = team_ratings.drop_duplicates("game_id").set_index("game_id")["lg_epa"]
    q = qb_games.merge(games[["game_id", "season", "gameday"]], on="game_id")
    q = q.sort_values(["gameday", "game_id"])
    q["lg"] = q["game_id"].map(lg).fillna(0.0)
    q["cum_prev"] = q.groupby("qb_id")["dropbacks"].cumsum() - q["dropbacks"]
    q["grp"] = q["qb_id"].map(lambda x: info.get(x, (None, np.nan))[0])
    q["first"] = q["qb_id"].map(lambda x: info.get(x, (None, np.nan))[1])
    early = q[(q["cum_prev"] < EARLY_DROPBACKS) & (q["first"] >= first_season) & q["grp"].notna()]
    early = early.assign(rel=early["qb_epa"] - early["dropbacks"] * early["lg"])
    out = {}
    for s_ in range(first_season, int(games["season"].max()) + 2):
        e = early[early["season"] < s_]
        n_all, r_all = e["dropbacks"].sum(), e["rel"].sum()
        pooled = (r_all + K_DRAFT * p.qb_prior_offset) / (n_all + K_DRAFT)
        out[s_] = {"_pooled": pooled, "_n": int(n_all)}
        for g_ in DRAFT_GROUPS:
            x = e[e["grp"] == g_]
            out[s_][g_] = (x["rel"].sum() + K_DRAFT * pooled) / (x["dropbacks"].sum() + K_DRAFT)
    return out


def compute_qb_features(games: pd.DataFrame, qb_games: pd.DataFrame,
                        team_ratings: pd.DataFrame, p: RatingParams | None = None,
                        avail_rows: pd.DataFrame | None = None) -> pd.DataFrame:
    """Expected starter, QB ratings, backup, and (Milestone 5) the non-QB passing
    residual of each team plus P(expected starter plays).

    off_pass_resid: recency-weighted, shrunk team average over past games of
    (dropback EPA - dropbacks x that QB's pregame rating), per dropback. It is
    the part of the passing offense not explained by who the QB was (line,
    receivers, scheme), so the offense can be rated as QB + non-QB parts.
    """
    p = p or RatingParams()
    dc = _depth_chart_qbs(games)
    out_set = _injury_out(games)
    offsets = draft_prior_offsets(games, qb_games, team_ratings, p)         if p.qb_prior_mode == "draft" else {}
    dinfo = _qb_draft_info(sorted(games["season"].unique())) if offsets else {}
    p_play, status = {}, {}
    if avail_rows is not None and len(avail_rows):
        for gid_, pid, pp, st, pr in zip(avail_rows["game_id"], avail_rows["gsis_id"],
                                         avail_rows["p_play"], avail_rows["status"],
                                         avail_rows["practice"]):
            p_play[(gid_, pid)] = float(pp)
            status[(gid_, pid)] = f"{st}/{pr}"

    qbg = qb_games.merge(games[["game_id", "season", "gameday"]], on="game_id")
    primary = (qbg.sort_values("dropbacks", ascending=False)
               .groupby(["game_id", "team"]).head(1).set_index(["game_id", "team"])["qb_id"])
    qb_by_game = {k: v for k, v in qbg.groupby("game_id")}
    lg = team_ratings.drop_duplicates("game_id").set_index("game_id")["lg_epa"]

    obs = defaultdict(list)          # qb -> [(season, dropbacks, epa_sum)]
    last_primary = {}                # team -> qb id of primary passer in its previous game
    team_hist = defaultdict(list)    # team -> [(season, {qb_id: dropbacks})], one per game
    resid = defaultdict(list)        # team -> [(season, dropbacks, epa - db x QB pregame rating)]
    rows = []

    def prior_for(q, season, lg_epa):
        if offsets and q is not None and q in dinfo:
            off = offsets.get(season, offsets[max(offsets)])
            return lg_epa + off.get(dinfo[q][0], off["_pooled"])
        if offsets:
            off = offsets.get(season, offsets[max(offsets)])
            return lg_epa + off["_pooled"]
        return lg_epa + p.qb_prior_offset

    def rating_of(q, season, lg_epa):
        pm = prior_for(q, season, lg_epa)
        if q is None:
            return pm
        return _weighted(obs[q][-40:], season, p, 1, [2], p.qb_halflife_games,
                         p.qb_prior_dropbacks, [pm])[0]

    for day, day_games in games.groupby("gameday", sort=True):
        for g in day_games.itertuples():
            lg_g = lg.get(g.game_id, 0.0)

            def rating(q):
                return rating_of(q, g.season, lg_g)

            for t in (g.home_team, g.away_team):
                cand = dc.get((g.game_id, t), [])
                src = "depth_chart"
                qb = None
                qb2 = None   # backup: next healthy QB on the pregame depth chart
                for i, q in enumerate(cand):
                    if (g.season, g.week, t, q) in out_set:
                        if qb is None:
                            src = "depth_chart+injury"
                        continue
                    if qb is None:
                        qb = q
                    elif q != qb:
                        qb2 = q
                        break
                if qb is None:
                    qb = last_primary.get(t)
                    src = "prev_game" if qb else "none"
                r_qb = rating(qb)
                # qb_delta compares the expected starter with the dropback-weighted mix
                # of QBs in the games behind the team's offense rating (same recency
                # and season weights, same 60-game window). Comparing only with last
                # game's QB missed backups on their 2nd+ start, whose team rating
                # still mostly reflects the injured starter.
                mix = defaultdict(float)
                hist = team_hist[t][-60:]
                for k, (s_, qbs) in enumerate(hist):
                    w = 0.5 ** ((len(hist) - 1 - k) / p.halflife_games) *                         p.season_carry ** (g.season - s_)
                    for q, db in qbs.items():
                        mix[q] += w * db
                wsum = sum(mix.values())
                if wsum > 0:
                    r_mix = sum(w * rating(q) for q, w in mix.items()) / wsum
                    share = mix.get(qb, 0.0) / wsum
                else:
                    r_mix, share = r_qb, np.nan
                pres = _weighted(resid[t][-60:], g.season, p, 1, [2], p.halflife_games,
                                 p.prior_plays, [0.0])[0]
                rows.append({"game_id": g.game_id, "team": t, "qb_id": qb, "qb_source": src,
                             "qb_epa": r_qb, "qb_delta": r_qb - r_mix,
                             "qb_n_obs": len(obs[qb]) if qb else 0,
                             "qb_changed": qb != last_primary.get(t),
                             "qb_mix_share": share,
                             # backup rating; unknown backup -> the unknown-QB prior
                             "qb2_id": qb2, "qb2_epa": rating(qb2),
                             "off_pass_resid": pres,
                             # P(expected starter plays): final-report status (1.0 if none)
                             "qb_start_prob": p_play.get((g.game_id, qb), 1.0),
                             "qb_status": status.get((g.game_id, qb), "")})
        for g in day_games.itertuples():
            gq = qb_by_game.get(g.game_id)
            if gq is None:
                continue
            lg_g = lg.get(g.game_id, 0.0)
            # non-QB passing residual uses each QB's rating *before* this game
            for t, tq in gq.groupby("team"):
                db = float(tq["dropbacks"].sum())
                res = sum(float(e) - float(d) * rating_of(q, g.season, lg_g)
                          for q, d, e in zip(tq["qb_id"], tq["dropbacks"], tq["qb_epa"]))
                resid[t].append((g.season, db, res))
            for rec in gq.itertuples():
                obs[rec.qb_id].append((g.season, rec.dropbacks, rec.qb_epa))
            for t, tq in gq.groupby("team"):
                team_hist[t].append((g.season, dict(zip(tq["qb_id"], tq["dropbacks"]))))
            for t in (g.home_team, g.away_team):
                if (g.game_id, t) in primary.index:
                    last_primary[t] = primary.loc[(g.game_id, t)]
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Assemble
# --------------------------------------------------------------------------- #
def assemble_game_features(games: pd.DataFrame, ratings: pd.DataFrame,
                           qbf: pd.DataFrame, team_extra: pd.DataFrame | None = None) -> pd.DataFrame:
    """team_extra: optional per-(game_id, team) columns (injury and travel
    features) added as home_*/away_*."""
    r = ratings.merge(qbf, on=["game_id", "team"], how="left")
    if team_extra is not None and len(team_extra):
        r = r.merge(team_extra, on=["game_id", "team"], how="left")
    cols = ["team", "off_epa", "off_sr", "def_epa", "def_sr", "n_obs", "asof_date",
            "qb_id", "qb_source", "qb_epa", "qb_delta", "qb_n_obs", "qb_changed",
            "qb_mix_share", "qb2_id", "qb2_epa"]
    m5 = ["off_run_epa", "off_pass_resid", "qb_start_prob", "qb_status",
          "inj_skill", "inj_ol", "inj_rush", "travel_mi", "tz_shift", "venue_known"]
    cols += [c for c in m5 if c in r.columns]
    lgc = ["lg_epa", "lg_sr"] + [c for c in ["lg_run_epa"] if c in r.columns]
    h = r[r["side"] == "home"][["game_id"] + lgc + cols]
    a = r[r["side"] == "away"][["game_id"] + cols]
    h = h.rename(columns={c: "home_" + c for c in cols})
    a = a.rename(columns={c: "away_" + c for c in cols})
    base = games[["game_id", "season", "game_type", "week", "gameday", "home_team",
                  "away_team", "neutral", "home_rest", "away_rest", "div_game"]]
    f = base.merge(h.drop(columns=["home_team"]), on="game_id").merge(
        a.drop(columns=["away_team"]), on="game_id")
    f["asof_date"] = f[["home_asof_date", "away_asof_date"]].max(axis=1)
    # Weather forecasts exist only for upcoming games (weather.py); never a model
    # input, and game-time actuals are never used.
    f["weather"] = "unavailable"
    return f


def team_context(games: pd.DataFrame, qb_games: pd.DataFrame,
                 verbose: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(availability rows with P(plays), per-team injury + travel features)."""
    from .availability import injury_rows, team_injury_features, with_p_play
    from .travel import travel_features
    rows = with_p_play(injury_rows(games, qb_games))
    try:
        pg = read_processed("player_games")
    except FileNotFoundError:
        pg = None
    extra = travel_features(games)
    if pg is not None:
        extra = extra.merge(team_injury_features(games, rows, pg), on=["game_id", "team"], how="left")
    elif verbose:
        print("player_games missing (run `python -m nflsim.players`): injury features skipped")
    return rows, extra


def variant_path(tag: str):
    return PROCESSED / "variants" / f"game_features_{tag}.parquet"


def build_all(seasons=None, params: RatingParams | None = None, verbose=True,
              tag: str | None = None) -> dict:
    """Build processed tables. With `tag`, only the game features are written, to
    data/processed/variants/game_features_<tag>.parquet (for walk-forward tests of
    rating variants); the default tables are left untouched."""
    PROCESSED.mkdir(parents=True, exist_ok=True)
    pbp = load_pbp(seasons)
    games = load_games(seasons)
    drives = build_drives(pbp)
    pat = build_pat_table(pbp)
    tg = build_team_games(pbp)
    qbg = build_qb_games(pbp)
    if verbose:
        print(f"drives={len(drives)} team_games={len(tg)} qb_games={len(qbg)}")
    ratings = compute_team_ratings(games, tg, params)
    avail, extra = team_context(games, qbg, verbose)
    qbf = compute_qb_features(games, qbg, ratings, params, avail_rows=avail)
    feats = assemble_game_features(games, ratings, qbf, extra)
    if tag:
        variant_path(tag).parent.mkdir(parents=True, exist_ok=True)
        feats.to_parquet(variant_path(tag), index=False)
        if verbose:
            print(f"wrote {variant_path(tag)} ({(params or RatingParams()).tag() or 'defaults'})")
        return {"game_features": feats}
    out = {"drives": drives, "pat": pat, "team_games": tg, "qb_games": qbg,
           "games": games, "game_features": feats, "availability": avail}
    for k, v in out.items():
        v.to_parquet(PROCESSED / f"{k}.parquet", index=False)
    return out


def read_processed(name: str) -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / f"{name}.parquet")


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Build pregame feature tables from cached nflverse data")
    ap.add_argument("--tag", help="write only a variant game-features file (see build_all)")
    ap.add_argument("--qb-prior", choices=["fixed", "draft"], default=None)
    ap.add_argument("--qb-prior-dropbacks", type=float)
    ap.add_argument("--qb-halflife", type=float)
    ap.add_argument("--sos-current", choices=["on", "off"])
    ap.add_argument("--fumble-luck", choices=["on", "off"])
    a = ap.parse_args(argv)
    p = RatingParams()
    if a.qb_prior:
        p.qb_prior_mode = a.qb_prior
    if a.qb_prior_dropbacks is not None:
        p.qb_prior_dropbacks = a.qb_prior_dropbacks
    if a.qb_halflife is not None:
        p.qb_halflife_games = a.qb_halflife
    if a.sos_current:
        p.sos_current = a.sos_current == "on"
    if a.fumble_luck:
        p.fumble_luck = a.fumble_luck == "on"
    build_all(params=p, tag=a.tag)


if __name__ == "__main__":
    main()
