"""Grade the forward test for one week once its games are final: sim vs market vs actual. No API calls.

    python -m nflsim.refresh                        # final scores, box scores, play-by-play
    python -m nflsim.forward_grade --week 13        # on the VPS: run by nflsim.forward_weekly on Tuesdays

Inputs: forward_test/<season>/weekNN_{games,props,prop_pctl}.csv (frozen predictions, committed),
data/forward_odds/<season>/market_{props,lines}.parquet (git-ignored), nflverse results.
Writes forward_test/<season>/graded/weekNN_games.csv, weekNN_props.csv and weekNN_summary.md: the
committed graded results. They hold consensus lines and no-vig probabilities, not per-book prices.

Games: anchored margin/total vs the closing consensus line vs actual; win probability Brier vs no-vig
closing moneyline; plays per team vs actual (pass + run plays in play-by-play).
Props: per player and stat, at each pull (early, close), the consensus line (median across books) and
no-vig P(over) (two-sided pairs only); the sim's P(over) at that line from the 1-99 percentile file
(linear interpolation of the CDF; week 13 percentiles come from a byte-identical rerun); actual stat;
whether the sim's side won (pushes excluded); log loss and Brier score of sim vs market.
Line movement: from the early to the close pull, did the line (or, at an unchanged line, the no-vig
probability) move toward the sim? Moves of zero are left out. Calibration: close-pull props binned by the
sim's P(over), against how often the over hit. Results only: no betting columns or recommendations.
Anytime TD: books post Yes only, so the market probability is the implied Yes probability with the vig.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import odds_feed as OF
from .ingest import ROOT

PCTLS = np.arange(1, 100)
ACTUAL_COLS = {"pass_yds": "passing_yards", "pass_att": "attempts", "pass_cmp": "completions", "pass_td": "passing_tds",
               "pass_int": "passing_interceptions", "rush_yds": "rushing_yards", "rush_att": "carries",
               "rec": "receptions", "rec_yds": "receiving_yards", "targets": "targets"}
CAL_BINS = [0, 0.2, 0.4, 0.6, 0.8, 1.0]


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
                         "books": y["book"].nunique(), "vig_removed": False})
            continue
        line = x["point"].mode().iloc[0]
        y = x[x["point"] == line]
        ov = y[y["side"] == "over"]
        fair = ov["fair_prob"].dropna()
        rows.append({"game_id": gid, "pull": pull, "player_id": pid, "stat": stat, "line": float(line),
                     "mkt_p_over": float(fair.median()) if len(fair) else np.nan,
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
    j = j.drop(columns=pcols).copy().merge(actual_stats(season, week, data), on=["game_id", "player_id", "stat"], how="left")
    j["played"] = j["actual"].notna()
    j["over"] = np.where(j["actual"] > j["line"], 1.0, np.where(j["actual"] < j["line"], 0.0, np.nan))
    j["sim_side"] = np.where(j["sim_p_over"] >= j["mkt_p_over"], "over", "under")
    j["sim_side_won"] = np.where(j["over"].isna(), np.nan, (j["sim_side"] == "over") == (j["over"] == 1)).astype(float)
    eps = 1e-6
    for who in ("sim", "mkt"):
        p = j[f"{who}_p_over"].clip(eps, 1 - eps)
        j[f"logloss_{who}"] = -(j["over"] * np.log(p) + (1 - j["over"]) * np.log(1 - p))
        j[f"brier_{who}"] = (j[f"{who}_p_over"] - j["over"]) ** 2
    return j


def _toward(start, end, target) -> np.ndarray:
    """1 if end moved from start toward target, 0 if away, NaN if it did not move (or no target side)."""
    mv, want = np.sign(np.asarray(end, float) - start), np.sign(np.asarray(target, float) - start)
    return np.where((mv == 0) | (want == 0) | np.isnan(mv) | np.isnan(want), np.nan, (mv == want).astype(float))


def prop_moves(p: pd.DataFrame) -> pd.DataFrame:
    """Early -> close per player and stat: line move toward the sim's median, or (same line) no-vig move
    toward the sim's P(over) at the early line."""
    if not len(p):
        return pd.DataFrame()
    k = ["game_id", "player_id", "stat"]
    e = p.loc[p["pull"] == "early", k + ["line", "mkt_p_over", "sim_p_over", "median"]]
    c = p.loc[p["pull"] == "close", k + ["line", "mkt_p_over"]]
    j = e.merge(c, on=k, how="inner", suffixes=("", "_close")).set_index(k)
    same = j["line"] == j["line_close"]
    j["toward_sim"] = np.where(same, _toward(j["mkt_p_over"], j["mkt_p_over_close"], j["sim_p_over"]),
                               _toward(j["line"], j["line_close"], j["median"]))
    j["moved_by"] = np.where(same, "probability", "line")
    return j.reset_index()


def game_moves(g: pd.DataFrame) -> dict:
    out = {}
    if "early_spread_home" in g and "close_spread_home" in g:
        out["spread"] = _toward(-g["early_spread_home"], -g["close_spread_home"], g["anc_margin"])
    if "early_total" in g and "close_total" in g:
        out["total"] = _toward(g["early_total"], g["close_total"], g["anc_total"])
    return out


def calibration(p: pd.DataFrame) -> pd.DataFrame:
    q = p[(p["pull"] == "close") & p["over"].notna() & p["sim_p_over"].notna()]
    if not len(q):
        return pd.DataFrame()
    b = pd.cut(q["sim_p_over"], CAL_BINS, include_lowest=True)
    return q.groupby(b, observed=True).agg(n=("over", "size"), sim_p=("sim_p_over", "mean"),
                                           mkt_p=("mkt_p_over", "mean"), over_rate=("over", "mean")).reset_index()


def is_final(season: int, week: int, fdir: Path, data: Path) -> tuple[bool, str]:
    """All predicted games have final scores and box scores in nflverse."""
    g = pd.read_csv(fdir / f"week{week:02d}_games.csv")
    sch = pd.read_parquet(data / "raw" / "schedules" / f"{season}.parquet")
    sc = sch.set_index("game_id")["home_score"]
    no_score = [x for x in g["game_id"] if pd.isna(sc.get(x))]
    ps = pd.read_parquet(data / "raw" / "player_stats" / f"{season}.parquet", columns=["game_id", "week"])
    no_box = sorted(set(g["game_id"]) - set(ps.loc[ps["week"] == week, "game_id"]))
    if no_score or no_box:
        return False, f"not final yet: scores missing {no_score or 'none'}, box scores missing {no_box or 'none'}"
    return True, "final"


OWN_TOL = pd.Timedelta(minutes=5)
FALLBACK_WINDOW = {"close": pd.Timedelta(hours=3), "final": pd.Timedelta(minutes=30), "early": None}


def own_lines(L: pd.DataFrame, P: pd.DataFrame | None, pull: str) -> tuple[pd.DataFrame, dict]:
    """Game-line rows of one label, one snapshot per game (grader fix, user 2026-12-09; diagnostics/
    v1_grader_lines_plan.md). Each /odds call returns every listed game and stores them all under the call's label, so a
    label holds in-game odds and other games' (often days-old) snapshots. Keep, per game, the snapshot taken in that
    game's own prop pull of the same label (line pulled_at within 5 min of the game's prop pulled_at); if the game has
    no such prop pull, the latest snapshot of the label before kickoff and within the label's window. Never a row
    pulled at or after kickoff. Returns (rows, {game_id: "own pull" | "fallback" | "none"})."""
    x = L[L["pull"] == pull].copy()
    x["pulled_at"] = pd.to_datetime(x["pulled_at"], utc=True)
    x = x[x["pulled_at"] < pd.to_datetime(x["commence_time"], utc=True)]
    own = {}
    if P is not None and len(P):
        pp = P[P["pull"] == pull]
        own = pd.to_datetime(pp["pulled_at"], utc=True).groupby(pp["game_id"]).max().to_dict()
    keep, src = [], {}
    for gid, y in x.groupby("game_id"):
        t = own.get(gid)
        z = y[(y["pulled_at"] - t).abs() <= OWN_TOL] if t is not None else y.iloc[0:0]
        if len(z):
            z, src[gid] = z[z["pulled_at"] == z["pulled_at"].max()], "own pull"
        else:
            w = FALLBACK_WINDOW.get(pull)
            ko = pd.to_datetime(y["commence_time"], utc=True)
            z = y if w is None else y[y["pulled_at"] >= ko - w]
            z = z[z["pulled_at"] == z["pulled_at"].max()] if len(z) else z
            src[gid] = "fallback" if len(z) else "none"
        keep.append(z)
    return (pd.concat(keep) if keep else x.iloc[0:0]), src


def grade_games(season: int, week: int, fdir: Path, data: Path) -> pd.DataFrame:
    g = pd.read_csv(fdir / f"week{week:02d}_games.csv")
    sch = pd.read_parquet(data / "raw" / "schedules" / f"{season}.parquet")[["game_id", "home_score", "away_score"]]
    g = g.merge(sch, on="game_id", how="left")
    g["act_margin"], g["act_total"] = g["home_score"] - g["away_score"], g["home_score"] + g["away_score"]
    lp = data / "forward_odds" / str(season) / "market_lines.parquet"
    if lp.exists():
        L = pd.read_parquet(lp)
        L = L[L["game_id"].isin(g["game_id"])]
        pp = data / "forward_odds" / str(season) / "market_props.parquet"
        P = pd.read_parquet(pp, columns=["game_id", "pull", "pulled_at"]) if pp.exists() else None
        for pull in ("early", "close"):
            x, src = own_lines(L, P, pull)
            g[f"{pull}_lines_source"] = g["game_id"].map(src).fillna("none")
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
    out = [f"# Forward test, week {week}: graded", "", f"Games final: {len(done)} of {len(g)}.", ""]
    if len(done):
        mk = "brier_mkt" in done
        out += ["| | sim (anchored) | close market |", "|---|---|---|",
                f"| Win prob Brier | {done['brier_sim'].mean():.4f} | {done['brier_mkt'].mean():.4f} |" if mk else
                f"| Win prob Brier | {done['brier_sim'].mean():.4f} | n/a |",
                f"| Margin MAE | {(done['anc_margin'] - done['act_margin']).abs().mean():.2f} | "
                + (f"{(-done['close_spread_home'] - done['act_margin']).abs().mean():.2f} |" if "close_spread_home" in done else "n/a |"),
                f"| Total MAE | {(done['anc_total'] - done['act_total']).abs().mean():.2f} | "
                + (f"{(done['close_total'] - done['act_total']).abs().mean():.2f} |" if "close_total" in done else "n/a |"),
                f"| Plays per team, sim vs actual | {pd.concat([done['plays_home'], done['plays_away']]).mean():.1f} vs "
                f"{pd.concat([done['act_plays_home'], done['act_plays_away']]).mean():.1f} | |", ""]
        for k, v in game_moves(done).items():
            v = v[~np.isnan(v)]
            out.append(f"Game {k}: early -> close moved toward the sim in {int(v.sum())} of {len(v)} games that moved.")
        out.append("")
    if len(p):
        q = p[p["over"].notna()]
        out += ["Props (players who played, no push):", "",
                "| pull | stat | n | sim side won | log loss sim | log loss market | Brier sim | Brier market |",
                "|---|---|---|---|---|---|---|---|"]
        for (pull, stat), x in q.groupby(["pull", "stat"]):
            out.append(f"| {pull} | {stat} | {len(x)} | {x['sim_side_won'].mean():.1%} | {x['logloss_sim'].mean():.3f} | "
                       f"{x['logloss_mkt'].mean():.3f} | {x['brier_sim'].mean():.3f} | {x['brier_mkt'].mean():.3f} |")
        mv = prop_moves(p)
        if len(mv):
            out += ["", "Early -> close moves toward the sim (moves of zero left out):", "",
                    "| stat | moved | toward sim |", "|---|---|---|"]
            for stat, x in mv.groupby("stat"):
                t = x["toward_sim"].dropna()
                out.append(f"| {stat} | {len(t)} | {t.mean():.1%} |" if len(t) else f"| {stat} | 0 | n/a |")
            t = mv["toward_sim"].dropna()
            out.append(f"| all | {len(t)} | {t.mean():.1%} |" if len(t) else "| all | 0 | n/a |")
        cal = calibration(p)
        if len(cal):
            out += ["", "Calibration, close pull (sim P(over) bins):", "",
                    "| sim P(over) | n | mean sim | mean market | over hit |", "|---|---|---|---|---|"]
            for r in cal.itertuples():
                out.append(f"| {r.sim_p_over} | {r.n} | {r.sim_p:.2f} | {r.mkt_p:.2f} | {r.over_rate:.2f} |")
        out += ["", "Small samples: one week is noise; read the season totals."]
    return "\n".join(out) + "\n"


def discord_summary(week: int, g: pd.DataFrame, p: pd.DataFrame) -> str:
    """A few lines for Discord: results only."""
    done = g[g["home_score"].notna()]
    q = p[p["over"].notna()] if len(p) else p
    lines = [f"Week {week} graded: {len(done)} games, {len(q)} prop results ({q['player_id'].nunique() if len(q) else 0} players)."]
    if len(done) and "brier_mkt" in done:
        lines.append(f"Games: Brier sim {done['brier_sim'].mean():.4f} vs close {done['brier_mkt'].mean():.4f}; "
                     f"margin MAE {(done['anc_margin'] - done['act_margin']).abs().mean():.1f} vs "
                     f"{(-done['close_spread_home'] - done['act_margin']).abs().mean():.1f}.")
    for k, v in game_moves(done).items():
        v = v[~np.isnan(v)]
        if len(v):
            lines.append(f"Game {k} moved toward the sim: {int(v.sum())}/{len(v)}.")
    if len(q):
        c = q[q["pull"] == "close"]
        if len(c):
            lines.append(f"Props (close): log loss sim {c['logloss_sim'].mean():.3f} vs market {c['logloss_mkt'].mean():.3f}; "
                         f"sim side won {c['sim_side_won'].mean():.1%}.")
        mv = prop_moves(p)
        t = mv["toward_sim"].dropna() if len(mv) else pd.Series(dtype=float)
        if len(t):
            lines.append(f"Prop lines moved toward the sim: {t.mean():.1%} of {len(t)} moves.")
        cal = calibration(p)
        if len(cal):
            lines.append("Calibration (sim P bin: sim / hit): " + ", ".join(
                f"{r.sim_p:.2f}/{r.over_rate:.2f} (n {r.n})" for r in cal.itertuples()))
    return "\n".join(lines)


def grade(season: int, week: int, fdir: Path, data: Path) -> tuple[pd.DataFrame, pd.DataFrame, Path]:
    g = grade_games(season, week, fdir, data)
    p = grade_props(season, week, fdir, data)
    gd = fdir / "graded"
    gd.mkdir(exist_ok=True)
    g.to_csv(gd / f"week{week:02d}_games.csv", index=False, float_format="%.4f")
    keep = ["game_id", "pull", "team", "slot", "player_id", "player", "stat", "line", "books", "vig_removed",
            "mkt_p_over", "sim_p_over", "mean", "median", "actual", "over", "sim_side", "sim_side_won",
            "logloss_sim", "logloss_mkt", "brier_sim", "brier_mkt"]
    if len(p):
        p[keep].to_csv(gd / f"week{week:02d}_props.csv", index=False, float_format="%.4f")
    (gd / f"week{week:02d}_summary.md").write_text(summary(week, g, p))
    return g, p, gd


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nflsim.forward_grade")
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--fdir", type=Path, help="predictions folder (default forward_test/<season>)")
    a = ap.parse_args(argv)
    fdir = a.fdir or ROOT / "forward_test" / str(a.season)
    data = ROOT / "data"
    ok, why = is_final(a.season, a.week, fdir, data)
    if not ok:
        print(why)
        return 2
    g, p, gd = grade(a.season, a.week, fdir, data)
    print((gd / f"week{a.week:02d}_summary.md").read_text())
    print(discord_summary(a.week, g, p))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
