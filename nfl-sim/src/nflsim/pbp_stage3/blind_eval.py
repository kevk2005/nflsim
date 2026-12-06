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
    LAST["games"] = (summ_rows, win_rows)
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
INACTIVES_MIN = 90          # game-day inactives are announced about 90 minutes before kickoff
TIMING: dict = {}
SKIP: list = []
LAST: dict = {}
QB_MARKETS = {"passing_yards", "pass_attempts", "completions", "passing_tds"}


def american_to_prob(a):
    a = np.asarray(a, float)
    return np.where(a < 0, -a / (-a + 100), 100 / (a + 100))


def american_payout(a):
    a = np.asarray(a, float)
    return np.where(a < 0, 100 / -a, a / 100)


PROPS_WEEKS = (1, 7)      # weeks scored against closing lines (props_scoreboard sets it; default = the backfill weeks)


def props_report() -> list[str]:
    import pandas as pd
    from nflsim import odds_feed as OF
    pr = pd.read_parquet(OF.PROPS_PQ)
    pr = pr[(pr["pull_kind"] == "closing") & ~pr["market_key"].str.endswith("_alternate")]
    pr = pr[pr["game_id"].str.slice(5, 7).astype(int).between(1, 7)]
    # timing guard (user 2026-12-06): the v2 inputs use game-day inactives (announced ~90 min before kickoff), so a line
    # is only compared if its snapshot was taken after that point; earlier lines would be scored against information
    # the market did not have yet (none in weeks 1-7: all closing snapshots are 4-9 min before kickoff)
    ts = pr["snapshot_ts"].fillna(pr["pulled_at"])
    early = (pr["commence_time"] - ts).dt.total_seconds() / 60 > INACTIVES_MIN
    TIMING.clear()
    TIMING.update({"rows_before_inactives": int(early.sum()), "rows_kept": int((~early).sum()),
                   "mins_before_kickoff": [float((pr["commence_time"] - ts).dt.total_seconds().min() / 60),
                                           float((pr["commence_time"] - ts).dt.total_seconds().max() / 60)]})
    pr = pr[~early]
    # reviewed name aliases for the props test only (user 2026-12-06; data only, config/props_name_aliases.csv): a
    # book name that odds_feed.PlayerMapper left unmatched gets the reviewed player id when his team is in the game
    al = pd.read_csv(D.ROOT / "config" / "props_name_aliases.csv")
    amap = {(int(r.season), r.team, r.book_name): r.gsis_id for r in al.itertuples()}
    miss = pr["player_id"].isna()
    fill = [next((amap.get((int(g[:4]), t, nm)) for t in g.split("_")[2:4] if (int(g[:4]), t, nm) in amap), None)
            for g, nm in zip(pr.loc[miss, "game_id"], pr.loc[miss, "player_raw"])]
    pr = pr.copy()
    pr.loc[miss, "player_id"] = fill
    TIMING["alias_rows"] = int(pd.notna(pd.Series(fill, dtype=object)).sum())
    pred = load_pred("anchored").filter(pl.col("week").is_between(*PROPS_WEEKS) & pl.col("player_id").is_not_null()).to_pandas()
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
    SKIP.clear()
    for (gid, pid, mkt), x in pr.groupby(["game_id", "player_id", "market"], dropna=False):
        if pid is None or (isinstance(pid, float) and np.isnan(pid)):
            unmatched["no_player_id"] += x["player_raw"].nunique()
            SKIP.extend({"game_id": gid, "player_id": None, "player_raw": r, "market": mkt, "reason": "no_player_id"}
                        for r in x["player_raw"].unique())
            continue
        st = MARKET_STAT[mkt]
        if (gid, pid, st) not in pred.index:
            unmatched["no_prediction"] += 1
            SKIP.append({"game_id": gid, "player_id": pid, "player_raw": x["player_raw"].iloc[0], "market": mkt, "reason": "no_prediction"})
            continue
        if (gid, pid) not in played:
            unmatched["did_not_play"] += 1
            SKIP.append({"game_id": gid, "player_id": pid, "player_raw": x["player_raw"].iloc[0], "market": mkt, "reason": "did_not_play"})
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
    LAST["R"] = R
    md = ["# Blind props test, weeks 1-7: model vs closing prop lines (report only; locked predictions, anchored)", "",
          "Lines: the backfill's closing snapshots (4-9 min before kickoff, 10 books). Per player x market: the most common "
          "line across books; market probability = median over books of the no-vig over probability at that line. Model "
          "probability = P(over) from the locked distribution, pushes excluded (P(over) / (P(over) + P(under))). Players who "
          "played only (books void inactive players). Blend = 50/50 average of model and market probabilities (fixed, not fit). "
          "Hypothetical flat-bet ROI: 1 unit on the side the model favours, paid at the median over books of each book's "
          "closing payout (decimal odds - 1) for that side; "
          "results only, not a recommendation.", "",
          f"Matched {len(R)} player-markets; skipped: {unmatched}. Reviewed name aliases filled "
          f"{TIMING.get('alias_rows', 0)} line rows (config/props_name_aliases.csv).", ""]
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


def recon() -> list[str]:
    """Receiving reconciliation, weeks 7-11, unanchored, v2 lock: team totals summed over all receivers, and
    per-slot bias both conditional on the player being active (as in the game report) and unconditional
    (model mean x P(active) vs real, 0 if he did not play), every slot incl. overflow and unprojected players."""
    global LOCK
    LOCK = LOCK_V2
    p = load_pred("unanchored").filter(pl.col("week").is_between(7, 11))
    gids = p["game_id"].unique().to_list()
    p = p.with_columns(cmean=pl.struct("values", "counts").map_elements(lambda r: d_mean(r["values"], r["counts"]), return_dtype=pl.Float64))
    p = p.with_columns(umean=pl.col("cmean") * pl.col("p_active"))
    act = actual_lines().filter(pl.col("game_id").is_in(gids))
    pt = played_table().filter(pl.col("game_id").is_in(gids)).with_columns(did=pl.lit(True))
    pb = pl.read_parquet(D.RAW / "pbp" / "2026.parquet").filter(pl.col("game_id").is_in(gids) & pl.col("posteam").is_not_null()
                                                                 & (pl.col("two_point_attempt").fill_null(0) == 0))
    rt = pb.group_by("game_id", pl.col("posteam").alias("team")).agg(
        pass_att=((pl.col("play_type") == "pass") & (pl.col("sack").fill_null(0) == 0)).sum(),
        cmp=pl.col("complete_pass").fill_null(0).sum(),
        pass_yds=pl.col("passing_yards").fill_null(0).sum())
    ra = act.group_by("game_id", "team").agg(targets=pl.col("targets").sum(), rec=pl.col("rec").sum(), rec_yds=pl.col("rec_yds").sum())
    real = rt.join(ra, on=["game_id", "team"])
    g = load_games("unanchored")
    gt = pl.concat([g.select("game_id", pl.col(f"{s}_team").alias("team"), pl.col(f"{s}_pass_att_mean").alias("m_pass_att"),
                             pl.col(f"{s}_pass_yds_net_mean").alias("m_net")) for s in ("home", "away")])
    qb = p.filter(pl.col("slot").is_in(["QB1", "QB2"]) & pl.col("stat").is_in(["pass_cmp", "pass_yds", "pass_att"])).group_by(
        "game_id", "team", "stat").agg(pl.col("umean").sum()).pivot(on="stat", index=["game_id", "team"], values="umean")
    rc = p.filter(pl.col("stat").is_in(["targets", "rec", "rec_yds"])).group_by("game_id", "team", "stat").agg(
        pl.col("umean").sum()).pivot(on="stat", index=["game_id", "team"], values="umean")
    m = gt.join(qb, on=["game_id", "team"]).join(rc, on=["game_id", "team"]).join(real, on=["game_id", "team"])
    n = m.height
    md = ["# Receiving reconciliation, weeks 7-11, unanchored, v2 lock (report only)", "",
          f"{n} team-games. Model = mean over all sims (player means x P(active), summed over every slot incl. "
          "overflow slots RB3 / WR4+ / TE2+ / FB). Real: pbp (attempts, completions, passing yards) and player_stats "
          "(targets, receptions, receiving yards, summed over all players).", "",
          "## Team totals per team-game", "", "| stat | model | real | bias |", "|---|---:|---:|---:|"]
    # column names after the joins: model QB sums pass_att / pass_cmp / pass_yds; real pass_att_right, cmp, pass_yds_right
    rows = [("pass attempts (team)", m["m_pass_att"].mean(), m["pass_att_right"].mean()),
            ("pass attempts (QB1 + QB2)", m["pass_att"].mean(), m["pass_att_right"].mean()),
            ("targets (all receivers)", m["targets"].mean(), m["targets_right"].mean()),
            ("completions (QB1 + QB2)", m["pass_cmp"].mean(), m["cmp"].mean()),
            ("receptions (all receivers)", m["rec"].mean(), m["rec_right"].mean()),
            ("passing yards (QB1 + QB2, gross)", m["pass_yds"].mean(), m["pass_yds_right"].mean()),
            ("receiving yards (all receivers)", m["rec_yds"].mean(), m["rec_yds_right"].mean())]
    for lab, a, b in rows:
        if b is None:
            continue
        md.append(f"| {lab} | {a:.2f} | {b:.2f} | {a - b:+.2f} |")
    # per slot
    j = p.filter(pl.col("stat").is_in(["targets", "rec_yds"])).join(pt, on=["game_id", "player_id"], how="left").join(
        act.select("game_id", "player_id", "targets", pl.col("rec_yds").alias("ry")), on=["game_id", "player_id"], how="left")
    j = j.with_columns(real=pl.when(pl.col("stat") == "targets").then(pl.col("targets")).otherwise(pl.col("ry")).fill_null(0.0),
                       did=pl.col("did").fill_null(False))
    md += ["", "## By slot: receiving yards and targets per team-game", "",
           "Conditional = as in the game report: model mean over sims where the player is active, players who played, "
           "averaged per player-game. Unconditional = per team-game sums: model mean x P(active) vs his real value "
           "(0 if he did not play). Overflow slots (several players in one slot) count as one row with no player id; "
           "their real side is in 'unprojected'.", "",
           "| slot | rec yds: conditional bias (n) | rec yds model / real per team-game (unconditional) | bias | targets model / real | bias |",
           "|---|---|---|---:|---|---:|"]
    order = ["RB1", "RB2", "RB3", "FB", "WR1", "WR2", "WR3", "WR4", "WR5", "TE1", "TE2", "TE3", "QB1", "QB2"]
    tot = {"m_y": 0.0, "r_y": 0.0, "m_t": 0.0, "r_t": 0.0}
    for sl in order:
        y = j.filter((pl.col("slot") == sl) & (pl.col("stat") == "rec_yds"))
        t = j.filter((pl.col("slot") == sl) & (pl.col("stat") == "targets"))
        if not y.height:
            continue
        c = y.filter(pl.col("did") & pl.col("player_id").is_not_null())
        cb = f"{(c['cmean'] - c['real']).mean():+.1f} ({c.height})" if c.height else ""
        # real for overflow rows (null player id) is not attributable: leave real 0 there, counted in 'unprojected'
        my, ry = y["umean"].sum() / n, y.filter(pl.col("player_id").is_not_null())["real"].sum() / n
        mt, rtt = t["umean"].sum() / n, t.filter(pl.col("player_id").is_not_null())["real"].sum() / n
        tot["m_y"] += my; tot["r_y"] += ry; tot["m_t"] += mt; tot["r_t"] += rtt
        md.append(f"| {sl} | {cb} | {my:.1f} / {ry:.1f} | {my - ry:+.1f} | {mt:.2f} / {rtt:.2f} | {mt - rtt:+.2f} |")
    proj = p.filter(pl.col("player_id").is_not_null()).select("game_id", "player_id").unique()
    un = act.join(proj, on=["game_id", "player_id"], how="anti")
    uy, ut = un["rec_yds"].sum() / n, un["targets"].sum() / n
    md.append(f"| unprojected players (real only; incl. overflow-slot players) | | 0.0 / {uy:.1f} | {-uy:+.1f} | 0.00 / {ut:.2f} | {-ut:+.2f} |")
    md.append(f"| **total** | | {tot['m_y']:.1f} / {tot['r_y'] + uy:.1f} | {tot['m_y'] - tot['r_y'] - uy:+.1f} | "
              f"{tot['m_t']:.2f} / {tot['r_t'] + ut:.2f} | {tot['m_t'] - tot['r_t'] - ut:+.2f} |")
    return md


def _disagree_rows(x, edges=(0, 0.05, 0.10, 0.15, 0.20, 1.0)):
    out = []
    d = x.p_model - x.p_market
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (d.abs() >= lo) & (d.abs() < hi)
        if not m.any():
            continue
        z = x[m]
        so = (z.p_model - z.p_market) > 0
        won = np.where(so, z.y, 1 - z.y)
        said = np.where(so, z.p_market, 1 - z.p_market)
        roi = np.where(won == 1, np.where(so, z.pay_over, z.pay_under), -1.0)
        out.append((f"{lo:.0%}-{hi:.0%}", int(m.sum()), won.mean(), said.mean(), roi.mean()))
    return out


def props_full() -> list[str]:
    """Props report on the v2 lock, plus: v1 vs v2 side by side, skipped players, the 15-20% bucket, receiving
    markets by side, the timing rule and earlier-line (CLV) coverage."""
    import pandas as pd
    global LOCK
    LOCK = LOCK_V1
    props_report()
    R1, skip1 = LAST["R"].copy(), pd.DataFrame(SKIP)
    LOCK = LOCK_V2
    md = props_report()
    R2, skip2 = LAST["R"].copy(), pd.DataFrame(SKIP)
    md[0] = md[0].replace("locked predictions, anchored", "locked predictions v2 = pbp-blind-2026-w01-13-v2, anchored")
    eps = 1e-4

    def ll(p, y):
        p = np.clip(p, eps, 1 - eps)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
    md += ["", "## Before vs after the availability fix (v1 = pbp-blind-2026-w01-13, v2 = ...-v2), same closing lines", "",
           "Each version on its own matched set (v2 prices players v1 had no prediction for, and the other way round). "
           "Market log loss shown for each set.", "",
           "| market | n v1 | LL model v1 | LL market (v1 set) | n v2 | LL model v2 | LL market (v2 set) | blend v2 | model - market v1 | v2 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for mkt in MARKET_STAT:
        a, b = R1[R1.market == mkt], R2[R2.market == mkt]
        if not len(a) or not len(b):
            continue
        l1, k1, l2, k2 = ll(a.p_model, a.y), ll(a.p_market, a.y), ll(b.p_model, b.y), ll(b.p_market, b.y)
        md.append(f"| {mkt}{' (QB: low sample)' if mkt in QB_MARKETS else ''} | {len(a)} | {l1:.4f} | {k1:.4f} | {len(b)} | {l2:.4f} | "
                  f"{k2:.4f} | {ll(0.5 * (b.p_model + b.p_market), b.y):.4f} | {l1 - k1:+.4f} | {l2 - k2:+.4f} |")
    md += ["", "Disagreement buckets, all two-sided markets, v1 vs v2:", "",
           "| abs(d) | n v1 | model side won v1 | ROI v1 | n v2 | model side won v2 | market said v2 | ROI v2 |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    t1 = {r[0]: r for r in _disagree_rows(R1[R1.market != "anytime_td"])}
    for r in _disagree_rows(R2[R2.market != "anytime_td"]):
        q = t1.get(r[0], ("", 0, np.nan, np.nan, np.nan))
        md.append(f"| {r[0]} | {q[1]} | {q[2]:.1%} | {q[4]:+.1%} | {r[1]} | {r[2]:.1%} | {r[3]:.1%} | {r[4]:+.1%} |")
    # skipped players
    md += ["", "## Skipped player-markets (v2)", "",
           "no_player_id: the line's player name did not match a player id; no_prediction: matched, but the locked v2 "
           "predictions have no row for him (not in the pregame player set, or in an overflow slot shared by several "
           "players, which is priced as a sum and cannot be used for one player); did_not_play: void at the book.", ""]
    if len(skip2):
        rs = pl.read_parquet(D.PROCESSED / "stage3_roles_status.parquet").select("game_id", "player_id", "position").to_pandas()
        pa = load_pred("anchored").filter(pl.col("player_id").is_null()).select("game_id", "team", "slot").unique().to_pandas()
        sk = skip2.merge(rs, on=["game_id", "player_id"], how="left")
        pt = set(map(tuple, played_table().to_pandas()[["game_id", "player_id"]].to_numpy()))
        sk["played"] = [(g, p) in pt for g, p in zip(sk.game_id, sk.player_id)]
        sk["why"] = np.where(sk.reason != "no_prediction", sk.reason,
                             np.where(sk.position.isna(), "no_prediction: not in pregame player set",
                                      np.where(sk.position == "QB", "no_prediction: QB not the starter (QB2+)",
                                               "no_prediction: in an overflow slot (RB3+/WR4+/TE2+ shared)")))
        g = sk.groupby(["why", "market"]).agg(n=("market", "size"), played=("played", "sum")).reset_index()
        md += ["| reason | market | n | of them played |", "|---|---|---:|---:|"]
        md += [f"| {r.why} | {r.market} | {r.n} | {int(r.played)} |" for r in g.itertuples()]
        nn = sk[sk.reason == "no_player_id"].player_raw.value_counts().head(12)
        md += ["", "Most frequent unmatched names: " + ", ".join(f"{k} ({v})" for k, v in nn.items())]
        del pa
    # the 15-20% bucket
    x = R2[R2.market != "anytime_td"].copy()
    x["d"] = x.p_model - x.p_market
    b = x[(x.d.abs() >= 0.15) & (x.d.abs() < 0.20)].copy()
    b["side"] = np.where(b.d > 0, "model over", "model under")
    b["won"] = np.where(b.d > 0, b.y, 1 - b.y)
    md += ["", "## The 15-20% disagreement bucket (v2), broken down", "",
           "Is the low hit rate concentrated somewhere? Model side won, by market / side / week / slot.", "",
           "| split | value | n | model side won |", "|---|---|---:|---:|"]
    for col in ("market", "side", "week", "slot"):
        for k, z in b.groupby(col):
            md.append(f"| {col} | {k} | {len(z)} | {z.won.mean():.1%} |")
    nb = len(b)
    se = np.sqrt(0.25 / max(nb, 1))
    md.append(f"\nAll: n {nb}, won {b.won.mean():.1%} (binomial SE about {se:.1%} around 50%). Neighbouring buckets 10-15% "
              f"and 20%+ are in the table above.")
    # receiving by side
    md += ["", "## Receiving markets by side (v2): when the model favours over vs under", "",
           "| market | model side | abs(d) | n | model side won | market said | ROI |", "|---|---|---|---:|---:|---:|---:|"]
    for mkt in ("receiving_yards", "receptions"):
        z = R2[R2.market == mkt]
        for lab, m in (("over", z.p_model > z.p_market), ("under", z.p_model <= z.p_market)):
            for r in _disagree_rows(z[m]):
                md.append(f"| {mkt} | {lab} | {r[0]} | {r[1]} | {r[2]:.1%} | {r[3]:.1%} | {r[4]:+.1%} |")
    # timing / CLV
    md += ["", "## Timing rule and earlier lines (CLV)", "",
           "When each availability source is public (relative to kickoff): reserve lists (IR / PUP / NFI / suspension) "
           "from the transaction, normally days before and at the latest the day before (roster moves by 4 pm ET the day "
           "before the game; the weekly roster file records the status for that week); Out / Doubtful from the final "
           "injury report (Friday for Sunday games, the day before for Thursday / Monday / Saturday games); game-day "
           "inactives about 90 minutes before kickoff. The v2 predictions use all three, so they may only be compared "
           f"with lines taken after the inactive announcement (>= kickoff - {INACTIVES_MIN} min). Rows kept: "
           f"{TIMING.get('rows_kept')}; rows dropped as earlier: {TIMING.get('rows_before_inactives')}; snapshot range "
           f"{TIMING.get('mins_before_kickoff', [0, 0])[0]:.1f} to {TIMING.get('mins_before_kickoff', [0, 0])[1]:.1f} min before kickoff.",
           "", "Earliest-line / CLV: weeks 1-7 have only these closing snapshots (plus early live lines for one game), so "
           "closing-line value cannot be measured here. Any test against earlier lines (Tuesday / 60-90 min pulls, weeks "
           "8+) must use predictions built only from what was public at that line's time: the Tuesday table "
           "(stage3/tuesday.py, no injury report) for Tuesday lines; reserve lists + the final report but no inactives "
           "for lines before kickoff - 90 min."]
    return md


BT = {"v2.1": D.ROOT / "diagnostics" / "stage3" / "backtest_v21" / "predictions",
      "v2.2 refit": D.ROOT / "diagnostics" / "stage3" / "backtest_v22refit" / "predictions",
      "v2.2 old fit": LOCK_V2}
# v2.3 step 2 (docs/v23_catch_rate_plan.md): `blind_eval backtest --v23` compares v2.2 refit (+ V1: receptions and
# yards bit-identical) with C1 / C2 on the weeks 1-7 props; report diagnostics/pbp_backtest_2026_v23_catch_rate.md
# Reference run (user 2026-12-06): `blind_eval backtest --v1` puts the frozen v1 engine next to v2.1 and v2.2 refit;
# report diagnostics/pbp_backtest_2026_v1_v21_v22refit.md
BT_V1 = {"v1": D.ROOT / "diagnostics" / "stage3" / "backtest_v1" / "predictions",
         "v2.1": BT["v2.1"], "v2.2 refit": BT["v2.2 refit"]}
BT_V23 = {"v2.2 refit + V1": BT["v2.2 refit"],
          "C1": D.ROOT / "diagnostics" / "stage3" / "backtest_v22refit_c1" / "predictions",
          "C2": D.ROOT / "diagnostics" / "stage3" / "backtest_v22refit_c2" / "predictions"}


def backtest_report(bt=None) -> list[str]:
    """2026 BACKTEST (user 2026-12-06; run after the games, not blind; report only): v2.1 vs v2.2 refit (2023-25 fit
    with corrected 2025 availability), both on the corrected 2026 player set; v2.2 old fit = the blind v2 lock, for
    reference. Weeks 7-11 game report and weeks 1-7 props, side by side."""
    global LOCK, SUFFIX
    res = {}
    bt = bt or BT
    for lab, lk in bt.items():
        LOCK, SUFFIX = lk, "_v2"
        gm = games_report()
        if bt is BT and lab != "v2.2 old fit":
            (OUT / f"pbp_backtest_2026_games_w07-11_{lab.replace(' ', '_').replace('.', '')}.md").write_text(
                "\n".join(["**BACKTEST (run after the games, not blind): " + lab + "**", ""] + gm) + "\n", encoding="utf-8")
        summ, win = LAST["games"]
        props_report()
        res[lab] = {"summ": summ, "win": np.array(win), "R": LAST["R"].copy()}
    LOCK, SUFFIX = LOCK_V1, ""
    labs = list(bt)
    eps = 1e-4

    def ll(p, y):
        p = np.clip(np.asarray(p, float), eps, 1 - eps)
        y = np.asarray(y, float)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
    md = ["# 2026 BACKTEST, v2.1 vs v2.2 refit (report only; run after the games, NOT a blind test; nothing tuned on 2026)", "",
          "v2.2 refit = pbp-v2.2-method (shared factor 0.047 + catch-up CU[12]) on config/holdout/pbp_engine_2026_v22.toml "
          "(2023-25 refit with corrected 2025 availability, diagnostics/pbp_v22_refit.md). v2.1 = Stage 3 v2.1 model "
          "(remeasure variant plain_av_dir_pm_rs, as in the holdout check) on its game config pbp_engine_2026.toml. "
          "Both on the corrected 2026 player set (roster status != ACT or Out / Doubtful removed), weeks 1-13, 1000 sims "
          "per game, anchored to the schedule lines (weeks 1-13) and unanchored (weeks 7-11). v2.2 old fit = the blind v2 "
          "lock (pbp-blind-2026-w01-13-v2: v2.2 on the old game config), for reference. The game config's 2023-25 fit "
          "has no 2026 game; the Stage 3 settings are 2019-24 or earlier.", "",
          "## Weeks 7-11 game report", "", "### Averages, players who played (unanchored): bias = model - real", "",
          "| stat | slot | n | real | " + " | ".join(f"bias {x}" for x in labs) + " |", "|---|---|---:|---:|" + "---:|" * len(labs)]
    for st in ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds", "rush_td", "targets", "rec", "rec_yds", "rec_td", "td"]:
        for sl in MAIN_SLOTS:
            cells, n0, y0 = [], None, None
            for lab in labs:
                z = [r for r in res[lab]["summ"] if r[0] == "player" and r[1] == st and r[9] == sl]
                if len(z) < 10:
                    cells.append("")
                    continue
                m, y = np.mean([r[2] for r in z]), np.mean([r[3] for r in z])
                cells.append(f"{m - y:+.2f}")
                if lab == "v2.2 refit" or (lab == labs[0] and "v2.2 refit" not in labs):
                    n0, y0 = len(z), y
            if n0:
                md.append(f"| {st} | {sl} | {n0} | {y0:.2f} | " + " | ".join(cells) + " |")
    md += ["", "| team stat | n | real | " + " | ".join(f"bias {x}" for x in labs) + " |", "|---|---:|---:|" + "---:|" * len(labs)]
    for k in TEAM_K:
        cells = []
        for lab in labs:
            z = [r for r in res[lab]["summ"] if r[0] == "team" and r[1] == k]
            cells.append(f"{np.mean([r[2] for r in z]) - np.mean([r[3] for r in z]):+.1f}")
        md.append(f"| {k} | {len(z)} | {np.mean([r[3] for r in z]):.1f} | " + " | ".join(cells) + " |")
    md += ["", "### Range coverage: share of real values inside the model's 25-75 / 10-90 range (target 50% / 80%)", "",
           "| stat | n | " + " | ".join(f"{x} 25-75 / 10-90" for x in labs) + " |", "|---|---:|" + "---|" * len(labs)]
    for st in ["pass_att", "pass_yds", "rush_att", "rush_yds", "targets", "rec", "rec_yds"]:
        sls = RANGE_SLOTS["rush"] if st.startswith("rush") else (RANGE_SLOTS["rec"] if st in ("targets", "rec", "rec_yds") else MAIN_SLOTS)
        cells, n0 = [], 0
        for lab in labs:
            u = np.array([r[8] for r in res[lab]["summ"] if r[0] == "player" and r[1] == st and r[9] in sls])
            n0 = max(n0, len(u))
            cells.append(f"{((u >= .25) & (u <= .75)).mean():.0%} / {((u >= .1) & (u <= .9)).mean():.0%}" if len(u) else "")
        md.append(f"| {st} | {n0} | " + " | ".join(cells) + " |")
    for k in TEAM_K:
        cells = []
        for lab in labs:
            z = [r for r in res[lab]["summ"] if r[0] == "team" and r[1] == k]
            cells.append(f"{np.mean([r[5] <= r[3] <= r[6] for r in z]):.0%} / {np.mean([r[4] <= r[3] <= r[7] for r in z]):.0%}")
        md.append(f"| team {k} | {len(z)} | " + " | ".join(cells) + " |")
    md += ["", "### Win chance (home side; ties = half)", "", "| version | games | Brier unanchored | Brier anchored | Brier sportsbook |", "|---|---:|---:|---:|---:|"]
    for lab in labs:
        W = res[lab]["win"]
        yy = W[:, 3]
        md.append(f"| {lab} | {len(yy)} | {np.mean((W[:, 0] - yy) ** 2):.4f} | {np.mean((W[:, 2] - yy) ** 2):.4f} | {np.mean((W[:, 1] - yy) ** 2):.4f} |")
    md += ["", "## Weeks 1-7 props vs closing lines (anchored predictions)", "",
           "Each version on its own matched set; market log loss shown per set. Lower is better; model - market > 0 = the "
           "market is better.", "",
           "| market | " + " | ".join(f"n {x} | model - market {x} | blend - market {x}" for x in labs) + " |",
           "|---|" + "---:|---:|---:|" * len(labs)]
    for mkt in MARKET_STAT:
        cells = []
        for lab in labs:
            x = res[lab]["R"]
            x = x[x.market == mkt]
            if not len(x):
                cells += ["", "", ""]
                continue
            lk = ll(x.p_market, x.y)
            cells += [str(len(x)), f"{ll(x.p_model, x.y) - lk:+.4f}", f"{ll(0.5 * (x.p_model + x.p_market), x.y) - lk:+.4f}"]
        md.append(f"| {mkt}{' (QB: low sample)' if mkt in QB_MARKETS else ''} | " + " | ".join(cells) + " |")
    md += ["", "### Receiving markets by the side the model favours", "",
           "Model side = over if model P(over) > market P(over), else under. Won = share of player-markets where that side "
           "won (pushes excluded). Results only, no recommendation.", "",
           "| market | side | " + " | ".join(f"n {x} | won {x} | model - market LL {x}" for x in labs) + " |",
           "|---|---|" + "---:|---:|---:|" * len(labs)]
    for mkt in ("receiving_yards", "receptions"):
        for side in ("over", "under"):
            cells = []
            for lab in labs:
                z = res[lab]["R"]
                z = z[z.market == mkt]
                z = z[(z.p_model > z.p_market) if side == "over" else (z.p_model <= z.p_market)]
                won = (z.y if side == "over" else 1 - z.y).mean() if len(z) else np.nan
                cells += [str(len(z)), f"{won:.1%}", f"{ll(z.p_model, z.y) - ll(z.p_market, z.y):+.4f}" if len(z) else ""]
            md.append(f"| {mkt} | {side} | " + " | ".join(cells) + " |")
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
    elif cmd == "recon":
        md, out = recon(), OUT / "pbp_blind_2026_receiving_recon.md"
    elif cmd == "compare":
        md, out = compare(), OUT / "pbp_blind_2026_v1_vs_v2.md"
    elif cmd == "backtest" and "--v1" in a:
        md, out = backtest_report(BT_V1), OUT / "pbp_backtest_2026_v1_v21_v22refit.md"
        md[0] = ("# 2026 BACKTEST, v1 vs v2.1 vs v2.2 refit (report only; run after the games, NOT a blind test; nothing "
                 "tuned on 2026)")
        md[2] = ("v1 = the frozen forward-v1 engine (pbp-forward-v1; Stage 2 engine, no Stage 3 usage / availability "
                 "model; remeasure model v1 = usage None; engine code differs from the tag only by the off-by-default "
                 "v2.3 target fix) on v2.1's game config config/holdout/pbp_engine_2026.toml (2023-25 fit, data before "
                 "2026-09-01). v2.1 = plain_av_dir_pm_rs on the same config; v2.2 refit = pbp-v2.2-method on "
                 "config/holdout/pbp_engine_2026_v22.toml. All three: team ratings / tendencies walk-forward per game, "
                 "anchored to the schedule lines (weeks 1-13) and unanchored (weeks 7-11), 1000 sims per game, and the "
                 "same corrected 2026 player-to-slot mapping (roster status != ACT or Out / Doubtful removed). Live v1 "
                 "maps players from the raw depth chart (reserve-list 'ghosts' possible); here it gets the corrected "
                 "mapping, so this compares the models on equal inputs, not v1 as it would have run live.")
    elif cmd == "backtest" and "--v23" in a:
        md, out = backtest_report(BT_V23), OUT / "pbp_backtest_2026_v23_catch_rate.md"
        md[0] = ("# 2026 BACKTEST, v2.3 step 2 catch-rate fix: v2.2 refit + V1 vs C1 / C2 (report only; run after the "
                 "games, NOT a blind test; nothing tuned on 2026)")
        md[2] = ("All three on config/holdout/pbp_engine_2026_v22.toml (2023-25 refit) and the corrected 2026 player set, "
                 "1000 sims per game, anchored weeks 1-13 / unanchored weeks 7-11. v2.2 refit + V1 = the existing v2.2 "
                 "refit backtest (V1 leaves every stat but targets bit-identical; targets columns here are v2.2's). C1 / C2 "
                 "= v2.2 refit + V1 + the catch-rate variants of docs/v23_catch_rate_plan.md with the holdout-split values "
                 "(config [catch_rate_v23].ho, fit on the 2025 holdout run; nothing from 2026).")
    elif cmd == "backtest":
        md, out = backtest_report(), OUT / "pbp_backtest_2026_v21_vs_v22refit.md"
    elif cmd == "props_full":
        md, out = props_full(), OUT / "pbp_blind_2026_props_w01-07_v2.md"
    else:
        md, out = props_report(), OUT / f"pbp_blind_2026_props_w01-07{SUFFIX}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(D.ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
