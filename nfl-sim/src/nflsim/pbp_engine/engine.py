"""Play-by-play NFL game engine (Stage 1: league-average teams and players).

All simulated games advance together as NumPy arrays: each loop step resolves the next event
(kickoff, try, or one scrimmage snap) for every game that isn't over. Every random draw comes from
that game's own counter-based stream (rng.StreamRNG), so any single game replays exactly from its seed.

One step per snap: the result of each play (yards, completion, turnover, time used) is drawn as an
outcome; player movement during the play is not simulated. The clock runs between snaps.

Every probability comes from config/pbp_engine.toml (fitted by fit.py). Hand-set football rules
(field geometry, kickoff/overtime format, clock rules, end-of-half decisions) are in RULES below.
"""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .data import PERSONNEL, PERSONNEL_NAMES
from .features import N_US, usage_situ, SCORE_BAND_NAMES, TIME_BAND_NAMES, air_feats, onehot, score_band, situation, urgency
from .fit import (CONFIG, END_HALF_SECS, FG_RANGE_YL, FOURTH, LATE_SECS, PASS_TYPES, POS_SLOTS, RUN_TYPES, SLOT_GROUP,
                  SLOTS, ay_bucket, dist_bucket, end_half_bucket, gain_bucket, hurry, kick_now_bucket, need_bucket,
                  need_fg, needs_clock, score_state, shot_state, tempo, to_time_bucket, zone3, zone4, zone7)
from .exits import CAUSES, ExitModel, margin_bin
from .qtable import QTable
from .team_terms import TeamTerms, late_call_features, late_fg_features, tilt
from .rng import StreamRNG, sim_seeds

# ----------------------------------------------------------------------------------------------
# Hand-set rules (NFL rulebook / format, not fitted)
RULES = {
    "quarter_secs": 900,
    "ot_secs_regular": 600,       # regular-season OT: 10 minutes, ties allowed (since 2017)
    "ot_secs_playoff": 900,
    "ot_timeouts_regular": 2,
    "ot_both_possess": True,      # 2025 rule: both teams get a possession in regular-season OT too
    "timeouts_per_half": 3,
    "fg_snap_yards": 18,          # kick distance = yardline + 18 (end zone 10 + 8-yard snap/hold)
    "missed_fg_spot_yards": 8,    # missed FG: ball to the spot of the kick (or the 20, whichever is better)
    "fg_max_yl": 47,              # never attempt beyond a 65-yard kick
    "last_play_secs": 6,          # one play left in the half
    "fg_range_yl": 40,            # end-of-half FG range (<=58-yard kick)
    "hail_mary_max_yl": 70,
    "kneel_play_secs": 1.0,
    "kneel_runoff_secs": 39.0,    # play clock a kneeling offense can burn between snaps
    "two_min_warning": 120,
    "touchback_ko_yl": 65,        # 2025 kickoff rules: touchback to the 35 (informational; fitted table)
    "max_steps": 700,
}

# ----------------------------------------------------------------------------------------------
# Indices
KICKOFF, FREE_KICK, PAT, SCRIM, DONE = 0, 1, 2, 3, 4
QB1, QB2 = 0, 1
K_SLOT, P_SLOT = len(SLOTS), len(SLOTS) + 1
ALL_SLOTS = SLOTS + ["K", "P"]
N_SLOTS = len(ALL_SLOTS)

PSTATS = ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "sacked", "sack_yds",
          "rush_att", "rush_yds", "rush_td", "targets", "rec", "rec_yds", "rec_td", "fumbles", "fumbles_lost",
          "fg_att", "fg_made", "fg_long", "xp_att", "xp_made", "punts", "two_pt_made", "long_rush", "long_rec"]
PS = {k: i for i, k in enumerate(PSTATS)}

TSTATS = [
    "points", "plays", "dropbacks", "pass_att", "pass_cmp", "pass_yds", "pass_td", "ints", "sacks", "sack_yds",
    "scrambles", "scramble_yds", "throwaways", "rush_att", "rush_yds", "rush_td", "designed_runs", "fumbles",
    "fumbles_lost", "first_downs", "third_att", "third_conv", "fourth_att", "fourth_conv", "fourth_go",
    "fourth_decisions", "penalties", "penalty_yds", "pre_snap_pen", "dpi", "dpi_yds", "punts", "fg_att",
    "fg_made", "fg_blocked", "xp_att", "xp_made", "two_att", "two_made", "drives", "drive_start_yl",
    "dr_td", "dr_fg", "dr_punt", "dr_turnover", "dr_downs", "dr_end_half", "dr_missed_fg", "dr_safety",
    "dr_opp_td", "top_secs", "timeouts", "kneels", "spikes", "explosive_run10", "explosive_run20",
    "explosive_pass20", "explosive_pass40", "safeties_allowed", "def_td", "kick_ret_td", "punt_ret_td",
    "strip_sacks", "strip_sacks_lost", "pick_six", "punts_blocked", "fg_blocked_ret_td", "onside_att",
    "onside_rec", "hail_mary", "pressures", "blitzes_faced", "man_faced", "single_high_faced", "screens",
    "play_action", "qb_exits", "td", "rz_trips", "two_min_warning_plays", "def_two_pt", "fake_punts",
    "fake_fgs", "qb_exit_rest", "qb_exit_injury", "qb_exit_bench", "air_yards", "yac", "ko_touchback", "ko_returns", "ko_ret_start_yl", "rz_td", "throws",
]
TS = {k: i for i, k in enumerate(TSTATS)}

# shared diagnostics (league tables, not per sim)
# SimResult.snaps columns (diagnostics): drive = the offense's drive count so far; to_off / to_def = timeouts left
PLAY_KINDS = ["run", "sack", "scramble", "incomplete", "complete"]   # SimResult.diag["plays"] kind codes
SNAP_COLS = ["sim", "qtr", "clock", "sd", "down", "togo", "pos", "dropback", "yl", "drive", "to_off", "to_def"]
TOGO_BINS = [1, 2, 4, 7, 11, 16]  # togo 1, 2-3, 4-6, 7-10, 11-15, 16+


def _sig(z):
    return 1.0 / (1.0 + np.exp(-z))


def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _choose(P, u):
    c = np.cumsum(P, axis=1)
    return np.minimum((c < u[:, None] * c[:, -1:]).sum(axis=1), P.shape[1] - 1)


RCOLS = ["off_pass", "def_pass", "off_run", "def_run", "home", "proe", "fourth", "pace"]
N_RCOLS = len(RCOLS)


class Params:
    def __init__(self, path: Path | str = CONFIG):
        with open(path, "rb") as f:
            c = tomllib.load(f)
        self.c = c
        self.meta = c["meta"]
        self.coef = {k: np.asarray(c[k]["coef"], float) for k in
                     ["call_pass", "fourth_down", "personnel", "pass_type", "blitz", "man", "single_high",
                      "pressure", "dropback", "throw", "run_type", "fg"]}
        self.q = {
            "air": QTable(c["air_yards"]), "yac": QTable(c["yac"]), "run": QTable(c["run_yards"]),
            "sack": QTable(c["sack_yards"]), "scramble": QTable(c["scramble_yards"]),
            "fum_ret": QTable(c["fumble_return"]), "int_ret": QTable(c["int_return"]),
            "dpi": QTable(c["penalty"]["dpi_yards"]), "punt_recv": QTable(c["punt"]["receiving_yl"]),
            "punt_keep": QTable(c["punt"]["keeps_yl"]), "punt_block": QTable(c["punt"]["blocked_yl"]),
            "ko": QTable(c["kickoff"]["receiving_yl"]), "fk": QTable(c["free_kick"]["receiving_yl"]),
            "onside_rec": QTable(c["onside"]["recovered_kicking_yl"]),
            "onside_fail": QTable(c["onside"]["failed_receiving_yl"]),
            "runoff": QTable(c["clock"]["runoff"]), "runoff_pre_to": QTable(c["clock"]["runoff_before_timeout"]),
            "aborted": QTable(c["aborted_snap"]["yards"]), "runoff_oob": QTable(c["clock"]["runoff_oob"]),
            "runoff_end_half": QTable(c["clock"]["runoff_end_half"]),
        }
        self.dur = {k: QTable(v) for k, v in c["clock"]["duration"].items()}
        self.target_w = {k: np.asarray(c["target"][k]["weights"]) for k in ["screen", "other"]}  # [situ, slot]
        self.carrier_w = {k: np.asarray(v["weights"]) for k, v in c["carrier"].items() if isinstance(v, dict)}
        self.carrier_rb = np.stack([self.carrier_w[f"rb_{k}"] for k in range(N_US)])
        # position -> count -> [situ, slot]
        self.on_field = {pos: {n: np.asarray(w) for n, w in t.items()} for pos, t in c["on_field"]["odds_weights"].items()}
        self.fum = c["fumble"]
        self.pen = c["penalty"]
        self.punt_rate = np.asarray(c["punt"]["category_rate"])
        self.onside_rate = np.asarray(c["onside"]["attempt_rate"])
        self.go2 = np.asarray(c["pat"]["go_for_two"])
        self.to_off = np.asarray(c["timeouts"]["offense"])
        self.to_fresh_off = np.asarray(c["timeouts"]["fresh_offense"])
        self.to_fresh_def = np.asarray(c["timeouts"]["fresh_defense"])
        self.to_kneel_def = np.asarray(c["timeouts"]["defense_after_kneel"]) if "defense_after_kneel" in c["timeouts"] else None
        self.to_def = np.asarray(c["timeouts"]["defense"])
        self.to_end_half = np.asarray(c["timeouts"]["end_half_offense"])
        self.qb_exits = ExitModel(c["qb_exit"])
        eg = c["endgame"]
        self.kick_now = np.asarray(eg["kick_now"]["p"])
        self.q["shot_air"] = QTable(eg["shot_air_yards"])
        self.shot_res = np.asarray(eg["shot_result"]["p"])
        self.oob = np.asarray(c["out_of_bounds"]["rate"])
        self.pre_to_caller = "caller" in c["clock"]["runoff_before_timeout"].get("key", "")
        self.oob_lead = float(c["out_of_bounds"].get("protect_lead_ratio", 1.0))
        self.eoh = c["end_of_half"]
        self.kneel_tab = np.asarray(self.eoh["kneel_rate"])
        self.spike_tab = np.asarray(self.eoh["spike_rate"])
        # conditional rates for penalties that only apply to some outcomes
        db = dict(zip(c["dropback"]["classes"], c["dropback"]["observed_share"]))
        self.p_dpi_inc = self.pen["dpi_given_incomplete_or_int"]
        self.p_ground_away = self.pen["pass"]["grounding"] / db["throwaway"]
        pat = c["pat"]
        share2 = pat["n_2pt"] / (pat["n_2pt"] + pat["n_xp"])
        p_fail = (1 - share2) * (1 - pat["xp_make"]) + share2 * (1 - pat["two_pt_success"])
        self.def_ret_per_fail = pat["def_return_rate"] / p_fail
        self.tt = TeamTerms(c.get("team_terms"))   # Stage 2: team strength terms (zeros if absent)


@dataclass
class SimResult:
    seeds: np.ndarray
    score: np.ndarray              # (N, 2) home, away
    team: np.ndarray               # (N, 2, len(TSTATS))
    player: np.ndarray             # (N, 2, N_SLOTS, len(PSTATS))
    ot: np.ndarray                 # (N,) bool
    steps: int
    logs: dict = field(default_factory=dict)   # sim -> list of play dicts (sampled sims)
    trace: dict = field(default_factory=dict)  # sim -> list of trace lines
    diag: dict = field(default_factory=dict)   # league tables for validation
    snaps: np.ndarray | None = None            # optional: one row per run/pass call (see SNAP_COLS)
    usage: np.ndarray | None = None            # optional: [kind 0 snap/1 carry/2 target, situation, bitmask/slot]

    @property
    def margin(self):
        return self.score[:, 0] - self.score[:, 1]

    @property
    def total(self):
        return self.score.sum(1)


class Game:
    """Vectorized state for N simulated games of one matchup (home = team 0, away = team 1)."""

    def __init__(self, P: Params, n: int, seed: int = 0, seeds: np.ndarray | None = None, playoff: bool = False,
                 log_sample: int = 20, trace: bool = False, ratings=None):
        self.P = P
        # Stage 2 team strength: ratings[team] = (off_pass, def_pass, off_run, def_run, home, proe, fourth, pace)
        # with home 1 for the home team at a non-neutral site; (2, 5) means no tendencies. Either one matchup
        # for every sim, (2, k), or one per sim, (n, 2, k). None (or all zero) = league-average teams = Stage 1.
        if ratings is not None:
            ratings = np.asarray(ratings, float)
            if ratings.ndim == 2:
                ratings = np.broadcast_to(ratings, (n,) + ratings.shape)
            if ratings.shape[-1] < N_RCOLS:
                ratings = np.concatenate([ratings, np.zeros(ratings.shape[:-1] + (N_RCOLS - ratings.shape[-1],))], axis=-1)
            ratings = np.ascontiguousarray(ratings.reshape(n, 2, N_RCOLS))
        self.R = ratings
        self.has_r = self.R is not None and bool(np.any(self.R != 0))
        self.n = n
        self.seeds = sim_seeds(seed, n) if seeds is None else np.asarray(seeds, np.uint64)
        self.rng = StreamRNG(self.seeds)
        self.playoff = playoff
        self.trace_on = trace
        self.log_mask = np.zeros(n, bool)
        self.log_mask[:min(log_sample, n)] = True
        self.logs = {int(i): [] for i in np.where(self.log_mask)[0]}
        self.traces = {int(i): [] for i in np.where(self.log_mask)[0]} if trace else {}
        z = lambda dt=np.int16: np.zeros(n, dt)  # noqa: E731
        self.qtr = np.ones(n, np.int16)
        self.clock = np.full(n, float(RULES["quarter_secs"]))
        self.running = np.zeros(n, bool)
        self.score = np.zeros((n, 2), np.int32)
        self.pos = z(np.int8)
        self.down = np.ones(n, np.int16)
        self.togo = np.full(n, 10, np.int16)
        self.yl = np.full(n, 75, np.int16)
        self.to = np.full((n, 2), RULES["timeouts_per_half"], np.int8)
        self.phase = np.full(n, KICKOFF, np.int8)
        self.kick_team = z(np.int8)
        self.first_recv = z(np.int8)
        self.warned = np.zeros(n, bool)
        self.qb_out = np.zeros((n, 2), bool)
        self.qb_tov = np.zeros((n, 2), np.int16)     # starting QB's turnovers so far (benching hazard)
        self.qb_ptype = np.full((n, 2), -1, np.int8)  # what the starter did on his last play (injury hazard), once
        self.ot_first = z(np.int8)
        self.ot_phase = z(np.int8)
        self.ot = np.zeros(n, bool)
        self.drive_on = np.zeros(n, bool)
        self.drive_start = np.zeros((n, 5))     # (qtr, clock, offense score diff, yard line, play count) at drive start (diagnostics)
        self.play_no = np.zeros(n, np.int32)
        self.T = np.zeros((n, 2, len(TSTATS)), np.float32)
        self.PL = np.zeros((n, 2, N_SLOTS, len(PSTATS)), np.float32)
        self.diag = {"pass_by_dd": np.zeros((4, len(TOGO_BINS) + 1, 2)),
                     "fourth_by_yl": np.zeros((10, 3)), "runoff_sum": np.zeros(2),
                     "q4_lead_runs": np.zeros(2), "q2_late_snaps": 0.0,
                     "plays_by_qtr": np.zeros(6), "to_by_qtr": np.zeros(6), "running_snaps_by_qtr": np.zeros(6),
                     "runoff_by_qtr": np.zeros(6), "to_tb": np.zeros((2, 2, 5, 2)), "exp_tb": np.zeros((2, 2, 5)), "gap_sum": np.zeros((6, 12, 2)), "gap_n": np.zeros((6, 12, 2))}
        self.last_kind = np.full(n, -1, np.int8)
        self.last_qtr = np.zeros(n, np.int16)
        self.last_clock = np.zeros(n)
        self.to_since = np.zeros(n, bool)
        self.prev_grp = np.zeros(n, np.int8)
        self.rz_flag = np.zeros(n, bool)
        self.shot = np.zeros(n, np.int8)       # shot-play state of the current snap (0 none, 1 last play, 2 no TO)
        self.ez_only = np.zeros(n, bool)       # look-ahead: the only safe play is a throw into the end zone
        self.snap_pos = np.zeros(n, np.int8)   # offense at the current snap (to spot turnovers at period end)
        self.diag.update({"late_kick": np.zeros((4, 2, 3)), "comp_to": np.zeros((4, 3)), "expired_fg": np.zeros(2),
                          "shot": np.zeros((2, 2, 6)), "lookahead_to": 0.0})
        self.fresh = np.zeros(n, bool)
        self.steps = 0
        self.snap_rec = None  # set to [] to record every run/pass call (diagnostics only)
        self.play_rec = []    # filled with the snap records: every resolved play's raw gain
        self.usage_rec = None  # set to [] to record on-field slots, carriers and targets (diagnostics only)

    # ------------------------------------------------------------------ helpers
    def u(self, i, k=1):
        return self.rng.uniform(i, k)

    def pen_mult(self, i):
        """Home-field penalty multipliers (offensive fouls, defensive fouls) for the offense at each sim in i:
        exp(+-log_ratio / 2) by whether the offense is at home (team_terms.home_penalties); 1 without ratings."""
        n = len(i)
        hp = self.P.tt.home_pen
        if not self.has_r or hp is None:
            return np.ones(n), np.ones(n)
        o = self.pos[i].astype(int)
        hm = self.R[i, o, 4] - self.R[i, 1 - o, 4]
        return np.exp(hm * hp[0] / 2), np.exp(hm * hp[1] / 2)

    def team_F(self, i, kind):
        """[own-kind matchup, other matchup, home] for the offense at each sim in i (kind 'pass' or 'run'):
        pass plays get [pass, run, home], runs [run, pass, home] (team_terms.FEATS / FEATS_RUN)."""
        o = self.pos[i].astype(int)
        R = self.R
        c = 0 if kind == "pass" else 2
        r = R[i, o, c] + R[i, 1 - o, c + 1]
        c2 = 2 - c
        r2 = R[i, o, c2] + R[i, 1 - o, c2 + 1]
        hm = R[i, o, 4] - R[i, 1 - o, 4]
        if self.trace_on:
            self.tr(i, f"team_{kind}", None, None, None,
                    extra=[f"matchup {r[k]:+.3f} EPA/play (off {R[i[k], o[k], c]:+.3f}, def {R[i[k], 1 - o[k], c + 1]:+.3f}), "
                           f"home {hm[k]:+.0f}" for k in range(len(i))])
        return np.column_stack([r, r2, hm])

    def tadd(self, i, team, stat, v=1.0):
        np.add.at(self.T, (i, team, TS[stat]), v)

    def padd(self, i, team, slot, stat, v=1.0):
        np.add.at(self.PL, (i, team, slot, PS[stat]), v)

    def pmax(self, i, team, slot, stat, v):
        cur = self.PL[i, team, slot, PS[stat]]
        self.PL[i, team, slot, PS[stat]] = np.maximum(cur, v)

    def tr(self, i, name, probs=None, u=None, result=None, extra=None):
        """Trace one decision for traced sims: probabilities, the draw and the result."""
        if not self.trace_on:
            return
        lm = self.log_mask[i]
        if not lm.any():
            return
        for k in np.where(lm)[0]:
            s = int(i[k])
            parts = [f"    {name}:"]
            if probs is not None:
                pk = probs[k] if np.ndim(probs) > 1 else probs[k:k + 1]
                lab = probs_labels.get(name)
                if lab is not None and len(lab) == len(pk):
                    parts.append(" ".join(f"{a}={b:.3f}" for a, b in zip(lab, pk)))
                else:
                    parts.append(" ".join(f"{b:.3f}" for b in np.atleast_1d(pk)))
            if u is not None:
                parts.append(f"draw={float(u[k]):.4f}")
            if result is not None:
                r = result[k]
                parts.append(f"-> {r}")
            if extra is not None:
                parts.append(str(extra[k] if np.ndim(extra) else extra))
            self.traces[s].append(" ".join(parts))

    def log(self, i, kind, desc):
        lm = self.log_mask[i]
        if not lm.any():
            return
        for k in np.where(lm)[0]:
            s = int(i[k])
            d_ = desc(k) if callable(desc) else (desc[k] if isinstance(desc, (list, np.ndarray)) else desc)
            row = {"play": int(self.play_no[s]), "qtr": int(self.qtr[s]), "clock": float(self.clock[s]),
                   "pos": int(self.pos[s]), "down": int(self.down[s]), "togo": int(self.togo[s]),
                   "yl": int(self.yl[s]), "home": int(self.score[s, 0]), "away": int(self.score[s, 1]),
                   "kind": kind, "desc": str(d_)}
            self.logs[s].append(row)
            if self.trace_on:
                self.traces[s].append(f"  => {row['desc']}")

    def snap_header(self, i, label="SNAP"):
        if not self.trace_on:
            return
        for k in np.where(self.log_mask[i])[0]:
            s = int(i[k])
            p = int(self.pos[s])
            m, sec = divmod(int(max(self.clock[s], 0)), 60)
            sd = int(self.score[s, p] - self.score[s, 1 - p])
            team = "HOME" if p == 0 else "AWAY"
            dn = f"{self.down[s]}&{self.togo[s]}" if self.phase[s] == SCRIM else "--"
            self.traces[s].append(
                f"[{label}] Q{self.qtr[s]} {m:02d}:{sec:02d} {team} ball {dn} at {_spot(self.yl[s])} | "
                f"score H{self.score[s, 0]}-A{self.score[s, 1]} (off {sd:+d}) | TO H{self.to[s, 0]} A{self.to[s, 1]}"
                f" | clock {'running' if self.running[s] else 'stopped'}")

    def sd(self, i):
        p = self.pos[i]
        return self.score[i, p] - self.score[i, 1 - p]

    def hsecs(self, i):
        q = self.qtr[i]
        return np.where((q == 1) | (q == 3), self.clock[i] + RULES["quarter_secs"], self.clock[i])

    def gsecs(self, i):
        q = self.qtr[i].astype(float)
        return np.where(q >= 5, 0.0, self.clock[i] + np.maximum(4 - q, 0) * RULES["quarter_secs"])

    def situ(self, i):
        p = self.pos[i]
        return situation(self.down[i], self.togo[i], self.yl[i], self.sd(i), self.hsecs(i), self.qtr[i],
                         self.gsecs(i), self.to[i, p], self.to[i, 1 - p])

    def end_half_state(self, i):
        """Running clock, the offense needs it stopped, little time left: the end-of-half tables apply."""
        return (self.running[i] & needs_clock(self.qtr[i], self.sd(i)) & (self.clock[i] <= END_HALF_SECS)
                & (self.phase[i] == SCRIM))

    def late_window(self, i):
        q = self.qtr[i]
        return ((q == 2) & (self.clock[i] <= 120)) | ((q >= 4) & (self.clock[i] <= 300))

    def two_min_window(self, i):
        q = self.qtr[i]
        return (q == 2) | (q >= 4)

    # ------------------------------------------------------------------ clock
    def run_clock(self, i, secs, between=False):
        """Subtract time. Between snaps the two-minute warning stops the clock at 2:00."""
        before = self.clock[i]
        after = before - secs
        w = self.two_min_window(i) & ~self.warned[i] & (before > RULES["two_min_warning"]) & \
            (after <= RULES["two_min_warning"])
        if between:
            after = np.where(w, RULES["two_min_warning"], after)
            self.running[i[w]] = False
        self.clock[i] = np.maximum(after, 0)
        self.warned[i[w]] = True
        if not between:
            # warning comes after the play that crosses 2:00
            self.running[i[w]] = False
        # time of possession
        np.add.at(self.T, (i, self.pos[i], TS["top_secs"]), np.minimum(secs, before))
        return w

    # ------------------------------------------------------------------ periods / OT
    def end_periods(self):
        i = np.where((self.clock <= 0) & np.isin(self.phase, [KICKOFF, FREE_KICK, SCRIM]))[0]
        if len(i) == 0:
            return
        q = self.qtr[i]
        # end-of-half diagnostics (validation only)
        e = i[((q == 2) | (q >= 4)) & (self.phase[i] == SCRIM)]
        if len(e):
            pe = self.pos[e]
            nf = need_fg(self.qtr[e], self.sd(e)) & (self.yl[e] <= FG_RANGE_YL) & (self.prev_grp[e] != 3) \
                & (pe == self.snap_pos[e])
            self.diag["expired_fg"] += [nf.sum(), (nf & (self.to[e, pe] > 0)).sum()]
            cm = self.running[e] & (self.prev_grp[e] == 1) & needs_clock(self.qtr[e], self.sd(e)) \
                & (self.to[e, pe] > 0) & (self.last_clock[e] <= 45) & (pe == self.snap_pos[e])
            np.add.at(self.diag["comp_to"], (np.digitize(self.last_clock[e][cm], [10.5, 20.5, 30.5]), 2), 1)
        # drive ends at end of half / game
        endh = (q == 2) | (q >= 4)
        j = i[endh & (self.phase[i] == SCRIM)]
        self.end_drive(j, "dr_end_half")
        # Q1->Q2, Q3->Q4: same possession, new quarter
        m = (q == 1) | (q == 3)
        k = i[m]
        self.qtr[k] += 1
        self.clock[k] = RULES["quarter_secs"]
        self.running[k] = False
        # halftime
        k = i[q == 2]
        self.qtr[k] = 3
        self.clock[k] = RULES["quarter_secs"]
        self.running[k] = False
        self.to[k] = RULES["timeouts_per_half"]
        self.warned[k] = False
        self.phase[k] = KICKOFF
        self.kick_team[k] = self.first_recv[k]
        # end of regulation
        k = i[q == 4]
        tied = self.score[k, 0] == self.score[k, 1]
        self.phase[k[~tied]] = DONE
        self.start_ot(k[tied])
        # end of an OT period
        k = i[q >= 5]
        if self.playoff:
            self.qtr[k] += 1
            self.clock[k] = RULES["ot_secs_playoff"]
            self.running[k] = False
        else:
            self.phase[k] = DONE  # regular season: tie stands

    def start_ot(self, k):
        if len(k) == 0:
            return
        self.ot[k] = True
        self.qtr[k] = 5
        self.clock[k] = RULES["ot_secs_playoff"] if self.playoff else RULES["ot_secs_regular"]
        self.running[k] = False
        self.warned[k] = False
        self.to[k] = RULES["timeouts_per_half"] if self.playoff else RULES["ot_timeouts_regular"]
        recv = (self.u(k) < 0.5).astype(np.int8)
        self.ot_first[k] = recv
        self.ot_phase[k] = 0
        self.phase[k] = KICKOFF
        self.kick_team[k] = 1 - recv

    def ot_on_score(self, i, scorer, td_before_try=False):
        """Overtime: does this score end the game? (2025 rules: both teams possess)"""
        m = self.qtr[i] >= 5
        if not m.any():
            return np.zeros(len(i), bool)
        lead = self.score[i, scorer] > self.score[i, 1 - scorer]
        ph = self.ot_phase[i]
        first = self.ot_first[i]
        over = m & (((ph == 0) & (scorer != first)) | ((ph == 1) & lead) | (ph == 2))
        if td_before_try:  # a first-possession TD doesn't end it; the try still happens
            over &= ~((ph == 0) & (scorer == first))
        self.phase[i[over]] = DONE
        return over

    def ot_on_possession_end(self, i, loser):
        m = self.qtr[i] >= 5
        if not m.any():
            return
        ph = self.ot_phase[i]
        first = self.ot_first[i]
        a = m & (ph == 0) & (loser == first)
        self.ot_phase[i[a]] = 1
        b = m & (ph == 1) & (loser != first)
        tie = self.score[i, 0] == self.score[i, 1]
        self.phase[i[b & ~tie]] = DONE
        self.ot_phase[i[b & tie]] = 2

    # ------------------------------------------------------------------ possession
    def start_drive(self, i, yl):
        p = self.pos[i]
        self.phase[i] = SCRIM
        self.down[i] = 1
        self.yl[i] = np.clip(yl, 1, 99)
        self.togo[i] = np.minimum(10, self.yl[i])
        self.running[i] = False
        self.fresh[i] = True
        self.rz_flag[i] = False
        self.drive_on[i] = True
        self.drive_start[i] = np.column_stack([self.qtr[i], self.clock[i], self.sd(i), self.yl[i], self.play_no[i]])
        self.tadd(i, p, "drives")
        self.tadd(i, p, "drive_start_yl", 100 - self.yl[i])

    def end_drive(self, i, result):
        i = i[self.drive_on[i]]
        if len(i) == 0:
            return
        self.tadd(i, self.pos[i], result)
        # diagnostics: drives that began in Q4 with 5:00 or less, offense tied or down 1-3 -> result, clock left
        ds = self.drive_start[i]
        lt = (ds[:, 0] == 4) & (ds[:, 1] <= 300) & (ds[:, 2] >= -3) & (ds[:, 2] <= 0)
        if lt.any():
            dg = self.diag.setdefault("late_drives", {})
            st = np.where(ds[lt, 2] == 0, "tied", "down 1-3")
            il = i[lt]
            for s_, c_, d_, y_, pn_ in zip(st, self.clock[il], ds[lt], self.yl[il], self.play_no[il]):
                # [drives, clock at end, clock at start, yard line at start, yard line at end, plays]
                a = dg.setdefault((s_, result), [0, 0.0, 0.0, 0.0, 0.0, 0.0])
                for k_, v_ in enumerate((1, c_, d_[1], d_[3], y_, pn_ - d_[4])):
                    a[k_] += float(v_)
        if result == "dr_td":
            k = i[self.rz_flag[i]]
            self.tadd(k, self.pos[k], "rz_td")
        self.drive_on[i] = False

    def turnover(self, i, new_yl_for_new_team, result):
        """Ball goes to the other team at new_yl (their distance to goal)."""
        self.end_drive(i, result)
        loser = self.pos[i].copy()
        self.pos[i] = 1 - loser
        live = self.phase[i] != DONE
        self.ot_on_possession_end(i, loser)
        live = self.phase[i] != DONE
        self.start_drive(i[live], np.asarray(new_yl_for_new_team)[live])

    def score_points(self, i, team, pts, kind):
        np.add.at(self.score, (i, team), pts)
        self.tadd(i, team, "points", pts)

    def touchdown(self, i, team, defensive=False):
        """TD by ``team``. Offense TD ends the drive as TD; defensive TD ends it as opp TD."""
        if defensive:
            self.end_drive(i, "dr_opp_td")
            self.tadd(i, team, "def_td")
        else:
            self.end_drive(i, "dr_td")
        self.tadd(i, team, "td")
        self.score_points(i, team, 6, "td")
        self.pos[i] = team
        over = self.ot_on_score(i, team, td_before_try=True)
        k = i[~over]
        self.phase[k] = PAT
        self.running[i] = False

    def safety(self, i):
        """Offense (pos) tackled in its own end zone: 2 points to defense, offense free-kicks."""
        off = self.pos[i]
        self.end_drive(i, "dr_safety")
        self.tadd(i, off, "safeties_allowed")
        self.score_points(i, 1 - off, 2, "safety")
        over = self.ot_on_score(i, 1 - off)
        k = i[~over]
        self.phase[k] = FREE_KICK
        self.kick_team[k] = self.pos[k]
        self.running[i] = False

    # ------------------------------------------------------------------ kicks
    def do_kickoff(self, i):
        if len(i) == 0:
            return
        P = self.P
        self.play_no[i] += 1
        self.snap_header(i, "KICKOFF")
        k = self.kick_team[i]
        r = 1 - k
        self.ot_on_possession_end(i, k)  # kicking team's possession is over
        i = i[self.phase[i] != DONE]
        if len(i) == 0:
            return
        k = self.kick_team[i]
        r = 1 - k
        u = self.u(i, 3)
        # onside: kicking team trailing late
        kl = self.score[i, k] - self.score[i, r]
        trail_b = np.digitize(-kl, [1, 9, 17])
        q = self.qtr[i]
        c = self.clock[i]
        tb = np.where((q >= 4) & (c <= 120), 0, np.where((q >= 4) & (c <= 300), 1, np.where((q >= 4) & (c <= 600), 2, 3)))
        p_on = P.onside_rate[trail_b, tb]
        onside = u[:, 0] < p_on
        self.trace_on and self.tr(i, "onside_attempt", np.column_stack([1 - p_on, p_on]), u[:, 0], np.where(onside, "onside", "regular"))
        self.pos[i] = r
        # regular kickoffs
        j = ~onside
        ii = i[j]
        uu = u[j]
        kk = P.c["kickoff"]
        p_td, p_rec = kk["return_td_rate"], kk["kicking_team_recovers_rate"]
        td = uu[:, 1] < p_td
        lost = (~td) & (uu[:, 1] < p_td + p_rec)
        yl = P.q["ko"].draw(uu[:, 2])
        self.trace_on and self.tr(ii, "kickoff", np.column_stack([np.full(len(ii), p_td), np.full(len(ii), p_rec)]), uu[:, 1],
                np.where(td, "return TD", np.where(lost, "muffed, kicking team recovers", "receiving ball")),
                extra=[f"start at {_spot(x)}" for x in yl])
        tb_ = yl == RULES["touchback_ko_yl"]
        self.tadd(ii, self.pos[ii], "ko_touchback", tb_.astype(float))
        self.tadd(ii[~tb_], self.pos[ii[~tb_]], "ko_returns")
        self.tadd(ii[~tb_], self.pos[ii[~tb_]], "ko_ret_start_yl", 100 - yl[~tb_])
        # time: returns take ~5 s; touchbacks none
        self.run_clock(ii, np.maximum(P.dur["kickoff"].draw(self.u(ii), integer=False), 0))
        a = ii[td]
        self.tadd(a, self.pos[a], "kick_ret_td")
        self.log(a, "kickoff", "kickoff returned for a TOUCHDOWN")
        self.touchdown(a, self.pos[a].copy(), defensive=False)
        b = ii[lost]
        self.log(b, "kickoff", "kickoff muffed, kicking team recovers")
        self.pos[b] = 1 - self.pos[b]
        self.start_drive(b, 100 - yl[lost])
        cc = ii[~td & ~lost]
        ycc = yl[~td & ~lost]
        self.log(cc, "kickoff", lambda k: f"kickoff, {'touchback' if ycc[k] == 65 else 'returned'} to own {100 - int(ycc[k])}")
        self.start_drive(cc, yl[~td & ~lost])
        # onside
        ii = i[onside]
        if len(ii):
            uu = u[onside]
            kt = 1 - self.pos[ii]
            self.tadd(ii, kt, "onside_att")
            rec = uu[:, 1] < P.c["onside"]["recovery_rate"]
            self.trace_on and self.tr(ii, "onside_recover", None, uu[:, 1], np.where(rec, "recovered", "failed"))
            a = ii[rec]
            self.tadd(a, 1 - self.pos[a], "onside_rec")
            self.pos[a] = 1 - self.pos[a]
            self.log(a, "onside", "onside kick RECOVERED by kicking team")
            self.start_drive(a, P.q["onside_rec"].draw(uu[rec, 2]))
            b = ii[~rec]
            self.log(b, "onside", "onside kick recovered by receiving team")
            self.start_drive(b, P.q["onside_fail"].draw(uu[~rec, 2]))
            self.run_clock(ii, np.full(len(ii), 4.0))

    def do_free_kick(self, i):
        if len(i) == 0:
            return
        self.play_no[i] += 1
        self.snap_header(i, "FREE KICK")
        k = self.kick_team[i]
        self.ot_on_possession_end(i, k)
        i = i[self.phase[i] != DONE]
        u = self.u(i)
        self.pos[i] = 1 - self.kick_team[i]
        yl = self.P.q["fk"].draw(u)
        self.run_clock(i, np.full(len(i), 5.0))
        self.log(i, "free_kick", lambda k: f"free kick after safety, ball at own {100 - int(yl[k])}")
        self.start_drive(i, yl)

    def do_pat(self, i):
        if len(i) == 0:
            return
        P = self.P
        self.snap_header(i, "TRY")
        t = self.pos[i]
        u = self.u(i, 3)
        lead = np.clip(self.score[i, t] - self.score[i, 1 - t], -20, 20) + 20
        q4 = (self.qtr[i] >= 4).astype(int)
        p2 = P.go2[lead, q4]
        go2 = u[:, 0] < p2
        self.trace_on and self.tr(i, "go_for_two", np.column_stack([1 - p2, p2]), u[:, 0], np.where(go2, "2pt", "kick"))
        pat = P.c["pat"]
        # kick
        a = i[~go2]
        ua = u[~go2]
        made = ua[:, 1] < pat["xp_make"]
        self.tadd(a, self.pos[a], "xp_att")
        self.padd(a, self.pos[a], K_SLOT, "xp_att")
        self.trace_on and self.tr(a, "xp", np.column_stack([np.full(len(a), 1 - pat["xp_make"]), np.full(len(a), pat["xp_make"])]),
                ua[:, 1], np.where(made, "good", "no good"))
        g = a[made]
        self.score_points(g, self.pos[g], 1, "xp")
        self.tadd(g, self.pos[g], "xp_made")
        self.padd(g, self.pos[g], K_SLOT, "xp_made")
        self.log(a, "xp", np.where(made, "extra point good", "extra point NO GOOD"))
        # two-point try
        b = i[go2]
        ub = u[go2]
        ok = ub[:, 1] < pat["two_pt_success"]
        self.tadd(b, self.pos[b], "two_att")
        self.trace_on and self.tr(b, "two_point", np.column_stack([np.full(len(b), 1 - pat["two_pt_success"]),
                                                 np.full(len(b), pat["two_pt_success"])]), ub[:, 1],
                np.where(ok, "success", "failed"))
        g = b[ok]
        self.score_points(g, self.pos[g], 2, "2pt")
        self.tadd(g, self.pos[g], "two_made")
        self.log(b, "two_pt", np.where(ok, "two-point try GOOD", "two-point try fails"))
        # defensive return of a failed try
        failed = np.concatenate([a[~made], b[~ok]])
        uf = np.concatenate([ua[~made, 2], ub[~ok, 2]])
        dr = failed[uf < P.def_ret_per_fail]
        self.score_points(dr, 1 - self.pos[dr], 2, "def2")
        self.tadd(dr, 1 - self.pos[dr], "def_two_pt")
        # overtime check after the try, then kickoff by the scoring team
        self.phase[i] = KICKOFF
        self.kick_team[i] = self.pos[i]
        m = self.qtr[i] >= 5
        if m.any():
            j = i[m]
            ph = self.ot_phase[j]
            tie = self.score[j, 0] == self.score[j, 1]
            # second team's possession ended with this try: unequal -> over; sudden death -> over
            over = ((ph == 1) & (self.pos[j] != self.ot_first[j]) & ~tie) | (ph == 2)
            self.phase[j[over]] = DONE
            self.ot_phase[j[(ph == 1) & (self.pos[j] != self.ot_first[j]) & tie]] = 2

    # ------------------------------------------------------------------ scrimmage
    def pre_snap_clock(self, i):
        """Timeouts and the runoff before the next snap."""
        P = self.P
        p = self.pos[i]
        u = self.u(i, 4)
        sd = self.sd(i)
        q = self.qtr[i]
        tb = to_time_bucket(q, self.clock[i])
        ss = score_band(sd)
        h = (q == 2).astype(int)
        run = self.running[i].astype(int)
        fresh = self.fresh[i]
        p_off = np.where(fresh, P.to_fresh_off[h, tb], P.to_off[run, h, tb, ss])
        eh = self.end_half_state(i) & ~fresh
        if eh.any():
            fr = (self.yl[i] <= FG_RANGE_YL).astype(int)
            p_off = np.where(eh, P.to_end_half[h, end_half_bucket(self.clock[i]), fr], p_off)
        p_off = np.where(self.to[i, p] <= 0, 0.0, p_off)
        cm = (self.running[i] & ~fresh & (self.prev_grp[i] == 1) & needs_clock(q, sd) & (self.to[i, p] > 0)
              & (self.last_clock[i] <= 45) & (self.phase[i] == SCRIM))
        p_def = np.where(fresh, P.to_fresh_def[h, tb], P.to_def[run, h, tb, ss])
        if P.to_kneel_def is not None:   # newer configs: defense decides first, own table after a kneel
            p_def = np.where(~fresh & (run == 1) & (self.prev_grp[i] == 3), P.to_kneel_def[h, tb], p_def)
            p_def = np.where(self.to[i, 1 - p] <= 0, 0.0, p_def)
            def_to = u[:, 1] < p_def
            off_to = ~def_to & (u[:, 0] < p_off)
        else:
            off_to = u[:, 0] < p_off
            p_def = np.where(self.to[i, 1 - p] <= 0, 0.0, p_def)
            def_to = ~off_to & (u[:, 1] < p_def)
        # diagnostics: leading offense (up 1-8), Q4 last 2:00, defense has a timeout ->
        # [clock stopped, fresh drive, offense timeout, defense timeout, neither] counts
        lm = (q == 4) & (self.clock[i] <= 120) & (sd >= 1) & (sd <= 8) & (self.to[i, 1 - p] > 0)
        if lm.any():
            dl = self.diag.setdefault("lead_to", np.zeros(5))
            st = ~self.running[i] & ~fresh
            dl += [(lm & st).sum(), (lm & fresh).sum(), (lm & ~st & ~fresh & off_to).sum(),
                   (lm & ~st & ~fresh & def_to).sum(), (lm & ~st & ~fresh & ~off_to & ~def_to).sum()]
            if (lm & ~st & ~fresh & ~off_to & ~def_to).any():
                mm = lm & self.running[i] & ~fresh & ~off_to & ~def_to
                dl2 = self.diag.setdefault("lead_to_miss", np.zeros((5, 2)))
                np.add.at(dl2, (tb[mm], np.zeros(mm.sum(), int)), 1)
                np.add.at(dl2, (tb[mm], np.ones(mm.sum(), int)), p_def[mm])
        self.trace_on and self.tr(i, "timeout_offense", np.column_stack([1 - p_off, p_off]), u[:, 0], np.where(off_to, "TIMEOUT", "no"))
        self.trace_on and self.tr(i, "timeout_defense", np.column_stack([1 - p_def, p_def]), u[:, 1], np.where(def_to, "TIMEOUT", "no"))
        np.add.at(self.diag["comp_to"], (np.digitize(self.last_clock[i][cm & off_to], [10.5, 20.5, 30.5]), 0), 1)
        a = i[off_to]
        self.to[a, self.pos[a]] -= 1
        self.tadd(a, self.pos[a], "timeouts")
        b = i[def_to]
        self.to[b, 1 - self.pos[b]] -= 1
        self.tadd(b, 1 - self.pos[b], "timeouts")
        # occasionally the other team calls one too in the same break
        two = (off_to | def_to) & (u[:, 3] > 1 - P.c["timeouts"]["second_timeout_rate"])
        if two.any():
            k = i[two]
            other = np.where(off_to[two], 1 - self.pos[k], self.pos[k])
            has = self.to[k, other] > 0
            self.to[k[has], other[has]] -= 1
            self.tadd(k[has], other[has], "timeouts")
            self.diag.setdefault("to_kind", np.zeros(3))[2] += has.sum()
            self.trace_on and has.any() and self.tr(
                k[has], "second_timeout", None, u[two, 3][has],
                np.where(other[has] == self.pos[k[has]], "offense also calls a timeout", "defense also calls a timeout"))
        # a little time runs before a timeout is called on a running clock
        t = (off_to | def_to) & self.running[i]
        if t.any():
            k = i[t]
            if P.pre_to_caller:
                caller = np.where(off_to[t], np.where(sd[t] >= 1, 2, 1), 0)
                pre = np.maximum(P.q["runoff_pre_to"].draw(u[t, 3], tb[t], caller, integer=False), 0)
            else:
                pre = np.maximum(P.q["runoff_pre_to"].draw(u[t, 3], tb[t], integer=False), 0)
            pre = np.minimum(pre, np.maximum(self.clock[k] - 1, 0))  # a timeout stops the clock before it expires
            self.run_clock(k, pre, between=True)
        self.running[a] = False
        self.running[b] = False
        self.to_since[a] = True
        self.to_since[b] = True
        np.add.at(self.diag["to_by_qtr"], np.minimum(self.qtr[i], 5), off_to | def_to)
        dt_ = self.diag.setdefault("to_kind", np.zeros(3))
        dt_[0] += ((off_to | def_to) & ~fresh).sum()
        dt_[1] += ((off_to | def_to) & fresh).sum()
        nf = ~fresh
        np.add.at(self.diag["exp_tb"], (run[nf], h[nf], tb[nf]), 1)
        np.add.at(self.diag["to_tb"], (run[nf], h[nf], tb[nf], 0), off_to[nf])
        np.add.at(self.diag["to_tb"], (run[nf], h[nf], tb[nf], 1), def_to[nf])
        np.add.at(self.diag["running_snaps_by_qtr"], np.minimum(self.qtr[i], 5), self.running[i])
        # runoff
        j = self.running[i]
        k = i[j]
        if len(k):
            tband, sband = tempo(self.qtr[k], self.clock[k], self.sd(k))
            u_ro = (tilt(u[j, 2], P.tt.shift("runoff", self.R[k, self.pos[k].astype(int), 7][:, None]))
                    if self.has_r else u[j, 2])
            ro = np.where(self.oob_restart[k], P.q["runoff_oob"].draw(u[j, 2], tband, sband, integer=False),
                          P.q["runoff"].draw(u_ro, tband, sband, self.prev_grp[k], integer=False))
            eh = self.end_half_state(k) & ~self.oob_restart[k]
            if eh.any():
                ro_eh = self.clock[k] * P.q["runoff_end_half"].draw(u[j, 2], end_half_bucket(self.clock[k]),
                                                                    (self.yl[k] <= FG_RANGE_YL).astype(int),
                                                                    (self.to[k, self.pos[k]] > 0).astype(int),
                                                                    integer=False)
                ro = np.where(eh, ro_eh, ro)
            ro = np.maximum(ro, 0)
            # look-ahead: the offense needs the clock and this runoff would end the period -> timeout instead
            pk = self.pos[k]
            # (a field goal is available, or it's Q4/OT and the offense still needs points)
            worth = ((need_fg(self.qtr[k], self.sd(k)) & (self.yl[k] <= FG_RANGE_YL))
                     | ((self.qtr[k] >= 4) & needs_clock(self.qtr[k], self.sd(k))))
            save = (worth & (self.to[k, pk] > 0) & (ro >= self.clock[k]) & (self.phase[k] == SCRIM))
            if save.any():
                ks = k[save]
                ix = (np.zeros(save.sum(), int),) + ((np.ones(save.sum(), int),) if P.pre_to_caller else ())
                pre = np.minimum(np.maximum(P.q["runoff_pre_to"].draw(u[j, 3][save], *ix, integer=False), 0),
                                 np.maximum(self.clock[ks] - 1, 0))
                ro = np.where(save, 0.0, ro)
                self.run_clock(ks, pre, between=True)
                self.to[ks, self.pos[ks]] -= 1
                self.tadd(ks, self.pos[ks], "timeouts")
                self.running[ks] = False
                self.to_since[ks] = True
                self.diag["lookahead_to"] += float(save.sum())
                self.trace_on and self.tr(ks, "timeout_lookahead", None, None,
                                          ["TIMEOUT (clock would run out)"] * len(ks))
                cmk = cm[j][save]
                np.add.at(self.diag["comp_to"], (np.digitize(self.last_clock[ks][cmk], [10.5, 20.5, 30.5]), 0), 1)
            # completions in bounds followed by a snap without a timeout (if the clock lasts)
            nxt = cm[j] & ~save & (ro < self.clock[k])
            np.add.at(self.diag["comp_to"], (np.digitize(self.last_clock[k][nxt], [10.5, 20.5, 30.5]), 1), 1)
            self.trace_on and self.tr(k, "runoff_secs", None, u[j, 2], np.round(ro, 1),
                                      extra=[("end-of-half table" if e else f"tempo {TIME_BAND_NAMES[a]}, {SCORE_BAND_NAMES[b]}")
                                             for a, b, e in zip(tband, sband, eh)])
            np.add.at(self.diag["runoff_by_qtr"], np.minimum(self.qtr[k], 5), ro)
            self.run_clock(k, ro, between=True)
        self.oob_restart[i] = False
        self.fresh[i] = False

    def kneel_check(self, i):
        """Victory formation / end-of-half kneels."""
        P = self.P
        p = self.pos[i]
        sd = self.sd(i)
        q = self.qtr[i]
        c = self.clock[i]
        downs_left = 5 - self.down[i]
        t_def = self.to[i, 1 - p]
        burn = downs_left * RULES["kneel_play_secs"] + np.maximum(0, downs_left - 1 - t_def) * RULES["kneel_runoff_secs"]
        victory = (q >= 4) & (sd > 0) & (c <= burn) & (self.yl[i] < 99)
        u = self.u(i)
        cb = np.digitize(c, [21, 41, 61])
        yb = np.digitize(self.yl[i], [50, 75])
        eoh = ((q == 2) | ((q == 4) & (sd == 0))) & (c <= 120) & (self.down[i] <= 3)
        p_k = np.where(eoh, P.kneel_tab[np.minimum(cb, 3), yb], 0.0)
        kneel = victory | (u < p_k)
        self.trace_on and self.tr(i, "kneel", np.column_stack([1 - np.maximum(p_k, victory), np.maximum(p_k, victory)]), u,
                np.where(kneel, "KNEEL", "no"))
        return kneel

    def do_scrimmage(self, i):
        if len(i) == 0:
            return
        P = self.P
        self.pre_snap_clock(i)
        # clock may have run out during the runoff
        i = i[self.clock[i] > 0]
        if len(i) == 0:
            return
        self.play_no[i] += 1
        self.snap_header(i)
        rz = (self.yl[i] <= 20) & ~self.rz_flag[i]
        self.rz_flag[i[rz]] = True
        self.tadd(i[rz], self.pos[i[rz]], "rz_trips")
        ok = (self.last_kind[i] >= 0) & (self.last_qtr[i] == self.qtr[i])
        if ok.any():
            j = i[ok]
            qq_ = np.minimum(self.qtr[j], 5)
            np.add.at(self.diag["gap_sum"], (qq_, self.last_kind[j], self.to_since[j].astype(int)), self.last_clock[j] - self.clock[j])
            np.add.at(self.diag["gap_n"], (qq_, self.last_kind[j], self.to_since[j].astype(int)), 1)
        self.last_kind[i] = 11  # placeholder until the play sets it
        self.last_qtr[i] = self.qtr[i]
        self.last_clock[i] = self.clock[i]
        self.to_since[i] = False
        q = self.qtr[i]
        c = self.clock[i]
        p = self.pos[i]
        sd = self.sd(i)
        yl = self.yl[i].astype(int)
        down = self.down[i]
        to_off = self.to[i, p]
        # ---- decisions: kneel, spike, end-of-half kick / desperation, 4th down, run/pass
        call = np.full(len(i), -1)  # 0 run 1 pass 2 punt 3 fg 4 kneel 5 spike 6 hail mary 7 lateral
        kneel = self.kneel_check(i)
        call[kneel] = 4
        u = self.u(i, 6)
        half_end = (q == 2) | (q >= 4)
        nfg = need_fg(q, sd)
        in_range = yl <= FG_RANGE_YL
        # final seconds in field-goal range: kick now / spike / run a play (fitted, by clock and timeouts),
        # with look-ahead: no timeout and 7 s or less means no play that could let the clock run out
        late_fg = (call < 0) & half_end & nfg & in_range & (c <= LATE_SECS)
        decided = np.zeros(len(i), bool)
        ez_only = np.zeros(len(i), bool)
        if late_fg.any():
            f4_ = late_fg & (down == 4)
            call[f4_] = 3  # 4th down, last 20 s, a field goal helps: kick
            lf = late_fg & (down <= 3)
            cb_, tt_ = kick_now_bucket(c[lf]), (to_off[lf] > 0).astype(int)
            Pk = P.kick_now[cb_, tt_]
            ch = _choose(Pk, u[lf, 5])
            # look-ahead: a play here could let the clock run out. Without a timeout that's any play with 7 s or
            # less; with one, a play snapped with one play's worth of time left (<= 6 s) can still run it out.
            # look-ahead: a play here could let the clock run out. Without a timeout that's any play with 7 s or
            # less; with one, a play snapped with one play's worth of time left (<= 6 s). Then the only play is a
            # throw into the end zone (a catch scores, a miss stops the clock), else the kick.
            ez = (ch == 2) & (((tt_ == 0) & (c[lf] <= 7)) | (c[lf] <= RULES["last_play_secs"]))
            ez_only[np.where(lf)[0][ez]] = True
            np.add.at(self.diag["late_kick"], (cb_, tt_, ch), 1)
            self.trace_on and self.tr(i[lf], "kick_now", Pk, u[lf, 5], np.array(["KICK", "SPIKE", "play"])[ch])
            sub = np.full(lf.sum(), -1)
            sub[ch == 0] = 3
            sub[ch == 1] = 5
            call[lf] = sub
            decided[lf] = True
        last = (call < 0) & half_end & (c <= RULES["last_play_secs"])
        desperate = last & (((q == 2) & (yl > RULES["fg_range_yl"]) & (yl <= RULES["hail_mary_max_yl"]))
                            | ((q >= 4) & (sd < 0) & (sd >= -8) & (yl > RULES["fg_range_yl"]) )
                            | ((q >= 4) & (sd < -3) & (sd >= -8) & (yl > 30)))
        call[desperate & (yl <= RULES["hail_mary_max_yl"])] = 6
        call[desperate & (yl > RULES["hail_mary_max_yl"])] = 7
        q2_far = last & (q == 2) & (yl > RULES["hail_mary_max_yl"]) & (call < 0)
        call[q2_far] = 4
        # spike
        hurry = ((q == 2) & (c <= 120)) | ((q >= 4) & (sd <= 0) & (c <= 120))
        cb2 = np.digitize(c, [31, 61])
        p_sp = np.where((call < 0) & ~decided & hurry & self.running[i] & (down <= 3) & (c > RULES["last_play_secs"]),
                        P.spike_tab[cb2, (to_off > 0).astype(int)], 0.0)
        spike = u[:, 0] < p_sp
        ex = (call < 0) & hurry & self.running[i] & (down <= 3) & (c > RULES["last_play_secs"])
        np.add.at(self.diag.setdefault("spike_exp", np.zeros((3, 2, 2))), (cb2[ex], (to_off[ex] > 0).astype(int), spike[ex].astype(int)), 1)
        call[spike] = 5
        self.trace_on and self.tr(i, "spike", np.column_stack([1 - p_sp, p_sp]), u[:, 0], np.where(spike, "SPIKE", "no"))
        X = self.situ(i)
        # 4th down
        f4 = (call < 0) & (down == 4)
        if f4.any():
            dist = yl[f4] + RULES["fg_snap_yards"]
            X4 = np.column_stack([X[f4], np.clip(dist - 50, 0, None) / 10, dist >= 60])
            Z4 = X4 @ P.coef["fourth_down"].T
            nf4 = P.tt.n_features("fourth_down")
            if nf4 > 1 or self.has_r:
                F4 = self.R[i[f4], p[f4].astype(int), 6][:, None] if self.has_r else np.zeros((f4.sum(), 1))
                if nf4 > 1:   # late-game FG value: applies with or without team ratings
                    F4 = np.column_stack([F4, late_fg_features(q[f4], c[f4], sd[f4], yl[f4])])
                Z4 = Z4 + P.tt.logit_add("fourth_down", F4, Z4.shape[1])
            P4 = _softmax(Z4)
            ch = _choose(P4, u[f4, 1])
            ch = np.where((ch == 2) & (yl[f4] > RULES["fg_max_yl"]), 1, ch)
            self.trace_on and self.tr(i[f4], "fourth_down", P4, u[f4, 1], np.array(FOURTH)[ch])
            # fakes
            fk = np.where(ch == 1, P.c["fakes"]["fake_punt_rate"], np.where(ch == 2, P.c["fakes"]["fake_fg_rate"], 0))
            fake = u[f4, 2] < fk
            self.tadd(i[f4][fake & (ch == 1)], p[f4][fake & (ch == 1)], "fake_punts")
            self.tadd(i[f4][fake & (ch == 2)], p[f4][fake & (ch == 2)], "fake_fgs")
            ch = np.where(fake, 0, ch)
            sub = np.full(f4.sum(), -1)
            sub[ch == 1] = 2
            sub[ch == 2] = 3
            call[f4] = sub
            np.add.at(self.diag["fourth_by_yl"], (np.minimum(yl[f4] // 10, 9), ch), 1)
            # late-game 4th downs in FG range (Q4, last 2:00, ball inside the opp 40):
            # down 1-3 / tied / down 4-8 / up 1-3  x  go / punt / kick
            sd4 = sd[f4]
            st4 = np.select([(sd4 >= -3) & (sd4 <= -1), sd4 == 0, (sd4 >= -8) & (sd4 <= -4), (sd4 >= 1) & (sd4 <= 3)],
                            [0, 1, 2, 3], -1)
            lt = (q[f4] == 4) & (c[f4] <= 120) & (yl[f4] <= 40) & (st4 >= 0)
            np.add.at(self.diag.setdefault("fourth_late", np.zeros((4, 3))), (st4[lt], ch[lt]), 1)
            self.tadd(i[f4], p[f4], "fourth_decisions")
            self.tadd(i[f4][ch == 0], p[f4][ch == 0], "fourth_go")
        rp = call < 0
        if rp.any():
            ir = i[rp]
            Xr = np.column_stack([X[rp], urgency(self.sd(ir), self.qtr[ir], self.clock[ir], self.down[ir])])
            zp = Xr @ P.coef["call_pass"][0]
            nfc = P.tt.n_features("call_pass")
            if self.has_r or nfc > 4:
                nr = len(ir)
                Fc = self.R[i[rp], p[rp].astype(int), 5][:, None] if self.has_r else np.zeros((nr, 1))  # pass rate over expected
                if nfc > 1:                                                  # + [pass matchup, run matchup, home]
                    Fc = np.column_stack([Fc, self.team_F(ir, "pass") if self.has_r else np.zeros((nr, 3))])
                if nfc > 4:                                                  # + late close-game indicators (always)
                    Fc = np.column_stack([Fc, late_call_features(self.qtr[ir], self.clock[ir], self.sd(ir), self.yl[ir])])
                zp = zp + P.tt.logit_add("call_pass", Fc, 2)[:, 1]
            pp = _sig(zp)
            isp = u[rp, 3] < pp
            call[rp] = isp.astype(int)
            self.trace_on and self.tr(i[rp], "call_pass", np.column_stack([1 - pp, pp]), u[rp, 3], np.where(isp, "PASS", "RUN"))
            tg = np.digitize(self.togo[i[rp]], TOGO_BINS) - 1
            dd = np.clip(down[rp] - 1, 0, 3)
            np.add.at(self.diag["pass_by_dd"], (dd, np.clip(tg, 0, len(TOGO_BINS)), 0), isp)
            np.add.at(self.diag["pass_by_dd"], (dd, np.clip(tg, 0, len(TOGO_BINS)), 1), 1)
            if self.snap_rec is not None:  # opt-in diagnostic: one row per run/pass call
                j = i[rp]
                pj = self.pos[j].astype(int)
                self.snap_rec.append(np.column_stack([j, self.qtr[j], self.clock[j], self.sd(j), down[rp],
                                                      self.togo[j], self.pos[j], isp, self.yl[j], self.T[j, pj, TS["drives"]],
                                                      self.to[j, pj], self.to[j, 1 - pj]]).astype(float))
        # ---- end-of-half/game shot plays: a pass at the end zone or the sideline, never a run
        st = shot_state(q, sd, c, to_off)
        st = np.where(ez_only & (call < 0), 1, st)
        st = np.where(np.isin(call, [0, 1]) | (ez_only & (call < 0)), st, 0)
        call[st > 0] = 1
        self.ez_only[i] = ez_only & (st > 0)
        self.shot[i] = st
        self.snap_pos[i] = p
        # ---- pre-snap penalties (run/pass snaps only): replay the down
        rp = np.isin(call, [0, 1])
        pen = np.zeros(len(i), int)
        pre = P.pen["pre_snap"]
        mo, md = self.pen_mult(i)
        r_off, r_def = pre["off_rate"] * mo, pre["def_rate"] * md
        pen[rp & (u[:, 4] < r_off)] = 1
        pen[rp & (u[:, 4] >= r_off) & (u[:, 4] < r_off + r_def)] = 2
        if pen.any():
            self.trace_on and self.tr(i[rp], "pre_snap_penalty", np.column_stack([1 - r_off[rp] - r_def[rp],
                    r_off[rp], r_def[rp]]), u[rp, 4],
                    np.array(["none", "offense -5", "defense +5"])[pen[rp]])
            self.pre_snap_penalty(i[pen == 1], offense=True)
            self.pre_snap_penalty(i[pen == 2], offense=False)
        go = pen == 0
        i, call = i[go], call[go]
        if len(i) == 0:
            return
        np.add.at(self.diag["plays_by_qtr"], np.minimum(self.qtr[i], 5), np.isin(call, [0, 1, 4, 5, 6, 7]))
        # snaps in the last two minutes of Q2/Q4 (clock check)
        qq, cc_ = self.qtr[i], self.clock[i]
        late = np.isin(call, [0, 1, 4, 5, 6, 7]) & ((qq == 2) | (qq == 4)) & (cc_ <= 120)
        self.tadd(i[late], self.pos[i[late]], "two_min_warning_plays")
        self.diag["q2_late_snaps"] += float((late & (qq == 2)).sum())
        # QB exit hazard (per offensive snap)
        self.qb_exit(i[np.isin(call, [0, 1])])
        ab = np.isin(call, [0, 1]) & (self.u(i) < self.P.c["aborted_snap"]["rate"])
        if ab.any():
            self.play_aborted(i[ab])
            i, call = i[~ab], call[~ab]
        for code, fn in [(0, self.play_run), (1, self.play_pass), (2, self.play_punt), (3, self.play_fg),
                         (4, self.play_kneel), (5, self.play_spike), (6, self.play_hail_mary), (7, self.play_lateral)]:
            j = i[call == code]
            if len(j):
                fn(j)

    def pre_snap_penalty(self, i, offense):
        if len(i) == 0:
            return
        self.last_kind[i] = 10
        p = self.pos[i]
        if offense:
            yds = np.minimum(5, (100 - self.yl[i]) // 2)
            self.yl[i] += yds
            self.togo[i] += yds
            self.tadd(i, p, "penalties")
            self.tadd(i, p, "penalty_yds", yds)
            self.log(i, "penalty", lambda k: f"false start/delay, offense -{int(yds[k])}")
        else:
            yds = np.minimum(5, self.yl[i] // 2)
            yds = np.maximum(yds, 1)
            self.yl[i] -= yds
            self.togo[i] -= yds
            fd = self.togo[i] <= 0
            self.tadd(i[fd], p[fd], "first_downs")
            self.down[i[fd]] = 1
            self.togo[i[fd]] = np.minimum(10, self.yl[i[fd]])
            self.tadd(i, 1 - p, "penalties")
            self.tadd(i, 1 - p, "penalty_yds", yds)
            self.log(i, "penalty", lambda k: f"offside/neutral zone, defense +{int(yds[k])}")
        self.tadd(i, p, "pre_snap_pen")
        late = self.late_window(i).astype(int)
        gap = np.maximum(self.P.dur["pre_snap_penalty"].draw(self.u(i), late, integer=False), 0)
        self.run_clock(i, gap, between=True)
        self.running[i] = False

    def qb_exit(self, i):
        """Starting QB leaves for good: rest (lopsided, late), injury (after his last play, by what he did on
        it), or benching (trailing in the 2nd half after his own turnovers). See exits.py."""
        if len(i) == 0:
            return
        p = self.pos[i]
        live = ~self.qb_out[i, p]
        sd = self.sd(i)
        h_rest, h_bench = self.P.qb_exits.snap_hazards(sd, self.qtr[i], self.clock[i], self.qb_tov[i, p])
        pt = self.qb_ptype[i, p]
        h_inj = np.where(pt >= 0, self.P.qb_exits.play_hazard(np.maximum(pt, 0)), 0.0)
        self.qb_ptype[i, p] = -1
        u = self.u(i)
        cause = np.where(u < h_rest, 0, np.where(u < h_rest + h_inj, 1, np.where(u < h_rest + h_inj + h_bench, 2, -1)))
        ex = live & (cause >= 0)
        if ex.any():
            j = i[ex]
            cz = cause[ex]
            self.qb_out[j, self.pos[j]] = True
            self.tadd(j, self.pos[j], "qb_exits")
            for k_, nm in enumerate(CAUSES):
                self.tadd(j[cz == k_], self.pos[j][cz == k_], f"qb_exit_{nm}")
            np.add.at(self.diag.setdefault("qb_exit", np.zeros((3, 4, 5))),
                      (cz, margin_bin(sd[ex]), np.clip(self.qtr[j], 1, 5) - 1), 1)
            self.log(j, "qb_exit", [f"starting QB leaves the game ({CAUSES[c_]}); QB2 in" for c_ in cz])
            self.trace_on and self.tr(j, "qb_exit", np.column_stack([h_rest[ex], h_inj[ex], h_bench[ex]]), u[ex],
                                      [f"EXIT ({CAUSES[c_]})" for c_ in cz])

    def note_qb_play(self, i, ptype):
        """Record what the starting QB did on this play (sacked 0, ran 1, pressured 2, clean dropback 3)."""
        p = self.pos[i]
        st = ~self.qb_out[i, p]
        self.qb_ptype[i[st], p[st]] = np.asarray(ptype)[st]

    def qb_slot(self, i):
        return np.where(self.qb_out[i, self.pos[i]], QB2, QB1)

    # ---- personnel and on-field skill players
    def personnel(self, i, X, is_pass):
        P = self.P
        us = self.usit(i)
        Pm = _softmax(np.column_stack([X, is_pass, onehot(us, N_US)[:, 1:]]) @ P.coef["personnel"].T)
        u = self.u(i)
        g = _choose(Pm, u)
        self.trace_on and self.tr(i, "personnel", Pm, u, np.array(PERSONNEL_NAMES)[g])
        n = len(i)
        on = np.zeros((n, len(SLOTS)), bool)
        counts = np.asarray(PERSONNEL)[g]
        U = self.u(i, 12)
        G = -np.log(-np.log(U))
        col = 0
        for pi, pos in enumerate(["RB", "TE", "WR"]):
            sl = POS_SLOTS[pos]
            need = counts[:, [0, 1, 2][pi]]
            gg = G[:, col:col + len(sl)]
            col += len(sl)
            for nv in np.unique(need):
                m = need == nv
                if nv <= 0:
                    continue
                if nv >= len(sl):
                    on[np.ix_(np.where(m)[0], sl)] = True
                    continue
                w = P.on_field[pos].get(str(int(nv)), P.on_field[pos]["1"])[us[m]]
                keys = np.log(w) + gg[m]
                top = np.argsort(-keys, axis=1)[:, :nv]
                rows = np.where(m)[0]
                on[rows[:, None], np.asarray(sl)[top]] = True
        self.rec_usage(i, 0, (on.astype(np.int64) << np.arange(len(SLOTS))).sum(1))
        return g, on

    def usit(self, i):
        return usage_situ(self.qtr[i], self.clock[i], self.sd(i), self.down[i], self.togo[i], self.yl[i])

    def rec_usage(self, i, kind, v):
        if self.usage_rec is not None and len(i):
            self.usage_rec.append(np.column_stack([np.full(len(i), kind), self.usit(i), v]))

    # ---- run
    def play_run(self, i):
        P = self.P
        p = self.pos[i]
        X = self.situ(i)
        g, on = self.personnel(i, X, np.zeros(len(i)))
        u = self.u(i, 6)
        Prt = _softmax(np.column_stack([X, onehot(g, 7)]) @ P.coef["run_type"].T)
        rt = _choose(Prt, u[:, 0])
        self.trace_on and self.tr(i, "run_type", Prt, u[:, 0], np.array(RUN_TYPES)[rt])
        # ball carrier
        car = self.qb_slot(i).copy()
        yl = self.yl[i].astype(int)
        for code in (0, 3):
            m = rt == code
            if not m.any():
                continue
            w = P.carrier_rb[self.usit(i[m])] if code == 0 else P.carrier_w["wr_te"][None, :]
            allowed = POS_SLOTS["RB"] if code == 0 else POS_SLOTS["WR"] + POS_SLOTS["TE"]
            mask = np.zeros(len(SLOTS), bool)
            mask[allowed] = True
            W = w * on[m] * mask[None, :]
            none = W.sum(1) == 0
            W[none, allowed[0]] = 1.0
            car[m] = _choose(W, u[m, 1])
            self.trace_on and self.tr(i[m], "carrier", W / W.sum(1, keepdims=True), u[m, 1], np.array(SLOTS)[car[m]])
        self.rec_usage(i, 1, car)
        zone = zone7(yl)
        short = (self.togo[i] <= 2).astype(int)
        u_run = P.tt.apply("run_yards", u[:, 2], self.team_F(i, "run")) if self.has_r else u[:, 2]
        gain = P.q["run"].draw(u_run, rt, zone, short).astype(int)
        self.trace_on and self.tr(i, "run_yards", None, u[:, 2], gain, extra=[f"table run[{RUN_TYPES[a]},z{b},s{c}]" for a, b, c in zip(rt, zone, short)])
        fam = np.where(rt == 0, "rb_run", np.where(rt == 3, "wr_te_run", "qb_run"))
        pf = np.array([P.fum[f]["fumble_rate"] for f in fam])
        pl_ = np.array([P.fum[f]["lost_given_fumble"] for f in fam])
        fum = u[:, 3] < pf
        lost = fum & (u[:, 4] < pl_)
        self.trace_on and self.tr(i, "fumble", np.column_stack([1 - pf, pf]), u[:, 3], np.where(lost, "FUMBLE LOST", np.where(fum, "fumble, offense recovers", "no")))
        self.tadd(i, p, "rush_att")
        self.tadd(i, p, "plays")
        self.padd(i, p, car, "rush_att")
        self.padd(i[fum], p[fum], car[fum], "fumbles")
        qr = car <= QB2
        self.note_qb_play(i[qr], np.ones(qr.sum(), int))
        self.tadd(i[fum], p[fum], "fumbles")
        self.resolve(i, gain, kind="run", carrier=car, fumble_lost=lost, fam=0, u_extra=u[:, 5],
                     desc_fn=lambda k: f"{SLOTS[car[k]]} {RUN_TYPES[rt[k]].replace('_', ' ')} run for {gain[k]}")

    # ---- pass
    def play_pass(self, i):
        P = self.P
        p = self.pos[i]
        X = self.situ(i)
        n = len(i)
        g, on = self.personnel(i, X, np.ones(n))
        u = self.u(i, 12)
        G = onehot(g, 7)
        Zpt = np.column_stack([X, G]) @ P.coef["pass_type"].T
        Fp = None
        if self.has_r:
            Fp = self.team_F(i, "pass")
            Zpt = Zpt + P.tt.logit_add("pass_type", Fp, Zpt.shape[1])
        Ppt = _softmax(Zpt)
        pt = _choose(Ppt, u[:, 0])
        self.trace_on and self.tr(i, "pass_type", Ppt, u[:, 0], np.array(PASS_TYPES)[pt])
        pb = _sig(np.column_stack([X, G]) @ P.coef["blitz"][0])
        blitz = (u[:, 1] < pb).astype(float)
        pm = _sig(np.column_stack([X, G, blitz]) @ P.coef["man"][0])
        man = (u[:, 2] < pm).astype(float)
        ps = _sig(np.column_stack([X, blitz, man]) @ P.coef["single_high"][0])
        sh = (u[:, 3] < ps).astype(float)
        self.trace_on and self.tr(i, "def_call", np.column_stack([pb, pm, ps]), u[:, 1],
                [f"{'BLITZ' if b else 'no blitz'}, {'man' if m_ else 'zone'}, {'1-high' if s_ else '2-high'} "
                 f"(draws {u[k, 1]:.3f}/{u[k, 2]:.3f}/{u[k, 3]:.3f})" for k, (b, m_, s_) in enumerate(zip(blitz, man, sh))])
        PT = onehot(pt, 4)
        zpr = np.column_stack([X, blitz, man, sh, PT]) @ P.coef["pressure"][0]
        if self.has_r:
            zpr = zpr + P.tt.logit_add("pressure", Fp, 2)[:, 1]
        ppr = _sig(zpr)
        pres = (u[:, 4] < ppr).astype(float)
        self.trace_on and self.tr(i, "pressure", np.column_stack([1 - ppr, ppr]), u[:, 4], np.where(pres > 0, "PRESSURE", "clean"))
        Zdb = np.column_stack([X, pres, blitz, man, PT]) @ P.coef["dropback"].T
        if self.has_r:
            Zdb = Zdb + P.tt.logit_add("dropback", Fp, Zdb.shape[1])
        Pdb = _softmax(Zdb)
        dbo = _choose(Pdb, u[:, 5])
        self.trace_on and self.tr(i, "dropback", Pdb, u[:, 5], np.array(["throw", "sack", "scramble", "throwaway"])[dbo])
        for st, v in [("dropbacks", 1), ("pressures", pres), ("blitzes_faced", blitz), ("man_faced", man),
                      ("single_high_faced", sh), ("screens", (pt == 2)), ("play_action", (pt == 1))]:
            self.tadd(i, p, st, np.asarray(v, float))
        self.tadd(i, p, "plays")
        qb = self.qb_slot(i)
        self.note_qb_play(i, np.where(dbo == 1, 0, np.where(dbo == 2, 1, np.where(pres > 0, 2, 3))))
        # sacks
        m = dbo == 1
        if m.any():
            j = i[m]
            gain = P.q["sack"].draw(u[m, 6], (self.yl[j] >= 90).astype(int)).astype(int)
            pf, pl_ = P.fum["sack"]["fumble_rate"], P.fum["sack"]["lost_given_fumble"]
            fum = u[m, 7] < pf
            lost = fum & (u[m, 8] < pl_)
            self.trace_on and self.tr(j, "sack_yards", None, u[m, 6], gain)
            self.trace_on and self.tr(j, "strip_sack", np.column_stack([np.full(m.sum(), 1 - pf), np.full(m.sum(), pf)]), u[m, 7],
                    np.where(lost, "STRIP SACK, LOST", np.where(fum, "strip sack, recovered", "no")))
            self.tadd(j, p[m], "sacks")
            self.tadd(j, p[m], "sack_yds", -gain)
            self.tadd(j[fum], p[m][fum], "strip_sacks")
            self.tadd(j[lost], p[m][lost], "strip_sacks_lost")
            self.padd(j, p[m], qb[m], "sacked")
            self.padd(j, p[m], qb[m], "sack_yds", -gain)
            self.padd(j[fum], p[m][fum], qb[m][fum], "fumbles")
            self.tadd(j[fum], p[m][fum], "fumbles")
            self.resolve(j, gain, kind="sack", carrier=qb[m], fumble_lost=lost, fam=-1, u_extra=u[m, 9],
                         desc_fn=lambda k: f"QB sacked for {gain[k]}")
        # scrambles
        m = dbo == 2
        if m.any():
            j = i[m]
            gain = P.q["scramble"].draw(u[m, 6], zone3(self.yl[j])).astype(int)
            pf, pl_ = P.fum["scramble"]["fumble_rate"], P.fum["scramble"]["lost_given_fumble"]
            fum = u[m, 7] < pf
            lost = fum & (u[m, 8] < pl_)
            self.trace_on and self.tr(j, "scramble_yards", None, u[m, 6], gain)
            self.tadd(j, p[m], "scrambles")
            self.tadd(j, p[m], "scramble_yds", np.minimum(gain, self.yl[j]))
            self.tadd(j, p[m], "rush_att")
            self.padd(j, p[m], qb[m], "rush_att")
            self.padd(j[fum], p[m][fum], qb[m][fum], "fumbles")
            self.tadd(j[fum], p[m][fum], "fumbles")
            self.resolve(j, gain, kind="scramble", carrier=qb[m], fumble_lost=lost, fam=2, u_extra=u[m, 9],
                         desc_fn=lambda k: f"QB scrambles for {gain[k]}")
        # throwaways (incomplete; possible intentional grounding)
        m = dbo == 3
        if m.any():
            j = i[m]
            self.tadd(j, p[m], "throwaways")
            self.tadd(j, p[m], "pass_att")
            self.padd(j, p[m], qb[m], "pass_att")
            gr = u[m, 6] < P.p_ground_away
            self.trace_on and self.tr(j, "grounding", None, u[m, 6], np.where(gr, "INTENTIONAL GROUNDING", "no"))
            self.resolve(j, np.zeros(m.sum(), int), kind="incomplete", carrier=qb[m], fumble_lost=np.zeros(m.sum(), bool),
                         fam=-1, u_extra=u[m, 9], grounding=gr, desc_fn=lambda k: "pass thrown away")
        # throws
        m = dbo == 0
        if m.any():
            self.throw(i[m], X[m], on[m], pt[m], pres[m], blitz[m], man[m], sh[m], qb[m], u[m],
                       Fp[m] if self.has_r else None)

    def throw(self, i, X, on, pt, pres, blitz, man, sh, qb, u, Fp=None):
        P = self.P
        p = self.pos[i]
        yl = self.yl[i].astype(int)
        elig = np.zeros(len(SLOTS), bool)
        elig[2:] = True
        us = self.usit(i)
        W = np.where((pt == 2)[:, None], P.target_w["screen"][us], P.target_w["other"][us])
        W = W * on * elig[None, :]
        tgt = _choose(W, u[:, 6])
        self.rec_usage(i, 2, tgt)
        self.trace_on and self.tr(i, "target", W / W.sum(1, keepdims=True), u[:, 6], np.array(SLOTS)[tgt])
        sg = SLOT_GROUP[tgt]
        need = need_bucket(self.down[i], self.togo[i])
        u_air = P.tt.apply("air_yards", u[:, 7], Fp) if Fp is not None else u[:, 7]
        ay = P.q["air"].draw(u_air, sg, pt, zone4(yl), need).astype(int)
        sh_st = self.shot[i]
        if (sh_st > 0).any():
            m_ = sh_st > 0
            ay[m_] = P.q["shot_air"].draw(u[m_, 7], sh_st[m_] - 1, np.digitize(yl[m_], [21, 41])).astype(int)
            ez_ = m_ & self.ez_only[i]
            ay[ez_] = np.maximum(ay[ez_], yl[ez_] + np.minimum(ay[ez_] % 7, 9))  # into the end zone
        ay = np.minimum(ay, yl + 9)
        ay = np.maximum(ay, -(100 - yl) + 1)
        self.trace_on and self.tr(i, "air_yards", None, u[:, 7], ay)
        Xt = np.column_stack([X, air_feats(ay, yl), pres, blitz, man, sh, onehot(pt, 4), onehot(sg, 6)])
        Zt = Xt @ P.coef["throw"].T
        if Fp is not None:
            Zt = Zt + P.tt.logit_add("throw", Fp, Zt.shape[1])
        Pt = _softmax(Zt)
        if (sh_st > 0).any():
            # shot throws: completion and interception rates from real end-of-half shots
            m_ = sh_st > 0
            sr = P.shot_res[sh_st[m_] - 1, (yl[m_] <= FG_RANGE_YL).astype(int)]
            Pt[m_] = np.column_stack([sr[:, 0], 1 - sr[:, 0] - sr[:, 1], sr[:, 1]])
        res = _choose(Pt, u[:, 8])
        if (sh_st > 0).any():
            m_ = sh_st > 0
            st_, ir_ = sh_st[m_] - 1, (yl[m_] <= FG_RANGE_YL).astype(int)
            for col, v in [(0, 1.0), (1, (res[m_] == 0).astype(float)), (2, ay[m_].astype(float)),
                           (5, (ay[m_] >= yl[m_]).astype(float))]:
                np.add.at(self.diag["shot"], (st_, ir_, col), v)
        self.trace_on and self.tr(i, "throw_result", Pt, u[:, 8], np.array(["COMPLETE", "incomplete", "INTERCEPTED"])[res])
        self.tadd(i, p, "pass_att")
        self.padd(i, p, qb, "pass_att")
        self.padd(i, p, tgt, "targets")
        self.tadd(i, p, "air_yards", ay)
        self.tadd(i, p, "throws")
        # complete
        m = res == 0
        if m.any():
            j = i[m]
            room = yl[m] - ay[m]
            u_yac = P.tt.apply("yac", u[m, 9], Fp[m]) if Fp is not None else u[m, 9]
            yac = P.q["yac"].draw(u_yac, sg[m], pt[m], ay_bucket(ay[m])).astype(int)
            yac = np.where(room <= 0, 0, yac)
            gain = ay[m] + yac
            self.trace_on and self.tr(j, "yac", None, u[m, 9], yac)
            pf, pl_ = P.fum["completion"]["fumble_rate"], P.fum["completion"]["lost_given_fumble"]
            uu = self.u(j, 3)
            fum = uu[:, 0] < pf
            lost = fum & (uu[:, 1] < pl_)
            self.tadd(j, p[m], "pass_cmp")
            self.tadd(j, p[m], "yac", np.minimum(yac, np.maximum(yl[m] - ay[m], 0)))
            self.padd(j, p[m], qb[m], "pass_cmp")
            self.padd(j, p[m], tgt[m], "rec")
            self.padd(j[fum], p[m][fum], tgt[m][fum], "fumbles")
            self.tadd(j[fum], p[m][fum], "fumbles")
            tg_, ay_, yac_ = tgt[m], ay[m], yac
            sm = sh_st[m]
            oob_p = np.where(sm > 0, P.shot_res[np.maximum(sm - 1, 0), (yl[m] <= FG_RANGE_YL).astype(int), 2], np.nan)
            self.resolve(j, gain, kind="complete", carrier=tgt[m], passer=qb[m], fumble_lost=lost, fam=1,
                         u_extra=uu[:, 2], dpi_ok=True, ay=ay[m], oob_p=oob_p, tgt=tgt[m],
                         desc_fn=lambda k: f"pass complete to {SLOTS[tg_[k]]} ({ay_[k]} air + {yac_[k]} YAC)")
        m = res == 1
        if m.any():
            j = i[m]
            tg_, ay_ = tgt[m], ay[m]
            self.resolve(j, np.zeros(m.sum(), int), kind="incomplete", carrier=qb[m], fumble_lost=np.zeros(m.sum(), bool),
                         fam=-1, u_extra=u[m, 10], dpi_ok=True, ay=ay[m], tgt=tgt[m],
                         desc_fn=lambda k: f"pass incomplete to {SLOTS[tg_[k]]} ({ay_[k]} air)")
        m = res == 2
        if m.any():
            j = i[m]
            self.interception(j, ay[m], qb[m], tgt[m], u[m, 11])

    def interception(self, i, ay, qb, tgt, u):
        P = self.P
        p = self.pos[i]
        yl = self.yl[i].astype(int)
        # DPI can wipe out an interception
        dpi = u < P.p_dpi_inc * self.pen_mult(i)[1]
        if dpi.any():
            self.resolve(i[dpi], np.zeros(dpi.sum(), int), kind="incomplete", carrier=qb[dpi],
                         fumble_lost=np.zeros(dpi.sum(), bool), fam=-1, u_extra=np.zeros(dpi.sum()),
                         dpi_force=True, ay=ay[dpi], tgt=tgt[dpi], desc_fn=lambda k: "interception wiped out by DPI")
        i, ay, qb, tgt, yl, p = i[~dpi], ay[~dpi], qb[~dpi], tgt[~dpi], yl[~dpi], p[~dpi]
        if len(i) == 0:
            return
        np.add.at(self.qb_tov, (i, p), (qb == QB1) & ~self.qb_out[i, p])
        self.tadd(i, p, "ints")
        for dn, a_ in ((3, "third_att"), (4, "fourth_att")):  # an interception is a failed 3rd/4th down
            m = self.down[i] == dn
            self.tadd(i[m], p[m], a_)
        self.padd(i, p, qb, "pass_int")
        uu = self.u(i, 2)
        catch = yl - ay  # distance from the catch point to the offense's goal
        ez = catch <= 0
        tb = ez & (uu[:, 0] < P.c["int_return"]["endzone_touchback_rate"])
        db_ = dist_bucket(100 - np.maximum(catch, 0))
        u3 = self.u(i)
        six = ~tb & (u3 < np.asarray(P.c["int_return"]["td_rate"])[db_])
        ret = P.q["int_ret"].draw(uu[:, 1], db_).astype(int)
        dist = 100 - np.maximum(catch, -5)
        ret = np.minimum(ret, dist - 1)
        dyl = np.where(tb, 80, dist - ret)  # defense's distance to goal after the return
        dyl = np.where(~six & (dyl >= 100), 80, dyl)  # tackled in own end zone after INT: touchback
        self.trace_on and self.tr(i, "int_return", None, uu[:, 1], np.where(six, "PICK SIX", np.where(tb, "touchback", ret)))
        dur = self.P.dur["complete"].draw(self.u(i), integer=False)
        self.run_clock(i, dur)
        self.running[i] = False
        self.log(i, "pass", lambda k: f"INTERCEPTED (target {SLOTS[tgt[k]]}, {ay[k]} air), "
                 f"{'returned for TD' if six[k] else 'return ' + str(ret[k])}")
        a = i[six]
        self.tadd(a, 1 - self.pos[a], "pick_six")
        self.touchdown_by_defense(a)
        b = i[~six]
        self.turnover(b, dyl[~six], "dr_turnover")

    def touchdown_by_defense(self, i):
        if len(i) == 0:
            return
        d = 1 - self.pos[i]
        self.touchdown(i, d, defensive=True)

    # ---- shared result handling for run/pass outcomes
    def resolve(self, i, gain, kind, carrier, fumble_lost, fam, u_extra, desc_fn, passer=None, grounding=None,
                dpi_ok=False, dpi_force=False, ay=None, oob_p=None, tgt=None):
        """Apply a play's yardage, penalties, turnovers, scores, downs and clock. tgt: the targeted slot of a throw
        (only used with self.target_fix: v2.3 step 1, a nullified throw's target is reversed as in nflverse)."""
        P = self.P
        n = len(i)
        p = self.pos[i].copy()
        yl0 = self.yl[i].astype(int)
        down0 = self.down[i].copy()
        togo0 = self.togo[i].astype(int)
        gain = np.asarray(gain, int).copy()
        if self.snap_rec is not None:   # diagnostics: [sim, qtr, clock, sd, yard line, gain, kind (run, sack, scramble, incomplete, complete)]
            self.play_rec.append(np.column_stack([i, self.qtr[i], self.clock[i], self.sd(i), yl0, gain,
                                                  np.full(n, PLAY_KINDS.index(kind))]).astype(float))
        # starting QB's own lost fumbles count toward the benching hazard
        qf = np.asarray(fumble_lost, bool) & (np.asarray(carrier) == QB1) & ~self.qb_out[i, p]
        np.add.at(self.qb_tov, (i[qf], p[qf]), 1)
        uu = self.u(i, 5)
        # ---------- live-ball penalties (occurrence rates; accept/decline below)
        is_pass = kind in ("complete", "incomplete", "sack", "scramble")
        rates = P.pen["pass"] if is_pass else P.pen["run"]
        cls = np.full(n, -1)
        acc = np.zeros(n)
        names = ["def_5_auto", "def_15", "off_10", "off_5"]
        mo, md = self.pen_mult(i)
        for ci, nm in enumerate(names):
            r = rates[nm] * (md if nm.startswith("def") else mo)
            cls[(cls < 0) & (uu[:, 0] >= acc) & (uu[:, 0] < acc + r)] = ci
            acc = acc + r
        if dpi_ok and kind == "incomplete":
            dpi = uu[:, 1] < P.p_dpi_inc * md
            cls[dpi] = 4
        if dpi_force:
            cls[:] = 4
        if grounding is not None:
            cls[grounding] = 5
        new_yl = yl0 - gain
        td = new_yl <= 0
        dg = self.diag.setdefault("td_by_yl", np.zeros((2, 5, 2)))
        yb_ = np.digitize(yl0, [3, 6, 11, 21])
        np.add.at(dg, (int(kind in ("complete", "incomplete", "sack", "scramble")), yb_, 0), 1)
        np.add.at(dg, (int(kind in ("complete", "incomplete", "sack", "scramble")), yb_, 1), td)
        saf = new_yl >= 100
        fl = np.asarray(fumble_lost, bool) & ~td
        fd_play = (gain >= togo0) & ~fl
        # accept / decline
        pen_yds = np.zeros(n, int)
        acc_pen = np.zeros(n, bool)
        off_pen = np.zeros(n, bool)
        auto_fd = np.zeros(n, bool)
        replay = np.zeros(n, bool)
        loss_down = np.zeros(n, bool)
        add_on = np.zeros(n, bool)
        dpi_y = P.q["dpi"].draw(uu[:, 2]).astype(int)
        half_def = np.maximum(yl0 // 2, 1)          # half the distance to the goal
        half_off = (100 - yl0) // 2                 # half the distance to own goal
        # 0: defensive holding / illegal contact: +5, automatic first down
        y = np.minimum(5, half_def)
        m = (cls == 0) & (fl | (~td & (~fd_play | (gain < y))))
        acc_pen |= m; pen_yds = np.where(m, y, pen_yds); auto_fd |= m; replay |= m
        # 1: personal foul: 15 added to the end of the play, or from the spot on a turnover/safety
        m = (cls == 1) & ~td
        ms = m & (fl | saf)
        acc_pen |= ms; pen_yds = np.where(ms, np.minimum(15, half_def), pen_yds); auto_fd |= ms; replay |= ms
        ma = m & ~(fl | saf)
        acc_pen |= ma; add_on |= ma; auto_fd |= ma
        pen_yds = np.where(ma, np.minimum(15, np.maximum((yl0 - gain) // 2, 1)), pen_yds)
        # 2/3: offensive holding / OPI (10) or illegal man downfield (5): replay the down from the LOS
        y = np.minimum(np.where(cls == 2, 10, 5), half_off)
        bad_play = fl | saf | (gain <= -y) | ((down0 >= 3) & ~fd_play & ~td)
        m = np.isin(cls, [2, 3]) & ~bad_play
        acc_pen |= m; off_pen |= m; pen_yds = np.where(m, y, pen_yds); replay |= m
        # 4: DPI: spot foul, automatic first down (ball at the 1 if the foul is in the end zone)
        y = np.maximum(np.minimum(dpi_y, yl0 - 1), 1)
        m = (cls == 4) & ~(td | ((kind == "complete") & (gain >= y) & fd_play))
        acc_pen |= m; pen_yds = np.where(m, y, pen_yds); auto_fd |= m; replay |= m
        # 5: intentional grounding: loss of down at the spot (~10 yards)
        m = cls == 5
        acc_pen |= m; off_pen |= m; pen_yds = np.where(m, np.minimum(10, half_off), pen_yds); loss_down |= m
        if acc_pen.any():
            j = np.where(acc_pen)[0]
            pteam = np.where(off_pen[j], p[j], 1 - p[j])
            self.tadd(i[j], pteam, "penalties")
            self.tadd(i[j], pteam, "penalty_yds", pen_yds[j])
            d = j[cls[j] == 4]
            self.tadd(i[d], 1 - p[d], "dpi")
            self.tadd(i[d], 1 - p[d], "dpi_yds", pen_yds[d])
            self.trace_on and self.tr(i[j], "penalty", None, uu[j, 0], [f"{['def holding', 'personal foul', 'off holding', 'off 5', 'DPI', 'grounding'][cls[k]]} {'+' if not off_pen[k] else '-'}{pen_yds[k]}" for k in j])
        # play stands where the penalty replaced it?
        nullified = acc_pen & replay
        self.last_kind[i] = np.where(nullified, 5, {"run": 0, "complete": 1, "incomplete": 2, "sack": 3, "scramble": 4}[kind])
        # ---------- stats for plays that count
        cnt = ~nullified
        pp = p[cnt]
        ii = i[cnt]
        if kind in ("run", "scramble"):
            g = np.minimum(gain[cnt], yl0[cnt])  # can't gain more than the distance to the goal line
            self.tadd(ii, pp, "rush_yds", g)
            self.padd(ii, pp, np.asarray(carrier)[cnt], "rush_yds", g)
            self.pmax(ii, pp, np.asarray(carrier)[cnt], "long_rush", g)
            self.tadd(ii, pp, "explosive_run10", (g >= 10).astype(float))
            self.tadd(ii, pp, "explosive_run20", (g >= 20).astype(float))
            t = td[cnt]
            self.tadd(ii[t], pp[t], "rush_td")
            self.padd(ii[t], pp[t], np.asarray(carrier)[cnt][t], "rush_td")
        if kind == "complete":
            g = np.minimum(gain[cnt], yl0[cnt])
            self.tadd(ii, pp, "pass_yds", g)
            self.padd(ii, pp, np.asarray(passer)[cnt], "pass_yds", g)
            self.padd(ii, pp, np.asarray(carrier)[cnt], "rec_yds", g)
            self.pmax(ii, pp, np.asarray(carrier)[cnt], "long_rec", g)
            self.tadd(ii, pp, "explosive_pass20", (g >= 20).astype(float))
            self.tadd(ii, pp, "explosive_pass40", (g >= 40).astype(float))
            t = td[cnt]
            self.tadd(ii[t], pp[t], "pass_td")
            self.padd(ii[t], pp[t], np.asarray(passer)[cnt][t], "pass_td")
            self.padd(ii[t], pp[t], np.asarray(carrier)[cnt][t], "rec_td")
        if kind == "complete" or kind == "incomplete":
            pass
        # nullified plays: undo attempt counts made by callers (pass attempts / rush attempts / receptions)
        if nullified.any():
            k = i[nullified]
            pk = p[nullified]
            car = np.asarray(carrier)[nullified]
            self.tadd(k, pk, "plays", -1)  # a no-play is not an offensive play
            if kind in ("complete", "incomplete", "sack", "scramble"):
                self.tadd(k, pk, "dropbacks", -1)
            if kind in ("run", "scramble"):
                self.tadd(k, pk, "rush_att", -1)
                self.padd(k, pk, car, "rush_att", -1)
            if kind == "sack":
                g = gain[nullified]
                self.tadd(k, pk, "sacks", -1)
                self.tadd(k, pk, "sack_yds", g)
                self.padd(k, pk, car, "sacked", -1)
                self.padd(k, pk, car, "sack_yds", g)
            if kind in ("complete", "incomplete") and ay is not None and passer is not None or (kind == "incomplete" and ay is not None):
                self.tadd(k, pk, "air_yards", -np.asarray(ay)[nullified])
                self.tadd(k, pk, "throws", -1)
            if kind in ("complete", "incomplete"):
                self.tadd(k, pk, "pass_att", -1)
                qbs = np.asarray(passer)[nullified] if passer is not None else self.qb_slot(k)
                self.padd(k, pk, qbs, "pass_att", -1)
                if kind == "complete":
                    self.tadd(k, pk, "pass_cmp", -1)
                    self.padd(k, pk, qbs, "pass_cmp", -1)
                    self.padd(k, pk, car, "rec", -1)
                if tgt is not None and getattr(self, "target_fix", False):
                    self.padd(k, pk, np.asarray(tgt)[nullified], "targets", -1)
        # ---------- outcome after penalties
        eff_gain = np.where(acc_pen & replay & ~off_pen, pen_yds,
                            np.where(acc_pen & replay & off_pen, -pen_yds,
                                     np.where(acc_pen & loss_down, -pen_yds,
                                              np.where(acc_pen & add_on, gain + pen_yds, gain))))
        fl = fl & ~nullified
        td = td & ~nullified
        saf = saf & ~nullified & ~(acc_pen & add_on)
        # 3rd/4th-down attempts and conversions, counted the way nflverse does: every snap not wiped out by an
        # accepted replay-the-down penalty is an attempt; a TD is a conversion; a lost fumble or safety is not.
        counted = ~(acc_pen & replay)
        fd_any = ((eff_gain >= togo0) | (auto_fd & acc_pen)) & ~(acc_pen & off_pen)
        conv = td | (fd_any & ~fl & ~saf)
        for dn, a_, c_ in ((3, "third_att", "third_conv"), (4, "fourth_att", "fourth_conv")):
            m = (down0 == dn) & counted
            self.tadd(i[m], p[m], a_)
            self.tadd(i[m & conv], p[m & conv], c_)
        # clock: duration by play type; stops on incompletions, late out-of-bounds, scores, turnovers
        dk = {"run": "run", "scramble": "scramble", "complete": "complete", "sack": "complete", "incomplete": "incomplete"}[kind]
        dur = self.P.dur[dk].draw(uu[:, 3], integer=False)
        if nullified.any():
            dur = np.where(nullified, self.P.dur["live_penalty_no_play"].draw(uu[:, 3], self.late_window(i).astype(int),
                                                                              integer=False), dur)
        self.prev_grp[i] = {"run": 0, "scramble": 0, "complete": 1, "sack": 2, "incomplete": 0}[kind]
        gb = gain_bucket(gain)
        hur = hurry(self.qtr[i], self.clock[i], self.sd(i))
        oob = np.zeros(n, bool)
        if fam >= 0:
            po = P.oob[fam, gb, hur]
            sdi = self.sd(i)
            po = np.where((self.qtr[i] == 4) & (self.clock[i] <= 300) & (sdi >= 1) & (sdi <= 16), po * P.oob_lead, po)
            if oob_p is not None:
                po = np.where(np.isnan(oob_p), po, oob_p)
            oob = u_extra < po
            if oob_p is not None and kind == "complete":
                sm_ = ~np.isnan(oob_p) & ~td
                st_ = self.shot[i][sm_] - 1
                ir_ = (self.yl[i][sm_] <= FG_RANGE_YL).astype(int)
                np.add.at(self.diag["shot"], (st_, ir_, 3), 1)
                np.add.at(self.diag["shot"], (st_, ir_, 4), oob[sm_])
        # log description (sampled sims)
        if self.log_mask[i].any():
            desc = [""] * n
            for k in np.where(self.log_mask[i])[0]:
                s = desc_fn(k)
                if acc_pen[k]:
                    s += f" | PENALTY {['def holding', 'personal foul', 'off holding', 'illegal man downfield', 'DPI', 'grounding'][cls[k]]} {pen_yds[k]}" + (" (play nullified)" if nullified[k] else "")
                if fl[k]:
                    s += " | FUMBLE LOST"
                if td[k]:
                    s += " | TOUCHDOWN"
                if saf[k]:
                    s += " | SAFETY"
                if oob[k]:
                    s += " (out of bounds)"
                desc[k] = s
            self.log(i, kind, desc)
        self.run_clock(i, dur)
        stop = (kind == "incomplete") | td | saf | fl | (oob & self.late_window(i)) | (acc_pen & self.late_window(i))
        if kind == "incomplete":
            stop = np.ones(n, bool)
        stop = stop | nullified
        self.running[i] = ~stop
        self.oob_restart[i] = oob & ~stop
        # ---------- turnovers
        if fl.any():
            j = np.where(fl)[0]
            spot = yl0[j] - gain[j]  # offense distance to goal at the fumble
            ur = self.u(i[j])
            sk_ = int(kind == "sack")
            fb_ = dist_bucket(100 - spot)
            six = self.u(i[j]) < np.asarray(P.c["fumble_return"]["td_rate"])[sk_][fb_]
            ret = P.q["fum_ret"].draw(ur, np.full(len(j), sk_), fb_).astype(int)
            ret = np.minimum(ret, 100 - spot - 1)
            dyl = 100 - spot - ret
            dyl = np.where(dyl >= 100, 80, dyl)
            self.tadd(i[j], p[j], "fumbles_lost")
            self.padd(i[j], p[j], np.asarray(carrier)[j], "fumbles_lost")
            self.trace_on and self.tr(i[j], "fumble_return", None, ur, np.where(six, "RETURNED FOR TD", ret))
            a = i[j[six]]
            self.touchdown_by_defense(a)
            b = j[~six]
            self.turnover(i[b], dyl[~six], "dr_turnover")
        # fumble counts
        # ---------- scores
        if td.any():
            j = i[td]
            f_ = td & (gain >= togo0)
            self.tadd(i[f_], p[f_], "first_downs")  # nflverse counts a TD that reaches the line to gain
            self.touchdown(j, p[td].copy())
        if saf.any():
            self.safety(i[saf])
        # ---------- downs
        rest = ~fl & ~td & ~saf
        j = np.where(rest)[0]
        if len(j) == 0:
            return
        ii = i[j]
        ny = yl0[j] - eff_gain[j]
        ny = np.clip(ny, 1, 99)
        fd = fd_any[j]
        self.tadd(ii[fd], p[j][fd], "first_downs")
        self.yl[ii] = ny
        newd = np.where(fd, 1, np.where(acc_pen[j] & replay[j], down0[j], down0[j] + 1))
        newtogo = np.where(fd, np.minimum(10, ny), togo0[j] - eff_gain[j])
        newtogo = np.maximum(newtogo, 1)
        self.down[ii] = newd
        self.togo[ii] = np.minimum(newtogo, ny)
        tod = newd > 4
        if tod.any():
            k = ii[tod]
            self.log(k, "downs", "turnover on downs")
            self.turnover(k, 100 - self.yl[k], "dr_downs")

    def play_aborted(self, i):
        """Botched snap / exchange: a fumble at or behind the line."""
        P = self.P
        p = self.pos[i]
        u = self.u(i, 3)
        ab = P.c["aborted_snap"]
        gain = P.q["aborted"].draw(u[:, 0]).astype(int)
        lost = u[:, 1] < ab["lost_rate"]
        self.trace_on and self.tr(i, "aborted_snap", None, u[:, 1], np.where(lost, "FUMBLE LOST", "offense recovers"))
        qb = self.qb_slot(i)
        self.tadd(i, p, "plays")
        self.tadd(i, p, "rush_att")
        self.tadd(i, p, "fumbles")
        self.padd(i, p, qb, "rush_att")
        self.padd(i, p, qb, "fumbles")
        self.resolve(i, gain, kind="run", carrier=qb, fumble_lost=lost, fam=-1, u_extra=u[:, 2],
                     desc_fn=lambda k: f"fumbled snap, {gain[k]} yards")

    # ---- special plays
    def play_punt(self, i):
        P = self.P
        p = self.pos[i]
        u = self.u(i, 3)
        yl = self.yl[i].astype(int)
        b = np.digitize(yl, [40, 50, 60, 70, 80, 90])
        R = P.punt_rate[b]
        cat = _choose(R, u[:, 0])
        self.trace_on and self.tr(i, "punt_outcome", R, u[:, 0], np.array(["receiving ball", "kicking team keeps", "RETURN TD", "BLOCKED"])[cat])
        self.tadd(i, p, "punts")
        self.padd(i, p, P_SLOT, "punts")
        self.last_kind[i] = 6
        dur = P.dur["punt"].draw(u[:, 2], integer=False)
        self.run_clock(i, dur)
        self.running[i] = False
        ry = P.q["punt_recv"].draw(u[:, 1], b).astype(int)
        ky = P.q["punt_keep"].draw(u[:, 1]).astype(int)
        by = P.q["punt_block"].draw(u[:, 1]).astype(int)
        self.log(i, "punt", lambda k: ["punt, receiving team at own " + str(100 - ry[k]), "punt muffed/kept by kicking team",
                                       "punt returned for TD", "punt BLOCKED"][cat[k]])
        a = cat == 0
        self.end_drive(i[a], "dr_punt")
        self.turnover(i[a], ry[a], "dr_punt")
        k = i[cat == 1]
        self.end_drive(k, "dr_punt")
        self.start_drive(k, ky[cat == 1])
        k = i[cat == 2]
        self.end_drive(k, "dr_punt")
        self.tadd(k, 1 - self.pos[k], "punt_ret_td")
        self.touchdown(k, 1 - self.pos[k])
        k = i[cat == 3]
        self.tadd(k, self.pos[k], "punts_blocked")
        self.turnover(k, by[cat == 3], "dr_punt")

    def play_fg(self, i):
        P = self.P
        p = self.pos[i]
        u = self.u(i, 4)
        yl = self.yl[i].astype(int)
        dist = yl + RULES["fg_snap_yards"]
        pb = P.c["fg"]["block_rate"]
        pm = _sig(np.column_stack([np.ones(len(i)), dist / 10, (dist / 10) ** 2]) @ P.coef["fg"][0])
        blocked = u[:, 0] < pb
        made = ~blocked & (u[:, 1] < pm)
        self.trace_on and self.tr(i, "field_goal", np.column_stack([np.full(len(i), pb), pm]), u[:, 1],
                np.where(blocked, "BLOCKED", np.where(made, "GOOD", "no good")), extra=[f"{d} yards" for d in dist])
        self.tadd(i, p, "fg_att")
        self.padd(i, p, K_SLOT, "fg_att")
        self.last_kind[i] = 7
        dur = P.dur["fg"].draw(u[:, 2], integer=False)
        self.run_clock(i, dur)
        self.running[i] = False
        self.log(i, "fg", lambda k: f"{dist[k]}-yard field goal {'GOOD' if made[k] else ('BLOCKED' if blocked[k] else 'no good')}")
        a = i[made]
        self.tadd(a, p[made], "fg_made")
        self.padd(a, p[made], K_SLOT, "fg_made")
        self.pmax(a, p[made], K_SLOT, "fg_long", dist[made])
        self.end_drive(a, "dr_fg")
        self.score_points(a, p[made], 3, "fg")
        over = self.ot_on_score(a, p[made])
        k = a[~over]
        self.phase[k] = KICKOFF
        self.kick_team[k] = self.pos[k]
        # misses: ball to the other team at the spot of the kick (or the 20)
        mm = ~made & ~blocked
        spot = yl[mm] + RULES["missed_fg_spot_yards"]
        self.turnover(i[mm], np.where(spot <= 20, 80, 100 - spot), "dr_missed_fg")
        bb = i[blocked]
        if len(bb):
            self.tadd(bb, p[blocked], "fg_blocked")
            td = u[blocked, 3] < P.c["fg"]["block_td_rate"]
            self.tadd(bb[td], 1 - p[blocked][td], "fg_blocked_ret_td")
            self.end_drive(bb[td], "dr_missed_fg")
            self.drive_on[bb[td]] = False
            self.touchdown(bb[td], 1 - p[blocked][td], defensive=True)
            k = bb[~td]
            self.turnover(k, np.clip(100 - yl[blocked][~td] - 7, 1, 99), "dr_missed_fg")

    def play_kneel(self, i):
        p = self.pos[i]
        self.last_kind[i] = 8
        self.tadd(i, p, "kneels")
        self.tadd(i, p, "plays")
        self.log(i, "kneel", "QB kneels")
        self.run_clock(i, np.full(len(i), RULES["kneel_play_secs"]))
        self.yl[i] = np.minimum(self.yl[i] + 1, 99)
        self.togo[i] += 1
        self.down[i] += 1
        self.running[i] = True
        self.prev_grp[i] = 3
        tod = self.down[i] > 4
        k = i[tod]
        if len(k):
            self.turnover(k, 100 - self.yl[k], "dr_downs")

    def play_spike(self, i):
        p = self.pos[i]
        self.last_kind[i] = 9
        self.tadd(i, p, "spikes")
        self.tadd(i, p, "plays")
        self.tadd(i, p, "pass_att")
        self.padd(i, p, self.qb_slot(i), "pass_att")
        self.log(i, "spike", "QB spikes the ball")
        self.run_clock(i, np.full(len(i), 1.0))
        self.running[i] = False
        self.down[i] += 1
        tod = self.down[i] > 4
        k = i[tod]
        if len(k):
            self.turnover(k, 100 - self.yl[k], "dr_downs")

    def play_hail_mary(self, i):
        P = self.P
        p = self.pos[i]
        u = self.u(i)
        hm = P.eoh["hail_mary"]
        td = u < hm["td"]
        it = ~td & (u < hm["td"] + hm["int"])
        self.trace_on and self.tr(i, "hail_mary", np.column_stack([np.full(len(i), hm["td"]), np.full(len(i), hm["int"])]), u,
                np.where(td, "TOUCHDOWN", np.where(it, "intercepted", "incomplete")))
        self.tadd(i, p, "hail_mary")
        self.tadd(i, p, "plays")
        self.tadd(i, p, "dropbacks")
        self.tadd(i, p, "pass_att")
        qb = self.qb_slot(i)
        self.padd(i, p, qb, "pass_att")
        self.log(i, "hail_mary", np.where(td, "HAIL MARY complete for a TOUCHDOWN", np.where(it, "Hail Mary intercepted", "Hail Mary incomplete")))
        self.run_clock(i, np.full(len(i), 8.0))
        self.running[i] = False
        a = i[td]
        yl = self.yl[a].astype(int)
        tgt = np.full(len(a), SLOTS.index("WR1"))
        self.tadd(a, p[td], "pass_cmp")
        self.tadd(a, p[td], "pass_yds", yl)
        self.tadd(a, p[td], "pass_td")
        self.padd(a, p[td], qb[td], "pass_cmp")
        self.padd(a, p[td], qb[td], "pass_yds", yl)
        self.padd(a, p[td], qb[td], "pass_td")
        self.padd(a, p[td], tgt, "rec")
        self.padd(a, p[td], tgt, "rec_yds", yl)
        self.padd(a, p[td], tgt, "rec_td")
        self.touchdown(a, p[td].copy())
        b = i[it]
        self.tadd(b, p[it], "ints")
        self.padd(b, p[it], qb[it], "pass_int")
        self.turnover(b, np.full(len(b), 80), "dr_turnover")
        c = i[~td & ~it]
        self.down[c] += 1
        tod = self.down[c] > 4
        self.turnover(c[tod], 100 - self.yl[c[tod]], "dr_downs")

    def play_lateral(self, i):
        P = self.P
        p = self.pos[i]
        u = self.u(i)
        td = u < P.eoh["lateral"]["td"]
        self.trace_on and self.tr(i, "lateral_play", np.full(len(i), P.eoh["lateral"]["td"])[:, None], u, np.where(td, "TOUCHDOWN", "tackled"))
        self.tadd(i, p, "plays")
        self.log(i, "lateral", np.where(td, "multi-lateral play goes all the way for a TD", "multi-lateral play stopped"))
        self.run_clock(i, np.full(len(i), 12.0))
        self.running[i] = False
        a = i[td]
        self.touchdown(a, p[td].copy())
        c = i[~td]
        self.down[c] += 1
        tod = self.down[c] > 4
        self.turnover(c[tod], 100 - self.yl[c[tod]], "dr_downs")

    # ------------------------------------------------------------------ main loop
    def run(self) -> SimResult:
        n = self.n
        self.oob_restart = np.zeros(n, bool)
        allx = np.arange(n)
        recv = (self.u(allx) < 0.5).astype(np.int8)
        self.first_recv[:] = recv
        self.kick_team[:] = 1 - recv
        while True:
            self.end_periods()
            act = self.phase != DONE
            if not act.any() or self.steps >= RULES["max_steps"]:
                break
            self.steps += 1
            ph = self.phase
            self.do_kickoff(np.where(ph == KICKOFF)[0])
            self.do_free_kick(np.where(self.phase == FREE_KICK)[0])
            self.do_pat(np.where(self.phase == PAT)[0])
            self.end_periods()
            self.do_scrimmage(np.where(self.phase == SCRIM)[0])
        snaps = np.vstack(self.snap_rec).astype(np.float32) if self.snap_rec else None
        if self.play_rec:
            self.diag["plays"] = [np.vstack(self.play_rec).astype(np.float32)]
        usage = np.vstack(self.usage_rec).astype(np.int64) if self.usage_rec else None
        return SimResult(seeds=self.seeds, score=self.score.copy(), team=self.T, player=self.PL, ot=self.ot.copy(),
                         steps=self.steps, logs=self.logs, trace=self.traces, diag=self.diag, snaps=snaps, usage=usage)


probs_labels = {
    "onside_attempt": ["regular", "onside"], "go_for_two": ["kick", "go2"], "xp": ["miss", "make"],
    "two_point": ["fail", "success"], "timeout_offense": ["no", "TO"], "timeout_defense": ["no", "TO"],
    "kneel": ["no", "kneel"], "spike": ["no", "spike"], "fourth_down": FOURTH, "call_pass": ["run", "pass"],
    "pre_snap_penalty": ["none", "off", "def"], "personnel": PERSONNEL_NAMES, "run_type": RUN_TYPES,
    "carrier": SLOTS, "target": SLOTS, "fumble": ["no", "fumble"], "pass_type": PASS_TYPES,
    "def_call": ["P(blitz)", "P(man)", "P(1-high)"], "pressure": ["clean", "pressure"],
    "dropback": ["throw", "sack", "scramble", "throwaway"], "strip_sack": ["no", "fumble"],
    "throw_result": ["complete", "incomplete", "int"], "punt_outcome": ["recv", "keep", "ret_td", "blocked"],
    "field_goal": ["P(block)", "P(make|kick)"], "qb_exit": ["P(rest)", "P(injury)", "P(bench)"], "hail_mary": ["P(td)", "P(int)"], "kickoff": ["P(ret TD)", "P(muff lost)"],
}


def _spot(yl) -> str:
    """Field position for traces: yards to the opponent's goal -> 'opp 36' / 'own 32' / 'midfield'."""
    yl = int(yl)
    return "midfield" if yl == 50 else (f"opp {yl}" if yl < 50 else f"own {100 - yl}")


def simulate(n: int = 10000, seed: int = 0, params: Params | None = None, seeds=None, playoff=False,
             log_sample: int = 20, trace: bool = False, record_snaps: bool = False,
             record_usage: bool = False, ratings=None) -> SimResult:
    """``ratings``: optional (2, k) array for every sim, or (n, 2, k) one matchup per sim; one row per team
    (home = 0, away = 1), columns RCOLS (k = 5 or 8):
    off_pass, def_pass, off_run, def_run (EPA per play vs average), home (1 = home team, non-neutral), and
    the tendencies proe, fourth (log-odds) and pace (runoff normal score)."""
    P = params or Params()
    g = Game(P, n if seeds is None else len(seeds), seed=seed, seeds=seeds, playoff=playoff,
             log_sample=log_sample, trace=trace, ratings=ratings)
    if record_snaps:
        g.snap_rec = []
    if record_usage:
        g.usage_rec = []
    return g.run()
