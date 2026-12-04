"""Stage 1 checks: league-average engine vs real league averages (last 3 seasons).

    python -m nflsim.pbp_engine.validate [--sims 20000] [--out diagnostics/pbp_stage1.md]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
from pathlib import Path

import numpy as np
import polars as pl

from . import cache
from . import data as D
from .engine import TOGO_BINS, TS, Params, simulate

OUT = D.ROOT / "diagnostics" / "pbp_stage1.md"


def _n(df, col):
    return df[col].fill_null(0).to_numpy().astype(float)


def real_targets(as_of: dt.date, seasons: list[int] | None = None) -> dict:
    """Real league numbers from the last 3 completed seasons before ``as_of`` (or the given ``seasons``,
    games before ``as_of``; Stage 2 uses [2025, 2026] for current-rule targets)."""
    d = D.load_pbp(as_of, 3) if seasons is None else D.load_pbp(as_of, seasons=list(seasons))
    games = d["game_id"].n_unique()
    tg = games * 2
    k = d["kind"].to_numpy()
    two = d["two_pt"].fill_null(False).to_numpy().astype(bool)
    plays = np.isin(k, ["pass", "run", "kneel", "spike"]) & ~two
    dbk = plays & (_n(d, "qb_dropback") == 1) & np.isin(k, ["pass", "run"])
    sack = plays & (_n(d, "sack") == 1)
    att = np.isin(k, ["pass", "spike"]) & ~two & (_n(d, "sack") == 0)
    comp = att & (_n(d, "complete_pass") == 1)
    ints = att & (_n(d, "interception") == 1)
    runs = (k == "run") & ~two
    pyds = _n(d, "passing_yards")
    ryds = _n(d, "rushing_yards")
    ayds = _n(d, "air_yards")
    fum_lost = plays & (_n(d, "fumble_lost") == 1)
    fum = plays & (_n(d, "fumble") == 1)
    T: dict = {}
    fin = d.group_by("game_id").agg(pl.col("total_home_score").max().alias("h"), pl.col("total_away_score").max().alias("a"))
    sch = pl.read_parquet(D.RAW / "schedules" / "2025.parquet") if False else None  # scores from pbp
    hs = fin["h"].to_numpy().astype(float)
    as_ = fin["a"].to_numpy().astype(float)
    T["points_per_team"] = (hs.sum() + as_.sum()) / tg
    T["total_sd"] = float(np.std(hs + as_))
    T["margin_sd"] = float(np.std(hs - as_))
    T["plays_per_team"] = plays.sum() / tg
    T["dropbacks_per_team"] = dbk.sum() / tg
    T["pass_att_per_team"] = att.sum() / tg
    T["rush_att_per_team"] = runs.sum() / tg
    T["dropback_rate"] = dbk.sum() / (dbk.sum() + (runs & (_n(d, "qb_scramble") == 0)).sum())
    T["sack_rate"] = sack.sum() / dbk.sum()
    T["scramble_rate"] = (plays & (_n(d, "qb_scramble") == 1)).sum() / dbk.sum()
    T["comp_pct"] = comp.sum() / att.sum()
    T["int_rate"] = ints.sum() / att.sum()
    T["ypa"] = pyds[att].sum() / att.sum()
    T["pass_yds_per_team"] = pyds[att].sum() / tg
    T["ypc"] = ryds[runs].sum() / runs.sum()
    T["rush_yds_per_team"] = ryds[runs].sum() / tg
    T["run10_rate"] = (runs & (ryds >= 10)).sum() / runs.sum()
    T["run20_rate"] = (runs & (ryds >= 20)).sum() / runs.sum()
    T["pass20_rate"] = (att & (pyds >= 20)).sum() / att.sum()
    T["pass40_rate"] = (att & (pyds >= 40)).sum() / att.sum()
    T["fumble_rate_per_play"] = fum.sum() / plays.sum()
    T["fumbles_lost_per_team"] = fum_lost.sum() / tg
    T["ints_per_team"] = ints.sum() / tg
    T["sacks_per_team"] = sack.sum() / tg
    fd = (_n(d, "first_down_rush") + _n(d, "first_down_pass") + _n(d, "first_down_penalty"))
    T["first_downs_per_team"] = fd.sum() / tg
    third = (d["down"] == 3).fill_null(False).to_numpy() & np.isin(k, ["pass", "run"]) & ~two
    T["third_down_conv"] = (_n(d, "third_down_converted")[third].sum()) / third.sum()
    # drives
    dr = (d.filter(pl.col("fixed_drive").is_not_null() & pl.col("posteam").is_not_null())
          .group_by(["game_id", "fixed_drive"]).agg(pl.col("fixed_drive_result").first(), pl.col("posteam").first()))
    T["drives_per_team"] = dr.height / tg
    res = dr["fixed_drive_result"].fill_null("").to_numpy()
    for nm, lab in [("TD", "Touchdown"), ("FG", "Field goal"), ("Punt", "Punt"), ("Turnover", "Turnover"),
                    ("Downs", "Turnover on downs"), ("End of half", "End of half"), ("Missed FG", "Missed field goal"),
                    ("Safety", "Safety"), ("Opp TD", "Opp touchdown")]:
        T[f"drive_share_{nm}"] = float((res == lab).mean())
    # 4th down
    f4 = (d["down"] == 4).fill_null(False).to_numpy() & np.isin(k, ["pass", "run", "np_pass", "np_run", "punt", "np_punt", "fg", "np_fg"])
    go = f4 & np.isin(k, ["pass", "run", "np_pass", "np_run"])
    T["fourth_go_rate"] = go.sum() / f4.sum()
    T["fourth_decisions_per_team"] = f4.sum() / tg
    T["punts_per_team"] = (k == "punt").sum() / tg
    fg = k == "fg"
    T["fg_att_per_team"] = fg.sum() / tg
    T["fg_pct"] = (d["field_goal_result"] == "made").fill_null(False).to_numpy()[fg].mean()
    xp = k == "xp"
    T["xp_pct"] = (d["extra_point_result"] == "good").fill_null(False).to_numpy()[xp].mean()
    T["two_pt_tries_per_game"] = two.sum() / games
    T["two_pt_success"] = (d["two_point_conv_result"] == "success").fill_null(False).to_numpy()[two].mean()
    # penalties on scrimmage snaps (accepted), per team
    scr = np.isin(k, ["pass", "run", "np_pass", "np_run", "np_pre"]) & ~two
    pen = scr & (_n(d, "penalty") == 1)
    T["penalties_per_team"] = pen.sum() / tg
    T["penalty_yds_per_team"] = _n(d, "penalty_yards")[pen].sum() / tg
    dpi = (d["penalty_type"] == "Defensive Pass Interference").fill_null(False).to_numpy() & (_n(d, "penalty") == 1)
    T["dpi_per_team"] = dpi.sum() / tg
    T["dpi_yds_per_team"] = _n(d, "penalty_yards")[dpi].sum() / tg
    pre = scr & np.isin(d["pen_cls"].fill_null("").to_numpy(), ["pre_off", "pre_def"])
    T["pre_snap_pen_per_team"] = pre.sum() / tg
    # clock / game management
    T["timeouts_per_team"] = (k == "timeout").sum() / tg
    nxt_snap = (d.sort(["game_id", "play_id"]).with_columns(
        nk=pl.col("kind").shift(-1).over(["game_id", "qtr"])))
    # a timeout followed by no further snap in the quarter (e.g. right before the half ends) doesn't change play
    seq = d.sort(["game_id", "play_id"]).with_columns(
        _snap=pl.col("kind").is_in(["pass", "run", "kneel", "spike", "punt", "fg", "np_pass", "np_run", "np_pre"]).cast(pl.Int32))
    seq = seq.with_columns(_after=pl.col("_snap").reverse().cum_sum().reverse().over(["game_id", "qtr"]))
    T["timeouts_before_a_snap_per_team"] = seq.filter((pl.col("kind") == "timeout") & (pl.col("_after") > 0)).height / tg
    T["kneels_per_team"] = (k == "kneel").sum() / tg
    T["spikes_per_team"] = (k == "spike").sum() / tg
    late = np.isin(k, ["pass", "run", "kneel", "spike"]) & ~two & np.isin(_n(d, "qtr"), [2, 4]) & (_n(d, "clock") <= 120)
    T["snaps_last2min_per_team"] = late.sum() / tg
    q2late = late & (_n(d, "qtr") == 2)
    T["snaps_last2min_q2_per_team"] = q2late.sum() / tg
    # rare flows
    T["strip_sack_rate"] = (sack & (_n(d, "fumble") == 1)).sum() / sack.sum()
    T["pick_six_per_int"] = (ints & (_n(d, "return_touchdown") == 1)).sum() / ints.sum()
    T["pick_six_per_game"] = (ints & (_n(d, "return_touchdown") == 1)).sum() / games
    T["safeties_per_game"] = (_n(d, "safety") == 1).sum() / games
    T["fumble_ret_td_per_game"] = (plays & (_n(d, "fumble_lost") == 1) & (_n(d, "return_touchdown") == 1)).sum() / games
    pu = k == "punt"
    T["punt_ret_td_per_game"] = (pu & (_n(d, "return_touchdown") == 1)).sum() / games
    T["punt_block_rate"] = (_n(d, "punt_blocked")[pu] == 1).mean()
    T["fg_block_rate"] = (d["field_goal_result"] == "blocked").fill_null(False).to_numpy()[fg].mean()
    T["ot_rate"] = d.filter(pl.col("qtr") == 5)["game_id"].n_unique() / games
    T["tie_rate"] = float((hs == as_).mean())
    snaps = d.filter(pl.col("fixed_drive").is_not_null() & pl.col("kind").is_in(
        ["pass", "run", "kneel", "spike", "punt", "fg", "np_pass", "np_run", "np_pre", "np_punt", "np_fg"]))
    T["drive_start_own_yl"] = float(np.mean(100 - snaps.group_by(["game_id", "fixed_drive"]).agg(
        pl.col("yl").first())["yl"].to_numpy()))
    # FTN / participation rates on dropbacks
    seasons = sorted(d["season"].unique().to_list())
    ftn = D.load_ftn(seasons)
    part = D.load_participation(seasons)
    dbd = d.filter((pl.col("qb_dropback") == 1) & pl.col("kind").is_in(["pass", "run"]) & ~pl.col("two_pt"))
    dbd = dbd.join(ftn, on=["game_id", "play_id"], how="left").join(part, on=["game_id", "play_id"], how="left")
    T["pressure_rate"] = dbd["was_pressure"].drop_nulls().cast(pl.Float64).mean()
    thr = dbd.filter((pl.col("kind") == "pass") & (pl.col("sack") == 0) & pl.col("air_yards").is_not_null()
                     & ~pl.col("is_throw_away").fill_null(False) & pl.col("receiver_player_id").is_not_null())
    T["adot"] = float(thr["air_yards"].mean())
    T["blitz_rate"] = (dbd["n_blitzers"].drop_nulls() > 0).cast(pl.Float64).mean()
    T["screen_rate"] = dbd["is_screen_pass"].drop_nulls().cast(pl.Float64).mean()
    f_ = dbd.filter(pl.col("is_screen_pass").is_not_null())
    T["play_action_rate"] = float((f_["is_play_action"].fill_null(False) & ~f_["is_screen_pass"].fill_null(False)
                                   & ~f_["is_rpo"].fill_null(False)).cast(pl.Float64).mean())
    # pass rate by down/distance (play calls)
    calls = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null())
    isp = np.where(calls["kind"].is_in(["np_pass"]).to_numpy(), 1,
                   np.where(calls["kind"].is_in(["np_run"]).to_numpy(), 0, _n(calls, "qb_dropback")))
    tgb = np.clip(np.digitize(_n(calls, "togo"), TOGO_BINS) - 1, 0, len(TOGO_BINS))
    dd = np.clip(_n(calls, "down").astype(int) - 1, 0, 3)
    tab = np.zeros((4, len(TOGO_BINS) + 1, 2))
    np.add.at(tab, (dd, tgb, 0), isp)
    np.add.at(tab, (dd, tgb, 1), 1)
    T["_pass_by_dd"] = tab
    # kickoffs under the current rules (2025+)
    kd = D.load_pbp(as_of, seasons=list(range(2025, as_of.year + 1)))
    ko = kd.filter(pl.col("kind") == "kickoff")
    on = ko["desc"].fill_null("").str.contains("(?i)onside").to_numpy()
    T["ko_touchback_rate_2025rules"] = float(_n(ko, "touchback")[~on].mean())
    T["ko_return_td_per_game_2025rules"] = float(((_n(ko, "return_touchdown") == 1) & ~on).sum() / kd["game_id"].n_unique())
    T["onside_per_game"] = float(on.sum() / kd["game_id"].n_unique())
    T["_games"] = games
    return T


def sim_values(r) -> dict:
    n = len(r.score)
    T = r.team.reshape(-1, r.team.shape[-1]).astype(float)
    s = T.sum(0)
    tg = n * 2

    def g(k):
        return s[TS[k]]

    S: dict = {}
    S["points_per_team"] = r.score.mean()
    S["total_sd"] = r.total.std()
    S["margin_sd"] = r.margin.std()
    S["plays_per_team"] = g("plays") / tg
    S["dropbacks_per_team"] = (g("dropbacks") + g("hail_mary") * 0) / tg
    S["pass_att_per_team"] = g("pass_att") / tg
    S["rush_att_per_team"] = g("rush_att") / tg
    S["dropback_rate"] = g("dropbacks") / (g("dropbacks") + g("rush_att") - g("scrambles"))
    S["sack_rate"] = g("sacks") / g("dropbacks")
    S["scramble_rate"] = g("scrambles") / g("dropbacks")
    S["comp_pct"] = g("pass_cmp") / g("pass_att")
    S["int_rate"] = g("ints") / g("pass_att")
    S["ypa"] = g("pass_yds") / g("pass_att")
    S["adot"] = g("air_yards") / g("throws")
    S["pass_yds_per_team"] = g("pass_yds") / tg
    S["ypc"] = g("rush_yds") / g("rush_att")
    S["rush_yds_per_team"] = g("rush_yds") / tg
    S["run10_rate"] = g("explosive_run10") / g("rush_att")
    S["run20_rate"] = g("explosive_run20") / g("rush_att")
    S["pass20_rate"] = g("explosive_pass20") / g("pass_att")
    S["pass40_rate"] = g("explosive_pass40") / g("pass_att")
    S["fumble_rate_per_play"] = g("fumbles") / g("plays")
    S["fumbles_lost_per_team"] = g("fumbles_lost") / tg
    S["ints_per_team"] = g("ints") / tg
    S["sacks_per_team"] = g("sacks") / tg
    S["first_downs_per_team"] = g("first_downs") / tg
    S["third_down_conv"] = g("third_conv") / g("third_att")
    S["drives_per_team"] = g("drives") / tg
    dk = ["dr_td", "dr_fg", "dr_punt", "dr_turnover", "dr_downs", "dr_end_half", "dr_missed_fg", "dr_safety", "dr_opp_td"]
    tot = sum(g(x) for x in dk)
    for nm, x in zip(["TD", "FG", "Punt", "Turnover", "Downs", "End of half", "Missed FG", "Safety", "Opp TD"], dk):
        S[f"drive_share_{nm}"] = g(x) / tot
    S["fourth_go_rate"] = g("fourth_go") / g("fourth_decisions")
    S["fourth_decisions_per_team"] = g("fourth_decisions") / tg
    S["punts_per_team"] = g("punts") / tg
    S["fg_att_per_team"] = g("fg_att") / tg
    S["fg_pct"] = g("fg_made") / g("fg_att")
    S["xp_pct"] = g("xp_made") / g("xp_att")
    S["two_pt_tries_per_game"] = g("two_att") / n
    S["two_pt_success"] = g("two_made") / g("two_att")
    S["penalties_per_team"] = g("penalties") / tg
    S["penalty_yds_per_team"] = g("penalty_yds") / tg
    S["dpi_per_team"] = g("dpi") / tg
    S["dpi_yds_per_team"] = g("dpi_yds") / tg
    S["pre_snap_pen_per_team"] = g("pre_snap_pen") / tg
    S["timeouts_per_team"] = g("timeouts") / tg
    S["timeouts_before_a_snap_per_team"] = g("timeouts") / tg
    S["kneels_per_team"] = g("kneels") / tg
    S["spikes_per_team"] = g("spikes") / tg
    S["snaps_last2min_per_team"] = g("two_min_warning_plays") / tg
    S["snaps_last2min_q2_per_team"] = r.diag["q2_late_snaps"] / tg
    S["strip_sack_rate"] = g("strip_sacks") / g("sacks")
    S["pick_six_per_int"] = g("pick_six") / g("ints")
    S["pick_six_per_game"] = g("pick_six") / n
    S["safeties_per_game"] = g("safeties_allowed") / n
    S["fumble_ret_td_per_game"] = (g("def_td") - g("pick_six") - g("fg_blocked_ret_td")) / n
    S["punt_ret_td_per_game"] = g("punt_ret_td") / n
    S["punt_block_rate"] = g("punts_blocked") / g("punts")
    S["fg_block_rate"] = g("fg_blocked") / g("fg_att")
    S["ot_rate"] = r.ot.mean()
    S["tie_rate"] = (r.margin == 0).mean()
    S["drive_start_own_yl"] = g("drive_start_yl") / g("drives")
    S["pressure_rate"] = g("pressures") / g("dropbacks")
    S["blitz_rate"] = g("blitzes_faced") / g("dropbacks")
    S["screen_rate"] = g("screens") / g("dropbacks")
    S["play_action_rate"] = g("play_action") / g("dropbacks")
    S["_pass_by_dd"] = r.diag["pass_by_dd"]
    S["ko_touchback_rate_2025rules"] = g("ko_touchback") / (g("ko_touchback") + g("ko_returns"))
    S["ko_return_td_per_game_2025rules"] = g("kick_ret_td") / n
    S["onside_per_game"] = g("onside_att") / n
    S["onside_recovery"] = g("onside_rec") / max(g("onside_att"), 1)
    S["qb_exits_per_team"] = g("qb_exits") / tg
    return S


# name, label, kind (rate/count), tolerance (relative)
CHECKS = [
    ("Scoring", [("points_per_team", "Points per team", 0.04), ("total_sd", "SD of game total*", None),
                 ("margin_sd", "SD of margin*", None), ("ot_rate", "Overtime rate", 0.35), ("tie_rate", "Tie rate", None)]),
    ("Volume and pace", [("plays_per_team", "Offensive plays per team", 0.03), ("dropbacks_per_team", "Dropbacks per team", 0.04),
                         ("pass_att_per_team", "Pass attempts per team", 0.04), ("rush_att_per_team", "Rush attempts per team", 0.04),
                         ("dropback_rate", "Dropback share of plays", 0.03), ("drives_per_team", "Drives per team", 0.03),
                         ("first_downs_per_team", "First downs per team", 0.04)]),
    ("Passing", [("comp_pct", "Completion %", 0.02), ("ypa", "Yards per attempt", 0.03), ("adot", "Average depth of target", 0.05),
                 ("pass_yds_per_team", "Passing yards per team", 0.04), ("sack_rate", "Sack rate (per dropback)", 0.06),
                 ("scramble_rate", "Scramble rate (per dropback)", 0.08), ("int_rate", "INT rate (per attempt)", 0.08),
                 ("pass20_rate", "Completions of 20+ (per attempt)", 0.06), ("pass40_rate", "Completions of 40+ (per attempt)", 0.12),
                 ("pressure_rate", "Pressure rate", 0.05), ("blitz_rate", "Blitz rate (FTN, 1+ blitzer)", 0.05),
                 ("screen_rate", "Screen share of dropbacks", 0.10), ("play_action_rate", "Play-action share (not screen/RPO)", 0.08)]),
    ("Rushing", [("ypc", "Yards per carry", 0.03), ("rush_yds_per_team", "Rushing yards per team", 0.04),
                 ("run10_rate", "Runs of 10+", 0.06), ("run20_rate", "Runs of 20+", 0.12)]),
    ("Turnovers", [("ints_per_team", "INTs per team", 0.08), ("fumble_rate_per_play", "Fumbles per play", 0.10),
                   ("fumbles_lost_per_team", "Fumbles lost per team", 0.10)]),
    ("Downs and decisions", [("third_down_conv", "3rd-down conversion", 0.04), ("fourth_go_rate", "4th-down go rate", 0.08),
                             ("fourth_decisions_per_team", "4th-down decisions per team", 0.06),
                             ("punts_per_team", "Punts per team", 0.06), ("fg_att_per_team", "FG attempts per team", 0.06),
                             ("fg_pct", "FG %", 0.02), ("xp_pct", "XP %", 0.02),
                             ("two_pt_tries_per_game", "Two-point tries per game", 0.15), ("two_pt_success", "Two-point success", 0.1)]),
    ("Drive outcomes (share of drives)", [(f"drive_share_{x}", x, t) for x, t in
                                          [("TD", 0.05), ("FG", 0.07), ("Punt", 0.05), ("Turnover", 0.1), ("Downs", 0.15),
                                           ("End of half", 0.2), ("Missed FG", 0.2), ("Safety", 0.5), ("Opp TD", 0.4)]]
     + [("drive_start_own_yl", "Average drive start (own yard line)", 0.04)]),
    ("Penalties", [("penalties_per_team", "Accepted scrimmage penalties per team", 0.1), ("penalty_yds_per_team", "Penalty yards per team", 0.12),
                   ("pre_snap_pen_per_team", "Pre-snap penalties per team", 0.1), ("dpi_per_team", "DPI per team", 0.15),
                   ("dpi_yds_per_team", "DPI yards per team", 0.2)]),
    ("Clock and game management", [("timeouts_per_team", "Timeouts per team (all; info)", None),
                                   ("timeouts_before_a_snap_per_team", "Timeouts per team that precede another snap", 0.15), ("kneels_per_team", "Kneels per team", 0.25),
                                   ("spikes_per_team", "Spikes per team", 0.35), ("snaps_last2min_per_team", "Snaps in last 2 min of Q2/Q4 per team", 0.1),
                                   ("snaps_last2min_q2_per_team", "Snaps in last 2 min of Q2 per team", 0.12)]),
    ("Rare flows", [("strip_sack_rate", "Strip sacks (fumbles per sack)", 0.15), ("pick_six_per_int", "Pick-six per INT", 0.3),
                    ("pick_six_per_game", "Pick-sixes per game", 0.3), ("safeties_per_game", "Safeties per game", 0.35),
                    ("fumble_ret_td_per_game", "Fumble-return TDs per game", 0.4), ("punt_ret_td_per_game", "Punt-return TDs per game", 0.4),
                    ("punt_block_rate", "Punt block rate", 0.4), ("fg_block_rate", "FG block rate", 0.3),
                    ("ko_touchback_rate_2025rules", "Kickoff touchback rate (2025+ rules)", 0.1),
                    ("ko_return_td_per_game_2025rules", "Kickoff-return TDs per game (2025+)", 0.5),
                    ("onside_per_game", "Onside kicks per game", 0.4)]),
]


# Why each section's tolerances are what they are. Rule of thumb: about 2.5-3 standard errors of the real
# 3-season figure, never tighter than 2%, and tight where the number feeds a market directly.
WHY = {
    "Scoring": "Points feed totals and spreads directly, and the real 3-season mean is known to about 1%, so 4%. "
               "Overtime happens in ~40 of 816 real games (standard error ~15%), so 35%. SDs and ties are info only: "
               "both Stage 1 teams are identical, so they can't match real games that include strength gaps.",
    "Volume and pace": "Averages over ~100k real plays (standard error under 1%) that drive volume props, so 3-4%.",
    "Passing": "Completion %, yards per attempt and passing yards: huge samples and core props, 2-4%. Sacks, pressure, "
               "blitz: 5-6%. INTs (~1,200 real) and scrambles: 8%. 20+ completions 6%; 40+ (~750 real) 12%. Screens and "
               "play action are charted by FTN with their own definitions, so 8-10%.",
    "Rushing": "Per-carry averages over ~40k carries: 3-4%. 10+ runs 6%; 20+ runs (~1,000 real) 12%.",
    "Turnovers": "~1,200 INTs and ~700 lost fumbles in the real data (standard error 3-4%), so 8-10%.",
    "Downs and decisions": "3rd-down conversion (~20k attempts) drives drive length, so 4%. FG% and XP% 2% (big samples, "
                           "every kicker average here). 4th-down go rate 8%, decisions and punts 6%. Two-point tries "
                           "(~390 real) 10-15%.",
    "Drive outcomes (share of drives)": "Tolerance widens as the outcome gets rarer: TD and punt 5%, FG 7%, turnover "
                                        "10%, downs 15%, end of half and missed FG 20%, opponent TD 40%, safety 50% "
                                        "(~45 real safeties).",
    "Penalties": "Penalty counts depend on how nflverse records declined, offsetting and multiple flags (Stage 1 "
                 "allows one per play), so 10-20%.",
    "Clock and game management": "Timeouts, kneels and spikes are small counts with clock-log noise in nflverse: "
                                 "15% / 25% / 35%. Late-half snap counts 10-12%.",
    "Rare flows": "30-100 real events each (standard error 10-18%), so 15-50%. Kickoff checks use 2025 games only "
                  "(new kickoff rules).",
}


def compare(T, S, words=None) -> tuple[list[str], list[str]]:
    lines, misses = [], []
    for sec, items in CHECKS:
        if words:
            items = [it for it in items if any(w in it[1].lower() or w in it[0].lower() for w in words)]
            if not items:
                continue
        lines.append(f"\n### {sec}\n\n| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |\n"
                     f"|---|---:|---:|---:|---:|:--:|")
        for key, lab, tol in items:
            a, b = float(T.get(key, np.nan)), float(S.get(key, np.nan))
            rel = (b - a) / a if a else np.nan
            ok = "n/a" if tol is None else ("yes" if abs(rel) <= tol else "**no**")
            if ok == "**no**":
                misses.append(f"{lab}: real {a:.4g}, sim {b:.4g} ({rel:+.1%}, tolerance {tol:.0%})")
            fmt = (lambda x: f"{x:.1%}") if (abs(a) < 1 and "per" not in key and "sd" not in key and key not in ("ypa", "ypc", "adot")) else (lambda x: f"{x:.3g}")
            if "per_game" in key or "per_team" in key or key.endswith("_sd"):
                fmt = lambda x: f"{x:.3g}"  # noqa: E731
            tl = "info" if tol is None else f"±{tol:.0%}"
            lines.append(f"| {lab} | {fmt(a)} | {fmt(b)} | {rel:+.1%} | {tl} | {ok} |")
        if sec in WHY:
            lines.append(f"\n*Why these tolerances:* {WHY[sec]}")
    return lines, misses


def pass_rate_table(T, S) -> list[str]:
    labs = ["1", "2-3", "4-6", "7-10", "11-15", "16+"]
    rows = ["\n### Pass rate by down and distance (real / simulated)\n", "| Down | " + " | ".join(f"{x} to go" for x in labs) + " |",
            "|---|" + "---:|" * len(labs)]
    a, b = T["_pass_by_dd"], S["_pass_by_dd"]
    worst = 0.0
    for dn in range(4):
        cells = []
        for t in range(len(labs)):
            na, nb = a[dn, t, 1], b[dn, t, 1]
            if na < 50:
                cells.append("–")
                continue
            ra, rb = a[dn, t, 0] / na, (b[dn, t, 0] / nb if nb else np.nan)
            if na >= 400 and nb >= 400:
                worst = max(worst, abs(ra - rb))
            cells.append(f"{ra:.0%} / {rb:.0%}")
        rows.append(f"| {dn + 1} | " + " | ".join(cells) + " |")
    rows.append(f"\nLargest gap in cells with 400+ real and simulated plays: {worst:.1%} points.")
    return rows


SECTIONS = ("core", "situational", "endgame", "exits", "usage")
QUICK_OUT = cache.DIR / "quick_checks.md"


def _real_key(as_of: dt.date, *mods) -> str:
    raw = [f for sub in ("pbp", "ftn", "participation") for f in (D.RAW / sub).glob("*.parquet")]
    raw += [D.PROCESSED / "roles.parquet", D.PROCESSED / "player_games.parquet"]
    return cache.value_key(str(as_of), cache.files_key(raw), cache.src_key(D, *mods))


def cached_real_targets(as_of: dt.date, seasons: list[int] | None = None) -> dict:
    import sys
    key = _real_key(as_of, sys.modules[__name__]) + ("" if seasons is None else "-" + "-".join(map(str, seasons)))
    return cache.get_or_make("real_targets", key, lambda: real_targets(as_of, seasons))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage 1 checks. Full run (default): 20,000 sims, every check, writes "
                                 "diagnostics/pbp_stage1.md. While iterating use --quick and --only/--match.")
    ap.add_argument("--sims", type=int, default=None, help="default 20000 (3000 with --quick)")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--as-of", default=dt.date.today().isoformat())
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true", help="3,000 sims; report to data/cache/pbp_engine/quick_checks.md")
    ap.add_argument("--only", default=",".join(SECTIONS), help=f"comma list of sections: {','.join(SECTIONS)}")
    ap.add_argument("--match", default="", help="core table: keep only checks whose name contains one of these "
                    "comma-separated words (case-insensitive)")
    a = ap.parse_args(argv)
    sims = a.sims or (3000 if a.quick else 20000)
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    bad = only - set(SECTIONS)
    if bad:
        ap.error(f"unknown section(s): {bad}")
    full = not a.quick and only == set(SECTIONS) and not a.match and sims >= 20000
    out = Path(a.out) if a.out else (OUT if full else QUICK_OUT)
    as_of = dt.date.fromisoformat(a.as_of)
    info = {"sims": sims, "only": "+".join(sorted(only)), "match": a.match or "-"}
    P = Params()
    with cache.step("simulate", **info):
        t0 = time.time()
        r = simulate(sims, seed=a.seed, params=P, record_snaps=True, record_usage="usage" in only)
        secs = time.time() - t0
    S = sim_values(r)
    T: dict = {"_games": "?"}
    lines, misses, sit_lines = [], [], []
    with cache.step("checks", **info):
        if "core" in only:
            T = cached_real_targets(as_of)
            words = [w.strip().lower() for w in a.match.split(",") if w.strip()]
            lines, misses = compare(T, S, words)
            if not words:
                lines += pass_rate_table(T, S)
        if "situational" in only:
            from .situational import report as situational_report
            sit_l, sit_flags, sit_summary = situational_report(D.load_pbp(as_of, 3), r)
            sit_lines += sit_l
            S.update({f"situational_worst_{k}": v for k, v in sit_summary.items()})
            misses += [f"Situational: {f}" for f in sit_flags]
        if "endgame" in only:
            from .situational import endgame_report
            eg_lines, eg_flags = endgame_report(D.load_pbp(as_of, 3), r)
            sit_lines += eg_lines
            misses += [f"End of half: {f}" for f in eg_flags]
        if "exits" in only:
            from .exits import exits_report
            ex_lines, ex_flags = exits_report(P.c["qb_exit"], r)
            sit_lines += ex_lines
            misses += [f"QB exits: {f}" for f in ex_flags]
        if "usage" in only:
            from . import usage as U
            ru = cache.get_or_make("real_usage", _real_key(as_of, U), lambda: U.real_usage(as_of))
            us_lines, us_flags = U.report(ru, U.sim_usage(r.usage))
            sit_lines += us_lines
            misses += [f"Depth slots: {f}" for f in us_flags]
    scope = "" if full else (f" **Quick run** (sections: {', '.join(sorted(only))}"
                             + (f"; core checks matching: {a.match}" if a.match else "") + "). Not for reports or commits.")
    body = [f"# Play-by-play engine, Stage 1 checks\n",
            f"{sims:,} simulated games of two league-average teams (seed {a.seed}) vs {T['_games']} real regular-season games "
            f"(2023-2025). Config fit {P.meta['fit_date']} on seasons {P.meta['seasons']}.{scope}\n",
            f"Run time: {secs:.1f} s for {sims:,} games ({secs / sims * 1e4:.1f} s per 10,000).\n",
            "*Real game-level spread includes real team-strength differences; Stage 1 teams are identical, so smaller SDs are expected.\n"]
    body += lines + sit_lines
    if full:
        body += ["\n### Not in the real-data table", f"- Onside recovery rate (sim): {S['onside_recovery']:.1%}",
                 f"- Starting-QB exits per team-game (sim): {S['qb_exits_per_team']:.3f}"]
    body += ["\n### Checks outside tolerance\n"] + ([f"- {m}" for m in misses] or ["- none"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(body) + "\n", encoding="utf-8")
    print("\n".join(body))
    if full or a.out:
        json.dump({k: (float(v) if np.ndim(v) == 0 else None) for k, v in S.items()},
                  open(out.with_suffix(".json"), "w"), indent=1)


if __name__ == "__main__":
    main()
