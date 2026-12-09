import pandas as pd

from nflsim import site_cards_archive as C


def test_cards_match_page_rules():
    d = pd.DataFrame({
        "market": ["spread", "receiving yards", "receiving yards", "anytime td", "receptions", "receptions", "total"],
        "label": ["KC -3", "A over 50", "B over 40", "A yes", "A over 4.5", "A over 5.5", "Over 44"],
        "player_id": [None, "a", "b", "a", "a", "a", None],
        "edge": [0.05, 0.08, 0.20, 0.30, 0.04, 0.03, 0.005],
        "p_win": [0.6] * 7, "offered": [True] * 7, "priceable": [True] * 7,
        "modal": [True, True, True, True, True, True, True], "alternate": [False] * 7})
    c = C.cards(d, {"a": "WR1", "b": "WR3"})
    # backup (b) and anytime TD left out; one card per player and market; gap must exceed 1 point
    assert list(c["label"]) == ["A over 50", "KC -3", "A over 4.5"]
