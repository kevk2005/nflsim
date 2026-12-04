"""Situation feature matrix shared by the fitter and the engine (same code -> same numbers).

Every yes/no and multi-way league-average model in the engine is a logistic regression on
``situation(...)`` plus a few model-specific columns. Ratings (Stage 3+) are added to the log-odds.
"""
from __future__ import annotations

import numpy as np

SITU_NAMES = [
    "const", "d2", "d3", "d4", "ltg", "ltg_d2", "ltg_d3", "ltg_d4", "tg1", "tg2",
    "ylf", "ylf2", "gl5", "gl10", "rz", "g2g", "sdc", "sdc2", "late", "sdc_late", "sdc_late3",
    "h2", "hm2", "hm2_trail", "hm2_lead", "q4_5", "q4_5_lead", "q4_5_trail", "q2end",
    "to_off_late", "to_def_late", "blow_lead", "blow_trail", "hfrac", "d4_ylf", "d4_sdc_late",
    "tg1_d2", "tg1_d3", "tg1_d4", "tg3", "tg3_d3", "g2g_d1", "gl5_d1", "ltg2", "ltg2_d1", "ltg2_d3",
]


def situation(down, togo, yl, sd, hsecs, qtr, gsecs, to_off, to_def) -> np.ndarray:
    down = np.asarray(down, float)
    togo = np.maximum(np.asarray(togo, float), 1.0)
    yl = np.asarray(yl, float)
    sd = np.asarray(sd, float)
    hsecs = np.asarray(hsecs, float)
    qtr = np.asarray(qtr, float)
    gsecs = np.asarray(gsecs, float)
    to_off = np.asarray(to_off, float)
    to_def = np.asarray(to_def, float)
    n = down.shape[0]
    X = np.empty((n, len(SITU_NAMES)))
    d2, d3, d4 = (down == 2), (down == 3), (down == 4)
    ltg = np.log(togo)
    ylf = yl / 100.0
    sdc = np.clip(sd, -28, 28) / 10.0
    late = np.clip(1.0 - np.maximum(gsecs, 0) / 3600.0, 0, 1)
    late = np.where(qtr >= 5, 1.0, late)
    h2 = qtr >= 3
    hm2 = hsecs <= 120
    trail, lead = sd < 0, sd > 0
    q4_5 = (qtr >= 4) & (hsecs <= 300)
    cols = [
        np.ones(n), d2, d3, d4, ltg, ltg * d2, ltg * d3, ltg * d4, togo <= 1, togo <= 2,
        ylf, ylf ** 2, yl <= 5, yl <= 10, yl <= 20, togo >= yl, sdc, sdc ** 2, late, sdc * late,
        sdc * late ** 3, h2, hm2, hm2 & trail, hm2 & lead, q4_5, q4_5 & lead, q4_5 & trail,
        (qtr == 2) & hm2, to_off * hm2, to_def * hm2, (sd >= 17) & h2, (sd <= -17) & h2,
        np.minimum(hsecs, 1800) / 1800.0, d4 * ylf, d4 * sdc * late,
        (togo <= 1) & d2, (togo <= 1) & d3, (togo <= 1) & d4, togo <= 3, (togo <= 3) & d3,
        (togo >= yl) & (down == 1), (yl <= 5) & (down == 1), ltg ** 2, ltg ** 2 * (down == 1), ltg ** 2 * d3,
    ]
    for j, c in enumerate(cols):
        X[:, j] = c
    return X


def onehot(v, k: int) -> np.ndarray:
    """k-1 dummy columns (level 0 is the reference)."""
    v = np.asarray(v, int)
    return (v[:, None] == np.arange(1, k)[None, :]).astype(float)


def air_feats(ay, yl) -> np.ndarray:
    ay = np.asarray(ay, float)
    yl = np.asarray(yl, float)
    room = yl - ay  # yards between the catch point and the goal line (<=0: end zone)
    return np.column_stack([
        ay / 10, (ay / 10) ** 2, ay <= 0, ay >= 20, ay >= 35, np.clip(ay, 0, 60) ** 0.5,
        room <= 0, (room > 0) & (room <= 5),
    ])


AIR_NAMES = ["ay10", "ay10sq", "behind_los", "deep20", "deep35", "sqrt_ay", "in_endzone", "near_goal"]


# ---------------------------------------------------------------- score x time bands (urgency)
# Offense score margin bands and game-clock bands shared by the run/pass model, the between-snap
# tempo tables and the situational validation tables.
SCORE_BAND_NAMES = ["down 17+", "down 9-16", "down 1-8", "tied", "up 1-8", "up 9-16", "up 17+"]
TIME_BAND_NAMES = ["Q1-Q3 (not Q2 last 2:00)", "Q2 last 2:00", "Q4 15:00-5:01", "Q4 5:00-2:01", "Q4 last 2:00"]
N_SB, N_TB = len(SCORE_BAND_NAMES), len(TIME_BAND_NAMES)


def score_band(sd) -> np.ndarray:
    return np.digitize(np.asarray(sd, float), [-16, -8, 0, 1, 9, 17])


def time_band(qtr, clock) -> np.ndarray:
    """Overtime (10 min) is treated like the 4th quarter by clock."""
    qtr = np.asarray(qtr)
    clock = np.asarray(clock, float)
    t = np.zeros(qtr.shape, int)
    t[(qtr == 2) & (clock <= 120)] = 1
    q4 = qtr >= 4
    t[q4 & (clock > 300)] = 2
    t[q4 & (clock <= 300) & (clock > 120)] = 3
    t[q4 & (clock <= 120)] = 4
    return t


_TB_SHORT = ["q2_last2", "q4_15to5", "q4_5to2", "q4_last2"]
_SB_SHORT = ["down17", "down9_16", "down1_8", "tied", "up1_8", "up9_16", "up17"]
URG_NAMES = [f"urg_{t}_{s}" for t in _TB_SHORT for s in _SB_SHORT]
URG_NAMES = URG_NAMES + [f"{n}_d1" for n in URG_NAMES]


def urgency(sd, qtr, clock, down) -> np.ndarray:
    """One indicator per (late time band x score band), 4 x 7 = 28 columns, plus the same 28 on 1st down.

    Lets the run/pass call jump when a team must chase (or kill) the game instead of following one
    smooth score slope; 1st down gets its own jump because that's where real teams change most.
    """
    tb, sb = time_band(qtr, clock), score_band(sd)
    cell = np.where(tb > 0, (tb - 1) * N_SB + sb, -1)
    U = (cell[:, None] == np.arange((N_TB - 1) * N_SB)[None, :]).astype(float)
    return np.column_stack([U, U * (np.asarray(down) == 1)[:, None]])


# ---------------------------------------------------------------- depth-slot usage situations
USAGE_SITU_NAMES = ["early downs", "3rd/4th down", "goal line / short yardage", "red zone", "two-minute drill",
                    "blowout"]
N_US = len(USAGE_SITU_NAMES)


def usage_situ(qtr, clock, sd, down, togo, yl) -> np.ndarray:
    """One situation per snap, first match wins: blowout (Q4/OT, margin 17+, or 2nd half 24+) > two-minute
    drill (last 2:00 of Q2, or of Q4/OT down 1-16 or tied) > goal line / short yardage (ball at the 2 or
    closer, or 3rd/4th & 1) > red zone (inside the 20) > 3rd/4th down > early downs."""
    qtr, clock, sd, down, togo, yl = (np.asarray(x, float) for x in (qtr, clock, sd, down, togo, yl))
    blow = ((qtr >= 4) & (np.abs(sd) >= 17)) | ((qtr >= 3) & (np.abs(sd) >= 24))
    two = (clock <= 120) & ((qtr == 2) | ((qtr >= 4) & (sd <= 0) & (sd >= -16)))
    gl = (yl <= 2) | ((down >= 3) & (togo <= 1))
    out = np.zeros(len(qtr), int)
    out[down >= 3] = 1
    out[yl <= 20] = 3
    out[gl] = 2
    out[two] = 4
    out[blow] = 5
    return out
