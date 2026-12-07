"""Stored play-by-play v2.2 forward predictions for the app's 'play_by_play_v2.2' Mode.

Read-only: the app never runs v2.2. It shows the frozen forward-track files the scheduled v2.2 job writes
(<FORWARD_DIR>/<season>/<VERSION>/weekNN[_sat]_{games,props,prop_pctl}.csv), the same files that are graded.
FORWARD_DIR defaults to nfl-sim/forward_results (on the server a read-only mount of the forward results folder);
VERSION defaults to v2.2. Both can be changed with environment variables, no code change.

Per game the newest run is used (latest predicted_on; the Saturday run over the Tuesday/Wednesday one on the
same day). Prop chances come from the stored 1st..99th percentiles, the same way the forward grading does it.
Markets the files don't cover get no model number (never filled in).
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FORWARD_DIR = Path(os.environ.get("NFLSIM_FORWARD_DIR", ROOT / "forward_results"))
VERSION = os.environ.get("NFLSIM_SITE_PBP_VERSION", "v2.2")
MODE = "play_by_play_v2.2"
NOTE = "Newer play-by-play model; track record still being built."

PCTLS = np.arange(1, 100)
PCTL_COLS = [f"p{q:02d}" for q in PCTLS]
# app leg market -> v2.2 stat
STAT = {"passing_yards": "pass_yds", "passing_tds": "pass_td", "pass_attempts": "pass_att",
        "completions": "pass_cmp", "rushing_yards": "rush_yds", "rush_attempts": "rush_att",
        "receptions": "rec", "receiving_yards": "rec_yds", "anytime_td": "anytime_td"}


def _dir(season: int) -> Path:
    return FORWARD_DIR / str(season) / VERSION


def _read(p: Path) -> pd.DataFrame:
    return pd.read_csv(p, dtype={"player_id": str, "qb1_home": str, "qb1_away": str})


def runs(season: int) -> pd.DataFrame:
    """All stored game rows of a season, newest run per game, with the file tag ('week13_sat')."""
    d = _dir(season)
    if not d.is_dir():
        return pd.DataFrame()
    out = []
    for p in sorted(d.glob("week*_games.csv")):
        tag = p.name.removesuffix("_games.csv")
        out.append(_read(p).assign(_tag=tag, _sat=tag.endswith("_sat")))
    if not out:
        return pd.DataFrame()
    g = pd.concat(out, ignore_index=True)
    g = g.sort_values(["game_id", "predicted_on", "_sat"]).drop_duplicates("game_id", keep="last")
    return g.reset_index(drop=True)


def game(game_id: str) -> dict | None:
    g = runs(int(game_id.split("_")[0]))
    if g.empty or game_id not in set(g["game_id"]):
        return None
    return g[g["game_id"] == game_id].iloc[0].to_dict()


def player_rows(game_id: str, tag: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(props summary rows, percentile rows) of one game from the run file `tag`."""
    d = _dir(int(game_id.split("_")[0]))
    pr, pc = d / f"{tag}_props.csv", d / f"{tag}_prop_pctl.csv"
    if not (pr.exists() and pc.exists()):
        return pd.DataFrame(), pd.DataFrame()
    a, b = _read(pr), _read(pc)
    return a[a["game_id"] == game_id].reset_index(drop=True), b[b["game_id"] == game_id].reset_index(drop=True)


def _over_under(v: np.ndarray, line: float) -> tuple[float, float]:
    """P(stat > line), P(stat < line) from the 1st..99th percentiles (forward grading's method: interpolated
    CDF for a continuous-looking stat, share of percentiles otherwise; clipped to [0.005, 0.995])."""
    v = np.asarray(v, float)
    if np.all(np.diff(v) > 0):
        cdf = float(np.interp(line, v, PCTLS / 100.0, left=0.0, right=1.0))
        below = cdf
    else:
        cdf = (v <= line).sum() / 100.0
        below = (v < line).sum() / 100.0
    over = 1 - float(np.clip(cdf, 0.005, 0.995))
    under = float(np.clip(below, 0.005, 0.995))
    return over, min(under, 1 - over)


def leg_prob(leg, g: dict, props: pd.DataFrame, pctl: pd.DataFrame) -> tuple[float, float] | None:
    """(p_win, p_push) for one app Leg, or None when v2.2 has no number for it."""
    if leg is None:
        return None
    if leg.market == "moneyline":
        hw = float(g["anc_wp"])
        if leg.side == g["home_team"]:
            return hw, 0.0
        if leg.side == g["away_team"]:
            return 1 - hw, 0.0
        return None
    st_ = STAT.get(leg.market)
    if st_ is None or not leg.player_id:            # spread / total: no per-game distribution stored
        return None
    if st_ == "anytime_td":
        r = props[(props["player_id"] == leg.player_id) & (props["stat"] == "anytime_td")]
        if r.empty:
            return None
        p = r["mean_cal"].iloc[0]
        p = float(r["mean"].iloc[0] if pd.isna(p) else p)
        return (p if leg.side == "yes" else 1 - p), 0.0
    r = pctl[(pctl["player_id"] == leg.player_id) & (pctl["stat"] == st_)]
    if r.empty:
        return None
    over, under = _over_under(r[PCTL_COLS].iloc[0].to_numpy(float), float(leg.line))
    return (over if leg.side == "over" else under), max(0.0, 1 - over - under)


def player_team(props: pd.DataFrame) -> dict:
    return dict(zip(props["player_id"], props["team"])) if len(props) else {}


def stamp(g: dict) -> dict:
    """Version stamp shown in the sidebar."""
    return {"version": g.get("model"), "tag": g.get("engine"), "commit": g.get("commit"),
            "frozen": g.get("frozen"), "run": g.get("mode"), "run_date": g.get("predicted_on"),
            "sims": g.get("sims"), "information_as_of": g.get("information_as_of")}
