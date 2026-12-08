"""The site's odds: configured books only, median no-vig Book %, most common line, 'not offered'."""
import numpy as np
import pandas as pd
import pytest

from nflsim import odds as O
from nflsim import site_odds as SO

BOOKS = ["draftkings", "fanduel", "betmgm"]
T = pd.Timestamp("2026-12-08T13:00Z")
KICK = pd.Timestamp("2026-12-15T01:15Z")
GID = "2026_14_PIT_JAX"


def _line(book, market, outcome, team, point, price):
    return {"pull_id": "p1", "source": "live", "pulled_at": T, "snapshot_ts": pd.NaT, "bookmaker_filter": None,
            "event_id": "e1", "game_id": GID, "map_status": "ok", "commence_time": KICK, "home_team": "JAX",
            "away_team": "PIT", "book": book, "book_last_update": T, "market": market, "outcome": outcome,
            "team": team, "point": point, "price": price}


def _prop(book, player, pid, market_key, side, point, price):
    return {"pull_id": "p1", "source": "live", "pulled_at": T, "snapshot_ts": pd.NaT, "bookmaker_filter": None,
            "event_id": "e1", "game_id": GID, "commence_time": KICK, "book": book, "book_last_update": T,
            "market": SO._base_key(market_key).removeprefix("player_"), "market_key": market_key,
            "player_raw": player, "player_id": pid, "side": side, "point": point, "price": price}


@pytest.fixture
def snap():
    L = []
    for b, h, a in (("draftkings", -276, 226), ("fanduel", -290, 235), ("betmgm", -285, 230), ("bovada", -250, 300)):
        L += [_line(b, "h2h", "Jacksonville Jaguars", "JAX", np.nan, h), _line(b, "h2h", "Pittsburgh Steelers", "PIT", np.nan, a)]
    for b, pt in (("draftkings", 40.5), ("fanduel", 40.5), ("betmgm", 41.0), ("bovada", 44.0)):
        L += [_line(b, "totals", "Over", None, pt, -110), _line(b, "totals", "Under", None, pt, -110)]
    P = [  # passing yards: DK 220.5, FD 221.5, MGM 222.5 -> all different: middle line (221.5)
        _prop("draftkings", "Trevor Lawrence", "QB1", "player_pass_yds", "over", 220.5, -115),
        _prop("draftkings", "Trevor Lawrence", "QB1", "player_pass_yds", "under", 220.5, -105),
        _prop("fanduel", "Trevor Lawrence", "QB1", "player_pass_yds", "over", 221.5, -110),
        _prop("fanduel", "Trevor Lawrence", "QB1", "player_pass_yds", "under", 221.5, -110),
        _prop("betmgm", "Trevor Lawrence", "QB1", "player_pass_yds", "over", 222.5, -120),
        _prop("betmgm", "Trevor Lawrence", "QB1", "player_pass_yds", "under", 222.5, -110),
        # anytime TD yes only (one-sided) at DK and FD
        _prop("draftkings", "Travis Etienne", "RB1", "player_anytime_td", "yes", np.nan, 120),
        _prop("fanduel", "Travis Etienne", "RB1", "player_anytime_td", "yes", np.nan, 110),
        # only an outside book offers this one
        _prop("bovada", "Brian Thomas", "WR1", "player_reception_yds", "over", 60.5, -115),
        _prop("bovada", "Brian Thomas", "WR1", "player_reception_yds", "under", 60.5, -115),
    ]
    return pd.DataFrame(L), pd.DataFrame(P)


def test_books_from_config():
    assert SO.books() == BOOKS
    assert SO.books({"odds": {"books": ["fanduel"]}}) == ["fanduel"]
    assert SO.books_text(BOOKS) == "DraftKings, FanDuel and BetMGM"


def test_moneyline_median_no_vig_and_no_outside_book(snap):
    b = SO.site_board(GID, *snap, "JAX", "PIT", BOOKS)
    ml = b[(b["market"] == "Moneyline") & (b["sel_side"] == "jax")].iloc[0]
    fair = [O.devig(h, a)[0] for h, a in ((-276, 226), (-290, 235), (-285, 230))]
    assert ml["book_p"] == pytest.approx(np.median(fair))
    assert not ml["book_p_vig"] and ml["n_books"] == 3
    assert ml["price"] == -285                                    # median of the three, never Bovada's -250
    assert ml["bk_draftkings"] == "-276" and ml["bk_fanduel"] == "-290" and ml["bk_betmgm"] == "-285"
    assert "best of" not in " ".join(b["label"])
    assert not any(c == "bk_bovada" for c in b.columns)


def test_total_most_common_line(snap):
    b = SO.site_board(GID, *snap, "JAX", "PIT", BOOKS)
    ov = b[(b["market"] == "Total") & (b["sel_side"] == "over")]
    assert set(ov["point"]) == {40.5, 41.0}                         # Bovada's 44 is never shown
    modal = ov[ov["modal"]].iloc[0]
    assert modal["point"] == 40.5 and modal["n_books"] == 2
    assert modal["bk_betmgm"].startswith("O 41")                   # each book's own line
    assert SO.consensus(b, "JAX", "PIT")["total"] == 40.5


def test_all_lines_differ_takes_middle_line(snap):
    b = SO.site_board(GID, *snap, "JAX", "PIT", BOOKS)
    py = b[(b["market"] == "passing yards") & (b["sel_side"] == "over")]
    assert py.loc[py["modal"], "point"].tolist() == [221.5]
    assert py.loc[py["modal"], "book_p"].iloc[0] == pytest.approx(0.5)   # FD -110/-110


def test_one_sided_is_flagged_vig_included(snap):
    b = SO.site_board(GID, *snap, "JAX", "PIT", BOOKS)
    td = b[b["market"] == "anytime td"].iloc[0]
    assert td["book_p_vig"]
    imp = [1 / float(O.american_to_decimal(p)) for p in (120, 110)]
    assert td["book_p"] == pytest.approx(np.median(imp))


def test_not_offered(snap):
    b = SO.site_board(GID, *snap, "JAX", "PIT", BOOKS)
    no = b[~b["offered"]]
    assert len(no) and (no["market"] == "receiving yards").all()
    assert no["price"].isna().all() and no["point"].isna().all() and not no["priceable"].any()
    assert no["reason"].iloc[0] == "not offered by DraftKings, FanDuel and BetMGM"


def test_parquet_roundtrip(tmp_path, snap):
    b = SO.site_board(GID, *snap, "JAX", "PIT", BOOKS)
    SO.to_parquet(b, tmp_path / "b.parquet")
    r = SO.from_parquet(tmp_path / "b.parquet")
    assert list(r["leg"]) == list(b["leg"])
    assert r["book_p"].equals(b["book_p"])
