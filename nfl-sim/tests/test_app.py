"""Streamlit app smoke test on the saved data (no API calls): it loads, shows a
game's markets (all books pooled as one) in the sportsbook-style builder, prices
a QB + receiver parlay from the Popular tab (default game), swaps conflicting spread legs, and
greyed-out offerings cannot be selected.
(The QB + own WR/TE warning logic is unit-tested in test_app_support.py.)"""
from pathlib import Path

import pytest

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.fixture(scope="module")
def at():
    from nflsim.ingest import PROCESSED
    if not (PROCESSED / "prop_snapshots.parquet").exists() or \
            not (PROCESSED / "drive_plays.parquet").exists():
        pytest.skip("needs saved odds snapshots and player tables")
    from streamlit.testing.v1 import AppTest
    t = AppTest.from_file(APP, default_timeout=600)
    t.run()
    return t


def _price_buttons(at, cat=None):
    """Price-cell buttons on the builder (key pb_<view>|<row id>)."""
    return [b for b in at.button if str(b.key or "").startswith("pb_")
            and "|" in str(b.key) and not str(b.key).startswith(("pb_rm|", "pb_cat|"))
            and (cat is None or str(b.key).startswith(f"pb_{cat}|"))]


def _slip(at):
    k = f"slip|{at.session_state['pb_game']}"
    return at.session_state[k] if k in at.session_state else []


def test_app_loads_and_prices_qb_wr_parlay(at):
    assert not at.exception, at.exception
    # default game (newest with a saved snapshot)
    at.sidebar.slider[0].set_value(0)                            # no bootstrap, for speed
    at.sidebar.select_slider[0].set_value(2000)
    at.run()
    assert not at.exception, at.exception
    assert not any(sb.label == "Book" for sb in at.sidebar.selectbox)   # no book picker: books pooled
    # Popular tab (default): game-line grid + QB passing yards + top receivers' receiving yards
    pop = _price_buttons(at, "Popular")
    assert pop, "no priceable legs on the board"
    qb = next((b for b in pop if "passing_yards" in b.key and "'over'" in b.key), None)
    if qb is None:
        pytest.skip("default game has no QB passing-yards prop")
    qb.click().run()
    rec = next((b for b in _price_buttons(at, "Popular")
                if "receiving_yards" in b.key and "'over'" in b.key), None)
    if rec is not None:
        rec.click().run()
    assert not at.exception, at.exception
    assert len(_slip(at)) == (2 if rec is not None else 1)
    metrics = {m.label: m.value for m in at.metric}               # slip prices on every change
    assert "Sim hit %" in metrics and "If independent" in metrics and "Fair odds" in metrics
    assert 0 <= float(metrics["Sim hit %"].rstrip("%")) <= 100


def test_game_lines_grid_and_conflict_swap(at):
    sp = [b for b in _price_buttons(at, "Popular") if b.key.split("|", 1)[1].startswith("Leg(market='spread'")]
    if len(sp) < 2:
        pytest.skip("no two-sided main spread")
    assert len(sp) == 2                                            # grid: main line only
    gl = [b for b in _price_buttons(at, "Popular") if "Leg(market='" in b.key
          and b.key.split("market='")[1].split("'")[0] in ("spread", "total", "moneyline")]
    assert len(gl) == 6                                            # 6 buttons, not 10 checkbox rows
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


def test_tail_scanner_tab(at):
    from nflsim import gamereport as GR
    from nflsim import tails as TL
    assert not at.exception, at.exception
    assert any("Research" in str(t.label) for t in at.tabs)
    assert any("Game Report" in str(t.label) for t in at.tabs)
    banners = [e.value for e in list(at.error) + list(at.success) + list(at.warning)]
    if TL.load_report() is not None:
        assert any("Backtest keep test" in b for b in banners)
    else:
        assert any("No game-report backtest" in b for b in banners)
    if GR.saved_reports():                    # game report rendered: team section + players table
        md = " ".join(m.value for m in at.markdown)
        assert "#### Win probabilities" in md and "#### Players" in md


def test_injury_report_warning(at):
    """An upcoming game without a loaded injury report says so (never silently healthy)."""
    from nflsim import app_support as A
    from nflsim.features import read_processed
    g = read_processed("games").set_index("game_id").loc[at.session_state["pb_game"]]
    if pd_notna(g["label_home_score"]):
        pytest.skip("default game already played")
    s = A.injury_report_status(int(g["season"]), int(g["week"]), (g["away_team"], g["home_team"]))
    texts = " ".join(str(w.value) for w in list(at.warning) + list(at.info))
    if s["level"] == "none":
        assert "Injury report not loaded" in texts
    elif s["level"] == "partial":
        assert "Injury report partly loaded" in texts
    assert any("Refresh injuries" in str(b.label) for b in at.sidebar.button)


def pd_notna(x):
    import pandas as pd
    return pd.notna(x)
