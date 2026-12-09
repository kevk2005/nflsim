"""Stage 3 item 1: screen re-measure of prop widths with the usage hook: python -m nflsim.pbp_stage3.remeasure

Variants (same games, anchor shifts and sim seeds, so the comparison uses common random numbers):
  v1        engine3 with usage=None (bit-identical to the v1 engine)
  plain     engine3 with walk-forward overall touch shares (no buckets)
  bucketed  engine3 with walk-forward bucket shares
All three match sims to real players by the walk-forward snap slots (item 0), so the v1 numbers here differ
from diagnostics/pbp_stage3_props_width_screen.md (depth-chart slots).

Per (team-game, stat): sim mean, variance, 10th / 90th percentiles, F(y-), F(y) and the CRPS of the sim
sample at the actual value. Trailing game scripts ("@trail"): sims where the team finished down by TRAIL or
more, scored against team-games that actually finished that way (the sim's conditional distribution vs the
real one).

Plain vs bucketed (user rule): one-SE on the per-team-game sum of CRPS over the RB1/RB2, WR1-3, TE1 props
(carries, targets, receptions, rushing / receiving yards, TDs, also trailing), each stat scaled by its v1
mean CRPS; 2019-22 decides, 2023-24 is the check. Plain is the simpler model.
"""
from __future__ import annotations

import argparse
import datetime as dt
import inspect
import re
import time

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.engine import TS

from . import backtest as B
from . import availability as AV
from . import engine3 as E3
from . import props_check as PC
from . import usage as U
from . import share_noise as SN
from . import pass_mix as PM

VARIANTS = ["v1", "plain", "bucketed"]          # the 2026-12-04 usage decision (report())
# 2026-12-05 variants: name -> (share model, mean fixes, goal-line carry share). Mean fixes = calibrated shares
# ([usage_calibration]), slot YAC shift ([ypt_calibration]) and per-QB scramble shift ([qb_scramble]).
MODELS = {"v1": None, "plain0": ("plain", False, False), "plain": ("plain", True, False),
          "plain_gl": ("plain", True, True),
          "plain_noscr": ("plain", True, False), "plain_nogl": ("plain", True, False), "plain_scrraw": ("plain", True, False), "bucketed": ("bucketed", False, False),
          "plain_av": ("plain", True, False),      # 2026-12-05 next item 1: plain + non-QB availability
          "plain_av_prop": ("plain", True, False),
          **{f"plain_av_k{k}": ("plain", True, False) for k in (40, 160, 320)},
          "plain_av_dir": ("plain", True, False),
          "plain_av_dir_pm": ("plain", True, False),
          # 2026-12-05 game-spread diagnosis (one Stage 3 change at a time): lad0 = Stage 2 engine without the QB term
          # (QB-change group on the on_s2 job), v1 = + QB term, plain0 = + usage shares, lad3 = + share calibration,
          # YAC shift, goal-line usage (no scramble model, no run-yards shrink), lad4 = + scramble model, plain = +
          # run-yards shrink; plain_rs = plain with anchors re-solved under engine3 (any mode); lad5_k1 = plain
          # without the shrink but anchors re-solved (follow-up use)
          "lad0": None, "lad3": ("plain", True, False), "lad4": ("plain", True, False),
          "plain_rs": ("plain", True, False)}
LADDER_JOB = {"lad0": "on_s2"}   # 2026-12-05 next item 3: + pass/run mix   # 2026-12-05 next item 2: plain_av + per-game share variation   # target K1 retest (plain_av, K1 = k)  # same, proportional redistribution (r = 0; QB shares fixed)
ANYTD = {"RB1": ("rush_td", "rec_td"), "RB2": ("rush_td", "rec_td"), "WR1": ("rec_td",), "WR2": ("rec_td",),
         "WR3": ("rec_td",), "TE1": ("rec_td",)}
TRAIL = 9
PROP_STATS = ([f"{s}_{st}" for s in ("RB1", "RB2") for st in ("rush_att", "rush_yds", "rush_td", "targets", "rec",
                                                               "rec_yds", "rec_td")]
              + [f"{s}_{st}" for s in ("WR1", "WR2", "WR3", "TE1") for st in ("targets", "rec", "rec_yds", "rec_td")])
SHARE_STATS = [f"{s}_carry_share" for s in ("RB1", "RB2")] + [f"{s}_target_share" for s in ("RB1", "RB2", "WR1", "WR2",
                                                                                              "WR3", "TE1")]
TEAM_STATS = ["team_points", "team_plays", "team_dropbacks", "team_pass_att", "team_sacks", "team_designed_runs", "team_pass_rate", "team_pass_yds",
              "QB1_pass_yds", "QB1_rush_att", "QB1_rush_yds"]
MD = ROOT / "diagnostics" / "pbp_stage3_usage_screen.md"
MDF = ROOT / "diagnostics" / "pbp_stage3_meanfix_screen.md"


def crps(x: np.ndarray, y: float) -> float:
    xs = np.sort(x)
    n = len(xs)
    i = np.arange(1, n + 1)
    return float(np.abs(xs - y).mean() - (2 * i - n - 1) @ xs / n ** 2)


def _summ(x: np.ndarray, y) -> tuple:
    x = x[np.isfinite(x)]
    base = PC._summ(x, y)
    c = crps(x, y) if len(x) >= 10 and y is not None and np.isfinite(y) else np.nan
    return base + (c,)


def _build_usage(items, sims):
    """The engine's usage dict for a block of games (items as in _w); None for v1."""
    usage = None
    if items[0][3] is not None:
        usage = {k: np.concatenate([np.repeat(np.stack([it[3][0][k], it[3][1][k]])[None], sims, axis=0) for it in items])
                 for k in ("car", "tgt", "onm")}
        usage["cut"] = items[0][3][2]
        extra = items[0][3][3] if len(items[0][3]) > 3 else {}
        if extra.get("yac_shift") is not None:
            usage["yac_shift"] = extra["yac_shift"]
        if extra.get("qb_yds") is not None:
            usage["qb_yds"] = extra["qb_yds"]
        if extra.get("run_k") is not None:
            usage["run_k"] = extra["run_k"]
        if extra.get("lp"):
            usage["lp"] = extra["lp"]
        if extra.get("cu"):
            usage["cu"] = extra["cu"]
        if extra.get("f4p") is not None:
            usage["f4p"] = extra["f4p"]
        if extra.get("cr"):
            usage["cr"] = extra["cr"]
        if extra.get("tf"):
            usage["tf"] = True
        if extra.get("ta"):
            usage["ta"] = extra["ta"]
        if extra.get("scr"):
            usage["scr"] = np.concatenate([np.repeat(np.array([[it[3][0].get("scr", 0.0), it[3][1].get("scr", 0.0)]]),
                                                     sims, axis=0) for it in items])
        if extra.get("gl_car") is not None:
            usage["gl_car"], usage["gl_tgt"] = extra["gl_car"], extra["gl_tgt"]
            usage["gl_q"] = np.concatenate([np.repeat(np.array([[it[3][0].get("gl_q", np.nan), it[3][1].get("gl_q", np.nan)]]),
                                                      sims, axis=0) for it in items])
        if extra.get("av"):
            ex_ = []
            for it in items:
                rng = np.random.default_rng([B.SEED, 7, int(it[0])])
                ex_.append(np.stack([AV.draw_exit(*it[3][s_]["av"], sims, rng) for s_ in (0, 1)], axis=1))
            usage["exit"] = np.concatenate(ex_)
            if extra.get("repl") is not None:
                usage["repl"] = extra["repl"]
        if extra.get("pm") is not None:           # pass/run mix: proe scale, per-sim per-team pass-call shift
            k_, sg_ = extra["pm"]
            usage["pm_k"] = k_
            sh_ = []
            for it in items:
                rng = np.random.default_rng([B.SEED, 13, int(it[0])])
                sh_.append(PM.draw_shift(sg_, sims, rng))
            usage["pm_shift"] = np.concatenate(sh_)
        if extra.get("dir") is not None:          # per-sim share multipliers (share_noise), own random stream
            for k, it in enumerate(items):
                rng = np.random.default_rng([B.SEED, 11, int(it[0])])
                sl = slice(k * sims, (k + 1) * sims)
                for s_ in (0, 1):
                    c_, t_ = SN.draw(it[3][s_]["car"], it[3][s_]["tgt"], sims, rng, extra["dir"])
                    usage["car"][sl, s_], usage["tgt"][sl, s_] = c_, t_
    return usage


# Shared game-level factor (v2.2 work, user 2026-12-05): per sim, one draw z ~ N(0, gs) added to BOTH offenses'
# anchor shift (pass and run, as backtest.apply_shift with W = 0.5), own random stream 17, fixed per game. gs on
# the anchor-shift scale (about 75-90 points per unit for a team's own points).
GS = {0: 0.0, 1: 0.025, 2: 0.04, 3: 0.055, 4: 0.047, 5: 0.053}      # 4 / 5: v2.2 backtest / live ([shared_game_factor])
# v2.2 catch-rate fix variants (user 2026-12-05): k = scale of the team / QB completion term ("throw" team-term
# logits) by the target's slot group, b = completion logit intercept by slot group; groups WR / TE / RB (engine
# SLOT_GROUP 0-2 / 3-4 / 5). Values from the 2019-24 catch-rate slopes and means (v2.2 run, 200 sims): k about the
# observed slope (WR 1.04 / 0.70 / 0.61 -> 0.85, TE1 0.26 -> 0.3, RB 0.38 / -0.29 -> 0.3); b = logit(real) - logit(sim)
# of the pooled catch rate (WR 0.628 vs 0.636 -> +0.04, TE 0.692 vs 0.699 -> +0.03, RB 0.734 vs 0.775 -> +0.22).
CR = {1: {"k": {"WR": 0.85, "TE": 0.3, "RB": 0.3}},
      2: {"b": {"WR": 0.04, "TE": 0.03, "RB": 0.22}},
      3: {"k": {"WR": 0.85, "TE": 0.3, "RB": 0.3}, "b": {"WR": 0.04, "TE": 0.03, "RB": 0.22}}}


_crc = __import__("tomllib").loads(U.S3_CFG.read_text()).get("catch_rate")
if _crc:                                  # adopted v2.2 catch-rate intercepts (config [catch_rate]) = CR[2]
    CR[2] = {"b": {"WR": _crc["b_wr"], "TE": _crc["b_te"], "RB": _crc["b_rb"]}}

# v2.3 step 2 (docs/v23_catch_rate_plan.md): per-split values from config [catch_rate_v23]. Split "pre" = the 2019-24
# screen runs (fit in sample on 2019-24, as every v2.2 change); "ho" = holdout runs (fit on the 2025 holdout run;
# nothing from 2026). CR[4] = C1 (intercepts, V1 counting), CR[5] = C2's intercepts (fit with the throwaway shift on).
C23_SPLIT = "ho" if B.HOLDOUT else "pre"
_c23 = (__import__("tomllib").loads(U.S3_CFG.read_text()).get("catch_rate_v23") or {}).get(C23_SPLIT) or {}
for _k, _p in ((4, "c1"), (5, "c2")):
    if f"{_p}_b_wr" in _c23:
        CR[_k] = {"b": {"WR": _c23[f"{_p}_b_wr"], "TE": _c23[f"{_p}_b_te"], "RB": _c23[f"{_p}_b_rb"]}}
TA = _c23.get("ta")
# Phase B joint fix (docs/joint_completion_yac_plan.md, props rule v2.4): J1 / J2 completion intercepts per split from
# [joint_v24] of the split's Stage 3 config (fit on F only, joint_v24.py). CR[6] = J1, CR[7] = J2 (J1 with fit seasons
# weighted 1 / 2 / 4); token _yj<n> = J<n>'s refit slot YAC shift (same section) instead of [ypt_calibration].
_jv = __import__("tomllib").loads(U.S3_CFG.read_text()).get("joint_v24") or {}
for _k, _p in ((6, "j1"), (7, "j2")):
    if f"{_p}_b_wr" in _jv:
        CR[_k] = {"b": {"WR": _jv[f"{_p}_b_wr"], "TE": _jv[f"{_p}_b_te"], "RB": _jv[f"{_p}_b_rb"]}}


def F4P():
    """v2.2 4th-down patch table (config [fourth_down_patch]): (go, fg) logit shifts, shape (2, 160), cell index
    ((zone x 2 + to go) x 5 + score) x 4 + time, as remeasure.f4_cell / engine3.f4_index."""
    c = __import__("tomllib").loads(U.S3_CFG.read_text()).get("fourth_down_patch")
    return None if c is None else np.array([c["go"], c["fg"]], float)


# v2.2 catch-up grid (engine3 Game3.kneel_check / _TT; user 2026-12-05): s_per = seconds the trailing team needs per
# extra score (kneel when the clock after the kneels is under (scores needed - 1) x s_per; a 1-score lead reduces to
# the v1 victory rule), lead_run = run-call logit shift for offenses up 9+ in the last 5:00 (the residual).
# go_t9 = 4th-down go logit for offenses down 9-16 in Q4 before 5:00 (0.5 from logit(0.466) - logit(0.347));
# tr_cmp = completion logit for offenses down 9+ in Q4 (fit to yards / plays per drive)
CU = {0: None, 1: {"s_per": 60.0, "lead_run": 0.5}, 2: {"s_per": 120.0, "lead_run": 1.0},
      3: {"s_per": 60.0, "lead_run": 0.5, "go_t9": 0.5},
      4: {"s_per": 60.0, "lead_run": 0.5, "go_t9": 0.5, "tr_cmp": 0.3},
      5: {"s_per": 60.0, "lead_run": 0.0, "go_t9": 0.5, "tr_cmp": 0.3},
      # lead_run residual has no effect (cu4 = cu5), so 0; s_per 35 interpolated between 0 (v1 rule) and 60 on
      # leaders' points per drive in the last 5:00 (up 9-16 and 17+)
      6: {"s_per": 35.0, "lead_run": 0.0, "go_t9": 0.5, "tr_cmp": 0.3},
      7: {"s_per": 35.0, "lead_run": 0.0, "go_t9": 0.5, "tr_cmp": 0.2},
      # candidate (fit 2026-12-05 on 2019-22): tr_cmp interpolated on trailing offenses' yards per drive in Q4 (0 34.1,
      # 0.2 35.5, 0.3 36.6, real 36.2); go_t9 raised by logit(0.466) - logit(0.420) after cu6 measured 0.420
      8: {"s_per": 35.0, "lead_run": 0.0, "go_t9": 0.7, "tr_cmp": 0.25},
      # refit grid (user 2026-12-05): pooled 2019-24 with 2023-24 weighted up; lead_run back at 0.5 (it does set
      # leaders' pass share up 9+ in the last 5:00: 0.18 without vs 0.13, real 0.11-0.14)
      9: {"s_per": 35.0, "lead_run": 0.5, "go_t9": 0.7, "tr_cmp": 0.25},
      10: {"s_per": 35.0, "lead_run": 0.5, "go_t9": 0.7, "tr_cmp": 0.10},
      11: {"s_per": 20.0, "lead_run": 0.5, "go_t9": 0.7, "tr_cmp": 0.25},
      12: {"s_per": 20.0, "lead_run": 0.5, "go_t9": 0.7, "tr_cmp": 0.10}}
# adopted v2.2 setting (user 2026-12-05): config [catch_up]; CU[12] is the grid point it came from
CU[12] = {k: float(v) for k, v in __import__("tomllib").loads(U.S3_CFG.read_text())["catch_up"].items()
          if k not in ("fit_date", "fit_seasons", "method")}
# walk-forward split (walkforward.py): GS[4] = the split's [shared_game_factor] sd_backtest; CU[99] = the catch-up
# values under trial by wf_fits.catch_up ([catch_up_try] in the split's Stage 3 file)
if B.WF.SEASON:
    _wfc = __import__("tomllib").loads(U.S3_CFG.read_text())
    GS[4] = float(_wfc["shared_game_factor"]["sd_backtest"])
    if "catch_up_try" in _wfc:
        CU[99] = {k: float(v) for k, v in _wfc["catch_up_try"].items() if k in ("s_per", "lead_run", "go_t9", "tr_cmp")}
# v2.2 long-play fit grid (engine3 _LongQ; user 2026-12-05): air-yards stretch 21-40 / 41-60 yards out, run-yards
# compression above run_t yards for runs 21-40 yards out. Variant suffix _lp<k>.
LP = {0: None, 1: {"air20": 3.0, "air40": 2.0, "air60": 1.0, "run_t": 10.0, "run_c": 0.85},
      2: {"air20": 6.0, "air40": 4.0, "air60": 2.0, "run_t": 10.0, "run_c": 0.70},
      # fitted 2026-12-05 (longplay_fit.py): 3 = backtest (2019-22 targets), 4 = live (pooled 2019-25; run targets
      # 2025-26, giving no compression); ezc40 = completion logit on end-zone throws 21-40 out, set from the logit gap
      # left at the fitted air shift (sim 0.208 vs real 0.256 on 2019-22; 0.261 pooled 2019-25)
      3: {"air20": 2.15, "air40": 1.86, "air60": 0.76, "run_t": 10.0, "run_c": 0.85, "ezc40": 0.27},
      4: {"air20": 2.34, "air40": 1.89, "air60": 0.83, "run_t": 10.0, "run_c": 1.0, "ezc40": 0.29}}


def _ratings(items, sims):
    Rr = np.concatenate([np.repeat(it[2][None], sims, axis=0) for it in items])
    ex_ = items[0][3][3] if items[0][3] is not None and len(items[0][3]) > 3 else {}
    gs = ex_.get("gs", 0.0)
    if gs:
        io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
        z = np.concatenate([np.random.default_rng([B.SEED, 17, int(it[0])]).normal(0.0, gs, sims) for it in items])
        Rr = Rr.copy()
        Rr[:, :, io] += z[:, None]
        Rr[:, :, ir] += z[:, None]
    return Rr


def _corr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else np.nan


RZ_OFF = {"run", "complete", "incomplete", "sack", "scramble", "pass", "fg", "punt", "downs"}
RZ_DROP = {"complete", "incomplete", "sack", "scramble", "pass"}


def _rz_zone(yl):
    return "g05" if yl <= 5 else ("g10" if yl <= 10 else "g20")


_RE_RUN = re.compile(r"(?:run|scrambles) for (-?\d+)")
_RE_SACK = re.compile(r"sacked for (-?\d+)")
_RE_AIR = re.compile(r"(-?\d+) air")
_RE_CMP = re.compile(r"\((-?\d+) air \+ (-?\d+) YAC\)")


def lp_band(yl):
    return "b20" if yl <= 20 else ("b40" if yl <= 40 else ("b60" if yl <= 60 else ("b80" if yl <= 80 else "b99")))


def lp_tally(x, add):
    """Long-play tallies (2026-12-05) by starting distance to the goal: designed runs (kneels out), scrambles,
    completions and all dropbacks; gains capped at the distance (the log's gain is uncapped); lp:<band>_<type>_n /
    _g20 (run, scramble: 20+ yards) / _g30 (completion: 30+) / _td, and _gtd = TDs among the long ones."""
    k, s, d, yl = x["kind"], x["pos"], x["desc"], x["yl"]
    b = lp_band(yl)
    td = "TOUCHDOWN" in d and k != "pass"
    if k in RZ_DROP:
        add(s, f"lp:{b}_drop_n")
        if td:
            add(s, f"lp:{b}_drop_td")
    if k in ("run", "complete", "incomplete", "sack", "scramble", "pass"):   # field position (2026-12-05)
        gy = None
        if k in ("run", "scramble"):
            m_ = _RE_RUN.search(d)
            gy = int(m_.group(1)) if m_ else 0
        elif k == "complete":
            m_ = _RE_CMP.search(d)
            gy = int(m_.group(1)) + int(m_.group(2)) if m_ else 0
        elif k == "incomplete":
            gy = 0
        elif k == "sack":
            m_ = _RE_SACK.search(d)
            gy = int(m_.group(1)) if m_ else 0
        if gy is not None:
            gy = min(gy, yl)
            if x["down"] in (1, 2):
                add(s, f"fp:{b}_e_n")
                add(s, f"fp:{b}_e_yds", gy)
            if x["down"] == 3:
                add(s, f"fp:{b}_3_n")
                if gy >= x["togo"]:
                    add(s, f"fp:{b}_3_c")
            if (k == "run" and gy >= 10) or (k == "complete" and gy >= 20):
                add(s, f"fp:{b}_{'xrun' if k == 'run' else 'xpass'}")
        elif x["down"] == 3:                 # interception on 3rd down: an attempt, not converted
            add(s, f"fp:{b}_3_n")
    if k in ("complete", "incomplete", "pass") and "Hail Mary" not in d:      # throws: depth and end-zone shots
        m = _RE_AIR.search(d)
        if m:
            ay = int(m.group(1))
            add(s, f"lp:{b}_att_n")
            for nm, ok in (("deep", ay >= 20), ("ez", ay >= yl)):
                if ok:
                    add(s, f"lp:{b}_att_{nm}")
                    if k == "complete":
                        add(s, f"lp:{b}_att_{nm}c")
    if k in ("run", "scramble"):
        m = _RE_RUN.search(d)
        g, t, thr = (int(m.group(1)) if m else 0), ("scr" if k == "scramble" else "run"), 20
    elif k == "complete":
        m = _RE_CMP.search(d)
        g, t, thr = (int(m.group(1)) + int(m.group(2)) if m else 0), "cmp", 30
    else:
        return
    g = min(g, yl)
    add(s, f"lp:{b}_{t}_n")
    if td:
        add(s, f"lp:{b}_{t}_td")
    if g >= thr:
        add(s, f"lp:{b}_{t}_g{thr}")
        if td:
            add(s, f"lp:{b}_{t}_gtd")


def cu_phase(qtr, clock):
    return "h1" if qtr <= 2 else ("q3" if qtr == 3 else ("q4a" if (qtr == 4 and clock > 300) else "q4b"))


def cu_sd(d):
    return ("t17" if d <= -17 else "t9" if d <= -9 else "t1" if d <= -1 else "tie" if d == 0 else
            "l1" if d <= 8 else "l9" if d <= 16 else "l17")


def cu_mb(m):
    m = abs(m)
    return "m0" if m <= 3 else ("m4" if m <= 8 else ("m9" if m <= 16 else "m17"))


def f4_cell(yl, togo, qtr, clock, sd):
    """4th-down audit cell (2026-12-05): field zone x distance to go x score x time."""
    z = "z20" if yl <= 20 else ("z40" if yl <= 40 else ("z60" if yl <= 60 else "zown"))
    t = "s" if togo <= 2 else "l"
    b = "t9" if sd <= -9 else ("t1" if sd < 0 else ("e" if sd == 0 else ("l1" if sd <= 8 else "l9")))
    ph = "h1" if qtr <= 2 else ("q3" if qtr == 3 else ("q4a" if (qtr == 4 and clock > 300) else "q4b"))   # OT -> q4b
    return f"{z}_{t}_{b}_{ph}"


def rz_counts(rows, final=None) -> list[dict]:
    """Red-zone tallies for one sim's play log, per offense side (0 home, 1 away): plays inside the 20 by zone
    (1-5, 6-10, 11-20 yards to go to the goal) and type (designed run by a QB / by others, dropback), TDs on them
    (offensive), 4th-down calls (fg / punt / go) and red-zone trips with their result (TD, FG, other). Rows are the
    engine's play log (state before the play; yl = yards to the opponent's goal)."""
    c = [{}, {}]
    add = lambda s, k, v=1: c[s].__setitem__(k, c[s].get(k, 0) + v)
    cur, trip, res = None, False, None
    deep, dfg = 999, False
    q3 = None
    dst = None              # drive start: (phase, score-difference bucket, offense score, defense score, game secs)
    nplay = ndrop = 0

    def gsec(x):
        return (4 - min(x["qtr"], 4)) * 900 + x["clock"] if x["qtr"] <= 4 else 0.0

    def close_cu(nxt):
        # catch-up check (2026-12-05): per drive by phase and the offense's score difference at the start
        if cur is None or dst is None:
            return
        ph, sd, so, sdf, g0, y0 = dst
        k = f"cu:{ph}_{sd}"
        pts = None if nxt is None else (nxt["home"] if cur == 0 else nxt["away"]) - so
        td = (pts >= 6) if pts is not None else (res == "td")      # any offensive TD on the drive (fixed 2026-12-05)
        add(cur, f"{k}_n")
        add(cur, f"{k}_plays", nplay)
        add(cur, f"{k}_drop", ndrop)
        add(cur, f"{k}_yds", y0 - (0 if td else min(deep, y0)))
        if td:
            add(cur, f"{k}_td")
        elif dfg:
            add(cur, f"{k}_fg")
        if nxt is not None:
            add(cur, f"{k}_pts", max(pts, 0))
            add(cur, f"{k}_secs", max(g0 - gsec(nxt), 0.0))
            add(cur, f"{k}_m")              # drives with a measured result (points, time)

    def close():
        if cur is not None and trip:
            add(cur, f"trip_{res or 'other'}")
        if cur is not None and deep < 999:   # drives by deepest point reached (field position, 2026-12-05)
            add(cur, "dr:n")
            for lim in (60, 40, 20):
                if deep <= lim:
                    add(cur, f"dr:reach{lim}")
            if dfg:
                add(cur, f"dr:fg_{lp_band(deep)}")
    for x in rows:
        k = x["kind"]
        if k not in RZ_OFF and k not in ("kneel", "spike"):     # kneels / spikes belong to drives, as in pbp
            continue
        s = x["pos"]
        if s != cur:
            close_cu(x)
            close()
            cur, trip, res = s, False, None
            deep, dfg = 999, False
            so, sdf = (x["home"], x["away"]) if s == 0 else (x["away"], x["home"])
            dst = (cu_phase(x["qtr"], x["clock"]), cu_sd(so - sdf), so, sdf, gsec(x), x["yl"])
            nplay = ndrop = 0
        if k in ("kneel", "spike"):
            continue
        if k not in ("fg", "punt", "downs"):
            nplay += 1
            ndrop += k in RZ_DROP
        deep = min(deep, x["yl"])
        if k == "fg" and "GOOD" in x["desc"]:
            dfg = True
        if x["down"] == 4 and x["qtr"] >= 3 and k in RZ_OFF and k != "downs":     # 4th-down calls by score state
            so_, sd_ = (x["home"], x["away"]) if s == 0 else (x["away"], x["home"])
            add(s, f"c4:{cu_phase(x['qtr'], x['clock'])}_{cu_sd(so_ - sd_)}_{'fg' if k == 'fg' else ('punt' if k == 'punt' else 'go')}")
        if x["down"] == 4 and k in RZ_OFF and k != "downs":             # 4th-down audit, all quarters
            so_, sd_ = (x["home"], x["away"]) if s == 0 else (x["away"], x["home"])
            add(s, f"f4:{f4_cell(x['yl'], x['togo'], x['qtr'], x['clock'], so_ - sd_)}_{'fg' if k == 'fg' else ('punt' if k == 'punt' else 'go')}")
        if q3 is None and x["qtr"] >= 4:
            q3 = x["home"] - x["away"]
        lp_tally(x, add)
        if x["yl"] > 20:
            continue
        if not trip:
            trip = True
            add(s, "trips")
        z, td = _rz_zone(x["yl"]), "TOUCHDOWN" in x["desc"] and k != "pass"
        if x["down"] == 4:
            add(s, f"d4_{'fg' if k == 'fg' else ('punt' if k == 'punt' else ('downs' if k == 'downs' else 'go'))}")
        if k == "fg":
            if "GOOD" in x["desc"]:
                res = "fg"
            continue
        if k in ("punt", "downs"):
            continue
        t = "drop" if k in RZ_DROP else ("qbrun" if x["desc"].startswith("QB") else "run")
        add(s, f"{z}_{t}")
        if td:
            add(s, f"{z}_{t}_td")
            res = "td"
    close_cu(None)
    close()
    if final is not None and q3 is not None:      # margin from the end of Q3 to the final (home side's dict)
        fm = final[0] - final[1]
        b = cu_mb(q3)
        add(0, f"cu:g_{b}_n")
        add(0, f"cu:g_{b}_dabs", abs(fm) - abs(q3))
        if q3 != 0 and np.sign(fm) != np.sign(q3):
            add(0, f"cu:g_{b}_flip")
    return c


def _w_pts(items, sims, flag):
    """Anchor solve (final mode): per game, mean home points and mean total under the variant's usage."""
    seeds = np.concatenate([it[1] for it in items])
    Rr = _ratings(items, sims)
    r = E3.simulate(seeds=seeds, params=B._P, ratings=Rr, playoff=flag, log_sample=0, usage=_build_usage(items, sims))
    hp = r.team[:, 0, TS["points"]].astype(float).reshape(len(items), sims).mean(1)
    return hp, r.total.astype(float).reshape(len(items), sims).mean(1)


def _w(items, sims, flag):
    """items = [(game row, seeds, Rg, usage pair or None, [actuals side 0, side 1], [trailing side 0, side 1])]."""
    seeds = np.concatenate([it[1] for it in items])
    Rr = _ratings(items, sims) if items[0][3] is not None else np.concatenate([np.repeat(it[2][None], sims, axis=0) for it in items])
    rzl = items[0][3] is not None and len(items[0][3]) > 3 and items[0][3][3].get("rzlog")
    r = E3.simulate(seeds=seeds, params=B._P, ratings=Rr, playoff=flag, log_sample=len(seeds) if rzl else 0,
                    usage=_build_usage(items, sims))
    out = []
    for k, it in enumerate(items):
        sl = slice(k * sims, (k + 1) * sims)
        pts = r.team[sl][:, :, TS["points"]]
        sides = []
        for side in (0, 1):
            v = PC.sim_stats(r.player[sl], r.team[sl], side)
            a = it[4][side]
            res = {st: _summ(x, a.get(st)) for st, x in v.items()}
            for sn, tds in ANYTD.items():
                ind = (sum(v[f"{sn}_{t}"] for t in tds) >= 1).astype(float)
                ya = [a.get(f"{sn}_{t}") for t in tds]
                res[f"{sn}_anytd"] = _summ(ind, None if any(y is None for y in ya) else float(sum(ya) >= 1))
            tr = (pts[:, side] - pts[:, 1 - side]) <= -TRAIL
            if tr.sum() >= 20:
                for st in PROP_STATS:
                    res[f"{st}@trail"] = _summ(v[st][tr], a.get(st) if it[5][side] else None)
            sides.append(res)
        # game-level (Stage 2 checks, item 3 recheck): on the home side's rows; actual left empty
        m_ = r.margin[sl].astype(float)
        t_ = r.total[sl].astype(float)
        sides[0] = dict(sides[0])
        for nm, x_ in (("game_margin", m_), ("game_total", t_), ("game_blowout", (np.abs(m_) >= 21).astype(float)),
                       ("game_onescore", (np.abs(m_) <= 8).astype(float)), ("game_ot", r.ot[sl].astype(float)),
                       *[(f"game_m{k_}", (np.abs(m_) == k_).astype(float)) for k_ in (3, 6, 7, 10)]):
            sides[0][nm] = _summ(x_, None)
        tm_ = r.team[sl]          # scoring composition per side (diagnosis 2026-12-05); actuals joined in the report
        for side in (0, 1):
            sides[side] = dict(sides[side])
            for nm, c_ in (("tm_rush_td", "rush_td"), ("tm_pass_td", "pass_td"), ("tm_fg_made", "fg_made"),
                           ("tm_drives", "drives")):
                sides[side][nm] = _summ(tm_[:, side, TS[c_]].astype(float), None)
        # same-game correlations across sims (v2.2 work): QB1 vs QB1 passing yards (home side's rows), each team's
        # points vs its QB1 pass / RB1 rush+rec / WR1 / TE1 receiving yards; mean column = correlation
        vv = [PC.sim_stats(r.player[sl], r.team[sl], s_) for s_ in (0, 1)]
        nan7 = (np.nan,) * 7
        sides[0]["cor_qb_qb"] = (_corr(vv[0]["QB1_pass_yds"], vv[1]["QB1_pass_yds"]),) + nan7
        for side in (0, 1):
            v_ = vv[side]
            for nm, x_ in (("QB1", v_["QB1_pass_yds"]), ("RB1", v_["RB1_rush_yds"] + v_["RB1_rec_yds"]),
                           ("WR1", v_["WR1_rec_yds"]), ("TE1", v_["TE1_rec_yds"])):
                sides[side][f"cor_pts_{nm}"] = (_corr(v_["team_points"], x_),) + nan7
            for nm in ("WR1", "WR2", "WR3", "TE1", "RB1", "RB2"):    # QB1 passing yards vs each slot (2026-12-05)
                for k2 in ("rec", "rec_yds"):
                    sides[side][f"cor_qb_{nm}_{k2}"] = (_corr(v_["QB1_pass_yds"], v_[f"{nm}_{k2}"]),) + nan7
        if rzl:                   # red-zone tallies per team-game (mean over sims in the mean column)
            tot = [{}, {}]
            for i_ in range(k * sims, (k + 1) * sims):
                fin = (r.team[i_, 0, TS["points"]], r.team[i_, 1, TS["points"]])
                for s_, cc in enumerate(rz_counts(r.logs.get(i_, []), final=fin)):
                    for kk, vv_ in cc.items():
                        tot[s_][kk] = tot[s_].get(kk, 0) + vv_
            for s_ in (0, 1):
                for kk, vv_ in tot[s_].items():
                    sides[s_][f"rz:{kk}"] = (vv_ / sims,) + nan7
        out.append((it[0], sides))
    return out


def v1_code_key() -> str:
    return "".join(inspect.getsource(f) for f in (crps, _summ, _w, _build_usage)) + PC.sim_code() + inspect.getsource(E3) + str(ANYTD)


def code_key() -> str:
    from . import qb_scramble as QS, walk_c as WC, goal_line as GL_
    return "".join(inspect.getsource(f) for f in (crps, _summ, _w, _build_usage, _ratings, rz_counts, lp_tally, cu_phase, cu_sd, cu_mb, f4_cell)) + PC.sim_code() + inspect.getsource(E3) + \
        inspect.getsource(U) + U.S3_CFG.read_text() + E3.ONFIELD_CFG.read_text() + inspect.getsource(QS) + inspect.getsource(GL_) + \
        inspect.getsource(WC) + str(MODELS) + str(ANYTD) + str(LP) + str(GS) + str(CU) + str(CR) + str(F4P().tolist() if F4P() is not None else None) + inspect.getsource(AV) + inspect.getsource(SN) + inspect.getsource(PM)


def run_variant(group: str, variant: str, mode: str, ex, log=print) -> pl.DataFrame:
    """variant: a MODELS key, with suffix _tue for the Tuesday-information player set."""
    if variant.endswith("_tue"):
        from . import tuesday as TU
        keep = U.ROLES[0]
        U.ROLES[0] = TU.OUT
        try:
            return _run_variant(group, variant, variant[:-4], mode, ex, log)
        finally:
            U.ROLES[0] = keep
    return _run_variant(group, variant, variant, mode, ex, log)


def _run_variant(group: str, variant: str, base: str, mode: str, ex, log=print) -> pl.DataFrame:
    gs = None
    # QB passing-yards ladder (user 2026-12-06, report only): token _ua = no anchor shift (as the blind "unanchored"
    # mode); lad0 in the holdout group = the v1 engine with Stage 2 QB handling (job ho_all_s2), i.e. forward v1
    ua = "_ua" in base
    noyac = "_noyac" in base            # ladder split: slot YAC shift off (share calibration + goal line kept)
    base = base.replace("_ua", "").replace("_noyac", "")
    rk0 = "_rk0" in base                # walk-forward run-shrink fit (wf_fits.run_shrink): run matchup term off (k = 0)
    base = base.replace("_rk0", "")
    if base.endswith("_rs") and "_gs" not in base and base[:-3] in MODELS:   # <model>_rs: anchors re-solved
        base = base[:-3]
    if "_gs" in base:            # <model>_gs<n>: shared game factor GS[n], anchors = Part C's screen re-solve (plain_rs)
        base, gsn = base.split("_gs")
        gs = GS[int(gsn.split("_")[0])]
    mlp = re.search(r"_lp(\d+)", variant)
    lp = LP[int(mlp.group(1))] if mlp else None
    f4p = F4P() if "_f4p" in variant else None
    mcr = re.search(r"_cr(\d+)", variant)
    cr = CR[int(mcr.group(1))] if mcr else None
    mcu = re.search(r"_cu(\d+)", variant)
    cu = CU[int(mcu.group(1))] if mcu else None
    job = LADDER_JOB.get(base, PC.GROUPS[group]) if group == "chg" else PC.GROUPS[group]
    if group == "ho" and base == "lad0":
        job = "ho_all_s2"
    resolve = (mode == "final" and MODELS[base] is not None) or variant.endswith("_rs")
    if gs is not None and mode == "screen" and not variant.endswith("_rs"):
        games, R, shift, gap = B.select(job)
        d, W = np.load(B.OUT / "cache" / f"anchor3_plain_rs_{group}_screen.npz")["d"], np.full((games.height, 2), 0.5)
        resolve = False
    elif resolve:                   # anchors re-solved below under this variant's engine and usage (v1: its own = cached)
        games, R, shift, gap = B.select(job)
        d, W = None, np.full((games.height, 2), 0.5)
    else:
        c = B.cached_anchor(job, mode)
        if c is None:
            raise SystemExit(f"no cached {mode} anchor shift for {job}")
        games, R, shift, gap, d, W = c
    po = (games["game_type"] != "REG").to_numpy()
    sims, G = (50 if variant.endswith("_rz") else B.MODES[mode]["sims"]), games.height
    ck = code_key() if MODELS[base] is not None else v1_code_key()     # v1 doesn't use the usage code or config
    key = B._hash("remeasure", B.anchor_key(games, R, gap, None, po, mode), sims, variant, ck, str(U.ROLES[0]),
                  U.ROLES[0].stat().st_mtime)
    out_dir = B.OUT / mode
    kf, of = out_dir / f"usage_{group}_{variant}.key", out_dir / f"usage_{group}_{variant}.parquet"
    if kf.exists() and kf.read_text() == key and of.exists():
        log(f"{group}/{variant}: inputs unchanged, using {of.name}")
        write_roles_stamp(of)          # the key holds the table's path and mtime: stamping a cache hit is safe
        return pl.read_parquet(of)
    t0 = time.time()
    gid, ht, at = games["game_id"].to_list(), games["home_team"].to_list(), games["away_team"].to_list()
    act = PC.actuals(gid, slots=U.snap_slot_table(gid))
    am = {}
    for g, tt, st, y in zip(act["game_id"], act["team"], act["stat"], act["actual"]):
        am.setdefault((g, tt), {})[st] = y
    hs, as_ = games["home_score"].to_numpy(), games["away_score"].to_numpy()
    usage, miss = None, 0
    if MODELS[base] is not None:
        model, fixes, gl = MODELS[base]
        k1 = int(base.rsplit("_k", 1)[1]) if base.startswith("plain_av_k") else None
        if k1 is not None:            # target K1 retest: shares with K1 = k1, calibration refit in memory (same rule)
            U.K1_OVERRIDE["target"] = k1
        try:
            cal_ = U.fit_calibration(log=lambda *a: None, available=True, write=False) if k1 is not None else None
            oth = None
            if B.HOLDOUT:            # holdout season past the config: walk-forward other rates, as forward v2.1
                dat = U.Data(U.cutoffs(), log=lambda *a: None)
                excl = AV.unavailable([s_ for s_ in (B.HOLDOUT - 2, B.HOLDOUT - 1)
                                       if ((ROOT / "data" / "raw") / "participation" / f"{s_}.parquet").exists()])
                oth = {B.HOLDOUT: U.other_rates(dat, last=B.HOLDOUT, exclude=excl)[B.HOLDOUT]}
            usage = U.game_usage(gid, model, calibrate=fixes, goal_line=gl, cal=cal_, other=oth,
                                 cal_section="usage_calibration_av" if base.startswith("plain_av") else "usage_calibration")
        finally:
            U.K1_OVERRIDE.clear()
        if re.search(r"_gla(?=_|$)", variant):   # TD variant A (docs/td_variant_a_plan.md): player goal-line lift
            from . import td_gla as GLA
            usage = GLA.apply(usage, gid, GLA.beta(), U.snap_slot_table(gid))
        if re.search(r"_qu[12](?=_|$)", variant):   # Questionable usage U1 / U2 (docs/questionable_usage_plan.md)
            from . import q_usage as QU
            usage = QU.apply(usage, gid, variant, U.snap_slot_table(gid))
        cut = U.cutoffs()
        extra = {} if gs is None else {"gs": gs}
        if lp:
            extra["lp"] = lp
        if cu:
            extra["cu"] = cu
        if f4p is not None:
            extra["f4p"] = f4p
        if cr:
            extra["cr"] = cr
        if "_tf" in variant:          # v2.3 step 1 (docs/v23_untargeted_plan.md): target counting fix
            extra["tf"] = True
        if re.search(r"_ta(?=_|$)", variant):   # v2.3 step 2 (docs/v23_catch_rate_plan.md): throwaway shift
            assert TA is not None, "config [catch_rate_v23] has no ta for split " + C23_SPLIT
            extra["ta"] = TA
        if variant.endswith("_rz"):
            extra["rzlog"] = True
        if fixes:
            import tomllib
            from . import qb_scramble as QS
            extra["yac_shift"] = np.array(tomllib.loads(U.S3_CFG.read_text())["ypt_calibration"]["yac_shift"])
            myj = re.search(r"_yj(\d)", variant)
            if myj:                   # Phase B: J<n>'s refit YAC shift ([joint_v24])
                extra["yac_shift"] = np.array(tomllib.loads(U.S3_CFG.read_text())["joint_v24"][f"j{myj.group(1)}_yac_shift"])
            if noyac:
                extra["yac_shift"] = np.zeros_like(extra["yac_shift"])
            extra["qb_yds"] = np.array(tomllib.loads(U.S3_CFG.read_text())["qb_scramble"].get("qb_yds", [0.0, 0.0]))
            extra["run_k"] = float(tomllib.loads(U.S3_CFG.read_text()).get("run_ypc_shrink", {}).get("k", 1.0))
            sc = QS.game_shift(games)
            if base in ("lad3", "lad4"):                     # diagnosis: no run-yards shrink
                extra["run_k"] = 1.0
            if rk0:
                extra["run_k"] = 0.0
            if base in ("plain_noscr", "plain_scrraw", "lad3"):     # scramble A/B (2026-12-05): same usage, scramble model off / no offset
                extra["qb_yds"] = np.zeros(2)
                off = tomllib.loads(U.S3_CFG.read_text())["qb_scramble"].get("engine_offset", 0.0)
                sc = {} if base in ("plain_noscr", "lad3") else {k_: v_ - off for k_, v_ in sc.items()}
            extra["scr"] = bool(sc)
            for k_, u_ in usage.items():
                u_["scr"] = sc.get(k_, 0.0)
            if base.startswith("plain_av"):
                avi = AV.game_inputs(games)
                extra["av"] = True
                extra["repl"] = AV.repl_matrix() if base != "plain_av_prop" else np.zeros((14, 14))   # prop: r = 0, QB fixed
                extra["dir"] = SN.concentration() if base in ("plain_av_dir", "plain_av_dir_pm") else None
                pmc = PM.config() if base == "plain_av_dir_pm" else None
                extra["pm"] = (float(pmc["k"]), float(pmc["sigma"])) if pmc else None
                for k_, u_ in usage.items():
                    u_["av"] = avi.get(k_, (np.ones(14), np.zeros(14)))
            from . import goal_line as GL
            gli = GL.game_inputs(games) if base != "plain_nogl" else None
            if gli is not None:
                qd, extra["gl_car"], extra["gl_tgt"] = gli
                for k_, u_ in usage.items():
                    u_["gl_q"] = qd.get(k_, np.nan)
        blank = {"car": np.zeros((4, 14)), "tgt": np.zeros((4, 14)), "onm": np.ones(14)}
        for k in range(G):
            for t in (ht[k], at[k]):
                if (gid[k], t) not in usage:
                    usage[(gid[k], t)] = blank
                    miss += 1
    log(f"{group}/{variant}: inputs {time.time() - t0:.0f} s ({miss} team-games without usage rows)")
    pair = (lambda k: None) if usage is None else (lambda k: (usage[(gid[k], ht[k])], usage[(gid[k], at[k])], cut, extra))
    if d is None and ua:
        d = np.zeros((games.height, 2))
        log(f"{group}/{variant}: unanchored (no anchor shift)")
    if d is None:
        af = B.OUT / "cache" / f"anchor3_{B._hash('anchor3', key)}.npz"
        if af.exists():
            z = np.load(af)
            d = z["d"]
            log(f"{group}/{variant}: anchor shift from cache")
        else:
            d, info = solve_anchor(games, R, po, pair, ex, log=lambda m: log(f"{group}/{variant}: {m}"), mode=mode)
            af.parent.mkdir(parents=True, exist_ok=True)
            np.savez(af, d=d, **info)
    if B.WF.SEASON and variant == "plain_rs":     # split: the anchors the _gs variants read (Part C's re-solve)
        np.savez(B.OUT / "cache" / f"anchor3_plain_rs_{group}_{mode}.npz", d=d)
    Ra = B.apply_shift(R, d, W)
    seeds = np.concatenate([S.sim_seeds(B.SEED + a, (min(G, a + B.CHUNK) - a) * sims) for a in range(0, G, B.CHUNK)])
    futs = []
    t1 = time.time()
    for blk, flag in B._blocks(po, sims, ex._max_workers):
        items = [(int(k), seeds[k * sims:(k + 1) * sims], Ra[k],
                  None if usage is None else (usage[(gid[k], ht[k])], usage[(gid[k], at[k])], cut, extra),
                  [am.get((gid[k], ht[k]), {}), am.get((gid[k], at[k]), {})],
                  [hs[k] - as_[k] <= -TRAIL, as_[k] - hs[k] <= -TRAIL]) for k in blk]
        futs.append(ex.submit(_w, items, sims, flag))
    rows = []
    for f in futs:
        for gi, sides in f.result():
            for side in (0, 1):
                team = ht[gi] if side == 0 else at[gi]
                for st, vals in sides[side].items():
                    rows.append((gid[gi], team, side, int(games["season"][gi]), st) + tuple(float(x) for x in vals))
    log(f"{group}/{variant}: sims {time.time() - t1:.0f} s")
    sch = {"game_id": pl.String, "team": pl.String, "side": pl.Int64, "season": pl.Int64, "stat": pl.String} | \
        {c: pl.Float64 for c in ("mean", "var", "p10", "p90", "f_lo", "f_hi", "n_sims", "crps")}
    df = pl.DataFrame(rows, schema=sch, orient="row")
    act2 = act.with_columns(stat=pl.col("stat") + "@trail")
    df = df.join(pl.concat([act, act2]), on=["game_id", "team", "stat"], how="left")
    tr = {(g, ht[k]): hs[k] - as_[k] <= -TRAIL for k, g in enumerate(gid)} | \
         {(g, at[k]): as_[k] - hs[k] <= -TRAIL for k, g in enumerate(gid)}
    df = df.with_columns(actual=pl.when(pl.col("stat").str.ends_with("@trail") & ~pl.struct("game_id", "team").map_elements(
        lambda r: bool(tr[(r["game_id"], r["team"])]), return_dtype=pl.Boolean)).then(None).otherwise(pl.col("actual")))
    df = df.with_columns(group=pl.lit(group), variant=pl.lit(variant))
    if group == "chg":
        tg = TR.add_qb_flags(TR.load_team_games()).select("game_id", pl.col("posteam").alias("team"), "qb_change")
        df = df.join(tg, on=["game_id", "team"], how="left")
    else:
        df = df.with_columns(qb_change=pl.lit(False))
    out_dir.mkdir(parents=True, exist_ok=True)
    df.write_parquet(of)
    kf.write_text(key)
    write_roles_stamp(of)
    return df


def roles_stamp() -> dict:
    """Which snap-slot (roles) table this process reads (user 2026-12-09: part of every run's record)."""
    import hashlib
    from . import slots as SL
    p = U.ROLES[0]
    try:
        rel = str(p.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
    except ValueError:
        rel = str(p)
    return {"roles_table": rel, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "roles_src": SL.ROLES_SRC.name, "env_NFLSIM_S3_ROLES": bool(__import__("os").environ.get("NFLSIM_S3_ROLES"))}


def write_roles_stamp(of) -> None:
    """Sidecar <output>.roles.json next to a usage output (read by props_rule_v2.load_pair)."""
    import json
    of.with_suffix(".roles.json").write_text(json.dumps({**roles_stamp(), "output": of.name,
                                                         "stamped_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")},
                                                        indent=1))


def solve_anchor(games, R, po, pair, ex, log=print, mode: str = "final"):
    """Stage 2's anchor rule (as backtest.anchor_split with the equal split and forward_v2.anchor): one offense
    shift per team on pass and run until mean points match the market's (spread / total), final-mode solve sims
    and iterations, common random numbers across iterations, pooled secant slope; the sims run engine3 with the
    variant's usage (exits, share noise, pass mix drawn from their own streams, fixed across iterations)."""
    G, M = games.height, B.MODES[mode]
    n = M["solve_sims"]
    sp, tl = games["spread_line"].cast(pl.Float64).to_numpy(), games["total_line"].cast(pl.Float64).to_numpy()
    tgt = np.column_stack([(tl + sp) / 2, (tl - sp) / 2])
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((G, 2))
    W = np.full((G, 2), 0.5)
    slope = np.full((G, 2), S.ANCHOR_SLOPE0)
    seeds = S.sim_seeds(B.SEED, G * n)
    prev, times, errs = None, [], []
    for it in range(M["iters"] + 1):
        t0 = time.time()
        Ra = B.apply_shift(R, d, W)
        futs = [(blk, ex.submit(_w_pts, [(int(k), seeds[k * n:(k + 1) * n], Ra[k], pair(k)) for k in blk], n, flag))
                for blk, flag in B._blocks(po, n, ex._max_workers)]
        hp, tot = np.zeros(G), np.zeros(G)
        for blk, f in futs:
            hp[blk], tot[blk] = f.result()
        pts = np.column_stack([hp, tot - hp])
        err = np.where(ok[:, None], tgt - pts, 0.0)
        if prev is not None:
            dd, dp = d - prev[0], pts - prev[1]
            if (dd ** 2).sum() > 0:
                slope[:] = np.clip((dp * dd).sum() / (dd ** 2).sum(), 15.0, 150.0)
        times.append(round(time.time() - t0, 1))
        errs.append((float(np.abs(err).max()), float(np.abs(err).mean())))
        log(f"anchor iteration {it}: max |error| {errs[-1][0]:.2f}, mean |error| {errs[-1][1]:.3f} points ({times[-1]:.0f} s)")
        if np.abs(err).max() < S.ANCHOR_TOL or it == M["iters"]:
            break
        prev = (d.copy(), pts.copy())
        d = d + err / slope
    d = np.where(np.isfinite(d), d, 0.0)
    return d, {"times": np.array(times), "errs": np.array(errs), "slope": np.array(slope[0, 0])}


# --------------------------------------------------------------------------- report
def _sel(dfs: dict) -> dict:
    return {"control": {v: dfs[("ctl", v)] for v in VARIANTS},
            "QB-change": {v: dfs[("chg", v)].filter(pl.col("qb_change")) for v in VARIANTS}}


def crps_compare(sel: dict, seasons, stats) -> dict:
    """Per group: one-SE comparison of the per-team-game scaled CRPS sum (bucketed - plain, and each vs v1)."""
    out = {}
    for g, dv in sel.items():
        base = dv["v1"].filter(pl.col("season").is_in(list(seasons)) & pl.col("stat").is_in(stats)
                               & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
        scale = dict(base.group_by("stat").agg(pl.col("crps").mean()).iter_rows())
        tot = {}
        for v, d in dv.items():
            x = d.filter(pl.col("season").is_in(list(seasons)) & pl.col("stat").is_in(stats) & pl.col("crps").is_not_nan()
                         & pl.col("actual").is_not_null())
            x = x.with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(scale, default=None))
            tot[v] = x.group_by("game_id", "team").agg(pl.col("sc").sum()).sort("game_id", "team")
        j = tot["v1"].rename({"sc": "v1"}).join(tot["plain"].rename({"sc": "plain"}), on=["game_id", "team"]).join(
            tot["bucketed"].rename({"sc": "bucketed"}), on=["game_id", "team"])
        res = {"n": j.height, "mean": {v: j[v].mean() for v in VARIANTS}}
        for a, b in (("bucketed", "plain"), ("plain", "v1"), ("bucketed", "v1")):
            dlt = (j[a] - j[b]).to_numpy()
            res[f"{a}-{b}"] = (dlt.mean(), dlt.std(ddof=1) / np.sqrt(len(dlt)))
        out[g] = res
    return out


def _m(d, st, seasons, rng):
    return PC.metrics(d.filter((pl.col("stat") == st) & pl.col("season").is_in(list(seasons))), rng)


def report(dfs: dict, runtime: str) -> list[str]:
    rng = np.random.default_rng(B.SEED)
    sel = _sel(dfs)
    st_ = U.settings("plain"), U.settings("bucketed")
    md = [f"# Stage 3 item 1: usage hook, screen re-measure ({dt.date.today().isoformat()})", "",
          f"{B.MODES['screen']['sims']} sims per game, cached screen anchor shifts, common sim seeds across variants. "
          "All variants match sims to players by walk-forward snap slots. QB-change: the side with the new starter. "
          f"Trailing (@trail): team finished down {TRAIL}+ (sim: its own sims that finished that way). Runtime: {runtime}.",
          "", f"Usage settings (config [usage_shares], fit 2019-22): plain {st_[0]}; bucketed {st_[1]} "
          "(prior, halflife, last-season weight, K1, K2 per kind).", ""]
    stats_all = PROP_STATS + [f"{s}@trail" for s in PROP_STATS]
    md += ["## Decision: plain vs bucketed (one-SE, scaled CRPS summed per team-game; lower is better)", "",
           "| seasons | group | team-games | v1 | plain | bucketed | bucketed - plain (SE) | plain - v1 (SE) | bucketed - v1 (SE) |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    dec = {}
    for lab, ss in (("2019-22", PC.FIT), ("2023-24", PC.CHECK)):
        cmp_ = crps_compare(sel, ss, stats_all)
        for g, r in cmp_.items():
            f = lambda k: f"{r[k][0]:+.3f} ({r[k][1]:.3f})"  # noqa: E731
            md.append(f"| {lab} | {g} | {r['n']} | {r['mean']['v1']:.3f} | {r['mean']['plain']:.3f} | "
                      f"{r['mean']['bucketed']:.3f} | {f('bucketed-plain')} | {f('plain-v1')} | {f('bucketed-v1')} |")
            if lab == "2019-22":
                dec[g] = r["bucketed-plain"]
    md.append("")
    for g, (m, se) in dec.items():
        md.append(f"- {g}, 2019-22: bucketed - plain = {m:+.3f}, SE {se:.3f}: "
                  + ("bucketed better by more than 1 SE" if m < -se else "within 1 SE or worse: plain (simpler)"))
    md.append("")
    for lab, ss in (("2019-22", PC.FIT), ("2023-24", PC.CHECK)):
        md += [f"## {lab}: VR and bias by stat (v1 / plain / bucketed)", ""]
        for g, dv in sel.items():
            md += [f"### {g}", "", "| stat | team-games | VR v1 | VR plain | VR bucketed | bias v1 | bias plain | bias bucketed | "
                   "PIT 10-90 v1 / plain / bucketed |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for st in SHARE_STATS + PROP_STATS + [f"{s}@trail" for s in PROP_STATS] + TEAM_STATS:
                ms = [_m(dv[v], st, ss, rng) for v in VARIANTS]
                if not all(ms):
                    continue
                md.append(f"| {st} | {ms[0]['n']} | " + " | ".join(f"{m['vr']:.2f}" for m in ms) + " | "
                          + " | ".join(f"{m['bias']:+.3g}" for m in ms) + " | "
                          + " / ".join(f"{m['pit_cover']:.2f}" for m in ms) + " |")
            md.append("")
    md += ["## Median VR by layer (2019-24)", "", "| layer | group | v1 | plain | bucketed |", "|---|---|---:|---:|---:|"]
    for g, dv in sel.items():
        for layer in ("volume", "share", "efficiency", "outcome"):
            cells = []
            for v in VARIANTS:
                vr = [m["vr"] for st in PC.STATS if PC.LAYER[st][0] == layer and st not in ("team_points",)
                      for m in [_m(dv[v], st, PC.FIT + PC.CHECK, rng)] if m]
                cells.append(f"{np.median(vr):.2f}" if vr else "")
            md.append(f"| {layer} | {g} | " + " | ".join(cells) + " |")
    md.append("")
    return md


def availability(dfs: dict, variants) -> list[str]:
    """Report item 3: RB carry-share error in team-games where RB1 or RB2 didn't play or played < 35% of the
    snaps vs the rest. Excess = squared error minus sim variance (what a too-narrow sim leaves unexplained)."""
    rng = np.random.default_rng(B.SEED)
    md = ["## Report item 3: availability and the RB carry-share gap (2019-24)", "",
          "Affected = RB1 (walk-forward snap slot) was inactive or played under 35% of the snaps (most a teammate "
          "played: left early or lost the role), or RB2 was inactive (a normal RB2 often plays under 35%). Share of excess = the affected games' part of the total "
          "squared error beyond the sim variance.", "",
          "| group | variant | stat | affected share of team-games | VR affected | VR normal | VR all | share of excess from affected |",
          "|---|---|---|---:|---:|---:|---:|---:|"]
    for g, gname in (("ctl", "control"), ("chg", "QB-change")):
        for v in variants:
            d = dfs[(g, v)]
            if g == "chg":
                d = d.filter(pl.col("qb_change"))
            r1 = d.filter(pl.col("stat") == "RB1_rush_att").select("game_id", "team", p1=pl.col("played"))
            r2 = d.filter(pl.col("stat") == "RB2_rush_att").select("game_id", "team", p2=pl.col("played"))
            pl_ = r1.join(r2, on=["game_id", "team"], how="full", coalesce=True).with_columns(
                rb1=pl.col("p1").is_in(["none", "low"]).fill_null(False), rb2=(pl.col("p2") == "none").fill_null(False))
            for st in ("RB1_carry_share", "RB2_carry_share", "RB1_rush_att", "RB1_rush_yds"):
                x = d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan()).join(
                    pl_, on=["game_id", "team"], how="left").with_columns(
                    aff=(pl.col("rb1").fill_null(False) | pl.col("rb2").fill_null(False)))
                if x.height < 50:
                    continue
                e = ((x["actual"] - x["mean"]) ** 2 - x["var"]).to_numpy()
                a = x["aff"].to_numpy()
                ma, mn, mall = (PC.metrics(x.filter(pl.col("aff") == f), rng) for f in (True, False)), None, None
                ma, mn = list(ma)
                mall = PC.metrics(x, rng)
                md.append(f"| {gname} | {v} | {st} | {a.mean():.2f} | {ma['vr']:.2f} | {mn['vr']:.2f} | {mall['vr']:.2f} | "
                          f"{e[a].sum() / e.sum():.2f} |")
                r1m, r2m = x["rb1"].fill_null(False).to_numpy(), x["rb2"].fill_null(False).to_numpy()
                md.append(f"| | | of which RB1 out / < 35% | {r1m.mean():.2f} | | | | {e[r1m].sum() / e.sum():.2f} |")
                md.append(f"| | | of which RB2 inactive (RB1 played) | {(r2m & ~r1m).mean():.2f} | | | | "
                          f"{e[r2m & ~r1m].sum() / e.sum():.2f} |")
    md.append("")
    return md


def tuesday_section(dfs: dict, pairs) -> list[str]:
    """Report item 4: the same sims scored with ruled-out players removed vs Tuesday information."""
    rng = np.random.default_rng(B.SEED)
    md = ["## Report item 4: information timing (ruled-out players removed vs Tuesday information), 2019-24", "",
          "Tuesday: no injury report, so players ruled out later stay in their slots (their real stats are 0). "
          "QB1 is the actual starter in both.", "",
          "| group | model | stat | VR ruled-out removed | VR Tuesday | bias removed | bias Tuesday |", "|---|---|---|---:|---:|---:|---:|"]
    notes = []
    for g, gname in (("ctl", "control"), ("chg", "QB-change")):
        for v in pairs:
            a, b = dfs[(g, v)], dfs[(g, v + "_tue")]
            if g == "chg":
                a, b = a.filter(pl.col("qb_change")), b.filter(pl.col("qb_change"))
            for st in ("RB1_rush_att", "RB2_rush_att", "WR1_targets", "WR2_targets", "WR3_targets", "TE1_targets",
                       "WR1_rec_yds", "RB1_rush_yds", "team_points"):
                ma, mb = (PC.metrics(x.filter(pl.col("stat") == st), rng) for x in (a, b))
                if ma and mb:
                    md.append(f"| {gname} | {v} | {st} | {ma['vr']:.2f} | {mb['vr']:.2f} | {ma['bias']:+.3g} | {mb['bias']:+.3g} |")
        for v in pairs:
            a, b = dfs[(g, v)], dfs[(g, v + "_tue")]
            if g == "chg":
                a, b = a.filter(pl.col("qb_change")), b.filter(pl.col("qb_change"))
            stats = PROP_STATS
            sc = dict(a.filter(pl.col("stat").is_in(stats) & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
                      .group_by("stat").agg(pl.col("crps").mean()).iter_rows())
            t = [x.filter(pl.col("stat").is_in(stats) & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
                 .with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(sc, default=None))
                 .group_by("game_id", "team").agg(pl.col("sc").sum()) for x in (a, b)]
            j = t[0].join(t[1], on=["game_id", "team"], suffix="_t")
            dl = (j["sc_t"] - j["sc"]).to_numpy()
            notes.append(f"- {gname}, {v}: scaled CRPS per team-game, Tuesday minus ruled-out removed {dl.mean():+.3f} "
                      f"(SE {dl.std(ddof=1) / np.sqrt(len(dl)):.3f}, {len(dl)} team-games; the cost of not knowing the injury report)")
    md += [""] + notes
    md.append("")
    return md


MAIN_PROPS = ["QB1_pass_yds", "QB1_rush_yds", "RB1_rush_att", "RB1_rush_yds", "RB2_rush_att", "RB2_rush_yds"] + \
    [f"{s}_{st}" for s in ("WR1", "WR2", "WR3", "TE1") for st in ("targets", "rec", "rec_yds")]
TD_BINS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 1.01]


def _grp(dfs, g, v):
    d = dfs[(g, v)]
    return d.filter(pl.col("qb_change")) if g == "chg" else d


def _sc(d, st, ss, rng):
    return PC.metrics(d.filter((pl.col("stat") == st) & pl.col("season").is_in(list(ss))), rng)


def _crps_tg(d, st, ss):
    x = d.filter((pl.col("stat") == st) & pl.col("season").is_in(list(ss)) & pl.col("crps").is_not_nan()
                 & pl.col("actual").is_not_null()).select("game_id", "team", "crps")
    return x


def td_table(d: pl.DataFrame, st: str, ss) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Anytime-TD rows: sim P(TD) (mean of the indicator) and the actual indicator from the TD stats."""
    sl = st.split("_")[0]
    act = d.filter(pl.col("stat").is_in([f"{sl}_{t}" for t in ANYTD[sl]]) & pl.col("actual").is_not_null()).group_by(
        "game_id", "team").agg(td_actual=(pl.col("actual").sum() >= 1).cast(pl.Float64), k=pl.len())
    act = act.filter(pl.col("k") == len(ANYTD[sl])).drop("k")
    x = d.filter((pl.col("stat") == st) & pl.col("season").is_in(list(ss)) & pl.col("mean").is_not_nan()).drop(
        "actual").join(act, on=["game_id", "team"], how="inner").rename({"td_actual": "actual"})
    p, y = x["mean"].to_numpy(), x["actual"].to_numpy()
    rows = []
    for lo, hi in zip(TD_BINS[:-1], TD_BINS[1:]):
        m = (p >= lo) & (p < hi)
        if m.sum():
            rows.append(f"{lo:.1f}-{min(hi, 1):.1f}: {p[m].mean():.2f} vs {y[m].mean():.2f} (n {m.sum()})")
    return rows, p, y


def report_fixes(dfs: dict, runtime: str) -> list[str]:
    rng = np.random.default_rng(B.SEED)
    E1, E2 = PC.FIT, PC.CHECK
    md = [f"# Stage 3: mean-bias fixes, screen re-measure ({dt.date.today().isoformat()})", "",
          "200 sims per game, common seeds. Anchors: control = cached screen solve; QB-change = re-solved screen anchors "
          "with the walk-forward c (screen mode keeps the v1-engine anchors; final mode will re-solve with usage). "
          "Snap slots for all. Variants: v1 = no usage hook; plain0 = plain shares as chosen 2026-12-04; plain = plain + "
          "share calibration (other-player rate, slot-class factors) + slot YAC shift + per-QB scramble rate; plain_gl = "
          f"plain + a goal-line carry share. Runtime: {runtime}.", ""]
    md += ["## RB carry means (bias per team-game: plain0 -> plain)", "",
           "| group | seasons | RB1 carries | RB1 rush yds | RB2 carries | RB2 rush yds |", "|---|---|---:|---:|---:|---:|"]
    for g, gn in (("ctl", "control"), ("chg", "QB-change")):
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            cells = []
            for st in ("RB1_rush_att", "RB1_rush_yds", "RB2_rush_att", "RB2_rush_yds"):
                a, b = (_sc(_grp(dfs, g, v), st, ss, rng) for v in ("plain0", "plain"))
                cells.append(f"{a['bias']:+.2f} -> {b['bias']:+.2f}")
            md.append(f"| {gn} | {lab} | " + " | ".join(cells) + " |")
    md.append("")
    md += ["## Receiving yards (bias per team-game: plain0 -> plain; slot YAC shift fit 2019-22)", "",
           "| group | seasons | " + " | ".join(f"{s} rec yds" for s in ("RB1", "RB2", "WR1", "WR2", "WR3", "TE1")) + " | team pass yds |",
           "|---|---|" + "---:|" * 7]
    for g, gn in (("ctl", "control"), ("chg", "QB-change")):
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            cells = []
            for st in [f"{s}_rec_yds" for s in ("RB1", "RB2", "WR1", "WR2", "WR3", "TE1")] + ["team_pass_yds"]:
                a, b = (_sc(_grp(dfs, g, v), st, ss, rng) for v in ("plain0", "plain"))
                cells.append(f"{a['bias']:+.1f} -> {b['bias']:+.1f}")
            md.append(f"| {gn} | {lab} | " + " | ".join(cells) + " |")
    md.append("")
    md += ["## Backup QB: walk-forward c (QB-change side; v1 engine, old constant c -> walk-forward c)", "",
           "| seasons | team-games | QB1 pass yds bias | VR | CRPS mean | CRPS diff (SE) | team points bias |", "|---|---:|---:|---:|---:|---:|---:|"]
    if ("chg", "v1_c0") in dfs:
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            a, b = (_sc(_grp(dfs, "chg", v), "QB1_pass_yds", ss, rng) for v in ("v1_c0", "v1"))
            pa, pb = (_sc(_grp(dfs, "chg", v), "team_points", ss, rng) for v in ("v1_c0", "v1"))
            ca, cb = (_crps_tg(_grp(dfs, "chg", v), "QB1_pass_yds", ss) for v in ("v1_c0", "v1"))
            j = ca.join(cb, on=["game_id", "team"], suffix="_b")
            dl = (j["crps_b"] - j["crps"]).to_numpy()
            md.append(f"| {lab} | {a['n']} | {a['bias']:+.2f} -> {b['bias']:+.2f} | {a['vr']:.2f} -> {b['vr']:.2f} | "
                      f"{j['crps'].mean():.2f} -> {j['crps_b'].mean():.2f} | {dl.mean():+.3f} ({dl.std(ddof=1) / np.sqrt(len(dl)):.3f}) | "
                      f"{pa['bias']:+.2f} -> {pb['bias']:+.2f} |")
    md.append("")
    md += ["## QB rushing (plain0 -> plain: designed-run share calibration + per-QB scramble rate)", "",
           "| group | seasons | stat | bias | VR | calib. slope | CRPS diff (SE) |", "|---|---|---|---:|---:|---:|---:|"]
    for g, gn in (("ctl", "control"), ("chg", "QB-change")):
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            for st in ("QB1_rush_att", "QB1_rush_yds"):
                a, b = (_sc(_grp(dfs, g, v), st, ss, rng) for v in ("plain0", "plain"))
                ca, cb = (_crps_tg(_grp(dfs, g, v), st, ss) for v in ("plain0", "plain"))
                j = ca.join(cb, on=["game_id", "team"], suffix="_b")
                dl = (j["crps_b"] - j["crps"]).to_numpy()
                md.append(f"| {gn} | {lab} | {st} | {a['bias']:+.2f} -> {b['bias']:+.2f} | {a['vr']:.2f} -> {b['vr']:.2f} | "
                          f"{a['slope']:.2f} -> {b['slope']:.2f} | {dl.mean():+.3f} ({dl.std(ddof=1) / np.sqrt(len(dl)):.3f}) |")
    md.append("")
    md += ["## Anytime TD calibration (predicted P(TD) bin: mean predicted / actual rate (n)), both groups pooled", "",
           "Brier difference plain_gl - plain per team-game (negative = goal-line share better); 2019-22 decides.", ""]
    for lab, ss in (("2019-22", E1), ("2023-24", E2)):
        md += [f"### {lab}", "", "| slot | variant | calibration by bin | Brier |", "|---|---|---|---:|"]
        for sl in ("RB1", "RB2", "WR1", "TE1"):
            br = {}
            for v in ("v1", "plain0", "plain", "plain_gl"):
                p, y = [], []
                for g in ("ctl", "chg"):
                    _, p_, y_ = td_table(_grp(dfs, g, v), f"{sl}_anytd", ss)
                    p.append(p_)
                    y.append(y_)
                p, y = np.concatenate(p), np.concatenate(y)
                rows = []
                for lo, hi in zip(TD_BINS[:-1], TD_BINS[1:]):
                    m = (p >= lo) & (p < hi)
                    if m.sum():
                        rows.append(f"{lo:.1f}-{min(hi, 1):.1f}: {p[m].mean():.2f}/{y[m].mean():.2f} ({m.sum()})")
                br[v] = (p - y) ** 2
                md.append(f"| {sl} | {v} | " + "; ".join(rows) + f" | {br[v].mean():.4f} |")
            if len(br["plain"]) == len(br["plain_gl"]):
                dl = br["plain_gl"] - br["plain"]
                md.append(f"| {sl} | plain_gl - plain | | {dl.mean():+.4f} (SE {dl.std(ddof=1) / np.sqrt(len(dl)):.4f}) |")
        md.append("")
    md += ["## Calibration slope (actual on sim mean) for the main props; < 0.85 flagged", "",
           "| group | seasons | stat | v1 | plain0 | plain | plain_gl |", "|---|---|---|---:|---:|---:|---:|"]
    for g, gn in (("ctl", "control"), ("chg", "QB-change")):
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            for st in MAIN_PROPS:
                cells = []
                for v in ("v1", "plain0", "plain", "plain_gl"):
                    m = _sc(_grp(dfs, g, v), st, ss, rng)
                    cells.append(f"**{m['slope']:.2f}** (flag)" if m["slope"] < 0.85 else f"{m['slope']:.2f}")
                md.append(f"| {gn} | {lab} | {st} | " + " | ".join(cells) + " |")
    md.append("")
    md += ["## Overall: scaled CRPS per team-game over the RB1/RB2, WR1-3, TE1 props (no TDs)", "",
           "| group | seasons | plain - plain0 (SE) | plain_gl - plain (SE) |", "|---|---|---:|---:|"]
    stats = [x for x in PROP_STATS if not x.endswith("_td")]
    for g, gn in (("ctl", "control"), ("chg", "QB-change")):
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            base = _grp(dfs, g, "plain0").filter(pl.col("stat").is_in(stats) & pl.col("season").is_in(list(ss))
                                                 & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
            scale = dict(base.group_by("stat").agg(pl.col("crps").mean()).iter_rows())
            tot = {}
            for v in ("plain0", "plain", "plain_gl"):
                x = _grp(dfs, g, v).filter(pl.col("stat").is_in(stats) & pl.col("season").is_in(list(ss))
                                           & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
                tot[v] = x.with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(scale, default=None)).group_by(
                    "game_id", "team").agg(pl.col("sc").sum())
            j = tot["plain0"].join(tot["plain"], on=["game_id", "team"], suffix="_p").join(
                tot["plain_gl"], on=["game_id", "team"], suffix="_g")
            d1 = (j["sc_p"] - j["sc"]).to_numpy()
            d2 = (j["sc_g"] - j["sc_p"]).to_numpy()
            md.append(f"| {gn} | {lab} | {d1.mean():+.3f} ({d1.std(ddof=1) / np.sqrt(len(d1)):.3f}) | "
                      f"{d2.mean():+.3f} ({d2.std(ddof=1) / np.sqrt(len(d2)):.3f}) |")
    md.append("")
    md += ["## Team totals (bias: v1 / plain0 / plain)", "", "| group | seasons | " + " | ".join(TEAM_STATS) + " |",
           "|---|---|" + "---:|" * len(TEAM_STATS)]
    for g, gn in (("ctl", "control"), ("chg", "QB-change")):
        for lab, ss in (("2019-22", E1), ("2023-24", E2)):
            cells = []
            for st in TEAM_STATS:
                cells.append(" / ".join(f"{_sc(_grp(dfs, g, v), st, ss, rng)['bias']:+.2f}" for v in ("v1", "plain0", "plain")))
            md.append(f"| {gn} | {lab} | " + " | ".join(cells) + " |")
    md.append("")
    return md


def load(variants) -> dict:
    dfs = {}
    for v in variants:
        for g in PC.GROUPS:
            f = B.OUT / "screen" / f"usage_{g}_{v}.parquet"
            if f.exists():
                dfs[(g, v)] = pl.read_parquet(f)
    return dfs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=B.WORKERS)
    ap.add_argument("--variants", nargs="*", default=VARIANTS)
    ap.add_argument("--report-only", action="store_true", help="report from the stored parquets (no key check)")
    ap.add_argument("--runtime", default="")
    ap.add_argument("--fixes", action="store_true", help="write the mean-bias fixes report")
    ap.add_argument("--mode", default="screen", choices=list(B.MODES))
    a = ap.parse_args(argv)
    t0 = time.time()
    if a.report_only:
        dfs = load(VARIANTS + [v + "_tue" for v in VARIANTS])
        runtime = a.runtime
    else:
        dfs = {}
        with B.make_pool(max(1, min(a.workers, int(B.free_mem_gb() // B.MEM_PER_WORKER_GB)))) as ex:
            for v in a.variants:
                for g in PC.GROUPS:
                    dfs[(g, v)] = run_variant(g, v, a.mode, ex)
        runtime = f"{time.time() - t0:.0f} s"
        print(f"runtime {runtime}")
        if a.mode != "screen":       # final-mode outputs are reported by stage3/final_report.py
            return 0
        dfs = load(VARIANTS + [v + "_tue" for v in VARIANTS]) | dfs
    if a.fixes:
        dfs = load(list(MODELS) + ["v1_c0"]) | {k: v for k, v in dfs.items()}
        MDF.write_text(chr(10).join(report_fixes(dfs, runtime)) + chr(10))
        print(f"wrote {MDF.relative_to(ROOT)}")
        return 0
    if all((g, v) in dfs for g in PC.GROUPS for v in VARIANTS):
        md = report(dfs, runtime) + availability(dfs, VARIANTS)
        tue = [v for v in VARIANTS if all((g, v + "_tue") in dfs for g in PC.GROUPS)]
        if tue:
            md += tuesday_section(dfs, tue)
        MD.write_text(chr(10).join(md) + chr(10))
        print(f"wrote {MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
