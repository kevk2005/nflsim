"""forward_grade on a synthetic week: grading, line moves toward the sim, calibration, no betting columns."""
import numpy as np
import pandas as pd

from nflsim import forward_grade as FG
from nflsim.pbp_engine import forward as Fw


def _week(tmp):
    fdir, data = tmp / "ft", tmp / "data"
    for d in (fdir, data / "raw" / "schedules", data / "raw" / "player_stats", data / "raw" / "pbp",
              data / "forward_odds" / "2026"):
        d.mkdir(parents=True, exist_ok=True)
    gid = "2026_14_DAL_PHI"
    pd.DataFrame({"game_id": [gid], "home_team": ["PHI"], "away_team": ["DAL"], "anc_wp": [0.7], "anc_margin": [6.0],
                  "anc_total": [47.0], "plays_home": [64.0], "plays_away": [62.0]}).to_csv(fdir / "week14_games.csv", index=False)
    pd.DataFrame({"game_id": [gid] * 2, "player_id": ["Q1", "W1"], "player": ["QB", "WR"], "team": ["PHI", "PHI"],
                  "slot": ["QB1", "WR1"], "stat": ["pass_yds", "rec"], "mean": [250.0, 5.0], "median": [250.0, 5.0]}
                 ).to_csv(fdir / "week14_props.csv", index=False)
    pct = pd.DataFrame({"game_id": [gid] * 2, "player_id": ["Q1", "W1"], "stat": ["pass_yds", "rec"]})
    for i, c in enumerate(Fw.PCTL_COLS):
        pct[c] = [150 + 2.0 * (i + 1), float(np.floor((i + 1) / 10))]
    pct.to_csv(fdir / "week14_prop_pctl.csv", index=False)
    pd.DataFrame({"game_id": [gid], "season": [2026], "week": [14], "home_score": [27], "away_score": [20]}
                 ).to_parquet(data / "raw" / "schedules" / "2026.parquet")
    pd.DataFrame({"game_id": [gid] * 2, "player_id": ["Q1", "W1"], "week": [14, 14], "passing_yards": [280, 0],
                  "attempts": [35, 0], "completions": [24, 0], "passing_tds": [2, 0], "passing_interceptions": [0, 0],
                  "rushing_yards": [5, 0], "carries": [3, 0], "receptions": [0, 6], "receiving_yards": [0, 70],
                  "targets": [0, 8], "rushing_tds": [0, 0], "receiving_tds": [0, 1]}
                 ).to_parquet(data / "raw" / "player_stats" / "2026.parquet")
    pd.DataFrame({"game_id": [gid] * 4, "posteam": ["PHI", "PHI", "DAL", "DAL"], "play_type": ["pass", "run", "pass", "punt"]}
                 ).to_parquet(data / "raw" / "pbp" / "2026.parquet")
    rows = []
    # pass yds: early 240.5 -> close 245.5 (toward the sim's median 250); receptions: same line 4.5, no-vig over 0.50 -> 0.55
    for pull, ln, pr in (("early", 240.5, 0.5), ("close", 245.5, 0.5)):
        rows += [dict(game_id=gid, pull=pull, player_id="Q1", stat="pass_yds", side=s_, point=ln, price=-110, book="dk",
                      fair_prob=pr if s_ == "over" else 1 - pr) for s_ in ("over", "under")]
    for pull, pr in (("early", 0.50), ("close", 0.55)):
        rows += [dict(game_id=gid, pull=pull, player_id="W1", stat="rec", side=s_, point=4.5, price=-110, book="dk",
                      fair_prob=pr if s_ == "over" else 1 - pr) for s_ in ("over", "under")]
    return fdir, data, gid, pd.DataFrame(rows)


def test_grade_week(tmp_path, monkeypatch):
    fdir, data, gid, market = _week(tmp_path)
    monkeypatch.setattr(FG, "market_props", lambda season, gids, d: market)
    assert FG.is_final(2026, 14, fdir, data) == (True, "final")
    g, p, gd = FG.grade(2026, 14, fdir, data)
    assert g["act_margin"].iloc[0] == 7 and g["act_plays_home"].iloc[0] == 2 and g["act_plays_away"].iloc[0] == 1
    assert len(p) == 4 and set(p["pull"]) == {"early", "close"}
    q = p[(p["pull"] == "close") & (p["stat"] == "pass_yds")].iloc[0]
    assert q["line"] == 245.5 and q["over"] == 1.0 and 0.5 < q["sim_p_over"] < 0.6
    mv = FG.prop_moves(p).set_index("stat")
    assert mv.loc["pass_yds", "moved_by"] == "line" and mv.loc["pass_yds", "toward_sim"] == 1.0
    assert mv.loc["rec", "moved_by"] == "probability" and mv.loc["rec", "toward_sim"] == 1.0   # sim P(over 4.5) > 0.5
    out = pd.read_csv(gd / "week14_props.csv")
    assert not {"bet", "roi_units", "best_over", "best_under"} & set(out.columns)
    txt = FG.discord_summary(14, g, p)
    assert "Week 14 graded: 1 games" in txt and "moved toward the sim: 100.0% of 2 moves" in txt
    assert "bet" not in txt.lower() and "roi" not in txt.lower()


def test_not_final(tmp_path):
    fdir, data, gid, _ = _week(tmp_path)
    pd.DataFrame({"game_id": [gid], "season": [2026], "week": [14], "home_score": [None], "away_score": [None]}
                 ).to_parquet(data / "raw" / "schedules" / "2026.parquet")
    ok, why = FG.is_final(2026, 14, fdir, data)
    assert not ok and gid in why


def test_own_lines_keeps_the_games_own_snapshot():
    import pandas as pd
    from nflsim.forward_grade import own_lines
    ko = "2026-12-06T18:00:00Z"
    def row(t, pt, pull="close", gid="G"):
        return {"game_id": gid, "pull": pull, "pulled_at": t, "commence_time": ko, "market": "spreads", "point": pt}
    L = pd.DataFrame([row("2026-12-04T09:00:00Z", -3.0),        # another game's pull, days early
                      row("2026-12-06T16:30:05Z", -4.0),        # the game's own close pull
                      row("2026-12-06T21:00:00Z", 10.0),        # in-game (a later game's pull)
                      row("2026-12-06T17:40:00Z", -5.0, gid="H")])   # game H: no prop pull -> fallback
    P = pd.DataFrame({"game_id": ["G"], "pull": ["close"], "pulled_at": ["2026-12-06T16:30:00Z"]})
    x, src = own_lines(L, P, "close")
    assert src == {"G": "own pull", "H": "fallback"}
    assert sorted(x["point"]) == [-5.0, -4.0]
    # no props at all: G falls back to its latest pre-kickoff snapshot within 3 h, never the in-game row
    x, src = own_lines(L, None, "close")
    assert src["G"] == "fallback" and x.loc[x.game_id == "G", "point"].tolist() == [-4.0]
