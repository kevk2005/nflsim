"""Reports on the locked blind 2026 predictions (forward_test/2026/blind, tag pbp-blind-2026-w01-13). Report only.

    python -m nflsim.pbp_stage3.blind_eval check      # step 4: bias / calibration by stat x slot, weeks 1-7 and 8-13
    python -m nflsim.pbp_stage3.blind_eval games      # game report, weeks 7-11 (anchored + unanchored + sportsbook)
    python -m nflsim.pbp_stage3.blind_eval props      # steps 5-6: model vs closing prop lines, weeks 1-7

Predictions are read from the locked parquets only (never re-run). Real outcomes: nflverse player_stats / pbp /
schedules. A player counts as having played if he has a player_stats row or offensive snaps (snap_counts, via the
players table's pfr_id) in the game; a predicted player who played but has no stat row gets 0s. Model distributions
are over the sims where the player is active at kickoff, so they are compared with players who played.
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import stage2 as S

LOCK = D.ROOT / "forward_test" / "2026" / "blind"
LOCK_V1 = LOCK
LOCK_V2 = D.ROOT / "forward_test" / "2026" / "blind_v2"
OUT = D.ROOT / "diagnostics"
SUFFIX = ""
STAT_COL = {"pass_att": "attempts", "pass_cmp": "completions", "pass_yds": "passing_yards", "pass_td": "passing_tds",
            "pass_int": "passing_interceptions", "rush_att": "carries", "rush_yds": "rushing_yards",
            "rush_td": "rushing_tds", "targets": "targets", "rec": "receptions", "rec_yds": "receiving_yards",
            "rec_td": "receiving_tds"}
MAIN_SLOTS = ("QB1", "RB1", "RB2", "WR1", "WR2", "WR3", "TE1")
# team totals in the locked games files: the blind worker read the engine's designed_runs column, which the engine
# does not fill (always 0), so its "plays" (= dropbacks + designed runs) and "designed_runs" are wrong and not shown;
# rushing is compared as rush attempts incl. scrambles and kneels (engine rush_att) instead. Found 2026-12-06, after
# the lock; the predictions are not re-run.
TEAM_K = ("dropbacks", "rush_att", "total_yds", "sacks", "turnovers")
RANGE_SLOTS = {"rush": ("QB1", "RB1", "RB2"), "rec": ("RB1", "RB2", "WR1", "WR2", "WR3", "TE1")}


# --------------------------------------------------------------------------- predictions
def load_pred(mode: str) -> pl.DataFrame:
    return pl.read_parquet(LOCK / f"predictions_{mode}.parquet").with_columns(
        week=pl.col("game_id").str.slice(5, 2).cast(pl.Int32))


def load_games(mode: str) -> pl.DataFrame:
    return pl.read_parquet(LOCK / f"games_{mode}.parquet")


def dist_arrays(vals, cnts):
    v, c = np.asarray(vals, float), np.asarray(cnts, float)
    return v, c / c.sum()


def d_mean(vals, cnts) -> float:
    v, p = dist_arrays(vals, cnts)
    return float((v * p).sum())


def d_quant(vals, cnts, q) -> float:
    v, p = dist_arrays(vals, cnts)
    cp = np.cumsum(p)
    return float(v[min(np.searchsorted(cp, q - 1e-12), len(v) - 1)])


def d_pit(vals, cnts, y) -> float:
    """Mid-PIT: P(X < y) + 0.5 P(X = y) (discrete stats)."""
    v, p = dist_arrays(vals, cnts)
    return float(p[v < y].sum() + 0.5 * p[v == y].sum())


def d_over(vals, cnts, line) -> tuple[float, float]:
    """(P(X > line), P(X < line)): pushes (X = line) belong to neither side."""
    v, p = dist_arrays(vals, cnts)
    return float(p[v > line].sum()), float(p[v < line].sum())


# --------------------------------------------------------------------------- outcomes
def played_table(season: int = 2026) -> pl.DataFrame:
    """(game_id, player_id) of everyone who played (stat row or offensive snaps)."""
    ps = pl.read_parquet(D.RAW / "player_stats" / f"{season}.parquet").select("game_id", "player_id")
    sc = pl.read_parquet(D.RAW / "snap_counts" / f"{season}.parquet").filter(pl.col("offense_snaps") > 0)
    mp = pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "pfr_id").drop_nulls()
    sn = sc.join(mp, left_on="pfr_player_id", right_on="pfr_id").select("game_id", pl.col("gsis_id").alias("player_id"))
    return pl.concat([ps, sn]).unique()


def actual_lines(season: int = 2026) -> pl.DataFrame:
    ps = pl.read_parquet(D.RAW / "player_stats" / f"{season}.parquet")
    x = ps.select("game_id", "player_id", "player_display_name", "position", "team",
                  *[pl.col(c).fill_null(0).alias(s) for s, c in STAT_COL.items()])
    return x.with_columns(td=pl.col("rush_td") + pl.col("rec_td"))


def names() -> dict:
    ps = pl.concat([pl.read_parquet(D.RAW / "player_stats" / f"{s}.parquet").select("player_id", "player_display_name")
                    for s in (2025, 2026)]).unique("player_id", keep="last")
    nm = dict(zip(ps["player_id"], ps["player_display_name"]))
    r = pl.read_parquet(D.RAW / "rosters" / "2026.parquet").select("gsis_id", "full_name").drop_nulls()
    for p, n in zip(r["gsis_id"], r["full_name"]):
        nm.setdefault(p, n)
    return nm


def joined(pred: pl.DataFrame) -> pl.DataFrame:
    """Prediction rows of identified players who played, with the actual value (0 if no stat row)."""
    act = actual_lines()
    pt = played_table()
    long = act.unpivot(index=["game_id", "player_id"], on=list(STAT_COL) + ["td"], variable_name="stat", value_name="actual")
    p = pred.filter(pl.col("player_id").is_not_null()).join(pt, on=["game_id", "player_id"], how="inner")
    return p.join(long, on=["game_id", "player_id", "stat"], how="left").with_columns(pl.col("actual").fill_null(0.0))


# --------------------------------------------------------------------------- step 4
def calib(rows) -> dict:
    m = np.array([r[0] for r in rows])
    y = np.array([r[1] for r in rows])
    u = np.array([r[2] for r in rows])
    sl = float(np.cov(m, y)[0, 1] / np.var(m, ddof=1)) if len(m) > 2 and np.var(m) > 0 else np.nan
    return {"n": len(m), "model": m.mean(), "real": y.mean(), "bias": (m - y).mean(), "slope": sl,
            "in50": float(((u >= 0.25) & (u <= 0.75)).mean()), "in80": float(((u >= 0.1) & (u <= 0.9)).mean())}


def check() -> list[str]:
    j = joined(load_pred("anchored"))
    played_wk = sorted(set(pl.read_parquet(D.RAW / "schedules" / "2026.parquet").filter(
        pl.col("home_score").is_not_null() & (pl.col("game_type") == "REG"))["game_id"]))
    j = j.filter(pl.col("game_id").is_in(played_wk))
    md = ["# Blind 2026 predictions vs real outcomes, by stat x slot (report only; anchored, locked)", "",
          "Bias = model mean - real; slope = real on model mean (1 = right); in 25-75 / in 10-90 = share of real values "
          "inside the model's middle 50% / 80% (mid-PIT for discrete stats; targets 50% / 80%). Players who played only; "
          "the model's distribution is over the sims where he is active.", ""]
    stats = ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds", "targets", "rec", "rec_yds", "td"]
    for lab, (a, b) in (("weeks 1-7", (1, 7)), ("weeks 8-13 (played games)", (8, 13))):
        md += [f"## {lab}", "", "| stat | slot | n | model | real | bias | slope | in 25-75 | in 10-90 |",
               "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        x = j.filter(pl.col("week").is_between(a, b))
        for st in stats:
            for sl in MAIN_SLOTS:
                if st.startswith("pass") and sl != "QB1":
                    continue
                if st in ("targets", "rec", "rec_yds") and sl == "QB1":
                    continue
                y = x.filter((pl.col("stat") == st) & (pl.col("slot") == sl))
                if y.height < 10:
                    continue
                rows = [(d_mean(v, c), a_, d_pit(v, c, a_)) for v, c, a_ in zip(y["values"], y["counts"], y["actual"])]
                r = calib(rows)
                md.append(f"| {st} | {sl} | {r['n']} | {r['model']:.2f} | {r['real']:.2f} | {r['bias']:+.2f} | {r['slope']:.2f} | "
                          f"{r['in50']:.0%} | {r['in80']:.0%} |")
        md.append("")
    return md


# --------------------------------------------------------------------------- game report
def real_team(gids) -> pl.DataFrame:
    pb = pl.read_parquet(D.RAW / "pbp" / "2026.parquet").filter(pl.col("game_id").is_in(gids) & pl.col("posteam").is_not_null())
    pb = pb.filter((pl.col("play_type").is_in(["pass", "run", "qb_kneel", "qb_spike"])) & (pl.col("two_point_attempt").fill_null(0) == 0))
    return pb.group_by("game_id", pl.col("posteam").alias("team")).agg(
        dropbacks=(pl.col("qb_dropback").fill_null(0) == 1).sum(),
        designed_runs=((pl.col("play_type") == "run") & (pl.col("qb_scramble").fill_null(0) == 0)).sum(),
        rush_att=(pl.col("play_type") == "run").sum(),        # designed runs + scrambles, no kneels (= engine rush_att)
        pass_att=((pl.col("pass").fill_null(0) == 1) & (pl.col("sack").fill_null(0) == 0) & (pl.col("play_type") == "pass")).sum(),
        sacks=pl.col("sack").fill_null(0).sum(),
        total_yds=pl.col("yards_gained").fill_null(0).filter(pl.col("play_type").is_in(["pass", "run"])).sum(),
        turnovers=pl.col("interception").fill_null(0).sum() + pl.col("fumble_lost").fill_null(0).sum(),
    ).with_columns(plays=pl.col("dropbacks") + pl.col("designed_runs"))


def _fmt(v, c, dec=0):
    return f"{d_mean(v, c):.{dec}f} [{d_quant(v, c, 0.25):.0f}-{d_quant(v, c, 0.75):.0f}]"


def games_report() -> list[str]:
    pa, pu = load_pred("anchored"), load_pred("unanchored")
    ga, gu = load_games("anchored"), load_games("unanchored")
    sch = pl.read_parquet(D.RAW / "schedules" / "2026.parquet")
    wk = sch.filter(pl.col("week").is_between(7, 11) & (pl.col("game_type") == "REG") & pl.col("home_score").is_not_null()).sort("gameday", "gametime", "game_id")
    gids = wk["game_id"].to_list()
    act = actual_lines().filter(pl.col("game_id").is_in(gids))
    pt = played_table().filter(pl.col("game_id").is_in(gids))
    rt = real_team(gids)
    nm = names()
    mkt = S.no_vig(wk["home_moneyline"].to_numpy(), wk["away_moneyline"].to_numpy())
    mkt = dict(zip(gids, mkt))
    md_games, summ_rows, win_rows = [], [], []
    for g in wk.iter_rows(named=True):
        gid, h, a = g["game_id"], g["home_team"], g["away_team"]
        A = ga.filter(pl.col("game_id") == gid).row(0, named=True)
        Uu = gu.filter(pl.col("game_id") == gid).row(0, named=True)
        hs, as_ = g["home_score"], g["away_score"]
        win_rows += [(Uu["wp_home"], mkt[gid], A["wp_home"], float(hs > as_) + 0.5 * (hs == as_))]
        md_games += [f"### Week {g['week']}: {a} at {h} ({gid})", "",
                     "| | unanchored model | anchored model | sportsbook (no-vig) | real |", "|---|---:|---:|---:|---:|",
                     f"| {h} win chance | {Uu['wp_home']:.0%} | {A['wp_home']:.0%} | {mkt[gid]:.0%} | {'won' if hs > as_ else ('tie' if hs == as_ else 'lost')} |",
                     f"| score {h}-{a} | {Uu['home_points_mean']:.1f}-{Uu['away_points_mean']:.1f} | {A['home_points_mean']:.1f}-{A['away_points_mean']:.1f} | "
                     f"spread {g['spread_line']:+.1f}, total {g['total_line']:.1f} | {hs}-{as_} |", ""]
        md_games += ["Team totals (unanchored model mean [25-75%] vs real):", "",
                     "| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |", "|---|---|---|---|---|---|"]
        for side, t in (("home", h), ("away", a)):
            r = rt.filter((pl.col("game_id") == gid) & (pl.col("team") == t))
            r = r.row(0, named=True) if r.height else {}
            cells = []
            for k in TEAM_K:
                mean, p25, p75 = Uu[f"{side}_{k}_mean"], Uu[f"{side}_{k}_p25"], Uu[f"{side}_{k}_p75"]
                rv = r.get(k)
                cells.append(f"{mean:.0f} [{p25:.0f}-{p75:.0f}] / **{rv}**" if k not in ("sacks", "turnovers")
                             else f"{mean:.1f} [{p25:.0f}-{p75:.0f}] / **{rv}**")
                if rv is not None:
                    summ_rows.append(("team", k, mean, float(rv), Uu[f"{side}_{k}_p10"], p25, p75, Uu[f"{side}_{k}_p90"]))
            md_games.append(f"| {t} | " + " | ".join(cells) + " |")
        md_games += ["", "Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):", "",
                     "| team | player | slot | P(active) | passing | rushing | receiving |", "|---|---|---|---:|---|---|---|"]
        played = set(pt.filter(pl.col("game_id") == gid)["player_id"].to_list())
        x = pu.filter((pl.col("game_id") == gid) & pl.col("player_id").is_not_null())
        expected = set()
        for (t, pid, slot), y in x.group_by(["team", "player_id", "slot"], maintain_order=True):
            d = {s: (v, c) for s, v, c in zip(y["stat"], y["values"], y["counts"])}
            pa_ = y["p_active"][0]
            if pa_ >= 0.5:
                expected.add(pid)
            ar = act.filter((pl.col("game_id") == gid) & (pl.col("player_id") == pid))
            ar = ar.row(0, named=True) if ar.height else None
            did = pid in played
            for st, (v, c) in d.items():
                if did and st in STAT_COL or st == "td":
                    yv = float(ar[st]) if ar else 0.0
                    if did:
                        summ_rows.append(("player", f"{st}" + ("" if slot != "QB1" else ""), d_mean(v, c), yv,
                                          d_quant(v, c, 0.1), d_quant(v, c, 0.25), d_quant(v, c, 0.75), d_quant(v, c, 0.9),
                                          d_pit(v, c, yv), slot))

            def line(keys, decs):
                if not all(k in d for k in keys):
                    return ""
                m = " ".join(f"{d_mean(*d[k]):.{dd}f}" for k, dd in zip(keys, decs))
                rng = f"{keys[-2] if len(keys) > 2 else keys[-1]}"
                ky = [k for k in keys if k.endswith("yds")]
                if ky:
                    m += f" [{d_quant(*d[ky[0]], 0.25):.0f}-{d_quant(*d[ky[0]], 0.75):.0f} yds]"
                del rng
                r_ = " ".join(f"{int(ar[k]) if ar else 0}" for k in keys) if did else "did not play"
                return f"{m} / **{r_}**"
            pas = line(["pass_cmp", "pass_att", "pass_yds", "pass_td", "pass_int"], [1, 1, 0, 1, 1]) if slot in ("QB1", "QB2") else ""
            rus = line(["rush_att", "rush_yds", "rush_td"], [1, 0, 2])
            rec = line(["targets", "rec", "rec_yds", "rec_td"], [1, 1, 0, 2]) if slot not in ("QB1", "QB2") else ""
            flag = " (expected, did not play)" if pa_ >= 0.5 and not did else ""
            md_games.append(f"| {t} | {nm.get(pid, pid)}{flag} | {slot} | {pa_:.0%} | {pas} | {rus} | {rec} |")
        extra = act.filter((pl.col("game_id") == gid) & ~pl.col("player_id").is_in(list(expected))
                           & ((pl.col("pass_att") + pl.col("rush_att") + pl.col("targets")) >= 3))
        if extra.height:
            md_games += ["", "Played but not expected by the model (3+ attempts / carries / targets): " + ", ".join(
                f"{r['player_display_name']} ({r['team']} {r['position']}: {int(r['pass_att'])} att, {int(r['rush_att'])} car, "
                f"{int(r['targets'])} tgt, {int(r['rec_yds'] + r['rush_yds'] + r['pass_yds'])} yds)" for r in extra.iter_rows(named=True))]
        md_games.append("")
    # summary
    md = [f"# Game report: 2026 weeks 7-11, model before kickoff vs what happened (locked blind predictions{', v2: availability input fix' if SUFFIX else ''})", "",
          f"{len(gids)} games. Unanchored = the model's own picture (no shift to the betting line); anchored = shifted so "
          "the mean score matches the closing spread / total (as live runs); sportsbook = nflverse closing moneylines, "
          "no-vig. Player and team lines below are the unanchored model. Ranges = the model's 25th-75th percentile.", "",
          "## Summary", "", "### Are the averages right? (unanchored, players who played)", "",
          "| stat | slot | n | model mean | real mean | bias |", "|---|---|---:|---:|---:|---:|"]
    P = [r for r in summ_rows if r[0] == "player"]
    T = [r for r in summ_rows if r[0] == "team"]
    for st in ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds", "rush_td", "targets", "rec", "rec_yds", "rec_td", "td"]:
        for sl in MAIN_SLOTS:
            z = [r for r in P if r[1] == st and r[9] == sl]
            if len(z) >= 10:
                m, y = np.mean([r[2] for r in z]), np.mean([r[3] for r in z])
                md.append(f"| {st} | {sl} | {len(z)} | {m:.2f} | {y:.2f} | {m - y:+.2f} |")
    md += ["", "| team stat | n | model mean | real mean | bias |", "|---|---:|---:|---:|---:|"]
    for k in TEAM_K:
        z = [r for r in T if r[1] == k]
        m, y = np.mean([r[2] for r in z]), np.mean([r[3] for r in z])
        md.append(f"| {k} | {len(z)} | {m:.1f} | {y:.1f} | {m - y:+.1f} |")
    md += ["", "### Are the ranges right? Share of real values inside the model's range", "",
           "Should be about 50% for 25-75 and 80% for 10-90. Players: mid-PIT (discrete stats). Teams: real value within the "
           "stored quantiles, inclusive, so small-count stats (sacks, turnovers) read high. TDs (mostly 0 / 1) read high by "
           "construction; their calibration is in the props report.", "",
           "| stat | n | inside 25-75 | inside 10-90 |", "|---|---:|---:|---:|"]
    for st in ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds", "targets", "rec", "rec_yds", "td"]:
        sls = RANGE_SLOTS["rush"] if st.startswith("rush") else (RANGE_SLOTS["rec"] if st in ("targets", "rec", "rec_yds") else MAIN_SLOTS)
        z = [r[8] for r in P if r[1] == st and r[9] in sls]
        if z:
            u = np.array(z)
            md.append(f"| {st} ({'/'.join(sls) if len(sls) < 7 else 'main slots'}) | {len(u)} | {((u >= .25) & (u <= .75)).mean():.0%} | {((u >= .1) & (u <= .9)).mean():.0%} |")
    for k in TEAM_K:
        z = [r for r in T if r[1] == k]
        i50 = np.mean([r[5] <= r[3] <= r[6] for r in z])
        i80 = np.mean([r[4] <= r[3] <= r[7] for r in z])
        md.append(f"| team {k} | {len(z)} | {i50:.0%} | {i80:.0%} |")
    md += ["", "### Are the win chances right?", "",
           "Both teams of every game (each game counted twice, once per side). Ties count as half a win.", "",
           "| win chance | games x sides | unanchored model: won | sportsbook: games x sides | sportsbook: won |", "|---|---:|---:|---:|---:|"]
    W = np.array(win_rows)
    pu_, pm_, pa2, y_ = (np.r_[W[:, i], 1 - W[:, i]] for i in range(4))
    bins = [0, .2, .35, .5, .65, .8, 1.0001]
    for lo, hi in zip(bins[:-1], bins[1:]):
        mu, mm = (pu_ >= lo) & (pu_ < hi), (pm_ >= lo) & (pm_ < hi)
        md.append(f"| {lo:.0%}-{min(hi, 1):.0%} | {mu.sum()} | {y_[mu].mean() if mu.any() else float('nan'):.0%} (avg {pu_[mu].mean() if mu.any() else float('nan'):.0%}) | "
                  f"{mm.sum()} | {y_[mm].mean() if mm.any() else float('nan'):.0%} (avg {pm_[mm].mean() if mm.any() else float('nan'):.0%}) |")
    yy = W[:, 3]
    for lab, p in (("unanchored model", W[:, 0]), ("anchored model", W[:, 2]), ("sportsbook", W[:, 1])):
        pc = np.clip(p, 1e-3, 1 - 1e-3)
        md.append("") if lab == "unanchored model" else None
        md.append(f"- {lab}: Brier {np.mean((p - yy) ** 2):.3f}, log loss {-np.mean(yy * np.log(pc) + (1 - yy) * np.log(1 - pc)):.3f} (home side, {len(yy)} games)")
    md += ["", "## Games", ""] + md_games
    return md


# --------------------------------------------------------------------------- steps 5-6: prop lines
MARKET_STAT = {"receiving_yards": "rec_yds", "receptions": "rec", "rushing_yards": "rush_yds", "rush_attempts": "rush_att",
               "passing_yards": "pass_yds", "pass_attempts": "pass_att", "completions": "pass_cmp", "passing_tds": "pass_td",
               "anytime_td": "td"}
QB_MARKETS = {"passing_yards", "pass_attempts", "completions", "passing_tds"}


def american_to_prob(a):
    a = np.asarray(a, float)
    return np.where(a < 0, -a / (-a + 100), 100 / (a + 100))


def american_payout(a):
    a = np.asarray(a, float)
    return np.where(a < 0, 100 / -a, a / 100)


def props_report() -> list[str]:
    import pandas as pd
    from nflsim import odds_feed as OF
    pr = pd.read_parquet(OF.PROPS_PQ)
    pr = pr[(pr["pull_kind"] == "closing") & ~pr["market_key"].str.endswith("_alternate")]
    pr = pr[pr["game_id"].str.slice(5, 7).astype(int).between(1, 7)]
    pred = load_pred("anchored").filter(pl.col("week").is_between(1, 7) & pl.col("player_id").is_not_null()).to_pandas()
    pred = pred.set_index(["game_id", "player_id", "stat"])
    act = actual_lines().to_pandas().set_index(["game_id", "player_id"])
    played = set(map(tuple, played_table().to_pandas()[["game_id", "player_id"]].to_numpy()))
    # per-book over/under at each line; consensus = the most common line across books; no-vig per book, then median
    two = pr[pr["market"] != "anytime_td"].copy()
    # overround per book from two-sided pairs (for the approximate anytime-TD de-vig)
    pairs = two.pivot_table(index=["pull_id", "book", "player_raw", "market", "point"], columns="side", values="price", aggfunc="first").dropna()
    pairs["ovr"] = american_to_prob(pairs["over"]) + american_to_prob(pairs["under"])
    book_ovr = pairs.groupby(level="book")["ovr"].median().to_dict()
    rows, unmatched = [], {"no_player_id": 0, "no_prediction": 0, "did_not_play": 0}
    for (gid, pid, mkt), x in pr.groupby(["game_id", "player_id", "market"], dropna=False):
        if pid is None or (isinstance(pid, float) and np.isnan(pid)):
            unmatched["no_player_id"] += x["player_raw"].nunique()
            continue
        st = MARKET_STAT[mkt]
        if (gid, pid, st) not in pred.index:
            unmatched["no_prediction"] += 1
            continue
        if (gid, pid) not in played:
            unmatched["did_not_play"] += 1
            continue
        pv = pred.loc[(gid, pid, st)]
        v, c = pv["values"], pv["counts"]
        y = float(act.loc[(gid, pid), st]) if (gid, pid) in act.index else 0.0
        if mkt == "anytime_td":
            ip = american_to_prob(x["price"].to_numpy())
            fair = ip / np.array([book_ovr.get(b, np.nan) for b in x["book"]])
            p_m = float(np.nanmedian(fair))
            pm_over = d_over(v, c, 0.5)[0]
            rows.append({"game_id": gid, "player_id": pid, "market": mkt, "week": int(gid[5:7]), "slot": pv["slot"],
                         "line": 0.5, "p_model": pm_over, "p_market": p_m, "y": float(y >= 1),
                         "pay_over": float(np.median(american_payout(x["price"].to_numpy()))), "pay_under": np.nan,
                         "n_books": x["book"].nunique()})
            continue
        line = x["point"].mode().iloc[0]
        z = x[x["point"] == line]
        pw = z.pivot_table(index="book", columns="side", values="price", aggfunc="first").dropna()
        if not len(pw) or "over" not in pw or "under" not in pw:
            continue
        po, pu = american_to_prob(pw["over"]), american_to_prob(pw["under"])
        p_mk = float(np.median(po / (po + pu)))
        o, u = d_over(v, c, line)
        if y == line:
            continue                                  # push: no outcome
        rows.append({"game_id": gid, "player_id": pid, "market": mkt, "week": int(gid[5:7]), "slot": pv["slot"], "line": line,
                     "p_model": o / max(o + u, 1e-9), "p_market": p_mk, "y": float(y > line),
                     "pay_over": float(np.median(american_payout(pw["over"].to_numpy()))),
                     "pay_under": float(np.median(american_payout(pw["under"].to_numpy()))), "n_books": len(pw)})
    R = pd.DataFrame(rows)
    md = ["# Blind props test, weeks 1-7: model vs closing prop lines (report only; locked predictions, anchored)", "",
          "Lines: the backfill's closing snapshots (4-9 min before kickoff, 10 books). Per player x market: the most common "
          "line across books; market probability = median over books of the no-vig over probability at that line. Model "
          "probability = P(over) from the locked distribution, pushes excluded (P(over) / (P(over) + P(under))). Players who "
          "played only (books void inactive players). Blend = 50/50 average of model and market probabilities (fixed, not fit). "
          "Hypothetical flat-bet ROI: 1 unit on the side the model favours, paid at the median over books of each book's "
          "closing payout (decimal odds - 1) for that side; "
          "results only, not a recommendation.", "",
          f"Matched {len(R)} player-markets; skipped: {unmatched}.", ""]
    eps = 1e-4

    def ll(p, y):
        p = np.clip(p, eps, 1 - eps)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
    for lab, (a, b) in (("weeks 1-7", (1, 7)),):
        md += [f"## {lab}: accuracy by market", "",
               "| market | n | log loss model | market | blend | Brier model | market | blend | over rate |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for mkt in list(MARKET_STAT):
            x = R[(R.market == mkt) & R.week.between(a, b)]
            if not len(x):
                continue
            y, pm, pk = x.y.to_numpy(), x.p_model.to_numpy(), x.p_market.to_numpy()
            bl = 0.5 * (pm + pk)
            note = " (QB: low sample)" if mkt in QB_MARKETS else (" (approx. de-vig, yes side only)" if mkt == "anytime_td" else "")
            md.append(f"| {mkt}{note} | {len(x)} | {ll(pm, y):.4f} | {ll(pk, y):.4f} | {ll(bl, y):.4f} | "
                      f"{np.mean((pm - y) ** 2):.4f} | {np.mean((pk - y) ** 2):.4f} | {np.mean((bl - y) ** 2):.4f} | {y.mean():.3f} |")
        md += ["", "## Disagreements: when the model differs from the market by X points, how often is the model's side right?", "",
               "d = model P(over) - market P(over). The model's side = over if d > 0, else under. 'Market says' = the market's "
               "probability for that same side. Two-sided markets only (anytime TD separately below).", "",
               "| market | abs(d) | n | model's side won | market said | hypothetical ROI |", "|---|---|---:|---:|---:|---:|"]
        edges = [0, 0.05, 0.10, 0.15, 0.20, 1.0]
        for mkt in [m for m in MARKET_STAT if m != "anytime_td"] + ["all two-sided"]:
            x = R[(R.market != "anytime_td") & R.week.between(a, b)] if mkt == "all two-sided" else R[(R.market == mkt) & R.week.between(a, b)]
            if not len(x):
                continue
            d = x.p_model - x.p_market
            for lo, hi in zip(edges[:-1], edges[1:]):
                m = (d.abs() >= lo) & (d.abs() < hi)
                if m.sum() == 0:
                    continue
                z = x[m]
                side_over = (z.p_model - z.p_market) > 0
                won = np.where(side_over, z.y, 1 - z.y)
                said = np.where(side_over, z.p_market, 1 - z.p_market)
                pay = np.where(side_over, z.pay_over, z.pay_under)
                roi = np.where(won == 1, pay, -1.0)
                md.append(f"| {mkt}{' (QB: low sample)' if mkt in QB_MARKETS else ''} | {lo:.0%}-{hi:.0%} | {m.sum()} | "
                          f"{won.mean():.1%} | {said.mean():.1%} | {roi.mean():+.1%} |")
        x = R[(R.market == "anytime_td") & R.week.between(a, b)]
        if len(x):
            md += ["", "### Anytime TD (yes side only, approximate de-vig: implied probability / the book's median two-sided "
                   "overround): model vs market on 'yes'", "", "| d = model - market | n | scored | market said | model said | ROI betting yes when d > 0 |",
                   "|---|---:|---:|---:|---:|---:|"]
            d = x.p_model - x.p_market
            for lo, hi in ((-1, -0.10), (-0.10, -0.05), (-0.05, 0), (0, 0.05), (0.05, 0.10), (0.10, 1)):
                m = (d >= lo) & (d < hi)
                if not m.any():
                    continue
                z = x[m]
                roi = np.where(z.y == 1, z.pay_over, -1.0).mean() if lo >= 0 else np.nan
                md.append(f"| {lo:+.0%} to {hi:+.0%} | {m.sum()} | {z.y.mean():.1%} | {z.p_market.mean():.1%} | {z.p_model.mean():.1%} | "
                          f"{'' if np.isnan(roi) else f'{roi:+.1%}'} |")
        md += ["", "## Coverage: unique player-markets compared per week", "", "| week | " + " | ".join(MARKET_STAT) + " | total |",
               "|---|" + "---:|" * (len(MARKET_STAT) + 1)]
        for w in range(1, 8):
            x = R[R.week == w]
            md.append(f"| {w} | " + " | ".join(str(int((x.market == m).sum())) for m in MARKET_STAT) + f" | {len(x)} |")
    return md


def compare() -> list[str]:
    """Averages by stat x slot (players who played, weeks 7-11, unanchored) and team totals: v1 lock vs v2 lock."""
    global LOCK
    res = {}
    for lab, lk in (("v1", LOCK_V1), ("v2", LOCK_V2)):
        LOCK = lk
        j = joined(load_pred("unanchored"))
        res[lab] = {(st, sl): (np.mean([d_mean(v, c) for v, c in zip(y["values"], y["counts"])]), y["actual"].mean(), y.height)
                    for (st, sl), y in j.group_by(["stat", "slot"]) if sl in MAIN_SLOTS}
        g = load_games("unanchored")
        res[lab]["team"] = {k: (g[f"home_{k}_mean"].to_list() + g[f"away_{k}_mean"].to_list()) for k in ("dropbacks", "rush_att", "total_yds", "points")}
    LOCK = LOCK_V2
    md = ["# Blind 2026 weeks 7-11, unanchored: averages before (v1) vs after (v2) the availability input fix", "",
          "Players who played; model mean = mean over the sims where the player is active. The player set differs between "
          "v1 and v2 (v2 drops players ruled out before kickoff, so their slots go to the players who actually played).", "",
          "| stat | slot | n v1 | model v1 | n v2 | model v2 | real (v2 set) | bias v1 | bias v2 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for st in ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds", "targets", "rec", "rec_yds", "td"]:
        for sl in MAIN_SLOTS:
            if st.startswith("pass") and sl != "QB1" or st in ("targets", "rec", "rec_yds") and sl == "QB1":
                continue
            a, b = res["v1"].get((st, sl)), res["v2"].get((st, sl))
            if not a or not b:
                continue
            md.append(f"| {st} | {sl} | {a[2]} | {a[0]:.2f} | {b[2]} | {b[0]:.2f} | {b[1]:.2f} | {a[0] - a[1]:+.2f} | {b[0] - b[1]:+.2f} |")
    md += ["", "| team stat (model mean per team-game) | v1 | v2 |", "|---|---:|---:|"]
    for k in res["v1"]["team"]:
        md.append(f"| {k} | {np.mean(res['v1']['team'][k]):.1f} | {np.mean(res['v2']['team'][k]):.1f} |")
    return md


def main(argv=None) -> int:
    global LOCK, SUFFIX
    a = argv or sys.argv[1:] or ["check"]
    cmd = a[0]
    if "--v2" in a:
        LOCK, SUFFIX = LOCK_V2, "_v2"
    if cmd == "check":
        md, out = check(), OUT / f"pbp_blind_2026_check{SUFFIX}.md"
    elif cmd == "games":
        md, out = games_report(), OUT / f"pbp_blind_2026_games_w07-11{SUFFIX}.md"
    elif cmd == "compare":
        md, out = compare(), OUT / "pbp_blind_2026_v1_vs_v2.md"
    else:
        md, out = props_report(), OUT / f"pbp_blind_2026_props_w01-07{SUFFIX}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(D.ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
