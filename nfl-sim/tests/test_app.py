"""Streamlit app on saved results (no simulation, no API call on page load).

The fixture runs the server job (nflsim.site_precompute, 2,000 sims for speed) into a temp folder for
PHI @ ARI 2026 week 13 (saved odds: moneyline + anytime TD) and, when the saved odds collection has it,
PIT @ JAX week 14. The app is then run with simulate_game, the bootstrap and the Odds API transport
patched to fail: any live simulation or API call would raise."""
from pathlib import Path

import pytest

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
W13, W14 = "2026_13_PHI_ARI", "2026_14_PIT_JAX"


def _boom(*a, **k):
    raise AssertionError("the site must not simulate or call The Odds API")


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    from nflsim.ingest import PROCESSED
    from nflsim import site_precompute as J
    if not (PROCESSED / "prop_snapshots.parquet").exists() or not (PROCESSED / "drive_plays.parquet").exists():
        pytest.skip("needs saved odds snapshots and player tables")
    out = tmp_path_factory.mktemp("site_results")
    base = ["--no-guard", "--n-sims", "2000", "--out", str(out)]
    J.main(base + ["--games", W13, "--now", "2026-12-06T12:00Z"])
    if (J.ODDS_DIR / "2026" / "market_lines.parquet").exists():
        J.main(base + ["--games", W14, "--now", "2026-12-09T00:00Z"])
    return out


@pytest.fixture(scope="module")
def guard(results):
    mp = pytest.MonkeyPatch()
    from nflsim import odds_feed, parlay, pipeline
    from nflsim import site_results as SR
    mp.setattr(SR, "RESULTS", results)
    mp.setattr(pipeline, "simulate_game", _boom)
    mp.setattr(pipeline, "load_context", _boom)
    mp.setattr(parlay, "bootstrap_model_uncertainty", _boom)
    mp.setattr(odds_feed, "_real_transport", _boom)
    yield
    mp.undo()


TAB_PROPS, TAB_PARLAY = "📋  Props", "🎯  Parlay Builder"


def _app(game_id=None, mode=None, tab=TAB_PARLAY):
    from streamlit.testing.v1 import AppTest
    t = AppTest.from_file(APP, default_timeout=300)
    if game_id:
        t.session_state["game_id"] = game_id
    t.session_state["main_tab"] = tab                 # only the open tab is rendered
    t.run()
    if mode:
        next(s for s in t.sidebar.selectbox if s.label == "Mode").set_value(mode).run()
    return t


@pytest.fixture(scope="module")
def at(guard):
    return _app()


@pytest.fixture(scope="module")
def at_props(guard):
    return _app(tab=TAB_PROPS)


def _price_buttons(at, cat=None):
    """Price-cell buttons on the builder (key pb_<view>|<row id>)."""
    return [b for b in at.button if str(b.key or "").startswith("pb_")
            and "|" in str(b.key) and not str(b.key).startswith(("pb_rm|", "pb_cat|"))
            and (cat is None or str(b.key).startswith(f"pb_{cat}|"))]


def _slip(at):
    k = f"slip|{at.session_state['pb_game']}"
    return at.session_state[k] if k in at.session_state else []


def test_no_sim_controls_no_live_work(at):
    assert not at.exception, at.exception
    assert not at.sidebar.select_slider and not at.sidebar.number_input        # no sim count, no seed
    assert not any("Bootstrap" in s.label for s in at.slider)
    assert not any(t.label == "QB early exits" for t in at.toggle)
    labels = " ".join(str(b.label) for b in at.button)
    assert "Reload odds" not in labels and "Refresh" not in labels and "Build report" not in labels
    assert "🕒 Updated" in " ".join(m.value for m in at.markdown)


def test_only_open_tab_renders(at, at_props):
    assert _price_buttons(at) and not _price_buttons(at_props)
    assert not any("book" in getattr(df.value, "columns", []) for df in at.dataframe)


def test_props_show_each_book_and_median_book_pct(at_props):
    at = at_props
    tabs = [df.value for df in at.dataframe if "book" in getattr(df.value, "columns", [])]
    assert tabs, "no Every market table"
    tab = tabs[0]
    for c in ("draftkings", "fanduel", "betmgm"):
        assert c in tab.columns
    assert "best of" not in " ".join(tab["label"])
    off = tab[tab["book"] != "not offered"]
    assert off["book"].str.rstrip("*").str.rstrip("%").astype(float).between(0, 100).all()


def test_prices_parlay_from_saved_sims(at):
    pop = _price_buttons(at, "Popular")
    assert pop, "no priceable legs on the board"
    pop[0].click().run()
    assert not at.exception, at.exception
    assert len(_slip(at)) == 1
    metrics = {m.label: m.value for m in at.metric}
    assert "Sim hit %" in metrics and "Fair odds" in metrics
    assert 0 <= float(metrics["Sim hit %"].rstrip("%")) <= 100
    at.button(key="pb_clear").click().run()


def test_game_lines_grid_and_conflict_swap(at):
    sp = [b for b in _price_buttons(at, "Popular") if b.key.split("|", 1)[1].startswith("Leg(market='spread'")]
    if len(sp) < 2:
        pytest.skip("no two-sided main spread")
    assert len(sp) == 2                                            # grid: the books' most common line only
    sp[0].click().run()
    other = next(b for b in _price_buttons(at, "Popular") if b.key == sp[1].key)
    other.click().run()
    slip = _slip(at)
    assert sp[1].key.split("|", 1)[1] in slip and sp[0].key.split("|", 1)[1] not in slip   # swapped
    assert not at.exception, at.exception


def test_greyed_out_cannot_be_priced(at):
    for b in _price_buttons(at):
        if b.disabled:
            assert b.key.split("|", 1)[1] not in _slip(at)


def test_tail_scanner_tab(guard):
    from nflsim import tails as TL
    at = _app(tab="🔬  Research")
    assert not at.exception, at.exception
    assert any("Research" in str(t.label) for t in at.tabs)
    banners = [e.value for e in list(at.error) + list(at.success) + list(at.warning)]
    if TL.load_report() is not None:
        assert any("Backtest keep test" in b for b in banners)


@pytest.mark.parametrize("mode", ["independent", "market_anchored", "play_by_play_v2.2"])
def test_atd_not_in_gap_cards_and_flagged(guard, mode):
    from nflsim import site_v22 as V
    if mode == "play_by_play_v2.2" and V.game(W13) is None:
        pytest.skip("needs the stored v2.2 week-13 files")
    t = _app(W13, None if mode == "independent" else mode, tab=TAB_PROPS)
    assert not t.exception, t.exception
    html = " ".join(m.value for m in t.markdown)
    cards = html.split("<div class='edge-mkt'>")[1:]
    assert not any(c.startswith("anytime td") for c in cards), "anytime TD in the gap cards"
    tables = [df.value for df in t.dataframe if "note" in getattr(df.value, "columns", [])]
    assert tables, "Every market table without the reliability column"
    tab = tables[0]
    atd = tab[tab["market"] == "anytime td"]
    assert len(atd) and atd["note"].str.startswith("low reliability").all()
    assert (tab.loc[tab["market"] != "anytime td", "note"] == "").all()
