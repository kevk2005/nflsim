"""The website's odds: the configured sportsbooks only (config/site.toml [odds] books, default
DraftKings, FanDuel, BetMGM). No line shopping: no 'best of N' price anywhere.

Reads saved snapshots only (never The Odds API). Odds collection and grading keep every book; only
what the site shows is limited to these books.

Board (one row per exact offering = leg at one line, from the configured books):
  price      median of the books' American prices for that exact leg (computed on decimal odds)
  book_p     median of the books' no-vig probabilities for that exact leg. No-vig = the two sides of
             the same book's market at the same line, de-vigged multiplicatively (odds.devig). A book
             quoting one side only (most anytime-TD 'yes' prices) has no no-vig number: its implied
             probability (vig included) is used instead and book_p_vig is True.
  modal      True on the most common line of the selection among the books' main lines (ties: the
             line nearest the books' median line, then the lower line). The headline Book % of a
             selection is book_p of its modal row.
  bk_<book>  that book's own main line and price for the selection ('' = not offered by that book).
Selections that another book offers but none of the configured books do get one row with
offered=False ('not offered'): no price, no line, nothing priced.
"""
from __future__ import annotations

import json
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd

from . import odds as O
from .markets import Leg

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "site.toml"
DEFAULT_BOOKS = ["draftkings", "fanduel", "betmgm"]


def load_config(path: Path | None = None) -> dict:
    p = path or CONFIG
    return tomllib.loads(p.read_text()) if p.exists() else {}


def books(cfg: dict | None = None) -> list[str]:
    cfg = load_config() if cfg is None else cfg
    return list(cfg.get("odds", {}).get("books", DEFAULT_BOOKS))


def book_label(book: str, cfg: dict | None = None) -> str:
    cfg = load_config() if cfg is None else cfg
    return cfg.get("odds", {}).get("labels", {}).get(book, book)


def books_text(bks: list[str], cfg: dict | None = None) -> str:
    """'DraftKings, FanDuel and BetMGM'."""
    n = [book_label(b, cfg) for b in bks]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]


def _base_key(k: str) -> str:
    return str(k).removesuffix("_alternate").removeprefix("alternate_")


def _sel_side(leg, side) -> str:
    if leg is not None:
        return str(leg.side).lower()
    return str(side).lower()


def _median_american(prices) -> float:
    d = np.median(O.american_to_decimal(np.asarray(prices, float)))
    return float(np.round(O.decimal_to_american(d))) if d > 1 else np.nan


def _line_txt(market_key: str, side: str, point, price) -> str:
    base = _base_key(market_key)
    if base == "h2h" or pd.isna(point):
        return f"{price:+.0f}"
    if base == "spreads":
        return f"{float(point):+g}  {price:+.0f}"
    if base == "totals":
        return f"{str(side)[0].upper()} {float(point):g}  {price:+.0f}"
    return f"{float(point):g}  {price:+.0f}"


def add_fair(b: pd.DataFrame, home: str) -> pd.DataFrame:
    """Per book row: implied probability (vig in) and the no-vig probability of its two-sided pair."""
    b = b.copy()
    b["implied"] = 1.0 / O.american_to_decimal(b["price"].to_numpy(float))
    b["fair"] = np.nan
    pkey = []
    for r in b.itertuples():
        base = _base_key(r.market_key)
        pt = np.nan if pd.isna(r.point) else float(r.point)
        if base == "h2h":
            line = 0.0
        elif base == "spreads" and r.leg is not None:
            line = pt if r.leg.side == home else -pt          # home-perspective line pairs the two teams
        else:
            line = pt
        pkey.append(f"{r.book}|{r.market_key}|{r.group}|{line}")
    b["_pk"] = pkey
    for _, x in b.groupby("_pk", sort=False):
        if len(x) == 2 and x["side"].astype(str).str.lower().nunique() == 2:
            i, j = x.index
            pa, pb, _ = O.devig(b.at[i, "price"], b.at[j, "price"])
            b.at[i, "fair"], b.at[j, "fair"] = pa, pb
    return b.drop(columns="_pk")


def _modal_point(points: pd.Series) -> float:
    pts = points.dropna().astype(float)
    if pts.empty:
        return np.nan
    c = pts.value_counts()
    top = c[c == c.max()].index.to_numpy(float)
    if len(top) == 1:
        return float(top[0])
    med = float(np.median(pts))
    return float(sorted(top, key=lambda p: (abs(p - med), p))[0])


def site_board(game_id: str, lines: pd.DataFrame, props: pd.DataFrame, home: str, away: str,
               bks: list[str] | None = None, as_of: pd.Timestamp | None = None) -> pd.DataFrame:
    """The site's board for one game (see module doc). Empty frame when no book has the game."""
    from .app_support import books_for_game, market_board
    bks = books(None) if bks is None else bks
    per = []
    for b in books_for_game(lines, props, game_id):
        x = market_board(game_id, b, lines, props, home, away, as_of)
        if len(x):
            per.append(x.assign(book=b))
    if not per:
        return pd.DataFrame()
    allb = pd.concat(per, ignore_index=True)
    allb["base_key"] = allb["market_key"].map(_base_key)
    allb["sel_who"] = allb["player_id"].where(allb["player_id"].notna(), allb["group"])
    allb["sel_side"] = [_sel_side(l, s) for l, s in zip(allb["leg"], allb["side"])]
    allb["sel"] = allb["base_key"] + "|" + allb["sel_who"].astype(str) + "|" + allb["sel_side"]
    allb["is_alt_key"] = allb["market_key"].astype(str).ne(allb["base_key"])
    allb["rid"] = [repr(l) if l is not None else f"{g}|{lab}" for l, g, lab in
                   zip(allb["leg"], allb["group"], allb["label"])]

    mine = allb[allb["book"].isin(bks)]
    mine = add_fair(mine, home) if len(mine) else mine.assign(implied=np.nan, fair=np.nan)

    rows = []
    for rid, x in mine.groupby("rid", sort=False):
        # same leg under a main key at one book and an alternate key at another: it counts as main
        f = x.sort_values("is_alt_key", kind="stable").iloc[0].to_dict()
        prob = x["fair"].where(x["fair"].notna(), x["implied"])
        f.update(price=_median_american(x["price"]), book_p=float(np.median(prob)),
                 book_p_vig=bool(x["fair"].isna().any()), n_books=int(x["book"].nunique()),
                 books=",".join(b for b in bks if b in set(x["book"])),
                 snapshot_time=x["snapshot_time"].max(), offered=True)
        rows.append(f)
    out = pd.DataFrame(rows)

    # modal line + each book's own main line per selection
    if len(out):
        out["modal"] = False
        for c in bks:
            out[f"bk_{c}"] = ""
        main = mine[~mine["is_alt_key"]]
        for sel, x in main.groupby("sel", sort=False):
            pm = _modal_point(x["point"])
            idx = out.index[(out["sel"] == sel) & ~out["is_alt_key"]]
            at = out.loc[idx, "point"].astype(float)
            out.loc[idx[(at == pm).to_numpy() | (np.isnan(pm) & at.isna()).to_numpy()], "modal"] = True
            txt = {}
            for bk, y in x.groupby("book"):
                y = y.assign(_d=(y["point"].astype(float) - (pm if not np.isnan(pm) else 0)).abs()).sort_values("_d")
                r = y.iloc[0]
                txt[bk] = _line_txt(r["market_key"], r["sel_side"], r["point"], r["price"])
            for bk, t in txt.items():
                out.loc[out["sel"] == sel, f"bk_{bk}"] = t
        # selections only on alternate keys (no main key at these books): their lines all count as modal
        alt_only = ~out["sel"].isin(set(main["sel"]))
        out.loc[alt_only, "modal"] = True

    # selections none of the configured books offer
    gone = allb[~allb["is_alt_key"] & ~allb["sel"].isin(set(mine["sel"]))].drop_duplicates("sel")
    if len(gone):
        g = gone.copy()
        g["label"] = [(f"{r.group} {r.market} {r.sel_side}" if r.order == 1 else f"{r.market} {r.sel_side}")
                      for r in g.itertuples()]
        g = g.assign(price=np.nan, point=np.nan, leg=None, priceable=False, offered=False, modal=True,
                     reason="not offered by " + books_text(bks), book_p=np.nan, book_p_vig=False,
                     n_books=0, books="", rid=g["sel"].map(lambda s: f"notoffered|{s}"))
        for c in bks:
            g[f"bk_{c}"] = ""
        out = pd.concat([out, g[out.columns.intersection(g.columns)]], ignore_index=True) if len(out) else g
    drop = [c for c in ("book", "implied", "fair", "is_alt_key", "sel_who") if c in out.columns]
    out = out.drop(columns=drop)
    out["alternate"] = out["alternate"].fillna(False).astype(bool)
    return out.sort_values(["order", "group", "market", "alternate", "point", "side"],
                           na_position="first").reset_index(drop=True)


def consensus(board: pd.DataFrame, home: str, away: str) -> dict:
    """Headline game lines from a site board: modal spread (home handicap), modal total, and the
    median no-vig home moneyline probability with each team's median price."""
    out = {"home_spread": None, "total": None, "p_home_ml": None, "ml": {}}
    if board is None or board.empty:
        return out
    m = board[board["offered"] & board["modal"] & ~board["alternate"]]
    sp = m[(m["base_key"] == "spreads") & (m["sel_side"] == home.lower())]
    if len(sp):
        out["home_spread"] = float(sp["point"].iloc[0])
    else:
        sa = m[(m["base_key"] == "spreads") & (m["sel_side"] == away.lower())]
        if len(sa):
            out["home_spread"] = -float(sa["point"].iloc[0])
    to = m[(m["base_key"] == "totals") & (m["sel_side"] == "over")]
    if len(to):
        out["total"] = float(to["point"].iloc[0])
    ml = m[m["base_key"] == "h2h"]
    for t in (home, away):
        y = ml[ml["sel_side"] == t.lower()]
        if len(y):
            out["ml"][t] = float(y["price"].iloc[0])
    h = ml[ml["sel_side"] == home.lower()]
    if len(h) and not h["book_p_vig"].iloc[0]:
        out["p_home_ml"] = float(h["book_p"].iloc[0])
    return out


# ── storage (the board is saved by the job; Leg objects as JSON) ─────────────
def to_parquet(board: pd.DataFrame, path: Path) -> None:
    b = board.copy()
    b["leg"] = [json.dumps({"market": l.market, "side": l.side, "line": l.line, "player_id": l.player_id})
                if l is not None else None for l in b["leg"]]
    for c in ("point", "price", "book_p"):
        b[c] = pd.to_numeric(b[c], errors="coerce")
    b["player_id"] = b["player_id"].astype("string")
    tmp = path.with_suffix(".tmp")
    b.to_parquet(tmp, index=False)
    tmp.replace(path)


def from_parquet(path: Path) -> pd.DataFrame:
    b = pd.read_parquet(path)
    b["leg"] = [Leg(**json.loads(s)) if isinstance(s, str) else None for s in b["leg"]]
    b["player_id"] = b["player_id"].astype(object).where(b["player_id"].notna(), None)
    return b
