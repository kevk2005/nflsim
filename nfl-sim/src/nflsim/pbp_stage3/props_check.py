"""Stage 3 item 2, steps 1-2: how wide are the sim's prop distributions vs real outcomes, and at which layer
(team volume, player share, efficiency) are they too narrow?  python -m nflsim.pbp_stage3.props_check [--mode screen]

Games: QB-change games (the on_s3 job: Stage 3 QB term, equal anchor split) and the fixed sample of
regular-starter games (ctl_s2), both with their cached anchor shifts (no anchor solves here). 2019-24 only;
2019-22 and 2023-24 are reported apart. Slots map to real players by the pregame depth chart
(forward.depth_slots: the chart rank, closed up for players ruled out); QB1 is the actual starter.

Per (team-game, stat) the worker returns the sim mean and variance, the 10th / 90th percentiles and the sim
CDF at the actual value: F(y-) = P(X < y) and F(y) = P(X <= y). The report turns these into
- randomized PIT u = F(y-) + V (F(y) - F(y-)), V ~ U(0, 1): uniform if calibrated, ties included. PIT 10-90
  coverage = share of u in [0.1, 0.9] (0.80 if calibrated, also for counts);
- variance ratio VR = mean (y - sim mean)^2 / mean sim variance (1 if calibrated; > 1 = too narrow);
- calibration slope of y on the sim mean (1 if the game-to-game spread of the means is right).
Ratios (shares, yards per target / carry / dropback) use the sims where the denominator is > 0, and the
team-games where the real denominator is > 0.
Writes diagnostics/stage3/<mode>/props_<group>.parquet and diagnostics/pbp_stage3_props_width[_screen].md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import time

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.engine import PS, SLOTS, TS, simulate
from nflsim.pbp_engine.forward import depth_slots

from . import backtest as B

GROUPS = {"chg": "on_s3", "ctl": "ctl_s2"}   # props group -> backtest job whose games and anchor it uses
if B.HOLDOUT:                                  # 2025-26 holdout: one group, every played game
    GROUPS = {"ho": "ho_all"}
SL = {s: SLOTS.index(s) for s in ("QB1", "RB1", "RB2", "WR1", "WR2", "WR3", "TE1")}
RUSH_SLOTS = list(range(len(SLOTS)))
from . import walkforward as _WF
FIT, CHECK = _WF.fit((2019, 2020, 2021, 2022)), _WF.check((2023, 2024))
MD = ROOT / "diagnostics" / "pbp_stage3_props_width.md"

# stat -> (layer, position group)
LAYER = {}
for st in ("team_dropbacks", "team_designed_runs", "team_plays", "team_pass_rate", "team_targets", "team_pass_att",
           "team_sacks"):
    LAYER[st] = ("volume", "team")
LAYER["team_yds_per_dropback"] = ("efficiency", "team")
LAYER["team_pass_yds"] = ("outcome", "team")
LAYER["team_points"] = ("outcome", "team")
for st in ("pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds"):
    LAYER[f"QB1_{st}"] = ("outcome", "QB")
LAYER["QB1_att_share"] = ("share", "QB")
LAYER["QB1_yds_per_att"] = ("efficiency", "QB")
for s in ("RB1", "RB2"):
    for st in ("rush_att", "rush_yds", "rush_td", "targets", "rec", "rec_yds", "rec_td"):
        LAYER[f"{s}_{st}"] = ("outcome", "RB")
    LAYER[f"{s}_carry_share"] = ("share", "RB")
    LAYER[f"{s}_target_share"] = ("share", "RB")
    LAYER[f"{s}_yds_per_carry"] = ("efficiency", "RB")
for s in ("WR1", "WR2", "WR3", "TE1"):
    for st in ("targets", "rec", "rec_yds", "rec_td"):
        LAYER[f"{s}_{st}"] = ("outcome", "WR/TE")
    LAYER[f"{s}_target_share"] = ("share", "WR/TE")
    LAYER[f"{s}_yds_per_target"] = ("efficiency", "WR/TE")
STATS = list(LAYER)


def _ratio(a, b):
    return np.where(b > 0, a / np.maximum(b, 1e-9), np.nan)


def sim_stats(PL: np.ndarray, TM: np.ndarray, side: int) -> dict:
    """Per-sim values of every STATS entry for one team. PL (sims, 2, slots, stats), TM (sims, 2, team stats)."""
    p = PL[:, side]
    t = TM[:, side]
    v = {}
    db = t[:, TS["dropbacks"]]
    dr = t[:, TS["rush_att"]] - t[:, TS["scrambles"]]
    tgt = p[:, :, PS["targets"]].sum(1)
    att = p[:, :, PS["pass_att"]].sum(1)
    v.update(team_dropbacks=db, team_designed_runs=dr, team_plays=db + dr, team_pass_rate=_ratio(db, db + dr),
             team_targets=tgt, team_pass_att=att, team_pass_yds=p[:, :, PS["pass_yds"]].sum(1),
             team_yds_per_dropback=_ratio(p[:, :, PS["pass_yds"]].sum(1) - t[:, TS["sack_yds"]], db),
             team_points=t[:, TS["points"]], team_sacks=t[:, TS["sacks"]])
    q = p[:, SL["QB1"]]
    for st in ("pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds"):
        v[f"QB1_{st}"] = q[:, PS[st]]
    v["QB1_att_share"] = _ratio(q[:, PS["pass_att"]], att)
    v["QB1_yds_per_att"] = _ratio(q[:, PS["pass_yds"]], q[:, PS["pass_att"]])
    for s in ("RB1", "RB2"):
        x = p[:, SL[s]]
        for st in ("rush_att", "rush_yds", "rush_td", "targets", "rec", "rec_yds", "rec_td"):
            v[f"{s}_{st}"] = x[:, PS[st]]
        v[f"{s}_carry_share"] = _ratio(x[:, PS["rush_att"]], dr)
        v[f"{s}_target_share"] = _ratio(x[:, PS["targets"]], tgt)
        v[f"{s}_yds_per_carry"] = _ratio(x[:, PS["rush_yds"]], x[:, PS["rush_att"]])
    for s in ("WR1", "WR2", "WR3", "TE1"):
        x = p[:, SL[s]]
        for st in ("targets", "rec", "rec_yds", "rec_td"):
            v[f"{s}_{st}"] = x[:, PS[st]]
        v[f"{s}_target_share"] = _ratio(x[:, PS["targets"]], tgt)
        v[f"{s}_yds_per_target"] = _ratio(x[:, PS["rec_yds"]], x[:, PS["targets"]])
    return v


def _summ(x: np.ndarray, y: float | None) -> tuple:
    x = x[np.isfinite(x)]
    if len(x) < 10:
        return (np.nan,) * 7
    if y is None or not np.isfinite(y):
        lo = hi = np.nan
    else:
        lo, hi = float((x < y).mean()), float((x <= y).mean())
    p10, p90 = np.percentile(x, [10, 90])
    return float(x.mean()), float(x.var()), float(p10), float(p90), lo, hi, len(x)


def _w_props(items, sims, flag):
    """items = [(game row, seeds, Rg, [actuals side 0, actuals side 1])] -> per game, per side: stat -> summary."""
    seeds = np.concatenate([it[1] for it in items])
    Rr = np.concatenate([np.repeat(it[2][None], sims, axis=0) for it in items])
    r = simulate(seeds=seeds, params=B._P, ratings=Rr, playoff=flag, log_sample=0, record_snaps=False, record_usage=False)
    out = []
    for k, it in enumerate(items):
        sl = slice(k * sims, (k + 1) * sims)
        sides = []
        for side in (0, 1):
            v = sim_stats(r.player[sl], r.team[sl], side)
            sides.append({st: _summ(x, it[3][side].get(st)) for st, x in v.items()})
        out.append((it[0], sides))
    return out


# --------------------------------------------------------------------------- real outcomes
def actuals(game_ids: list[str], slots: pl.DataFrame | None = None) -> pl.DataFrame:
    """Long table (game_id, team, stat, actual, slot player snap share bucket)."""
    seasons = sorted({int(g[:4]) for g in game_ids})
    tg = TR.add_qb_flags(TR.load_team_games()).filter(pl.col("game_id").is_in(game_ids)).select(
        "game_id", pl.col("posteam").alias("team"), "starter",
        team_dropbacks=pl.col("db_n0") + pl.col("db_n1") + pl.col("bk_n0") + pl.col("bk_n1"),
        team_designed_runs=pl.col("run_n0") + pl.col("run_n1"))
    ps = pl.concat([pl.read_parquet(D.RAW / "player_stats" / f"{s}.parquet",
                                    columns=["game_id", "player_id", "team", "attempts", "completions", "passing_yards",
                                             "passing_tds", "passing_interceptions", "carries", "rushing_yards",
                                             "targets", "receptions", "receiving_yards", "sack_yards_lost", "sacks_suffered", "rushing_tds",
                                             "receiving_tds"])
                    for s in seasons], how="diagonal_relaxed").filter(pl.col("game_id").is_in(game_ids)).fill_null(0)
    team = ps.group_by(["game_id", "team"]).agg(team_targets=pl.col("targets").sum(), team_pass_att=pl.col("attempts").sum(),
                                              team_pass_yds=pl.col("passing_yards").sum(), sack_yds=pl.col("sack_yards_lost").sum(),
                                              team_sacks=pl.col("sacks_suffered").sum())   # negative: yards lost
    slots = (depth_slots(game_ids) if slots is None else slots).select("game_id", "team", "player_id", "slot")
    slot_tbl = slots
    qb = tg.select("game_id", "team", pl.col("starter").alias("player_id"), slot=pl.lit("QB1"))
    slots = pl.concat([slots.filter(pl.col("slot") != "QB1"), qb.drop_nulls("player_id")])
    snaps = snap_counts(seasons, game_ids, slot_tbl)
    a = slots.join(ps.drop("team"), on=["game_id", "player_id"], how="left").fill_null(0).join(
        snaps, on=["game_id", "player_id"], how="left")
    t = tg.join(team, on=["game_id", "team"], how="left")
    rows = []
    sch = S.schedule(seasons, types=("REG", "WC", "DIV", "CON", "SB")).filter(pl.col("game_id").is_in(game_ids))
    pts = {}
    for g, h, a_, hs, as_ in zip(sch["game_id"], sch["home_team"], sch["away_team"], sch["home_score"], sch["away_score"]):
        pts[(g, h)], pts[(g, a_)] = hs, as_
    tm = {(r["game_id"], r["team"]): r for r in t.iter_rows(named=True)}
    for (g, tt), r in tm.items():
        db, dr = r["team_dropbacks"], r["team_designed_runs"]
        tv = {"team_dropbacks": db, "team_designed_runs": dr, "team_plays": db + dr,
              "team_pass_rate": db / (db + dr) if db + dr else None, "team_targets": r["team_targets"],
              "team_pass_att": r["team_pass_att"], "team_pass_yds": r["team_pass_yds"],
              "team_yds_per_dropback": (r["team_pass_yds"] + (r["sack_yds"] or 0)) / db if db else None,
              "team_points": pts.get((g, tt)), "team_sacks": r["team_sacks"]}
        rows += [(g, tt, k, v, None) for k, v in tv.items()]
    for r in a.iter_rows(named=True):
        s, key = r["slot"], (r["game_id"], r["team"])
        if s not in SL or key not in tm:
            continue
        T = tm[key]
        sh = r["snap_share"]
        bucket = "none" if not sh else ("low" if sh < 0.35 else "normal")
        st = {}
        if s == "QB1":
            st = {"pass_att": r["attempts"], "pass_cmp": r["completions"], "pass_yds": r["passing_yards"],
                  "pass_td": r["passing_tds"], "pass_int": r["passing_interceptions"], "rush_att": r["carries"],
                  "rush_yds": r["rushing_yards"],
                  "att_share": r["attempts"] / T["team_pass_att"] if T["team_pass_att"] else None,
                  "yds_per_att": r["passing_yards"] / r["attempts"] if r["attempts"] else None}
        elif s.startswith("RB"):
            st = {"rush_att": r["carries"], "rush_yds": r["rushing_yards"], "rush_td": r["rushing_tds"],
                  "targets": r["targets"], "rec": r["receptions"], "rec_yds": r["receiving_yards"],
                  "rec_td": r["receiving_tds"],
                  "carry_share": r["carries"] / T["team_designed_runs"] if T["team_designed_runs"] else None,
                  "target_share": r["targets"] / T["team_targets"] if T["team_targets"] else None,
                  "yds_per_carry": r["rushing_yards"] / r["carries"] if r["carries"] else None}
        else:
            st = {"targets": r["targets"], "rec": r["receptions"], "rec_yds": r["receiving_yards"],
                  "rec_td": r["receiving_tds"],
                  "target_share": r["targets"] / T["team_targets"] if T["team_targets"] else None,
                  "yds_per_target": r["receiving_yards"] / r["targets"] if r["targets"] else None}
        rows += [(r["game_id"], r["team"], f"{s}_{k}", v, bucket) for k, v in st.items()]
    # CAVEAT (2026-12-06, docs/workflow.md "Evaluation data caveats"): 2026 has no participation / snap data, so every
    # 2026 row has played == "none". A filter played != "none" silently drops all of 2026 (step 1's "holdout 2025-26"
    # slot table was 2025 only); for 2026 use all slot rows and label it.
    return pl.DataFrame(rows, schema={"game_id": pl.String, "team": pl.String, "stat": pl.String, "actual": pl.Float64,
                                      "played": pl.String}, orient="row").with_columns(
        pl.col("actual").cast(pl.Float64))


def snap_counts(seasons, game_ids, slots: pl.DataFrame | None = None) -> pl.DataFrame:
    """(game_id, player_id, snap_share): offensive plays a player was on, over the most any teammate in the
    depth chart was on (a proxy for the team's offensive plays)."""
    part = D.load_participation(seasons).filter(pl.col("game_id").is_in(game_ids)).select("game_id", "offense_players")
    x = part.drop_nulls().with_columns(pl.col("offense_players").str.split(";")).explode("offense_players").rename(
        {"offense_players": "player_id"}).group_by(["game_id", "player_id"]).len("snaps")
    sl = (depth_slots(game_ids) if slots is None else slots).select("game_id", "team", "player_id")
    x = x.join(sl, on=["game_id", "player_id"], how="inner")
    return x.with_columns(snap_share=pl.col("snaps") / pl.col("snaps").max().over(["game_id", "team"])).select(
        "game_id", "player_id", "snap_share")


# --------------------------------------------------------------------------- run
def sim_code() -> str:
    """Source of everything that shapes a props parquet (report code changes don't invalidate it)."""
    import inspect
    return "".join(inspect.getsource(f) for f in (sim_stats, _summ, _w_props, actuals, snap_counts, _ratio))


def run_group(group: str, mode: str, ex, log=print) -> pl.DataFrame:
    job = GROUPS[group]
    c = B.cached_anchor(job, mode)
    if c is None:
        raise SystemExit(f"no cached {mode} anchor shift for {job}: run python -m nflsim.pbp_stage3.backtest --mode {mode} --jobs {job}")
    games, R, shift, gap, d, W = c
    out_dir = B.OUT / mode
    key = B._hash("props", B.anchor_key(games, R, gap, None, (games["game_type"] != "REG").to_numpy(), mode),
                  B.MODES[mode]["sims"], STATS, sim_code())
    kf, of = out_dir / f"props_{group}.key", out_dir / f"props_{group}.parquet"
    if kf.exists() and kf.read_text() == key and of.exists():
        log(f"props_{group}: inputs unchanged, using {of.name}")
        return pl.read_parquet(of)
    t0 = time.time()
    act = actuals(list(games["game_id"]))
    am = {}
    for g, tt, st, y in zip(act["game_id"], act["team"], act["stat"], act["actual"]):
        am.setdefault((g, tt), {})[st] = y
    log(f"props_{group}: actuals {time.time() - t0:.0f} s, {games.height} games")
    Ra = B.apply_shift(R, d, W)
    po = (games["game_type"] != "REG").to_numpy()
    sims, G = B.MODES[mode]["sims"], games.height
    seeds = np.concatenate([S.sim_seeds(B.SEED + a, (min(G, a + B.CHUNK) - a) * sims) for a in range(0, G, B.CHUNK)])
    ht, at, gid = games["home_team"].to_list(), games["away_team"].to_list(), games["game_id"].to_list()
    futs = []
    t1 = time.time()
    for blk, flag in B._blocks(po, sims, ex._max_workers):
        items = [(int(k), seeds[k * sims:(k + 1) * sims], Ra[k],
                  [am.get((gid[k], ht[k]), {}), am.get((gid[k], at[k]), {})]) for k in blk]
        futs.append(ex.submit(_w_props, items, sims, flag))
    rows = []
    for f in futs:
        for gi, sides in f.result():
            for side in (0, 1):
                team = ht[gi] if side == 0 else at[gi]
                for st, (mu, var, p10, p90, lo, hi, n) in sides[side].items():
                    rows.append((gid[gi], team, side, int(games["season"][gi]), st, mu, var, p10, p90, lo, hi, n))
    log(f"props_{group}: sims {time.time() - t1:.0f} s")
    df = pl.DataFrame(rows, schema=["game_id", "team", "side", "season", "stat", "mean", "var", "p10", "p90", "f_lo",
                                    "f_hi", "n_sims"], orient="row").join(act, on=["game_id", "team", "stat"], how="left")
    df = df.with_columns(group=pl.lit(group))
    if group == "chg":   # the report keeps the side with the new starter
        tg = TR.add_qb_flags(TR.load_team_games()).select("game_id", pl.col("posteam").alias("team"), "qb_change")
        df = df.join(tg, on=["game_id", "team"], how="left")
    else:
        df = df.with_columns(qb_change=pl.lit(False))
    out_dir.mkdir(parents=True, exist_ok=True)
    df.write_parquet(of)
    kf.write_text(key)
    return df


# --------------------------------------------------------------------------- report
def metrics(d: pl.DataFrame, rng) -> dict:
    d = d.filter(pl.col("actual").is_not_null() & pl.col("mean").is_not_nan() & pl.col("f_lo").is_not_nan())
    if d.height < 20:
        return {}
    y, mu, var = d["actual"].to_numpy(), d["mean"].to_numpy(), d["var"].to_numpy()
    lo, hi = d["f_lo"].to_numpy(), d["f_hi"].to_numpy()
    u = lo + rng.random(len(lo)) * (hi - lo)
    vr = ((y - mu) ** 2).mean() / var.mean()
    b = np.polyfit(mu, y, 1)[0] if mu.std() > 0 else np.nan
    cov = ((d["p10"].to_numpy() <= y) & (y <= d["p90"].to_numpy())).mean()
    return {"n": d.height, "bias": (mu - y).mean(), "vr": vr, "slope": b, "cover": cov,
            "pit_cover": ((u >= 0.1) & (u <= 0.9)).mean(), "pit_lo": (u < 0.1).mean(), "pit_hi": (u > 0.9).mean(),
            "sd_real": np.sqrt(((y - mu) ** 2).mean()), "sd_sim": np.sqrt(var.mean())}


def _row(st, m, extra=""):
    if not m:
        return f"| {st}{extra} | | | | | | | | |"
    return (f"| {st}{extra} | {m['n']} | {m['bias']:+.3g} | {m['sd_real']:.3g} / {m['sd_sim']:.3g} | {m['vr']:.2f} | "
            f"{m['slope']:.2f} | {m['cover']:.2f} | {m['pit_cover']:.2f} | {m['pit_lo']:.2f} / {m['pit_hi']:.2f} |")


HEAD = ["| stat | team-games | bias | real error SD / sim SD | VR | calib. slope | 10-90 cover | PIT 10-90 | PIT <0.1 / >0.9 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]


def report(dfs: dict, mode: str, runtime: str) -> list[str]:
    rng = np.random.default_rng(B.SEED)
    sims = B.MODES[mode]["sims"]
    md = [f"# Stage 3 item 2, steps 1-2: prop distribution width ({dt.date.today().isoformat()}, {mode} run)", "",
          f"{sims} sims per game; anchor shifts from the cached {mode} solves. QB-change games: Stage 3 QB term, "
          "equal split; only the side with the new starter. Control: the fixed sample of regular-"
          f"starter games. Runtime: {runtime}.", "",
          "VR = mean squared error / mean sim variance (1 = right width; 1.3 means the real spread is 14% wider). "
          "PIT 10-90 = randomized PIT coverage (0.80 if calibrated, counts included). Calibration slope of actual "
          "on sim mean: < 1 means the sim's means spread too much across games, > 1 too little.", ""]
    sel = {"Regular starters (control)": dfs["ctl"], "QB-change games": dfs["chg"].filter(pl.col("qb_change"))}
    for lab, ss in (("2019-22", FIT), ("2023-24", CHECK)):
        md += [f"## {lab}", ""]
        for g, d0 in sel.items():
            d0 = d0.filter(pl.col("season").is_in(list(ss)))
            md += [f"### {g}", ""]
            for layer in ("volume", "share", "efficiency", "outcome"):
                md += [f"**{layer}**", ""] + HEAD
                for st in STATS:
                    if LAYER[st][0] == layer:
                        md.append(_row(st, metrics(d0.filter(pl.col("stat") == st), rng)))
                md.append("")
    # layer summary: median VR per layer and position group, both groups pooled over 2019-24
    md += ["## Summary: median VR by layer and position (2019-24)", "",
           "| layer | position | control | QB-change |", "|---|---|---:|---:|"]
    vr = {}
    for g, d0 in sel.items():
        for st in STATS:
            m = metrics(d0.filter(pl.col("stat") == st), rng)
            if m:
                vr.setdefault(LAYER[st], {}).setdefault(g, []).append(m["vr"])
    for (layer, pos), v in sorted(vr.items()):
        cells = [f"{np.median(v[g]):.2f}" if g in v else "" for g in sel]
        md.append(f"| {layer} | {pos} | {cells[0]} | {cells[1]} |")
    md.append("")
    # cause check: slot player participation
    md += ["## Cause check: did the depth-chart slot player play? (control, 2019-24)", "",
           "Played = the slot player's offensive snaps over the most any depth-chart teammate played: none (0), low "
           "(< 35%: in-game injury, benched, or a wrong depth-chart slot), normal. The sim always plays the slot.", "",
           "| stat | played | share of team-games | " + " | ".join(HEAD[0].split(" | ")[1:]), "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    d0 = dfs["ctl"]
    for st in ("WR1_targets", "WR2_targets", "WR3_targets", "TE1_targets", "RB1_rush_att", "RB2_rush_att", "WR1_rec_yds", "RB1_rush_yds"):
        x = d0.filter(pl.col("stat") == st)
        tot = x.filter(pl.col("actual").is_not_null()).height
        for b in ("normal", "low", "none", "all", "normal+low"):
            xb = x if b == "all" else x.filter(pl.col("played").is_in(b.split("+")))
            m = metrics(xb, rng)
            share = xb.filter(pl.col("actual").is_not_null()).height / tot if tot else 0
            md.append(_row(st, m, "").replace(f"| {st} |", f"| {st} | {b} | {share:.2f} |", 1))
    md.append("")
    return md


# --------------------------------------------------------------------------- step 2: usage means vs spread
PRIOR_STATS = {"target_share": ("targets", "team_targets"), "carry_share": ("carries", "team_designed_runs"),
               "rush_att": ("carries", None)}
PRIOR_N = 8   # a player's previous appearances (this season and last) behind his walk-forward usage


def player_priors() -> pl.DataFrame:
    """(game_id, player_id, prior_target_share, prior_carry_share, prior_rush_att): the player's usage in his
    previous PRIOR_N games (this season or last; ratio of sums), walk-forward (earlier games only)."""
    seasons = list(range(2018, 2025))
    ps = pl.concat([pl.read_parquet(D.RAW / "player_stats" / f"{s}.parquet",
                                    columns=["game_id", "player_id", "team", "season", "targets", "carries"])
                    for s in seasons], how="diagonal_relaxed").fill_null(0)
    tt = ps.group_by(["game_id", "team"]).agg(team_targets=pl.col("targets").sum())
    tg = TR.load_team_games().select("game_id", pl.col("posteam").alias("team"), "gdate",
                                     team_designed_runs=pl.col("run_n0") + pl.col("run_n1"))
    x = ps.join(tt, on=["game_id", "team"]).join(tg, on=["game_id", "team"]).sort(["player_id", "gdate"])
    out = []
    for (pid,), g in x.group_by(["player_id"], maintain_order=True):
        se = g["season"].to_numpy()
        cols = {k: g[k].to_numpy().astype(float) for k in ("targets", "carries", "team_targets", "team_designed_runs")}
        for i in range(g.height):
            j = [k for k in range(max(0, i - 3 * PRIOR_N), i) if se[i] - se[k] <= 1][-PRIOR_N:]
            if len(j) < 3:
                continue
            j = np.array(j)
            tsum, dsum = cols["team_targets"][j].sum(), cols["team_designed_runs"][j].sum()
            out.append((g["game_id"][i], pid, cols["targets"][j].sum() / tsum if tsum else np.nan,
                        cols["carries"][j].sum() / dsum if dsum else np.nan, cols["carries"][j].mean()))
    return pl.DataFrame(out, schema={"game_id": pl.String, "player_id": pl.String, "prior_target_share": pl.Float64,
                                     "prior_carry_share": pl.Float64, "prior_rush_att": pl.Float64}, orient="row")


def prior_table(ctl: pl.DataFrame) -> list[str]:
    """Control games: how much of the share error is the mean (player-specific usage the sim doesn't have) and
    how much is game-to-game spread. Blend y = a + b sim mean + c prior is fit on 2019-22, scored on 2023-24."""
    games = ctl["game_id"].unique().to_list()
    slots = depth_slots(games).select("game_id", "team", "player_id", "slot")
    tg = TR.add_qb_flags(TR.load_team_games()).filter(pl.col("game_id").is_in(games)).select(
        "game_id", pl.col("posteam").alias("team"), pl.col("starter").alias("player_id"), slot=pl.lit("QB1"))
    slots = pl.concat([slots.filter(pl.col("slot") != "QB1"), tg.drop_nulls("player_id")])
    pri = player_priors()
    d = ctl.with_columns(slot=pl.col("stat").str.split("_").list.first(),
                         kind=pl.col("stat").str.split_exact("_", 1).struct.field("field_1"))
    d = d.join(slots, on=["game_id", "team", "slot"], how="left").join(pri, on=["game_id", "player_id"], how="left")
    out = ["## Step 2: usage means vs game-to-game spread (control games)", "",
           f"Prior = the slot player's own usage in his previous {PRIOR_N} games (walk-forward; this season or last). "
           "VR with the sim's mean, with the prior alone, and with the best blend of both (fit on 2019-22, VR on "
           "2023-24), all over the sim's variance. If the blend brings VR near 1, the sim's spread is right and its "
           "means lack player-specific usage; if VR stays well above 1, the spread itself is too narrow.", "",
           "| stat | team-games 2023-24 | VR sim mean (2023-24) | VR prior | VR blend | blend: sim mean / prior weight |",
           "|---|---:|---:|---:|---:|---:|"]
    for st, pcol in (("RB1_carry_share", "prior_carry_share"), ("RB2_carry_share", "prior_carry_share"),
                     ("RB1_target_share", "prior_target_share"), ("WR1_target_share", "prior_target_share"),
                     ("WR2_target_share", "prior_target_share"), ("WR3_target_share", "prior_target_share"),
                     ("TE1_target_share", "prior_target_share"), ("QB1_rush_att", "prior_rush_att"),
                     ("RB1_rush_att", None), ("WR1_targets", None)):
        x = d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
        if pcol is None:   # counts: prior share x the sim's team volume
            base = "prior_carry_share" if "rush" in st else "prior_target_share"
            vol = "team_designed_runs" if "rush" in st else "team_targets"
            tv = ctl.filter(pl.col("stat") == vol).select("game_id", "team", tvol="mean")
            x = x.join(tv, on=["game_id", "team"], how="left").with_columns(prior=pl.col(base) * pl.col("tvol"))
        else:
            x = x.with_columns(prior=pl.col(pcol))
        x = x.filter(pl.col("prior").is_not_null() & pl.col("prior").is_not_nan())
        fit, chk = x.filter(pl.col("season").is_in(list(FIT))), x.filter(pl.col("season").is_in(list(CHECK)))
        if fit.height < 30 or chk.height < 30:
            continue
        X = np.column_stack([np.ones(fit.height), fit["mean"].to_numpy(), fit["prior"].to_numpy()])
        b = np.linalg.lstsq(X, fit["actual"].to_numpy(), rcond=None)[0]
        y, mu, pr, v = (chk[c].to_numpy() for c in ("actual", "mean", "prior", "var"))
        bl = b[0] + b[1] * mu + b[2] * pr
        vr = lambda m: ((y - m) ** 2).mean() / v.mean()  # noqa: E731
        out.append(f"| {st} | {chk.height} | {vr(mu):.2f} | {vr(pr):.2f} | {vr(bl):.2f} | {b[1]:.2f} / {b[2]:.2f} |")
    return out + [""]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=list(B.MODES), default="screen")
    ap.add_argument("--workers", type=int, default=B.WORKERS)
    a = ap.parse_args(argv)
    t0 = time.time()
    with B.make_pool(max(1, min(a.workers, int(B.free_mem_gb() // B.MEM_PER_WORKER_GB)))) as ex:
        dfs = {g: run_group(g, a.mode, ex) for g in GROUPS}
    runtime = f"{time.time() - t0:.0f} s"
    md = report(dfs, a.mode, runtime) + prior_table(dfs["ctl"])
    out = MD if a.mode == "final" else MD.with_name(MD.stem + "_screen.md")
    out.write_text("\n".join(md) + "\n")
    print(f"wrote {out.relative_to(ROOT)}; runtime {runtime}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
