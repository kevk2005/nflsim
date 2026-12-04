"""Grade the forward test for one week once its games are final: sim vs market vs actual. No API calls.

    python -m nflsim.refresh                        # final scores, box scores, play-by-play
    scripts/fetch_forward_odds.sh                   # market files from the VPS (data/forward_odds/)
    .venv/bin/python scripts/forward_grade.py --week 13

Inputs: forward_test/<season>/weekNN_{games,props,prop_pctl}.csv (frozen predictions, committed),
data/forward_odds/<season>/market_{props,lines}.parquet (git-ignored), nflverse results.
Writes forward_test/<season>/graded/weekNN_games.csv, weekNN_props.csv and weekNN_summary.md: the
committed graded results. They hold consensus lines and no-vig probabilities, not per-book prices.

Games: anchored margin/total vs the closing consensus line vs actual; win probability Brier vs no-vig
closing moneyline; plays per team vs actual (pass + run plays in play-by-play).
Props: per player and stat, at each pull (early, close), the consensus line (median across books) and
no-vig P(over) (two-sided pairs only); the sim's P(over) at that line from the 1-99 percentile file
(linear interpolation of the CDF; week 13 percentiles come from a byte-identical rerun); actual stat;
whether the sim's side won (pushes excluded); log loss of sim vs market against the outcome; flat
1-unit ROI at the best posted price on the sim's side when |sim - market| >= 3 points (information only).
Anytime TD: books post Yes only, so the market probability is the implied Yes probability with the vig.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nflsim import odds_feed as OF  # noqa: E402

PCTLS = np.arange(1, 100)
ACTUAL_COLS = {"pass_yds": "passing_yards", "pass_att": "attempts", "pass_cmp": "completions", "pass_td": "passing_tds",
               "pass_int": "passing_interceptions", "rush_yds": "rushing_yards", "rush_att": "carries",
               "rec": "receptions", "rec_yds": "receiving_yards", "targets": "targets"}
EDGE = 0.03


def p_over(pct_row: np.ndarray, line: float) -> float:
    """P(stat > line) from the 1st..99th percentiles (interpolated CDF, clipped to [0.005, 0.995])."""
    v = np.asarray(pct_row, float)
    if np.all(np.diff(v) > 0):          # continuous-looking stat: interpolate between percentiles
        cdf = np.interp(line, v, PCTLS / 100.0, left=0.0, right=1.0)
    else:                               # flat stretches (counts at a half-point line): share at or below
        cdf = (v <= line).sum() / 100.0
    return float(1 - np.clip(cdf, 0.005, 0.995))


def american_to_prob(price) -> float:
    price = float(price)
    return 100 / (price + 100) if price > 0 else -price / (-price + 100)


def payout(price) -> float:
    price = float(price)
    return price / 100 if price > 0 else 100 / -price


def market_props(season: int, game_ids: list, data: Path) -> pd.DataFrame:
    p = data / "forward_odds" / str(season) / "market_props.parquet"
    if not p.exists():
        return pd.DataFrame()
    m = pd.read_parquet(p)
    m = m[m["game_id"].isin(game_ids)].copy()
    if not len(m):
        return m
    mapper = OF.PlayerMapper()
    teams = {}
    for gid in m["game_id"].unique():
        _, _, away, home = gid.split("_")
        teams[gid] = (home, away)
    keys = m[["game_id", "player_raw", "stat"]].drop_duplicates()
    ids = {(g, r, s): mapper.match(r, g, season, teams[g], {"pass_yds": "passing_yards"}.get(s))[0]
           for g, r, s in keys.itertuples(index=False)}
    m["player_id"] = [ids[(g, r, s)] for g, r, s in zip(m["game_id"], m["player_raw"], m["stat"])]
    return m


def consensus(m: pd.DataFrame) -> pd.DataFrame:
    """Per game/pull/player/stat: the most common line across books, its median no-vig P(over), and the
    best over and under prices at that line."""
    rows = []
    if not len(m):
        return pd.DataFrame()
    for (gid, pull, pid, stat), x in m[m["player_id"].notna()].groupby(["game_id", "pull", "player_id", "stat"]):
        if stat == "anytime_td":
            y = x[x["side"] == "yes"]
            if not len(y):
                continue
            rows.append({"game_id": gid, "pull": pull, "player_id": pid, "stat": stat, "line": 0.5,
                         "mkt_p_over": float(np.median([american_to_prob(v) for v in y["price"]])),
                         "best_over": y["price"].max(), "best_under": np.nan, "books": y["book"].nunique(),
                         "vig_removed": False})
            continue
        line = x["point"].mode().iloc[0]
        y = x[x["point"] == line]
        ov, un = y[y["side"] == "over"], y[y["side"] == "under"]
        fair = ov["fair_prob"].dropna()
        rows.append({"game_id": gid, "pull": pull, "player_id": pid, "stat": stat, "line": float(line),
                     "mkt_p_over": float(fair.median()) if len(fair) else np.nan,
                     "best_over": ov["price"].max() if len(ov) else np.nan,
                     "best_under": un["price"].max() if len(un) else np.nan,
                     "books": y["book"].nunique(), "vig_removed": True})
    return pd.DataFrame(rows)


def actual_stats(season: int, week: int, data: Path) -> pd.DataFrame:
    ps = pd.read_parquet(data / "raw" / "player_stats" / f"{season}.parquet")
    ps = ps[(ps["week"] == week)]
    out = []
    for stat, col in ACTUAL_COLS.items():
        out.append(ps[["game_id", "player_id"]].assign(stat=stat, actual=ps[col].astype(float)))
    td = ps["rushing_tds"].fillna(0) + ps["receiving_tds"].fillna(0)
    out.append(ps[["game_id", "player_id"]].assign(stat="anytime_td", actual=(td >= 1).astype(float)))
    return pd.concat(out, ignore_index=True)


def grade_props(season: int, week: int, fdir: Path, data: Path) -> pd.DataFrame:
    sim = pd.read_csv(fdir / f"week{week:02d}_props.csv")
    pct = pd.read_csv(fdir / f"week{week:02d}_prop_pctl.csv")
    pcols = [f"p{q:02d}" for q in PCTLS]
    mk = consensus(market_props(season, sim["game_id"].unique().tolist(), data))
    if not len(mk):
        return pd.DataFrame()
    j = mk.merge(sim[["game_id", "player_id", "player", "team", "slot", "stat", "mean", "median"]],
                 on=["game_id", "player_id", "stat"], how="inner")
    j = j.merge(pct[["game_id", "player_id", "stat"] + pcols], on=["game_id", "player_id", "stat"], how="left")
    j["sim_p_over"] = [m_ if s == "anytime_td" else (p_over(r, ln) if not np.isnan(r).any() else np.nan)
                       for s, m_, r, ln in zip(j["stat"], j["mean"], j[pcols].to_numpy(float), j["line"])]
    j = j.drop(columns=pcols).merge(actual_stats(season, week, data), on=["game_id", "player_id", "stat"], how="left")
    j["played"] = j["actual"].notna()
    j["over"] = np.where(j["actual"] > j["line"], 1.0, np.where(j["actual"] < j["line"], 0.0, np.nan))
    j["sim_side"] = np.where(j["sim_p_over"] >= j["mkt_p_over"], "over", "under")
    j["sim_side_won"] = np.where(j["over"].isna(), np.nan, (j["sim_side"] == "over") == (j["over"] == 1)).astype(float)
    eps = 1e-6
    for who in ("sim", "mkt"):
        p = j[f"{who}_p_over"].clip(eps, 1 - eps)
        j[f"logloss_{who}"] = -(j["over"] * np.log(p) + (1 - j["over"]) * np.log(1 - p))
    edge = (j["sim_p_over"] - j["mkt_p_over"]).abs() >= EDGE
    price = np.where(j["sim_side"] == "over", j["best_over"], j["best_under"])
    j["bet"] = edge & j["over"].notna() & pd.notna(price)
    j["roi_units"] = np.where(j["bet"], np.where(j["sim_side_won"] == 1,
                                                 [payout(x) if pd.notna(x) else np.nan for x in price], -1.0), np.nan)
    return j


def grade_games(season: int, week: int, fdir: Path, data: Path) -> pd.DataFrame:
    g = pd.read_csv(fdir / f"week{week:02d}_games.csv")
    sch = pd.read_parquet(data / "raw" / "schedules" / f"{season}.parquet")[["game_id", "home_score", "away_score"]]
    g = g.merge(sch, on="game_id", how="left")
    g["act_margin"], g["act_total"] = g["home_score"] - g["away_score"], g["home_score"] + g["away_score"]
    lp = data / "forward_odds" / str(season) / "market_lines.parquet"
    if lp.exists():
        L = pd.read_parquet(lp)
        L = L[L["game_id"].isin(g["game_id"])]
        for pull in ("early", "close"):
            x = L[L["pull"] == pull]
            sp = x[(x["market"] == "spreads") & (x["team"] == x["home_team"])].groupby("game_id")["point"].median()
            tt = x[(x["market"] == "totals") & (x["outcome"] == "Over")].groupby("game_id")["point"].median()
            g[f"{pull}_spread_home"] = g["game_id"].map(sp)        # home handicap (negative = home favored)
            g[f"{pull}_total"] = g["game_id"].map(tt)
            h2h = x[x["market"] == "h2h"]
            wp = {}
            for gid, y in h2h.groupby("game_id"):
                ps = []
                for _, b in y.groupby("book"):
                    if len(b) == 2:
                        hp = b.loc[b["team"] == b["home_team"], "price"]
                        ap = b.loc[b["team"] != b["home_team"], "price"]
                        if len(hp) and len(ap):
                            ph, pa = american_to_prob(hp.iloc[0]), american_to_prob(ap.iloc[0])
                            ps.append(ph / (ph + pa))
                if ps:
                    wp[gid] = float(np.median(ps))
            g[f"{pull}_mkt_wp"] = g["game_id"].map(wp)
    pbp = pd.read_parquet(data / "raw" / "pbp" / f"{season}.parquet", columns=["game_id", "posteam", "play_type"])
    pl_ = pbp[pbp["play_type"].isin(["pass", "run"])].groupby(["game_id", "posteam"]).size()
    g["act_plays_home"] = [pl_.get((a, h), np.nan) for a, h in zip(g["game_id"], g["home_team"])]
    g["act_plays_away"] = [pl_.get((a, h), np.nan) for a, h in zip(g["game_id"], g["away_team"])]
    g["home_win"] = np.where(g["act_margin"] > 0, 1.0, np.where(g["act_margin"] < 0, 0.0, 0.5))
    g["brier_sim"] = (g["anc_wp"] - g["home_win"]) ** 2
    if "close_mkt_wp" in g:
        g["brier_mkt"] = (g["close_mkt_wp"] - g["home_win"]) ** 2
    return g


def summary(week: int, g: pd.DataFrame, p: pd.DataFrame) -> str:
    done = g[g["home_score"].notna()]
    out = [f"# Forward test, week {week}: graded", "",
           f"Games final: {len(done)} of {len(g)}.", ""]
    if len(done):
        out += ["| | sim (anchored) | close market |", "|---|---|---|",
                f"| Win prob Brier | {done['brier_sim'].mean():.4f} | "
                f"{done['brier_mkt'].mean():.4f} |" if "brier_mkt" in done else f"| Win prob Brier | {done['brier_sim'].mean():.4f} | n/a |",
                f"| Margin MAE | {(done['anc_margin'] - done['act_margin']).abs().mean():.2f} | "
                + (f"{(-done['close_spread_home'] - done['act_margin']).abs().mean():.2f} |" if "close_spread_home" in done else "n/a |"),
                f"| Total MAE | {(done['anc_total'] - done['act_total']).abs().mean():.2f} | "
                + (f"{(done['close_total'] - done['act_total']).abs().mean():.2f} |" if "close_total" in done else "n/a |"),
                f"| Plays per team, sim vs actual | {pd.concat([done['plays_home'], done['plays_away']]).mean():.1f} vs "
                f"{pd.concat([done['act_plays_home'], done['act_plays_away']]).mean():.1f} | |", ""]
    if len(p):
        q = p[p["over"].notna()]
        out += ["Props (players who played, no push):", "",
                "| pull | stat | n | sim side won | log loss sim | log loss market | bets | ROI (units/bet) |",
                "|---|---|---|---|---|---|---|---|"]
        for (pull, stat), x in q.groupby(["pull", "stat"]):
            b = x[x["bet"]]
            out.append(f"| {pull} | {stat} | {len(x)} | {x['sim_side_won'].mean():.1%} | {x['logloss_sim'].mean():.3f} | "
                       f"{x['logloss_mkt'].mean():.3f} | {len(b)} | {b['roi_units'].mean() if len(b) else float('nan'):+.3f} |")
        out += ["", "Small samples: one week is noise; read the season totals."]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--season", type=int, default=2026)
    a = ap.parse_args(argv)
    fdir = ROOT / "forward_test" / str(a.season)
    data = ROOT / "data"
    g = grade_games(a.season, a.week, fdir, data)
    p = grade_props(a.season, a.week, fdir, data)
    gd = fdir / "graded"
    gd.mkdir(exist_ok=True)
    g.to_csv(gd / f"week{a.week:02d}_games.csv", index=False, float_format="%.4f")
    keep = ["game_id", "pull", "team", "slot", "player_id", "player", "stat", "line", "books", "vig_removed",
            "mkt_p_over", "sim_p_over", "mean", "median", "actual", "over", "sim_side", "sim_side_won",
            "logloss_sim", "logloss_mkt", "bet", "roi_units"]
    if len(p):
        p[keep].to_csv(gd / f"week{a.week:02d}_props.csv", index=False, float_format="%.4f")
    (gd / f"week{a.week:02d}_summary.md").write_text(summary(a.week, g, p))
    print((gd / f"week{a.week:02d}_summary.md").read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
