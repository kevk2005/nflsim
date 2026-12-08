"""Site, every Mode: anytime TD never in the 'Biggest gaps' cards, flagged low reliability in 'Every market'.
Needs the saved odds snapshots (PHI @ ARI 2026 week 13 has ML + anytime TD) and, for the v2.2 Mode,
the stored v2.2 week-13 forward files; skipped when they are missing."""
from pathlib import Path

import pytest

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
GID = "2026_13_PHI_ARI"


def _run(mode):
    from streamlit.testing.v1 import AppTest
    t = AppTest.from_file(APP, default_timeout=900)
    t.session_state["game_id"] = GID
    t.run()
    if mode != "independent":
        sb = next(s for s in t.sidebar.selectbox if s.label == "Mode")
        sb.set_value(mode).run()
    for s in t.sidebar.select_slider:              # fewest sims, for speed
        s.set_value(s.options[0]).run()
        break
    return t


@pytest.mark.parametrize("mode", ["independent", "market_anchored", "play_by_play_v2.2"])
def test_atd_not_in_gap_cards_and_flagged(mode):
    from nflsim.ingest import PROCESSED
    from nflsim import site_v22 as V
    if not (PROCESSED / "prop_snapshots.parquet").exists():
        pytest.skip("needs saved odds snapshots")
    if mode == "play_by_play_v2.2" and V.game(GID) is None:
        pytest.skip("needs the stored v2.2 week-13 files")
    t = _run(mode)
    assert not t.exception, t.exception
    assert t.session_state["game_id"] == GID
    html = " ".join(m.value for m in t.markdown)
    cards = [p for p in html.split("<div class='edge-mkt'>")[1:]]
    assert cards, "no gap cards rendered"
    assert not any(c.startswith("anytime td") for c in cards), "anytime TD in the gap cards"
    tables = [df.value for df in t.dataframe if "note" in getattr(df.value, "columns", [])]
    assert tables, "Every market table without the reliability column"
    tab = tables[0]
    atd = tab[tab["market"] == "anytime td"]
    assert len(atd) and atd["note"].str.startswith("low reliability").all()
    assert (tab.loc[tab["market"] != "anytime td", "note"] == "").all()
