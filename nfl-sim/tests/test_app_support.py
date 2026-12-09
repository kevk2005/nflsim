"""Milestone 3: market board, QB-receiver warning, actual grading, parlay log,
and the real-line ROI / calibration math. Small hand-made tables, no API calls."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from nflsim import app_support as A
from nflsim.markets import LOSS, PUSH, VOID, WIN, Leg

KICK = pd.Timestamp("2026-10-25 17:00", tz="UTC")


def _lines():
    base = {"game_id": "G1", "commence_time": KICK, "pulled_at": KICK - pd.Timedelta(hours=1),
            "book": "fanatics", "home_team": "PHI", "away_team": "DAL"}
    rows = []
    for t, snap in (("early", KICK - pd.Timedelta(hours=5)), ("late", KICK - pd.Timedelta(minutes=10)),
                    ("post", KICK + pd.Timedelta(minutes=5))):
        price = {"early": -150, "late": -170, "post": -400}[t]
        rows += [{**base, "snapshot_ts": snap, "market": "h2h", "outcome": "Philadelphia Eagles",
                  "team": "PHI", "point": np.nan, "price": price},
                 {**base, "snapshot_ts": snap, "market": "spreads", "outcome": "Dallas Cowboys",
                  "team": "DAL", "point": 3.5, "price": -110},
                 {**base, "snapshot_ts": snap, "market": "totals", "outcome": "Over",
                  "team": None, "point": 44.5, "price": -105}]
    rows.append({**base, "book": "draftkings", "snapshot_ts": KICK - pd.Timedelta(minutes=10),
                 "market": "h2h", "outcome": "Philadelphia Eagles", "team": "PHI", "point": np.nan,
                 "price": -160})
    return pd.DataFrame(rows)


def _props():
    base = {"game_id": "G1", "commence_time": KICK, "pulled_at": KICK - pd.Timedelta(hours=1),
            "book": "fanatics", "snapshot_ts": KICK - pd.Timedelta(minutes=10)}
    return pd.DataFrame([
        {**base, "market": "passing_yards", "market_key": "player_pass_yds", "player_raw": "Jalen Hurts",
         "player_id": "QB-PHI", "side": "over", "point": 224.5, "price": -115},
        {**base, "market": "receiving_yards", "market_key": "player_reception_yds_alternate",
         "player_raw": "A.J. Brown", "player_id": "WR-PHI", "side": "over", "point": 99.5, "price": 250},
        {**base, "market": "anytime_td", "market_key": "player_anytime_td", "player_raw": "Eagles D/ST",
         "player_id": None, "side": "yes", "point": np.nan, "price": 1200},
        {**base, "market": "anytime_td", "market_key": "player_anytime_td", "player_raw": "Hollywood Brown",
         "player_id": None, "side": "yes", "point": np.nan, "price": 400},
        {**base, "market": None, "market_key": "player_reception_longest", "player_raw": "A.J. Brown",
         "player_id": "WR-PHI", "side": "over", "point": 24.5, "price": -110},
    ])


def test_market_board_latest_pre_kickoff_and_greying():
    b = A.market_board("G1", "fanatics", _lines(), _props(), "PHI", "DAL")
    gl = b[b["group"] == "Game lines"]
    assert len(gl) == 3
    # latest pre-kickoff snapshot only: never the post-kickoff price, never another book
    assert gl.loc[gl["market"] == "Moneyline", "price"].item() == -170
    assert b["snapshot_time"].max() < KICK
    assert list(b["order"]) == sorted(b["order"])                 # game lines first
    legs = dict(zip(b["label"], b["leg"]))
    assert legs["PHI ML"] == Leg("moneyline", "PHI")
    assert legs["DAL +3.5"] == Leg("spread", "DAL", 3.5)
    assert legs["Over 44.5"] == Leg("total", "over", 44.5)
    p = b[b["group"] != "Game lines"].set_index("label")
    assert p.loc["Jalen Hurts passing yards over 224.5", "priceable"]
    alt = p.loc["A.J. Brown receiving yards over 99.5"]
    assert alt["priceable"] and alt["alternate"]
    assert not p.loc["Eagles D/ST anytime td yes", "priceable"]
    assert "not a player" in p.loc["Eagles D/ST anytime td yes", "reason"]
    assert "not matched" in p.loc["Hollywood Brown anytime td yes", "reason"]
    longest = b[b["market"].str.contains("longest")]
    assert len(longest) == 1 and not longest["priceable"].item()
    assert longest["leg"].item() is None


def test_market_board_partial_pull_keeps_other_markets():
    """A later pull of one market updates that market and leaves the rest visible."""
    p = _props()
    late = p[p["market_key"] == "player_pass_yds"].assign(
        snapshot_ts=KICK - pd.Timedelta(minutes=2), point=230.5, price=-110)
    b = A.market_board("G1", "fanatics", _lines(), pd.concat([p, late]), "PHI", "DAL")
    pyd = b[b["market"] == "passing yards"]
    assert len(pyd) == 1 and pyd["point"].item() == 230.5          # newest price for that market
    assert (b["market"] == "receiving yards").any()                # other markets still shown
    assert b["snapshot_time"].nunique() >= 2


def test_market_board_all_books_best_price():
    b = A.market_board_all("G1", _lines(), _props(), "PHI", "DAL")
    ml = b[b["market"] == "Moneyline"]
    assert len(ml) == 1 and ml["price"].item() == -160 and ml["book"].item() == "draftkings"
    assert ml["n_books"].item() == 2 and "best of 2" in ml["label"].item()
    assert (b["leg"].notna() == b["priceable"]).all()
    assert b["snapshot_time"].max() < KICK                          # still never post-kickoff
    plain = A.market_board_all("G1", _lines(), _props(), "PHI", "DAL", show_book=False)
    assert plain["price"].tolist() == b["price"].tolist()          # same pooled prices ...
    assert not plain["label"].str.contains("draftkings|fanatics|best of").any()   # ... as one book


def test_market_board_as_of_and_empty():
    b = A.market_board("G1", "fanatics", _lines(), _props(), "PHI", "DAL",
                       as_of=KICK - pd.Timedelta(hours=2))
    assert b.loc[b["market"] == "Moneyline", "price"].item() == -150
    assert len(A.market_board("G1", "nobook", _lines(), _props(), "PHI", "DAL")) == 0


def test_alt_cost_plan():
    from nflsim.odds_feed import ALT_PROP_MARKETS, market_from_key
    assert len(ALT_PROP_MARKETS) == 8 and "anytime_td" not in ALT_PROP_MARKETS
    assert A.alt_cost_per_game() == 8
    assert market_from_key("player_reception_yds_alternate") == "receiving_yards"
    assert market_from_key("player_reception_longest") is None


def test_qb_receiver_pairs():
    teams = {0: SimpleNamespace(team="PHI", ids=["QB-PHI", "WR-PHI", "TE-PHI", "RB-PHI"],
                                position=["QB", "WR", "TE", "RB"]),
             1: SimpleNamespace(team="DAL", ids=["QB-DAL", "WR-DAL"], position=["QB", "WR"])}
    q = Leg("passing_yards", "over", 224.5, "QB-PHI")
    w = Leg("receiving_yards", "over", 60.5, "WR-PHI")
    t = Leg("anytime_td", "yes", None, "TE-PHI")
    rb = Leg("rushing_yards", "over", 50.5, "RB-PHI")
    other = Leg("receptions", "over", 4.5, "WR-DAL")
    assert A.qb_receiver_pairs([q, w], teams) == [(q, w)]
    assert len(A.qb_receiver_pairs([q, w, t], teams)) == 2
    assert A.qb_receiver_pairs([q, rb, other, Leg("moneyline", "PHI")], teams) == []


def test_grade_leg_actual():
    g = ("PHI", "DAL", 24, 20)
    assert A.grade_leg_actual(Leg("moneyline", "PHI"), *g, None, True) == WIN
    assert A.grade_leg_actual(Leg("spread", "DAL", 3.5), *g, None, True) == LOSS
    assert A.grade_leg_actual(Leg("spread", "DAL", 4.0), *g, None, True) == PUSH
    assert A.grade_leg_actual(Leg("total", "under", 44.5), *g, None, True) == WIN
    assert A.grade_leg_actual(Leg("total", "over", 44.0), *g, None, True) == PUSH
    s = {"passing_yards": 230, "receiving_tds": 0, "rushing_tds": 0, "special_teams_tds": 1}
    assert A.grade_leg_actual(Leg("passing_yards", "over", 224.5, "x"), *g, s, True) == WIN
    assert A.grade_leg_actual(Leg("passing_yards", "under", 224.5, "x"), *g, s, True) == LOSS
    assert A.grade_leg_actual(Leg("passing_yards", "over", 230, "x"), *g, s, True) == PUSH
    assert A.grade_leg_actual(Leg("anytime_td", "yes", None, "x"), *g, s, True) == WIN   # return TD counts
    assert A.grade_leg_actual(Leg("receptions", "over", 2.5, "x"), *g, s, False) == VOID


def test_parlay_log_roundtrip(tmp_path):
    p = tmp_path / "log.jsonl"
    legs = [Leg("moneyline", "PHI"), Leg("passing_yards", "over", 224.5, "QB-PHI", "Hurts o224.5")]
    A.log_parlay({"game_id": "G1", "legs": [A.leg_to_dict(l) for l in legs], "parlay_odds": 300,
                  "result": None}, p)
    e = A.load_log(p)
    assert len(e) == 1 and [A.leg_from_dict(d) for d in e[0]["legs"]] == legs


def test_real_line_report_math():
    from nflsim.backtest import real_line_report
    # Two games. Over at +100 with model 0.6 (EV +0.2) wins in G1 and loses in G2;
    # a -200 favorite with model 0.6 (EV -0.1) is never bet. Best price across books.
    rows = []
    for gid, res in (("G1", "win"), ("G2", "loss")):
        for book, price in (("fanatics", -110), ("draftkings", 100)):
            rows.append({"game_id": gid, "book": book, "player_id": "p", "player_raw": "P", "market": "receptions",
                         "side": "over", "point": 4.5, "price": price, "fair_prob": 0.5, "snapshot": KICK,
                         "source": "historical", "p_win": 0.6, "p_push": 0.0, "p_active": 1.0,
                         "actual": 5.0, "result": res})
        rows.append({"game_id": gid, "book": "fanatics", "player_id": "q", "player_raw": "Q",
                     "market": "receptions", "side": "over", "point": 2.5, "price": -200, "fair_prob": 0.64,
                     "snapshot": KICK, "source": "historical", "p_win": 0.6, "p_push": 0.0, "p_active": 1.0,
                     "actual": 3.0, "result": "win"})
    r = real_line_report(pd.DataFrame(rows))
    best = r["roi"]["best_price_all_books|ev>=0"]
    assert best["n_bets"] == 2 and best["units_profit"] == pytest.approx(0.0)   # +1 then -1 at +100
    fan = r["roi"]["fanatics|ev>=0"]
    assert fan["n_bets"] == 2 and fan["units_profit"] == pytest.approx(100 / 110 - 1)
    assert r["calibration_two_sided"]["n"] == 6


def test_prop_report_scores():
    from nflsim.backtest import prop_report
    props = pd.DataFrame({"game_id": ["a", "b", "c", "d"], "season": 2024, "week": 1, "team": "X",
                          "player_id": "p", "role": "WR1", "market": "receptions", "line_type": "fixed",
                          "line": 4.5, "p_over": [0.8, 0.2, 0.5, 0.5], "sim_mean": 4.0, "p_active": 0.9,
                          "played": [True, True, True, False], "actual": [6, 2, 5, None],
                          "y": [1.0, 0.0, 1.0, None]})
    sgp = pd.DataFrame({"game_id": ["a", "b"], "season": 2024, "week": 1, "team": "X", "template": "QB+WR1",
                        "variant": "median", "legs": "", "n_legs": 2, "n_valid_sims": 1000,
                        "p_joint": [0.3, 0.3], "p_indep": [0.25, 0.25], "p_legs": [[.5, .5], [.5, .5]],
                        "y": [1.0, 0.0]})
    r = prop_report(props, sgp)
    assert r["props_overall"]["n"] == 3                 # the void prop is dropped
    assert r["props_overall"]["brier"] == pytest.approx((0.04 + 0.04 + 0.25) / 3)
    assert r["props_void_rate"] == pytest.approx(0.25)
    t = r["sgp_by_template"]["QB+WR1|median"]
    assert t["n"] == 2 and t["actual_rate"] == 0.5
    assert t["brier_joint"] == pytest.approx(((0.3 - 1) ** 2 + 0.3 ** 2) / 2)


# --------------------------------------------------------------------------- #
# Parlay builder: categories, main lines, conflicts, Popular
# --------------------------------------------------------------------------- #
def test_category_mapping_and_unknown_keys(caplog):
    assert A.category_for_key("player_pass_yds") == "Passing"
    assert A.category_for_key("player_reception_yds_alternate") == "Receiving"
    assert A.category_for_key("alternate_spreads") == "Game Lines"
    assert A.category_for_key("player_sacks") == "Defense / Special Teams"
    assert A.category_for_key("player_kicking_points") == "Defense / Special Teams"
    assert A.category_for_key("totals_h1") == "Halves / Quarters"
    assert A.category_for_key("player_rush_reception_yds") == "Combos"
    with caplog.at_level("WARNING"):
        assert A.category_for_key("player_mystery_market") == A.OTHER
    assert "player_mystery_market" in A.unknown_market_keys()
    assert "player_mystery_market" in caplog.text
    # every key the feed pulls has a real category (none fall into Other)
    from nflsim.odds_feed import ALT_PROP_MARKETS, PROP_MARKETS
    for k in list(PROP_MARKETS.values()) + list(ALT_PROP_MARKETS.values()) + ["h2h", "spreads", "totals"]:
        assert A.category_for_key(k) in A.CATEGORIES
    assert A.POPULAR not in A.CATEGORIES                 # Popular is a view, not a category


def _gl_board():
    rows = []
    for team, pt, pr in (("SEA", -7, -110), ("DAL", 7, -110), ("SEA", -6.5, -125), ("DAL", 6.5, 105)):
        rows.append({"group": "Game lines", "market_key": "spreads", "market": "Spread", "side": team,
                     "point": pt, "price": pr, "player_id": None, "leg": Leg("spread", team, pt),
                     "label": f"{team} {pt:+g}", "priceable": True})
    for side, pt, pr in (("Over", 51, -110), ("Under", 51, -110), ("Over", 51.5, -102), ("Under", 51.5, -120)):
        rows.append({"group": "Game lines", "market_key": "totals", "market": "Total", "side": side,
                     "point": pt, "price": pr, "player_id": None, "leg": Leg("total", side.lower(), pt),
                     "label": f"{side} {pt}", "priceable": True})
    for team, pr in (("SEA", -295), ("DAL", 265)):
        rows.append({"group": "Game lines", "market_key": "h2h", "market": "Moneyline", "side": team,
                     "point": np.nan, "price": pr, "player_id": None, "leg": Leg("moneyline", team),
                     "label": f"{team} ML", "priceable": True})
    for pid, nm, pt, po, pu in (("WR1", "CeeDee Lamb", 74.5, -115, -115), ("WR1", "CeeDee Lamb", 89.5, 160, -210),
                                ("WR2", "Cooper Kupp", 55.5, -110, -120)):
        for side, pr in (("over", po), ("under", pu)):
            rows.append({"group": nm, "market_key": "player_reception_yds", "market": "receiving yards",
                         "side": side, "point": pt, "price": pr, "player_id": pid,
                         "leg": Leg("receiving_yards", side, pt, pid), "label": f"{nm} {side} {pt}",
                         "priceable": True})
    rows.append({"group": "Dallas Cowboys Defense", "market_key": "player_anytime_td", "market": "anytime td",
                 "side": "yes", "point": np.nan, "price": 1500, "player_id": None, "leg": None,
                 "label": "Dallas Cowboys Defense anytime td yes", "priceable": False})
    return pd.DataFrame(rows)


def test_main_lines_closest_to_even_and_grid_has_six():
    b = A.prepare_board(_gl_board(), {"WR1": "DAL", "WR2": "SEA"}, {"WR1": "WR", "WR2": "WR"})
    main_gl = b[(b["category"] == "Game Lines") & b["main"]]
    assert len(main_gl) == 6                                    # 2 spread + 2 total + 2 ML
    assert set(main_gl.loc[main_gl["market_key"] == "spreads", "point"]) == {-7, 7}
    assert set(main_gl.loc[main_gl["market_key"] == "totals", "point"]) == {51}
    lamb = b[b["player"] == "CeeDee Lamb"]
    assert set(lamb.loc[lamb["main"], "point"]) == {74.5}
    assert b.loc[b["market_key"] == "h2h", "team"].tolist() == ["SEA", "DAL"]
    d = b[b["group"] == "Dallas Cowboys Defense"].iloc[0]
    assert d["position"] == "DEF" and d["category"] == "TD Scorers" and not d["priceable"]
    # every row in exactly one category, none dropped
    assert b["category"].notna().all() and len(b) == len(_gl_board())


def test_leg_conflicts():
    assert A.legs_conflict(Leg("spread", "SEA", -7), Leg("spread", "DAL", 7))
    assert A.legs_conflict(Leg("moneyline", "SEA"), Leg("moneyline", "DAL"))
    assert A.legs_conflict(Leg("receiving_yards", "over", 74.5, "WR1"),
                           Leg("receiving_yards", "under", 74.5, "WR1"))
    assert not A.legs_conflict(Leg("total", "over", 51), Leg("total", "over", 51.5))      # same side stacks
    assert not A.legs_conflict(Leg("receiving_yards", "over", 74.5, "WR1"),
                               Leg("receiving_yards", "under", 55.5, "WR2"))            # other player
    assert not A.legs_conflict(Leg("spread", "SEA", -7), Leg("moneyline", "DAL"))


def test_popular_rids():
    b = A.prepare_board(_gl_board(), {"WR1": "DAL", "WR2": "SEA"}, {"WR1": "WR", "WR2": "WR"})
    ids = A.popular_rids(b, {})
    pop = b[b["rid"].isin(ids)]
    assert len(pop[pop["category"] == "Game Lines"]) == 6
    assert set(pop.loc[pop["market_key"] == "player_reception_yds", "point"]) == {74.5, 55.5}


def test_injury_report_status_levels():
    def inj(rows):
        return pd.DataFrame(rows, columns=["season", "week", "team", "report_status"])
    wk12 = [(2026, 12, "DAL", "Out"), (2026, 12, "SEA", "Questionable")]
    s = A.injury_report_status(2026, 13, ("DAL", "SEA"), inj(wk12))
    assert s["level"] == "none" and s["latest_week"] == 12              # week 13 not loaded yet
    practice = wk12 + [(2026, 13, "DAL", None), (2026, 13, "SEA", None)]
    assert A.injury_report_status(2026, 13, ("DAL", "SEA"), inj(practice))["level"] == "partial"
    one = practice + [(2026, 13, "DAL", "Questionable")]
    p = A.injury_report_status(2026, 13, ("DAL", "SEA"), inj(one))
    assert p["level"] == "partial" and p["teams"]["SEA"]["statuses"] == 0
    both = one + [(2026, 13, "SEA", "Out")]
    assert A.injury_report_status(2026, 13, ("DAL", "SEA"), inj(both))["level"] == "final"
    # stale: injury file newer than the built model inputs
    assert A.injury_report_status(2026, 13, ("DAL", "SEA"), inj(both), raw_mtime=200.0,
                                  features_mtime=100.0)["stale"]
    assert not A.injury_report_status(2026, 13, ("DAL", "SEA"), inj(both), raw_mtime=100.0,
                                      features_mtime=200.0)["stale"]


def test_snapshot_time_all_null_column_is_utc():
    """A snapshot_ts column with no backfilled rows loads tz-naive; it must still
    compare with UTC kickoff times (this broke tails and the prop backtest)."""
    from nflsim.odds_feed import snapshot_time
    df = pd.DataFrame({"snapshot_ts": pd.Series([pd.NaT, pd.NaT], dtype="datetime64[ms]"),
                       "pulled_at": [KICK - pd.Timedelta(hours=2), KICK + pd.Timedelta(hours=1)],
                       "commence_time": [KICK, KICK]})
    t = snapshot_time(df)
    assert str(t.dt.tz) == "UTC"
    assert (t < df["commence_time"]).tolist() == [True, False]


def test_anchor_check_keeps_home_baseline_columns():
    """Anchored rows store the model's unanchored means separately, so the
    home-baseline columns are not overwritten."""
    from nflsim.backtest import anchor_check
    pr = pd.DataFrame({"game_id": ["a", "b"], "anchored": [True, True],
                       "sim_margin": [3.0, -1.0], "sim_total": [45.0, 41.0],
                       "anchor_margin": [3.0, -1.0], "anchor_total": [45.0, 41.0],
                       "unanchored_margin": [1.0, 0.0], "unanchored_total": [47.0, 43.0],
                       "base_margin": [2.0, 2.0], "base_total": [44.0, 44.0],
                       "iterations": [3, 4], "d_home": [0.1, -0.1], "d_away": [0.0, 0.1]})
    r = anchor_check(pr)
    assert r["n_outside_tolerance"] == 0
    assert r["market_minus_model_total_mean"] == pytest.approx(-2.0)      # vs unanchored, not baseline
    assert r["market_minus_model_margin_mean_abs"] == pytest.approx(1.5)


def test_takes_plain_language():
    # spreads as home handicaps: model SEA by 6.6 (-6.6) vs book SEA -6.5 -> agrees
    assert A.spread_take(-6.6, -6.5, "SEA", "DAL")["level"] == "none"
    t = A.spread_take(-9.5, -6.5, "SEA", "DAL")                 # model likes SEA by 3 more
    assert t["level"] == "strong" and t["pick"] == "SEA -6.5"
    t = A.spread_take(-5.0, -6.5, "SEA", "DAL")                 # model: SEA by less -> DAL +6.5
    assert t["level"] == "lean" and t["pick"] == "DAL +6.5"
    assert A.total_take(46.0, 44.5)["pick"] == "Over 44.5"
    assert A.total_take(41.0, 44.5)["level"] == "strong"
    assert A.spread_take(-3.0, None, "SEA", "DAL")["level"] == "na"
    m = A.ml_take(0.80, -200, 170, "SEA", "DAL")                # book no-vig ~0.65
    assert m["level"] == "strong" and m["pick"] == "SEA ML"


def test_team_identity_and_record():
    assert A.team_name("KC") == "Kansas City Chiefs"
    a, h = A.matchup_colors("DAL", "NYG")                      # two blues are kept apart
    assert a != h
    for t in A.TEAMS:
        assert A._lum(A.team_colors(t)[1]) >= 0.06            # every accent readable on dark
    g = pd.DataFrame({"season": [2026] * 3, "gameday": ["2026-09-10", "2026-09-17", "2026-12-01"],
                      "home_team": ["KC", "LV", "KC"], "away_team": ["BAL", "KC", "DEN"],
                      "label_home_score": [27, 10, None], "label_away_score": [20, 24, None]})
    assert A.team_record(g, "KC", 2026, "2026-12-01") == "2-0"
    k = A.kickoff_utc("2026-12-03", "20:15")
    assert str(k) == "2026-12-04 01:15:00+00:00"
    assert A.countdown(k, k - pd.Timedelta(hours=26)) == "Kickoff in 1d 2h"
    assert A.countdown(k, k + pd.Timedelta(minutes=1)) == "Kicked off"


def test_anytime_td_low_reliability():
    d = pd.DataFrame({"market": ["anytime td", "receiving yards", "Moneyline"], "edge": [0.06, 0.02, 0.05],
                      "player_id": ["w1", "w1", None]})
    assert list(A.gap_card_rows(d, {"w1": "WR1"})["market"]) == ["receiving yards", "Moneyline"]


def test_gap_cards_starters_only():
    from types import SimpleNamespace as N
    tp = N(team="KC", qb_id="q1", ids=["q1", "q2", "r1", "r2", "w1", "w2", "w3", "t1", "t2", "u"],
           position=["QB", "QB", "RB", "RB", "WR", "WR", "WR", "TE", "TE", "WR"], rank=[1, 2, 1, 2, 1, 2, 3, 1, 2, 9])
    ps = A.starter_slots({"home": tp})
    assert ps == {"q1": "QB1", "r1": "RB1", "w1": "WR1", "w2": "WR2", "t1": "TE1"}
    d = pd.DataFrame({"market": ["spread", "receiving yards", "receiving yards", "rushing yards", "receptions"],
                      "player_id": [None, "w2", "w3", "r2", "t1"]})
    assert list(A.gap_card_rows(d, ps)["player_id"].fillna("-")) == ["-", "w2", "t1"]
    assert list(A.gap_card_rows(d, None)["market"]) == ["spread"]       # old summary: game lines only
    assert A.reliability_note("anytime td").startswith("low reliability: model overrates backups")
    assert A.reliability_note("Moneyline") == ""
