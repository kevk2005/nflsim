"""Milestone 5: probability that a player on the final injury report plays.

Estimated from data, never hand-set. For every player with a game status
(Questionable / Doubtful / Out) on a team's final weekly injury report:

  P(plays | status, last practice participation, group)

group = "QB" (the team's incumbent starter: primary passer in the team's
previous game; "plays" = primary passer in this game) or "OTHER" (any other
player; "plays" = any offensive, defensive or special-teams snap, from
nflverse snap counts).

Rates for season S use only the WINDOW seasons before S (the Questionable
play rate drifts down over time: 84% in 2016, about 70% since 2021). Season
2016 (the first season on file) has no earlier data, so its rows use 2016's own rates;
those rows are only ever drive-model *training* inputs (tests start in 2018 for
tuning and 2021 for evaluation), and this is flagged in `p_source`.

Smoothing: QB cells are shrunk toward the OTHER rate for the same
status x practice cell (strength K_QB games); OTHER cells toward the
status-only rate (strength K_CELL).

Assumption (documented, as in earlier milestones): the final weekly report
status and that week's last practice participation are known before kickoff.
Players with no game status are assumed to play (not modeled here).
Out is fixed at P = 0 (its official meaning, and the earlier rule): only 1
Out player in 2024-26 logged a snap; the 2-4% in older seasons are stale
report rows, not players who played.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from .ingest import load

STATUSES = ("Questionable", "Doubtful", "Out")
K_CELL = 20.0
K_QB = 20.0
WINDOW = 3          # seasons of history used for each season's rates


def practice_bucket(s) -> str:
    if not isinstance(s, str) or not s.strip():
        return "none"
    u = s.upper()
    if "DID NOT" in u or "DNP" in u:
        return "dnp"
    if "LIMITED" in u:
        return "limited"
    if "FULL" in u:
        return "full"
    return "none"


@lru_cache(maxsize=1)
def _pfr_to_gsis() -> dict:
    r = load("rosters").to_pandas()[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id")
    return dict(zip(r["pfr_id"], r["gsis_id"]))


def norm_name(s) -> str:
    """Exact-match key for names: lowercase, letters only, common suffixes dropped.
    ("D.J. Moore" == "DJ Moore"; no fuzzy matching.)"""
    if not isinstance(s, str):
        return ""
    t = "".join(ch for ch in s.lower().replace("-", " ") if ch.isalpha() or ch == " ").split()
    t = [w for w in t if w not in ("jr", "sr", "ii", "iii", "iv", "v")]
    return "".join(t)


def _snaps(seasons) -> pd.DataFrame:
    """Snap-count rows with gsis_id (via roster pfr ids; ~72% of rows map) and a
    normalized name, for players with at least one snap."""
    sc = load("snap_counts", list(seasons)).to_pandas()
    sc = sc[(sc[["offense_snaps", "defense_snaps", "st_snaps"]].fillna(0).sum(1)) > 0]
    sc = sc.assign(gsis_id=sc["pfr_player_id"].map(_pfr_to_gsis()),
                   nm=sc["player"].map(norm_name))
    return sc[["game_id", "team", "gsis_id", "nm"]]


def label_played(rows: pd.DataFrame, seasons, name_col: str = "full_name") -> np.ndarray:
    """1/0 = played / did not play; NaN = cannot tell (no snap counts for that
    game yet, or the player has no roster pfr id and no exact name match).

    A player is matched by gsis_id when his id appears anywhere in the mapped
    snap counts; otherwise by exact normalized name within the same game and team."""
    sc = _snaps(seasons)
    by_id = set(zip(sc["game_id"], sc["gsis_id"].dropna()))
    known_ids = set(sc["gsis_id"].dropna())
    by_name = set(zip(sc["game_id"], sc["team"], sc["nm"]))
    games_with = set(sc["game_id"])
    out = np.full(len(rows), np.nan)
    for i, (g, t, pid, nm) in enumerate(zip(rows["game_id"], rows["team"], rows["gsis_id"],
                                            rows[name_col].map(norm_name))):
        if g not in games_with:
            continue
        if (g, pid) in by_id or (nm and (g, t, nm) in by_name):
            out[i] = 1.0
        elif pid in known_ids:
            out[i] = 0.0
    return out


def _game_key(games: pd.DataFrame) -> dict:
    gk = {}
    for g in games[["game_id", "season", "week", "home_team", "away_team"]].itertuples(index=False):
        gk[(int(g.season), int(g.week), g.home_team)] = g.game_id
        gk[(int(g.season), int(g.week), g.away_team)] = g.game_id
    return gk


def injury_rows(games: pd.DataFrame, qb_games: pd.DataFrame | None = None) -> pd.DataFrame:
    """Final-report rows with a game status, joined to game_id, with postgame
    labels (`played`, and for QBs `incumbent` / `started`). Labels are used only
    to estimate rates from earlier seasons, never as features."""
    seasons = sorted(games["season"].unique())
    inj = load("injuries", seasons).to_pandas()
    inj = inj[inj["report_status"].isin(STATUSES) & inj["gsis_id"].notna()].copy()
    if "date_modified" in inj:
        inj = inj.sort_values("date_modified")
    inj = inj.drop_duplicates(["season", "week", "team", "gsis_id"], keep="last")
    gk = _game_key(games)
    inj["game_id"] = [gk.get((int(s), int(w), t)) for s, w, t in
                      zip(inj["season"], inj["week"], inj["team"])]
    inj = inj.dropna(subset=["game_id"])
    inj["practice"] = inj["practice_status"].map(practice_bucket)
    inj = inj.rename(columns={"report_status": "status"})
    inj["played"] = label_played(inj, seasons)
    inj["incumbent_qb"] = False
    inj["started"] = np.nan
    if qb_games is not None and len(qb_games):
        gd = games.set_index("game_id")["gameday"]
        q = qb_games.assign(gameday=qb_games["game_id"].map(gd))
        prim = (q.sort_values("dropbacks", ascending=False).groupby(["game_id", "team"]).head(1)
                .sort_values("gameday"))
        prim_by_game = dict(zip(zip(prim["game_id"], prim["team"]), prim["qb_id"]))
        # previous game's primary passer per team, as of each game
        prev = {}
        last = {}
        for g in games.sort_values(["gameday", "game_id"]).itertuples():
            for t in (g.home_team, g.away_team):
                prev[(g.game_id, t)] = last.get(t)
            for t in (g.home_team, g.away_team):
                if (g.game_id, t) in prim_by_game:
                    last[t] = prim_by_game[(g.game_id, t)]
        isqb = inj["position"] == "QB"
        inj.loc[isqb, "incumbent_qb"] = [prev.get((g, t)) == p for g, t, p in
                                         zip(inj.loc[isqb, "game_id"], inj.loc[isqb, "team"],
                                             inj.loc[isqb, "gsis_id"])]
        st = [float(prim_by_game.get((g, t)) == p) if (g, t) in prim_by_game else np.nan
              for g, t, p in zip(inj["game_id"], inj["team"], inj["gsis_id"])]
        inj["started"] = st
    inj["group"] = np.where(inj["incumbent_qb"], "QB", "OTHER")
    inj["y"] = np.where(inj["group"] == "QB", inj["started"], inj["played"].astype(float))
    inj["season"] = inj["season"].astype(int)
    return inj[["season", "week", "team", "game_id", "gsis_id", "full_name", "position", "status",
                "practice", "group", "played", "started", "y"]].reset_index(drop=True)


def fit_rates(rows: pd.DataFrame) -> dict:
    """{(group, status, practice): rate} plus fallbacks, from labelled rows."""
    r = rows.dropna(subset=["y"])
    oth = r[r["group"] == "OTHER"]
    base_status = oth.groupby("status")["y"].agg(["sum", "size"])
    out = {}
    for pr in ("dnp", "limited", "full", "none"):
        out[("OTHER", "Out", pr)] = out[("QB", "Out", pr)] = 0.0
    for st in ("Questionable", "Doubtful"):
        s_sum, s_n = (base_status.loc[st] if st in base_status.index else (0.0, 0.0))
        prior_s = (s_sum + 0.5) / (s_n + 1.0)
        out[("OTHER", st, None)] = prior_s
        for pr in ("dnp", "limited", "full", "none"):
            c = oth[(oth["status"] == st) & (oth["practice"] == pr)]["y"]
            rate_o = (c.sum() + K_CELL * prior_s) / (len(c) + K_CELL)
            out[("OTHER", st, pr)] = rate_o
            q = r[(r["group"] == "QB") & (r["status"] == st) & (r["practice"] == pr)]["y"]
            out[("QB", st, pr)] = (q.sum() + K_QB * rate_o) / (len(q) + K_QB)
    out["_n"] = {"OTHER": int(len(oth)), "QB": int((r["group"] == "QB").sum())}
    return out


def with_p_play(rows: pd.DataFrame) -> pd.DataFrame:
    """Adds `p_play` (expanding-window estimate) and `p_source` to injury rows."""
    rows = rows.copy()
    rows["p_play"] = np.nan
    rows["p_source"] = ""
    first = int(rows["season"].min())
    for s in sorted(rows["season"].unique()):
        train = (rows[(rows["season"] < s) & (rows["season"] >= s - WINDOW)] if s > first
                 else rows[rows["season"] == s])
        rates = fit_rates(train)
        m = rows["season"] == s
        rows.loc[m, "p_play"] = [rates[(g, st, pr)] for g, st, pr in
                                 zip(rows.loc[m, "group"], rows.loc[m, "status"],
                                     rows.loc[m, "practice"])]
        rows.loc[m, "p_source"] = f"seasons {max(first, s - WINDOW)}-{s - 1}" if s > first else f"in-season {s} (first season)"
    return rows


def p_play_lookup(rows: pd.DataFrame) -> dict:
    """{(game_id, gsis_id): p_play} from rows returned by with_p_play."""
    return dict(zip(zip(rows["game_id"], rows["gsis_id"]), rows["p_play"]))


# --------------------------------------------------------------------------- #
# Team-level key-injury features (Milestone 5 item 2)
# --------------------------------------------------------------------------- #
SKILL_POS = {"WR", "TE", "RB", "FB"}
OL_POS = {"T", "G", "C", "OL", "OT", "OG"}
USAGE_GAMES = 4      # team games behind "who are the key players" (all strictly before)
RUSH_GAMES = 8


def team_injury_features(games: pd.DataFrame, rows: pd.DataFrame,
                         player_games: pd.DataFrame) -> pd.DataFrame:
    """Per (game_id, team), expected missing key players from the final report:

      inj_skill  sum over WR/TE/RB of (1 - P(plays)) x the player's share of the
                 team's targets + carries in its previous USAGE_GAMES games
      inj_ol     expected missing among the team's 5 offensive linemen with the
                 most offensive snaps in its previous USAGE_GAMES games
      inj_rush   expected missing among its 2 top pass rushers (sacks + 0.5 x QB
                 hits) in its previous RUSH_GAMES games

    `rows` comes from with_p_play(). Only games strictly before each game
    define the key players. A player already missing in those games has ~0
    usage, so long absences (already in the team ratings) add ~nothing.
    The QB is excluded here: it is handled by the QB features.
    """
    g = games.sort_values(["gameday", "game_id"]).reset_index(drop=True)
    seasons = sorted(g["season"].unique())
    miss_id = {(a, b): 1.0 - p for a, b, p in zip(rows["game_id"], rows["gsis_id"], rows["p_play"])}
    rws = rows.assign(nm=rows.get("full_name", pd.Series("", index=rows.index)).map(norm_name)) \
        if "full_name" in rows else rows.assign(nm="")
    miss_nm = {(a, t, n): 1.0 - p for a, t, n, p in
               zip(rws["game_id"], rws["team"], rws["nm"], rws["p_play"]) if n}

    # usage per game: {team: {game_id: (Series pid->tgt+car, team total)}}
    pgk = player_games[player_games["position"].isin(SKILL_POS)].assign(
        tc=player_games["targets"] + player_games["carries"])
    tot = player_games.drop_duplicates(["game_id", "team"]).set_index(["game_id", "team"])
    tot = (tot["team_targets"] + tot["team_carries"]).to_dict()
    use = {k: dict(zip(x["player_id"], x["tc"])) for k, x in pgk.groupby(["game_id", "team"])}
    # OL snaps per game, keyed by normalized name (snap ids map for only ~72% of rows)
    sc = load("snap_counts", seasons).to_pandas()
    sc = sc[sc["position"].isin(OL_POS) & (sc["offense_snaps"] > 0)]
    sc = sc.assign(nm=sc["player"].map(norm_name), gid=sc["pfr_player_id"].map(_pfr_to_gsis()))
    ol = {k: list(zip(x["nm"], x["gid"], x["offense_snaps"])) for k, x in sc.groupby(["game_id", "team"])}
    # pass-rush production per game from weekly player stats
    ps = load("player_stats", seasons).to_pandas()
    gk = _game_key(g)
    ps["game_id"] = [gk.get((int(s), int(w), t)) for s, w, t in zip(ps["season"], ps["week"], ps["team"])]
    ps = ps.dropna(subset=["game_id"])
    ps["pr"] = ps["def_sacks"].fillna(0) + 0.5 * ps["def_qb_hits"].fillna(0)
    ps = ps[ps["pr"] > 0]
    rush = {k: dict(zip(x["player_id"], x["pr"])) for k, x in ps.groupby(["game_id", "team"])}

    hist = {}   # team -> list of prior game_ids (played)
    out = []
    for day, dg in g.groupby("gameday", sort=True):
        for r in dg.itertuples(index=False):
            for t in (r.home_team, r.away_team):
                prev = hist.get(t, [])
                pu = prev[-USAGE_GAMES:]
                # skill usage share
                num, den = {}, 0.0
                for pg_ in pu:
                    den += tot.get((pg_, t), 0.0)
                    for pid, v in use.get((pg_, t), {}).items():
                        num[pid] = num.get(pid, 0.0) + v
                skill = sum(v / den * miss_id.get((r.game_id, pid), 0.0)
                            for pid, v in num.items()) if den > 0 else 0.0
                # OL: top 5 by snaps
                sn = {}
                ids = {}
                for pg_ in pu:
                    for nm, gid_, s_ in ol.get((pg_, t), []):
                        sn[nm] = sn.get(nm, 0) + s_
                        if isinstance(gid_, str):
                            ids[nm] = gid_
                top = sorted(sn, key=sn.get, reverse=True)[:5]
                ol_miss = sum(miss_nm.get((r.game_id, t, nm),
                                          miss_id.get((r.game_id, ids.get(nm)), 0.0)) for nm in top)
                # pass rush: top 2
                pr = {}
                for pg_ in prev[-RUSH_GAMES:]:
                    for pid, v in rush.get((pg_, t), {}).items():
                        pr[pid] = pr.get(pid, 0.0) + v
                top_r = sorted(pr, key=pr.get, reverse=True)[:2]
                rush_miss = sum(miss_id.get((r.game_id, pid), 0.0) for pid in top_r)
                out.append((r.game_id, t, skill, ol_miss, rush_miss, len(pu)))
        for r in dg.itertuples(index=False):
            if pd.notna(r.label_home_score):
                for t in (r.home_team, r.away_team):
                    hist.setdefault(t, []).append(r.game_id)
    return pd.DataFrame(out, columns=["game_id", "team", "inj_skill", "inj_ol", "inj_rush",
                                      "inj_hist_games"])
