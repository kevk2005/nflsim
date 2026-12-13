"""Logic behind the Streamlit market browser and parlay builder (Milestone 3).

Kept out of app/streamlit_app.py so it can be tested. Everything here reads
saved files only: odds snapshots (odds_feed), nflverse results, and the user's
parlay log. Nothing here calls The Odds API.

Market board: the latest pre-kickoff snapshot of one book for one game, grouped
like a sportsbook (game lines first, then by player). Every offering is either
priceable by the simulator (a markets.Leg can be built) or greyed out with the
reason. Nothing that is not in a saved snapshot is shown, and nothing greyed out
is ever priced.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import odds as O
from .ingest import PROCESSED
from .markets import LOSS, PLAYER_MARKETS, PUSH, VOID, WIN, Leg

LOG_PATH = PROCESSED / "parlay_log.jsonl"
DEFAULT_BOOK = "fanatics"
ALL_BOOKS = "All books (best price)"
POOLED = "pooled"       # the app's single "book": every saved book merged, best price per line
GAME_MARKET_NAMES = {"h2h": "Moneyline", "spreads": "Spread", "totals": "Total"}
QB_MARKETS = {"passing_yards", "passing_tds", "pass_attempts", "completions"}
RECEIVER_MARKETS = {"receptions", "receiving_yards", "anytime_td"}

# Alternate prop lines: odds_feed.ALT_PROP_MARKETS (official docs keys), pulled
# with `odds_feed pull-props --alternates` (costs credits: needs approval).
# Alternate spreads/totals (alternate_spreads, alternate_totals) are not supported
# by the feed yet; if they ever appear in a snapshot they are shown and priced.
ALT_GAME_KEYS = ["alternate_spreads", "alternate_totals"]

# Markets whose model numbers have a known backtest weakness, in every Mode. They stay in the
# 'Every market' table with this note and never appear in the 'Biggest gaps' cards.
LOW_RELIABILITY = {
    "anytime td": "low reliability: model overrates backups, underrates main scorers in backtests",
}


def reliability_note(market: str) -> str:
    """Note for the 'Every market' table ('' = no known issue). `market` is the board's display name."""
    return LOW_RELIABILITY.get(str(market), "")


# Player props get a 'Biggest gaps' card only for starters (user 2026-12-09: backups' cards lost in week 13).
STARTER_SLOTS = {"QB1", "RB1", "WR1", "WR2", "TE1"}

# Card ranking options (overnight plan 2026-12-13, item 4), off by default ("gap" = today's ranking).
#  "uncertainty": gap / u, u = the market's 2024-25 error spread relative to the model's own claim on starters
#                 (sqrt(mean (y - p)^2) / sqrt(mean p(1 - p)) at the walk-forward median and fixed lines,
#                 prop_wf_props_noexits 2024-25; QB1 and other starters separately). No 2026 data.
#  "qb_cap":      at most QB_CAP QB1 prop cards per game, the rest by gap.
CARD_RANKS = ("gap", "uncertainty", "qb_cap")
QB_CAP = 2
U_MARKET = {("completions", "QB"): 1.005, ("pass attempts", "QB"): 1.006, ("passing tds", "QB"): 1.023,
            ("passing yards", "QB"): 1.026, ("rushing yards", "QB"): 0.993, ("receiving yards", "skill"): 1.002,
            ("receptions", "skill"): 0.999, ("rush attempts", "skill"): 0.997, ("rushing yards", "skill"): 1.012}


def card_key(dg, pslot: dict | None, how: str = "gap"):
    """Sort key for 'Biggest gaps' rows (higher first)."""
    if how == "uncertainty":
        grp = dg["player_id"].map(pslot or {}).eq("QB1").map({True: "QB", False: "skill"})
        u = [U_MARKET.get((str(m), g), 1.0) for m, g in zip(dg["market"], grp)]
        return dg["edge"] / u
    return dg["edge"]


def card_rank_option() -> str:
    """The page's card ranking, from NFLSIM_CARD_RANK (default "gap", today's ranking)."""
    import os
    how = os.environ.get("NFLSIM_CARD_RANK", "gap")
    return how if how in CARD_RANKS else "gap"


def rank_cards(dg, pslot: dict | None, how: str = "gap"):
    """'Biggest gaps' rows above 1 point, one per player (or label) and market, best first; with "qb_cap" at most
    QB_CAP QB1 prop rows are kept. The caller takes the top 6."""
    if how not in CARD_RANKS:
        raise ValueError(f"how must be one of {CARD_RANKS}")
    k = dg["player_id"].fillna(dg["label"]).astype(str) + "|" + dg["market"].astype(str)
    hi = dg.assign(_k=k, _s=card_key(dg, pslot, how))[dg["edge"] > 0.01]
    hi = hi.sort_values("_s", ascending=False, kind="stable").drop_duplicates("_k")
    if how == "qb_cap":
        qb = hi["player_id"].map(pslot or {}).eq("QB1")
        hi = hi[~qb | (qb.cumsum() <= QB_CAP)]
    return hi.drop(columns=["_k", "_s"])


def starter_slots(teams) -> dict:
    """player_id -> QB1 / RB1 / WR1 / WR2 / TE1 for a site simulation's rosters (`PlayerSim.teams`): QB1 = the
    team's expected passer, others by depth-chart rank within position. Everyone else is left out."""
    out = {}
    for tp in teams.values():
        if tp.qb_id:
            out[tp.qb_id] = "QB1"
        for pid, pos, rk in zip(tp.ids, tp.position, tp.rank):
            r = int(rk)
            if pos == "RB" and r == 1:
                out.setdefault(pid, "RB1")
            elif pos == "WR" and r in (1, 2):
                out.setdefault(pid, f"WR{r}")
            elif pos == "TE" and r == 1:
                out.setdefault(pid, "TE1")
    return out


def gap_card_rows(d: pd.DataFrame, pslot: dict | None) -> pd.DataFrame:
    """Rows eligible for the 'Biggest gaps' cards: low-reliability markets left out, and player props only for
    starters (`pslot`: player_id -> slot; unknown or missing = no card, so an old summary shows game lines only)."""
    d = d[~d["market"].astype(str).isin(LOW_RELIABILITY)]
    slot = d["player_id"].map(pslot or {})
    return d[d["player_id"].isna() | slot.isin(STARTER_SLOTS)]


def alt_cost_per_game(regions: int = 1) -> int:
    """Extra credits (upper bound) per game for the alternate prop markets."""
    from .odds_feed import ALT_PROP_MARKETS
    return len(ALT_PROP_MARKETS) * regions


def _snap_time(df: pd.DataFrame) -> pd.Series:
    from .odds_feed import snapshot_time
    return snapshot_time(df)


def _latest_pre_kickoff(df: pd.DataFrame, book: str, as_of: pd.Timestamp | None,
                       market_col: str = "market") -> pd.DataFrame:
    """The book's latest pre-kickoff snapshot of each market (a pull of a few
    markets must not hide the other markets from an earlier pull)."""
    d = df[df["book"] == book].copy()
    if d.empty:
        return d
    d["t"] = _snap_time(d)
    d = d[d["t"] < d["commence_time"]]          # never a post-kickoff price
    if as_of is not None:
        d = d[d["t"] <= as_of]
    if d.empty:
        return d
    return d[d["t"] == d.groupby(market_col)["t"].transform("max")]


def load_snapshots(lines_path: Path | None = None, props_path: Path | None = None):
    from .odds_feed import LINES_PQ, PROPS_PQ
    lp, pp = lines_path or LINES_PQ, props_path or PROPS_PQ
    lines = pd.read_parquet(lp) if lp.exists() else pd.DataFrame()
    props = pd.read_parquet(pp) if pp.exists() else pd.DataFrame()
    return lines, props


def game_list(lines: pd.DataFrame, props: pd.DataFrame, games: pd.DataFrame) -> pd.DataFrame:
    """Games with at least one saved snapshot, newest kickoff first."""
    ids = set(lines.get("game_id", pd.Series(dtype=str)).dropna()) | \
        set(props.get("game_id", pd.Series(dtype=str)).dropna())
    g = games[games["game_id"].isin(ids)].copy()
    g["played"] = g["label_home_score"].notna()
    g["label"] = [f"{r.season} wk{r.week}: {r.away_team} @ {r.home_team}"
                  + (f"  (final {int(r.label_away_score)}-{int(r.label_home_score)})" if r.played else "")
                  for r in g.itertuples()]
    return g.sort_values(["gameday", "game_id"], ascending=[False, True]).reset_index(drop=True)


def books_for_game(lines: pd.DataFrame, props: pd.DataFrame, game_id: str) -> list:
    b = set()
    for d in (lines, props):
        if len(d):
            b |= set(d.loc[d["game_id"] == game_id, "book"])
    return sorted(b)


def market_board(game_id: str, book: str, lines: pd.DataFrame, props: pd.DataFrame,
                 home: str, away: str, as_of: pd.Timestamp | None = None) -> pd.DataFrame:
    """One row per offering in the book's latest pre-kickoff snapshot.
    Columns: group, order, market, label, side, point, price, player_id, priceable,
    reason, alternate, snapshot_time, leg (markets.Leg or None)."""
    rows = []
    if len(lines):
        d = _latest_pre_kickoff(lines[lines["game_id"] == game_id], book, as_of)
        for r in d.itertuples():
            alt = r.market in ALT_GAME_KEYS
            base = {"alternate_spreads": "spreads", "alternate_totals": "totals"}.get(r.market, r.market)
            leg, reason = None, ""
            if base == "h2h":
                leg = Leg("moneyline", r.team)
                label = f"{r.team} ML"
            elif base == "spreads":
                leg = Leg("spread", r.team, float(r.point))
                label = f"{r.team} {float(r.point):+g}"
            elif base == "totals":
                leg = Leg("total", str(r.outcome).lower(), float(r.point))
                label = f"{str(r.outcome)} {float(r.point):g}"
            else:
                label, reason = f"{r.market} {r.outcome}", "market the simulator can't price"
            if leg is not None and r.team not in (home, away, None) and base != "totals":
                leg, reason = None, "team not in this game"
            rows.append({"group": "Game lines", "order": 0, "market_key": str(r.market),
                         "market": GAME_MARKET_NAMES.get(base, r.market), "label": label,
                         "side": r.outcome, "point": r.point, "price": float(r.price), "player_id": None,
                         "priceable": leg is not None, "reason": reason, "alternate": alt,
                         "snapshot_time": r.t, "leg": leg})
    if len(props):
        from .odds_feed import market_from_key
        d = _latest_pre_kickoff(props[props["game_id"] == game_id], book, as_of, "market_key")
        for r in d.itertuples():
            key = str(r.market_key)
            alt = key.endswith("_alternate")
            mkt = market_from_key(key)
            leg, reason = None, ""
            if mkt not in PLAYER_MARKETS:
                reason = "market the simulator can't price"
            elif not isinstance(r.player_id, str):
                reason = ("not a player (team/defense/no-scorer outcome)"
                          if any(w in str(r.player_raw) for w in ("D/ST", "Defense", "No Scorer"))
                          else "player not matched to a roster (never guessed)")
            elif mkt == "anytime_td":
                if r.side in ("yes", "no"):
                    leg = Leg("anytime_td", r.side, None, r.player_id)
            elif r.side in ("over", "under") and pd.notna(r.point):
                leg = Leg(mkt, r.side, float(r.point), r.player_id)
            if leg is None and not reason:
                reason = "unsupported outcome"
            nice = (mkt or key).replace("_", " ")
            pt = "" if pd.isna(r.point) else f" {float(r.point):g}"
            rows.append({"group": str(r.player_raw), "order": 1, "market_key": key, "market": nice,
                         "label": f"{r.player_raw} {nice} {r.side}{pt}", "side": r.side, "point": r.point,
                         "price": float(r.price), "player_id": r.player_id if isinstance(r.player_id, str) else None,
                         "priceable": leg is not None, "reason": reason, "alternate": alt,
                         "snapshot_time": r.t, "leg": leg})
    if not rows:
        return pd.DataFrame(columns=["group", "order", "market_key", "market", "label", "side", "point", "price",
                                     "player_id", "priceable", "reason", "alternate", "snapshot_time", "leg"])
    b = pd.DataFrame(rows)
    return b.sort_values(["order", "group", "market", "alternate", "point", "side"],
                         na_position="first").reset_index(drop=True)


def market_board_all(game_id: str, lines: pd.DataFrame, props: pd.DataFrame, home: str, away: str,
                     as_of: pd.Timestamp | None = None, show_book: bool = True) -> pd.DataFrame:
    """Every book's board merged: one row per offering (same leg), at the best
    (highest-payout) price, with the book that has it and how many books quote it.
    Offerings that can't be priced are kept once, greyed out. show_book=False
    leaves the labels plain, as if every price came from one book."""
    boards = []
    for b in books_for_game(lines, props, game_id):
        x = market_board(game_id, b, lines, props, home, away, as_of)
        if len(x):
            boards.append(x.assign(book=b))
    if not boards:
        return market_board(game_id, "", lines, props, home, away, as_of).assign(book=None, n_books=0)
    d = pd.concat(boards, ignore_index=True)
    d["dec"] = O.american_to_decimal(d["price"].to_numpy(float))
    d["key"] = [repr(l) if l is not None else f"{g}|{lab}" for l, g, lab in zip(d["leg"], d["group"], d["label"])]
    n = d.groupby("key")["book"].nunique()
    d = d.sort_values("dec", ascending=False).drop_duplicates("key")
    d["n_books"] = d["key"].map(n)
    if show_book:
        d["label"] = [f"{lab}  ({b}{'' if k == 1 else f', best of {k}'})"
                      for lab, b, k in zip(d["label"], d["book"], d["n_books"])]
    d = d.drop(columns=["dec", "key"])
    return d.sort_values(["order", "group", "market", "alternate", "point", "side"],
                         na_position="first").reset_index(drop=True)


def qb_receiver_pairs(legs: list, teams: dict) -> list:
    """(QB leg, receiver leg) pairs where a QB passing leg is combined with a leg
    on a WR/TE of the same team. `teams` = PlayerSim.teams (side -> TeamPlayers).
    The simulator understates these correlations (README: Known limitations)."""
    where = {}
    for tp in teams.values():
        for pid, pos in zip(tp.ids, tp.position):
            where[pid] = (tp.team, pos)
    qbs = [l for l in legs if l.player_id and l.market in QB_MARKETS
           and where.get(l.player_id, (None, None))[1] == "QB"]
    recs = [l for l in legs if l.player_id and l.market in RECEIVER_MARKETS
            and where.get(l.player_id, (None, None))[1] in ("WR", "TE")]
    return [(q, r) for q in qbs for r in recs if where[q.player_id][0] == where[r.player_id][0]]


QB_WR_WARNING = ("This parlay pairs a QB with his own WR/TE. Out of sample (2024-25) the model's "
                 "QB-receiver correlations run about 0.04-0.07 below actual, so the joint probability "
                 "of these legs is likely UNDERSTATED (fair odds too long). See README, Known limitations.")


# --------------------------------------------------------------------------- #
# Sportsbook-style categories for the parlay builder
# --------------------------------------------------------------------------- #
# One mapping from The Odds API market key to a category tab. `_alternate`
# variants map like their base key. Keys the simulator can't price (only the 9
# PROP_MARKETS plus moneyline/spread/total are priceable) are still categorized
# so they show greyed out if a pull ever returns them. "Popular" is a shortcut
# view over the other tabs, not a category of its own: every row has exactly
# one category below (or "Other").
POPULAR = "Popular"
OTHER = "Other"
CATEGORIES = ["Game Lines", "TD Scorers", "Passing", "Rushing", "Receiving", "Combos",
              "Defense / Special Teams", "Halves / Quarters"]
TAB_ORDER = [POPULAR] + CATEGORIES + [OTHER]
MARKET_CATEGORY = {
    # game lines
    "h2h": "Game Lines", "spreads": "Game Lines", "totals": "Game Lines",
    "alternate_spreads": "Game Lines", "alternate_totals": "Game Lines",
    # TD scorers
    "player_anytime_td": "TD Scorers", "player_1st_td": "TD Scorers",
    "player_last_td": "TD Scorers", "player_tds_over": "TD Scorers",
    # passing
    "player_pass_yds": "Passing", "player_pass_tds": "Passing",
    "player_pass_completions": "Passing", "player_pass_attempts": "Passing",
    "player_pass_interceptions": "Passing", "player_pass_longest_completion": "Passing",
    # rushing
    "player_rush_yds": "Rushing", "player_rush_attempts": "Rushing", "player_rush_longest": "Rushing",
    # receiving
    "player_reception_yds": "Receiving", "player_receptions": "Receiving",
    "player_reception_longest": "Receiving",
    # combos
    "player_pass_rush_yds": "Combos", "player_rush_reception_yds": "Combos",
    "player_pass_rush_reception_yds": "Combos",
    # defense / special teams
    "player_sacks": "Defense / Special Teams", "player_solo_tackles": "Defense / Special Teams",
    "player_tackles_assists": "Defense / Special Teams",
    "player_defensive_interceptions": "Defense / Special Teams",
    "player_field_goals": "Defense / Special Teams", "player_kicking_points": "Defense / Special Teams",
    "player_pats": "Defense / Special Teams",
}
for _per in ("h1", "h2", "q1", "q2", "q3", "q4"):
    for _m in ("h2h", "spreads", "totals", "alternate_spreads", "alternate_totals"):
        MARKET_CATEGORY[f"{_m}_{_per}"] = "Halves / Quarters"

_log = __import__("logging").getLogger(__name__)
_UNKNOWN_KEYS: set = set()


def category_for_key(key) -> str:
    """Category tab for an Odds API market key. Unknown keys go to "Other" and
    are logged once, so a new market never vanishes silently."""
    k = str(key)
    cat = MARKET_CATEGORY.get(k) or MARKET_CATEGORY.get(k.removesuffix("_alternate"))
    if cat is None:
        if k not in _UNKNOWN_KEYS:
            _log.warning("unmapped market key %r -> %s tab", k, OTHER)
            _UNKNOWN_KEYS.add(k)
        return OTHER
    return cat


def unknown_market_keys() -> set:
    return set(_UNKNOWN_KEYS)


def row_id(leg, group, label) -> str:
    """Stable id of a board row (same leg = same id, whatever the book or price)."""
    return repr(leg) if leg is not None else f"{group}|{label}"


def _imp(price: float) -> float:
    return 1.0 / float(O.american_to_decimal(float(price)))


def main_line_flags(board: pd.DataFrame) -> pd.Series:
    """True for rows on the main line of their market: for each market (and
    player), the line whose two sides' prices are closest to even. Single-sided
    markets (anytime TD) and moneylines are all main. `_alternate` keys are
    main only when no standard key exists for that market and player."""
    out = pd.Series(False, index=board.index)
    if board.empty:
        return out
    b = board.copy()
    b["base_key"] = b["market_key"].astype(str).str.removesuffix("_alternate").str.replace(
        r"^alternate_", "", regex=True)
    b["is_alt_key"] = b["market_key"].astype(str).ne(b["base_key"])
    b["pkey"] = b["player_id"].where(b["player_id"].notna(), b["group"])
    for _, x in b.groupby(["base_key", "pkey"], sort=False, dropna=False):
        if x["is_alt_key"].any() and (~x["is_alt_key"]).any():
            x = x[~x["is_alt_key"]]
        base = str(x["base_key"].iloc[0])
        if base.startswith("h2h") or x["side"].nunique() < 2 or x["point"].isna().all():
            out.loc[x.index] = True
            continue
        # A "line" is |point| for spreads (SEA -7 pairs with DAL +7), else the point.
        lk = x["point"].astype(float).abs() if base.startswith("spreads") else x["point"].astype(float)
        best, best_score = None, None
        for ln, y in x.groupby(lk):
            if y["side"].nunique() < 2:
                score = (1, 0.0)               # one-sided lines lose to complete pairs
            else:
                p = [_imp(v) for v in y.groupby("side")["price"].max()]
                score = (0, abs(p[0] - p[1]))
            if best_score is None or score < best_score:
                best, best_score = ln, score
        out.loc[x.index[(lk == best).to_numpy()]] = True
    return out


def legs_conflict(a, b) -> bool:
    """Two legs that a book would not stack: same market and player, opposite
    sides (Over/Under on a prop or total, both teams' spread or moneyline)."""
    if a is None or b is None or a.market != b.market or a.player_id != b.player_id:
        return False
    return a.side != b.side


def prepare_board(board: pd.DataFrame, player_team: dict, player_pos: dict,
                  main: pd.Series | None = None) -> pd.DataFrame:
    """Add the builder's columns: rid, category, main, team, position, player.
    main: which rows are main lines (default: main_line_flags, the line closest to even)."""
    b = board.copy()
    b["rid"] = [row_id(l, g, lab) for l, g, lab in zip(b["leg"], b["group"], b["label"])]
    b["category"] = [category_for_key(k) for k in b["market_key"]]
    b["main"] = main_line_flags(b) if main is None else main.to_numpy(bool)
    gl = b["group"] == "Game lines"
    b["player"] = np.where(gl, "", b["group"])
    is_def = b["group"].str.contains("Defense|D/ST", regex=True, na=False)
    b["team"] = [player_team.get(p) if isinstance(p, str) else None for p in b["player_id"]]
    team_line = gl & b["market_key"].astype(str).str.startswith(("h2h", "spreads", "alternate_spreads"))
    b.loc[team_line, "team"] = [l.side if l is not None else None for l in b.loc[team_line, "leg"]]
    b["position"] = [player_pos.get(p) if isinstance(p, str) else None for p in b["player_id"]]
    b.loc[is_def & b["position"].isna(), "position"] = "DEF"
    return b


def popular_rids(b: pd.DataFrame, model_p: dict) -> list:
    """Popular tab: main spread/ML/total, every main QB passing-yards line, the
    two WR/TE with the highest main receiving-yards lines, and the four likeliest
    anytime-TD scorers by model %."""
    pr = b[b["priceable"] & b["main"]]
    ids = list(pr.loc[pr["market_key"].isin(["h2h", "spreads", "totals"]), "rid"])
    ids += list(pr.loc[pr["market_key"] == "player_pass_yds", "rid"])
    ry = pr[(pr["market_key"] == "player_reception_yds") & pr["position"].isin(["WR", "TE"])]
    top = (ry.groupby("player_id")["point"].max().sort_values(ascending=False).head(2).index)
    ids += list(ry.loc[ry["player_id"].isin(top), "rid"])
    td = pr[pr["market_key"] == "player_anytime_td"].copy()
    td["p"] = td["rid"].map(model_p)
    ids += list(td.sort_values("p", ascending=False, na_position="last").head(4)["rid"])
    return ids


# --------------------------------------------------------------------------- #
# Injury report freshness (app warning)
# --------------------------------------------------------------------------- #
GAME_STATUSES = ("Questionable", "Doubtful", "Out")


def injury_report_status(season: int, week: int, teams: tuple, injuries: pd.DataFrame | None = None,
                         raw_mtime: float | None = None, features_mtime: float | None = None) -> dict:
    """What the model knows about this game's injury report.

    level:
      "none"     no report rows for either team this week: every player is
                 assumed healthy (injury inputs are zero, every QB P(plays) = 1)
      "partial"  rows exist (practice reports) but at least one team has no game
                 status (Questionable/Doubtful/Out) listed yet. Final statuses
                 usually come two days before the game; a fully healthy team
                 also lists none.
      "final"    both teams have game statuses
    stale: the injury file was downloaded after the model inputs were built
    (python -m nflsim.refresh, or the app's refresh button, fixes it)."""
    if injuries is None:
        from .ingest import load, path_for
        try:
            injuries = load("injuries", [int(season)]).to_pandas()
            raw_mtime = path_for("injuries", int(season)).stat().st_mtime
        except Exception:
            injuries = pd.DataFrame(columns=["season", "week", "team", "report_status"])
        if features_mtime is None:
            p = PROCESSED / "game_features.parquet"
            features_mtime = p.stat().st_mtime if p.exists() else None
    w = injuries[(injuries["season"] == season) & (injuries["week"] == week)]
    per = {}
    for t in teams:
        x = w[w["team"] == t]
        per[t] = {"rows": int(len(x)), "statuses": int(x["report_status"].isin(GAME_STATUSES).sum())}
    if all(v["rows"] == 0 for v in per.values()):
        level = "none"
    elif all(v["statuses"] > 0 for v in per.values()):
        level = "final"
    else:
        level = "partial"
    latest_week = int(injuries.loc[injuries["season"] == season, "week"].max()) \
        if (injuries["season"] == season).any() else None
    stale = bool(raw_mtime and features_mtime and raw_mtime > features_mtime + 1)
    return {"level": level, "teams": per, "latest_week": latest_week, "stale": stale,
            "downloaded_at": (pd.Timestamp(raw_mtime, unit="s", tz="UTC") if raw_mtime else None)}


# --------------------------------------------------------------------------- #
# Grading against official results
# --------------------------------------------------------------------------- #
ACTUAL_COLS = {"passing_yards": "passing_yards", "passing_tds": "passing_tds",
               "pass_attempts": "attempts", "completions": "completions",
               "rushing_yards": "rushing_yards", "rush_attempts": "carries",
               "receptions": "receptions", "receiving_yards": "receiving_yards"}
TD_COLS = ("rushing_tds", "receiving_tds", "special_teams_tds", "fumble_recovery_tds")


def grade_leg_actual(leg: Leg, home: str, away: str, home_score: float, away_score: float,
                     stat_row: dict | None, played: bool) -> int:
    """WIN / LOSS / PUSH / VOID on official results. Player legs are VOID if the
    player did not play (books void them). Anytime TD counts any non-passing TD."""
    if leg.market == "total":
        t = home_score + away_score
        r = WIN if t > leg.line else LOSS if t < leg.line else PUSH
        return r if leg.side == "over" or r == PUSH else (LOSS if r == WIN else WIN)
    if leg.market in ("moneyline", "spread"):
        m = (home_score - away_score) if leg.side == home else (away_score - home_score)
        if leg.market == "spread":
            m = m + leg.line
        return WIN if m > 0 else LOSS if m < 0 else PUSH
    if not played:
        return VOID
    s = stat_row or {}
    if leg.market == "anytime_td":
        tds = sum(float(s.get(c, 0) or 0) for c in TD_COLS)
        return WIN if (tds >= 1) == (leg.side == "yes") else LOSS
    x = float(s.get(ACTUAL_COLS[leg.market], 0) or 0)
    r = WIN if x > leg.line else LOSS if x < leg.line else PUSH
    return r if leg.side == "over" or r == PUSH else (LOSS if r == WIN else WIN)


def actual_results(game_id: str):
    """(game row, {player_id: stat dict}, set of players who played) or None if
    the game has no final score yet. Needs an up-to-date nflverse ingest."""
    from .features import read_processed
    from .ingest import load
    games = read_processed("games")
    g = games[games["game_id"] == game_id]
    if g.empty or pd.isna(g.iloc[0]["label_home_score"]):
        return None
    g = g.iloc[0]
    try:
        st = load("player_stats", [int(g["season"])]).to_pandas()
    except Exception:
        return None
    st = st[st["game_id"] == game_id]
    if st.empty:
        return None
    pg = pd.read_parquet(PROCESSED / "player_games.parquet", columns=["game_id", "player_id"])
    played = set(pg.loc[pg["game_id"] == game_id, "player_id"]) | set(st["player_id"])
    return g, {r["player_id"]: r for r in st.to_dict("records")}, played


def grade_parlay_actual(legs: list, game_id: str, leg_odds: list | None = None,
                        parlay_odds: float | None = None, settlement: str = "reduce") -> dict | None:
    """Grade each leg and settle the parlay on official results; None if not final."""
    from .parlay import settle
    res = actual_results(game_id)
    if res is None:
        return None
    g, stats, played = res
    G = np.array([[grade_leg_actual(l, g["home_team"], g["away_team"], g["label_home_score"],
                                    g["label_away_score"], stats.get(l.player_id), l.player_id in played)
                   for l in legs]], dtype=np.int8)
    dec = np.asarray(O.american_to_decimal(leg_odds), float) if leg_odds else None
    pdec = float(O.american_to_decimal(parlay_odds)) if parlay_odds is not None else None
    s = settle(G, settlement, dec, pdec)
    payout = float(s["payout"][0])
    names = {WIN: "win", LOSS: "loss", PUSH: "push", VOID: "void"}
    status = ("win" if s["p_full_win"] else "reduced win" if s["p_reduced_win"] else
              "refund" if s["p_refund"] else "loss")
    return {"legs": [names[int(x)] for x in G[0]], "status": status,
            "payout_per_unit": None if np.isnan(payout) else payout,
            "final": f"{g['away_team']} {int(g['label_away_score'])} - {g['home_team']} {int(g['label_home_score'])}"}


# --------------------------------------------------------------------------- #
# Parlay log (local JSON lines, git-ignored data folder)
# --------------------------------------------------------------------------- #
def leg_to_dict(l: Leg) -> dict:
    return {"market": l.market, "side": l.side, "line": l.line, "player_id": l.player_id, "label": l.label}


def leg_from_dict(d: dict) -> Leg:
    return Leg(d["market"], d["side"], d.get("line"), d.get("player_id"), d.get("label"))


def log_parlay(entry: dict, path: Path | None = None) -> None:
    path = path or LOG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(entry, default=str) + "\n")


def load_log(path: Path | None = None) -> list:
    path = path or LOG_PATH
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def grade_log(path: Path | None = None) -> list:
    """Grade every logged parlay whose game is final; rewrite the log with results."""
    path = path or LOG_PATH
    out = []
    for e in load_log(path):
        if e.get("result") is None:
            legs = [leg_from_dict(d) for d in e["legs"]]
            e["result"] = grade_parlay_actual(legs, e["game_id"], e.get("leg_odds"),
                                              e.get("parlay_odds"), e.get("settlement", "reduce"))
        out.append(e)
    if out:
        path.write_text("".join(json.dumps(e, default=str) + "\n" for e in out))
    return out


# --------------------------------------------------------------------------- #
# Presentation helpers (redesign): team identity, records, plain-language takes
# --------------------------------------------------------------------------- #
# nflverse team codes -> (full name, primary colour, secondary colour)
TEAMS = {
    "ARI": ("Arizona Cardinals", "#97233F", "#FFB612"), "ATL": ("Atlanta Falcons", "#A71930", "#000000"),
    "BAL": ("Baltimore Ravens", "#241773", "#9E7C0C"), "BUF": ("Buffalo Bills", "#00338D", "#C60C30"),
    "CAR": ("Carolina Panthers", "#0085CA", "#101820"), "CHI": ("Chicago Bears", "#0B162A", "#C83803"),
    "CIN": ("Cincinnati Bengals", "#FB4F14", "#000000"), "CLE": ("Cleveland Browns", "#311D00", "#FF3C00"),
    "DAL": ("Dallas Cowboys", "#003594", "#869397"), "DEN": ("Denver Broncos", "#FB4F14", "#002244"),
    "DET": ("Detroit Lions", "#0076B6", "#B0B7BC"), "GB": ("Green Bay Packers", "#203731", "#FFB612"),
    "HOU": ("Houston Texans", "#03202F", "#A71930"), "IND": ("Indianapolis Colts", "#002C5F", "#A2AAAD"),
    "JAX": ("Jacksonville Jaguars", "#006778", "#D7A22A"), "KC": ("Kansas City Chiefs", "#E31837", "#FFB81C"),
    "LA": ("Los Angeles Rams", "#003594", "#FFA300"), "LAC": ("Los Angeles Chargers", "#0080C6", "#FFC20E"),
    "LV": ("Las Vegas Raiders", "#000000", "#A5ACAF"), "MIA": ("Miami Dolphins", "#008E97", "#FC4C02"),
    "MIN": ("Minnesota Vikings", "#4F2683", "#FFC62F"), "NE": ("New England Patriots", "#002244", "#C60C30"),
    "NO": ("New Orleans Saints", "#D3BC8D", "#101820"), "NYG": ("New York Giants", "#0B2265", "#A71930"),
    "NYJ": ("New York Jets", "#125740", "#FFFFFF"), "PHI": ("Philadelphia Eagles", "#004C54", "#A5ACAF"),
    "PIT": ("Pittsburgh Steelers", "#FFB612", "#101820"), "SEA": ("Seattle Seahawks", "#002244", "#69BE28"),
    "SF": ("San Francisco 49ers", "#AA0000", "#B3995D"), "TB": ("Tampa Bay Buccaneers", "#D50A0A", "#FF7900"),
    "TEN": ("Tennessee Titans", "#0C2340", "#4B92DB"), "WAS": ("Washington Commanders", "#5A1414", "#FFB612"),
}


def _lum(hex_: str) -> float:
    """Relative luminance (WCAG) of a #rrggbb colour."""
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def team_name(t: str) -> str:
    return TEAMS.get(t, (t, "", ""))[0]


def team_colors(t: str) -> tuple[str, str]:
    """(primary, accent). The accent is readable on the dark theme: the primary
    colour unless it is too dark, then the secondary (if that is brighter)."""
    _, p, s = TEAMS.get(t, (t, "#3b82f6", "#93c5fd"))
    acc = p if _lum(p) >= 0.06 else (s if _lum(s) > _lum(p) else p)
    if _lum(acc) < 0.06:
        acc = "#94a3b8"
    return p, acc


def matchup_colors(away: str, home: str) -> tuple[str, str]:
    """Accent colours for the two teams, kept apart when they would look alike."""
    a, h = team_colors(away)[1], team_colors(home)[1]

    def dist(x, y):
        return sum(abs(int(x[i:i + 2], 16) - int(y[i:i + 2], 16)) for i in (1, 3, 5))
    if dist(a, h) < 120:
        alt_a = TEAMS.get(away, ("", a, "#a78bfa"))[2]
        a = alt_a if _lum(alt_a) >= 0.06 and dist(alt_a, h) >= 120 else "#a78bfa"
    return a, h


def team_record(games: pd.DataFrame, team: str, season: int, before) -> str:
    """W-L(-T) in `season` from games completed before `before` (a date)."""
    g = games[(games["season"] == season) & games["label_home_score"].notna()
              & (pd.to_datetime(games["gameday"]) < pd.Timestamp(before))
              & ((games["home_team"] == team) | (games["away_team"] == team))]
    if g.empty:
        return "0-0"
    home = g["home_team"] == team
    pf = np.where(home, g["label_home_score"], g["label_away_score"])
    pa = np.where(home, g["label_away_score"], g["label_home_score"])
    w, l, t = int((pf > pa).sum()), int((pf < pa).sum()), int((pf == pa).sum())
    return f"{w}-{l}" + (f"-{t}" if t else "")


def kickoff_utc(gameday, gametime) -> pd.Timestamp | None:
    """Kickoff as UTC from the schedule's US-Eastern date and HH:MM time."""
    try:
        ts = pd.Timestamp(f"{pd.Timestamp(gameday):%Y-%m-%d} {str(gametime).strip()}")
        return ts.tz_localize("America/New_York").tz_convert("UTC")
    except (ValueError, TypeError):
        return None


def countdown(kick: pd.Timestamp | None, now: pd.Timestamp | None = None) -> str:
    if kick is None:
        return ""
    now = now or pd.Timestamp.now(tz="UTC")
    s = (kick - now).total_seconds()
    if s <= 0:
        return "Kicked off"
    d, h, m = int(s // 86400), int(s % 86400 // 3600), int(s % 3600 // 60)
    return f"Kickoff in {d}d {h}h" if d else (f"Kickoff in {h}h {m}m" if h else f"Kickoff in {m}m")


def _strength(x: float, lean: float, strong: float) -> str:
    return "none" if abs(x) < lean else ("lean" if abs(x) < strong else "strong")


def spread_take(model_home_spread: float, book_home_spread: float | None, home: str, away: str) -> dict:
    """Spreads as home handicaps (home favoured by 6.5 -> -6.5). d > 0: the model
    expects the home team to do better than the book's line."""
    if book_home_spread is None:
        return {"level": "na", "pick": "", "edge": None}
    d = book_home_spread - model_home_spread
    lvl = _strength(d, 1.0, 2.5)
    pick = (f"{home} {book_home_spread:+g}" if d > 0 else f"{away} {-book_home_spread:+g}")
    return {"level": lvl, "pick": "" if lvl == "none" else pick, "edge": abs(d)}


def total_take(model_total: float, book_total: float | None) -> dict:
    if book_total is None:
        return {"level": "na", "pick": "", "edge": None}
    d = model_total - book_total
    lvl = _strength(d, 1.0, 2.5)
    return {"level": lvl, "pick": "" if lvl == "none" else f"{'Over' if d > 0 else 'Under'} {book_total:g}",
            "edge": abs(d)}


def ml_take(p_home: float, home_price: float | None, away_price: float | None, home: str, away: str,
            book_p_home: float | None = None) -> dict:
    """Model win probability vs the book's no-vig probability, in percentage points.
    book_p_home (e.g. the median of several books' no-vig chances) is used when given; otherwise
    the two prices are de-vigged."""
    if book_p_home is not None and not pd.isna(book_p_home):
        ph = float(book_p_home)
    elif home_price is None or away_price is None:
        return {"level": "na", "pick": "", "edge": None}
    else:
        from .odds import devig
        ph, _, _ = devig(home_price, away_price)
    d = p_home - ph
    lvl = _strength(d, 0.03, 0.07)
    return {"level": lvl, "pick": "" if lvl == "none" else f"{home if d > 0 else away} ML",
            "edge": abs(d), "book_p_home": ph}


def consensus_lines(lines: pd.DataFrame) -> pd.DataFrame:
    """Per game: median home spread and total over each book's latest saved
    snapshot (pre-kickoff only). Columns game_id, home_spread, total."""
    if lines is None or lines.empty:
        return pd.DataFrame(columns=["game_id", "home_spread", "total"])
    d = lines.assign(t=_snap_time(lines))
    d = d[d["t"] < pd.to_datetime(d["commence_time"], utc=True)]
    last = d.groupby(["game_id", "book"])["t"].transform("max")
    d = d[d["t"] == last]
    sp = d[(d["market"] == "spreads") & (d["team"] == d["home_team"])].groupby("game_id")["point"].median()
    tot = d[(d["market"] == "totals") & (d["outcome"].str.lower() == "over")].groupby("game_id")["point"].median()
    out = pd.DataFrame({"home_spread": sp, "total": tot}).reset_index()
    return out.rename(columns={"index": "game_id"})
