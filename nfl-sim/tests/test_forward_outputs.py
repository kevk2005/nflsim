"""Forward test outputs: adding the percentile file must not change the week games/props files."""
import hashlib

import polars as pl

from nflsim.pbp_engine import forward as Fw

# SHA-256 (LF line endings) of the week files as committed before the market pulls (fe1e070)
COMMITTED = {"week13_games.csv": "383f3b4a1797489f", "week13_props.csv": "05cbdf223fbd6a9b"}


def _sha(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]


def test_committed_week_files_unchanged():
    for f, h in COMMITTED.items():
        p = Fw.OUT / "2026" / f
        if p.exists():
            assert _sha(p) == h, f"{f} changed after it was committed"


def _frames():
    gm = pl.DataFrame({"game_id": ["g1", "g2"], "season": [2026, 2026], "week": [14, 14], "anc_margin": [1.25, -3.5]})
    props = pl.DataFrame({"game_id": ["g1", "g2"], "team": ["A", "B"], "slot": ["QB1", "WR1"], "stat": ["pass_yds", "rec"],
                          "mean": [230.12345, 4.5], "median": [228.0, 4.0], "p10": [150.0, 1.0], "p90": [310.0, 8.0]})
    pct = props.select("game_id", "team", "slot", "stat").with_columns(
        **{c: pl.lit(float(i)) for i, c in enumerate(Fw.PCTL_COLS)})
    return gm, props, pct


def test_percentile_file_leaves_week_files_byte_identical(tmp_path, monkeypatch):
    stamp = {"engine": "t", "frozen": True, "commit": "abc", "predicted_on": "2026-12-08", "sims": 10}
    out = {}
    for with_pct in (False, True):
        d = tmp_path / str(with_pct)
        monkeypatch.setattr(Fw, "OUT", d)
        gm, props, pct = _frames()
        Fw.save(gm, props, 2026, 14, stamp)
        if with_pct:
            fq = Fw.save_pctl(pct, 2026, 14, stamp)
            assert pl.read_csv(fq).columns[4:103] == Fw.PCTL_COLS
        out[with_pct] = [(d / "2026" / f).read_bytes() for f in ("week14_games.csv", "week14_props.csv")]
    assert out[False] == out[True]
    assert not (tmp_path / "False" / "2026" / "week14_prop_pctl.csv").exists()


def test_percentile_file_never_overwrites_saved_games(tmp_path, monkeypatch):
    monkeypatch.setattr(Fw, "OUT", tmp_path)
    stamp = {"engine": "t", "frozen": True, "commit": "abc", "predicted_on": "2026-12-08", "sims": 10}
    _, _, pct = _frames()
    Fw.save_pctl(pct, 2026, 14, stamp)
    first = (tmp_path / "2026" / "week14_prop_pctl.csv").read_bytes()
    Fw.save_pctl(pct.with_columns(p50=pl.lit(999.0)), 2026, 14, stamp)
    assert (tmp_path / "2026" / "week14_prop_pctl.csv").read_bytes() == first
