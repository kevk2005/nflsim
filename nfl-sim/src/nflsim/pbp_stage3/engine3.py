"""Stage 3 engine: the v1 play-by-play engine plus the player-usage hook (user-approved design 2026-12-04).

``Game3`` subclasses the frozen v1 ``Game`` (nflsim.pbp_engine.engine, fingerprinted for the forward test, not
edited). With ``usage=None`` every overridden method calls the v1 method unchanged, so sims are bit-identical
to v1 (tested). With ``usage`` (per sim, per team):

  car (n, 2, 4, 14)  carry shares per situation bucket and depth slot (slot QB1 = the starter's designed runs;
                     when the starter is out of the game QB2 takes his share)
  tgt (n, 2, 4, 14)  target shares per bucket and slot (QB slots 0)
  onm (n, 2, 14)     on-field multiplier per slot from recorded snap share (0 = no player in the slot)
  cut dict           bucket cutoffs (config/pbp_stage3.toml [usage_buckets])
  yac_shift (6,)     optional: yards added to the YAC draw by target slot group (WR1, WR2, WR3+, TE1, TE2+, RB/QB;
                     config [ypt_calibration]); the engine's Params are copied, never changed
  scr (n, 2)         optional: logit shift on the scramble outcome of a dropback while the starter plays
                     (log of his walk-forward scramble rate / league rate + the engine offset; stage3/qb_scramble.py)
  gl_q (n, 2)        optional: starter's share of designed carries at the 10 or closer (nan = no adjustment)
  gl_car (14,)       optional: carry multipliers per slot there (QB1 unused); gl_tgt (14,): target multipliers per
                     slot at the 20 or closer (stage3/goal_line.py)
  run_k              optional float (default 1): scale on the run matchup feature in the run-yards team term
  pm_k, pm_shift     optional: pass/run mix ([pass_mix]): scale on the proe term in the pass-call logit; (n, 2) per-sim
                     per-team logit shift on every pass call (stage3/pass_mix.py)
  qb_yds (2,)        optional: yards added to [scramble, designed QB run / sneak] draws ([qb_scramble])
With usage, a kneel-down also counts as a QB rush attempt for -1 yard in the player stats (official stats count
kneels; team designed runs do not change).

a run or pass first draws the ball carrier / target from the shares of the current bucket (renormalized over
the team's slots), so the touch shares are never capped or distorted by the on-field layer. Personnel is then
drawn from the v1 model restricted to groupings with at least one player of his position, and the on-field set
always includes him; the other on-field players are drawn with the v1 Plackett-Luce keys using the on-field
weights refit on snap slots (config/pbp_stage3_onfield.toml) times ``onm``. The run type is drawn from the v1
model restricted to the carrier's kind (QB: designed run or sneak; RB/FB: rb; WR/TE: wr_te). Everything after
the carrier / target is v1 (yards, fumbles, air yards, ...).
"""
from __future__ import annotations

import copy
import tomllib

import numpy as np

from nflsim.pbp_engine import engine as E
from nflsim.pbp_engine.data import PERSONNEL, PERSONNEL_NAMES, ROOT
from nflsim.pbp_engine.features import N_US, onehot

ONFIELD_CFG = ROOT / "config" / "pbp_stage3_onfield.toml"
from . import walkforward as _WF
if _WF.SEASON:
    ONFIELD_CFG = _WF.onfield_cfg()
_ONF = None
NS = len(E.SLOTS)
POS_OF_SLOT = np.array(["QB", "QB", "RB", "RB", "RB", "RB", "WR", "WR", "WR", "WR", "WR", "TE", "TE", "TE"])
PCOL = {"RB": 0, "TE": 1, "WR": 2}   # PERSONNEL counts are (RB incl. FB, TE, WR)
assert len(POS_OF_SLOT) == NS and [E.SLOTS[k] for k in E.POS_SLOTS["RB"]] == ["RB1", "RB2", "RB3", "FB"]


def onfield_table() -> dict:
    global _ONF
    if _ONF is None:
        c = tomllib.load(open(ONFIELD_CFG, "rb"))["on_field"]["odds_weights"]
        _ONF = {pos: {n: np.asarray(w) for n, w in t.items()} for pos, t in c.items()}
    return _ONF


def bucket(qtr, hsecs, gsecs, sd, down, togo, yl, cut) -> np.ndarray:
    """Situation bucket (0 normal, 1 obvious passing, 2 short yardage / goal line, 3 red zone); same rules as
    stage3/usage.bucket_of (sd = offense score minus defense score)."""
    short_goal = ((down >= 3) & (togo <= 2)) | (yl <= 5)
    red = (yl <= 20) & ~short_goal
    passing = (((down >= 3) & (togo >= 3)) | ((down == 2) & (togo >= cut["long"]))
               | (np.isin(qtr, [2, 4]) & (hsecs <= cut["two_min"])) | ((qtr == 4) & (gsecs <= cut["late_s"]) & (sd <= -cut["late_d"])))
    return np.where(short_goal, 2, np.where(red, 3, np.where(passing, 1, 0)))


GL_YL, RZ_YL = 10, 20      # goal-line carries / red-zone targets (stage3/goal_line.py)


class _ShiftQ:
    """A quantile table whose draws are shifted by a per-first-key amount (the slot group for YAC)."""

    def __init__(self, base, shift):
        self.base, self.shift = base, np.asarray(shift, float)

    def draw(self, u, *keys, shift=0.0, stretch=1.0, integer=True):
        return self.base.draw(u, *keys, shift=shift + self.shift[np.asarray(keys[0], int)], stretch=stretch,
                              integer=integer)

    def __getattr__(self, k):
        return getattr(self.base, k)


class _LongQ:
    """v2.2 long-play fix (2026-12-05): a quantile table whose draws depend on the distance to the goal of the
    current plays (game._lp_yl, set just before the draw). kind "air": + shift (yards) for throws 1-20 / 21-40 /
    41-60 yards out (air20 / air40 / air60; the engine's later cap at the goal + 9 still applies); kind "run":
    draws above run_t compressed to run_t + (v - run_t) x run_c for runs 21-40 yards out."""

    def __init__(self, base, game, kind, prm):
        self.base, self.g, self.kind, self.prm = base, game, kind, prm

    def draw(self, u, *keys, shift=0.0, stretch=1.0, integer=True):
        v = self.base.draw(u, *keys, shift=shift, stretch=stretch, integer=False)
        yl = getattr(self.g, "_lp_yl", None)
        if yl is not None and len(yl) == len(v):
            b20, b40, b60 = yl <= 20, (yl > 20) & (yl <= 40), (yl > 40) & (yl <= 60)
            if self.kind == "air":
                v = v + np.where(b20, self.prm.get("air20", 0.0), np.where(
                    b40, self.prm.get("air40", 0.0), np.where(b60, self.prm.get("air60", 0.0), 0.0)))
                # end-zone throws from 21-40 yards out: completion logit term ezc40 (read by _TT, "throw")
                self.g._lp_ez = b40 & (np.rint(v) >= yl)
            else:
                t, c = self.prm.get("run_t", 10.0), self.prm.get("run_c", 1.0)
                v = np.where(b40 & (v > t), t + (v - t) * c, v)
        return np.rint(v) if integer else v

    def __getattr__(self, k):
        return getattr(self.base, k)


class _TT:
    """Team terms wrapper: adds the per-sim scramble shift to the dropback logits (column 2 = scramble)."""

    def __init__(self, base, game):
        self.base, self.g = base, game

    def logit_add(self, name, F, n_classes):
        z = self._logit_add(name, F, n_classes)
        g = self.g
        cr = getattr(g, "cr", None)
        if cr and name == "throw" and getattr(g, "_thr_i", None) is not None and len(g._thr_i) == len(F):
            # v2.2 catch-rate fix: team / QB completion term scaled by the target's slot group, + intercept
            sg = E.SLOT_GROUP[g.touch[g._thr_i]]
            grp = np.where(sg <= 2, 0, np.where(sg <= 4, 1, 2))          # WR / TE / RB
            z = np.array(z, float, copy=True)
            if cr.get("k"):
                kk = np.array([cr["k"]["WR"], cr["k"]["TE"], cr["k"]["RB"]])[grp]
                z *= kk[:, None]
            if cr.get("b"):
                z[:, 0] += np.array([cr["b"]["WR"], cr["b"]["TE"], cr["b"]["RB"]])[grp]
        cu = getattr(g, "cu", None)
        if cu and name == "fourth_down" and cu.get("go_t9"):
            # v2.2 catch-up: offenses down 9-16 in Q4 with more than 5:00 left go for it more (real 0.47 vs 0.35)
            i = getattr(g, "_f4_i", None)
            if i is not None and len(i) == len(F):
                sd = g.sd(i)
                m = (g.qtr[i] == 4) & (g.clock[i] > 300) & (sd <= -9) & (sd >= -16)
                if m.any():
                    z = np.array(z, float, copy=True)
                    z[:, 0] += cu["go_t9"] * m
            else:
                g.cu_miss = getattr(g, "cu_miss", 0) + 1
        if cu and name == "throw" and cu.get("tr_cmp") and getattr(g, "_thr_i", None) is not None and len(g._thr_i) == len(F):
            # v2.2 catch-up: offenses down 9+ in Q4 complete more (soft coverage); fit to yards / plays per drive
            i = g._thr_i
            m = (g.qtr[i] == 4) & (g.sd(i) <= -9)
            if m.any():
                z = np.array(z, float, copy=True)
                z[:, 0] += cu["tr_cmp"] * m
        f4p = getattr(g, "f4p", None)
        if f4p is not None and name == "fourth_down":
            # v2.2 4th-down patch table (config [fourth_down_patch]): go / FG logit shifts by cell
            i = getattr(g, "_f4_i", None)
            if i is not None and len(i) == len(F):
                c = f4_index(g.yl[i], g.togo[i], g.qtr[i], g.clock[i], g.sd(i))
                z = np.array(z, float, copy=True)
                z[:, 0] += f4p[0][c]
                z[:, 2] += f4p[1][c]
            else:
                g.f4_miss = getattr(g, "f4_miss", 0) + 1
        if cu and name == "call_pass" and cu.get("lead_run") and g._cur_i is not None and len(g._cur_i) == len(F):
            # v2.2 catch-up residual: offenses up 9+ in the last 5:00 call fewer passes
            i = g._cur_i
            m = (g.qtr[i] == 4) & (g.clock[i] <= 300) & (g.sd(i) >= 9)
            if m.any():
                z = np.array(z, float, copy=True)
                z[:, 1] -= cu["lead_run"] * m
        return z

    def _logit_add(self, name, F, n_classes):
        g = self.g
        if name == "call_pass" and (g.pm_k != 1.0 or g.U_pm is not None):
            # pass/run mix (stage3/pass_mix.py): proe term x k, per-sim per-team logit shift on the pass call
            F = np.array(F, float, copy=True)
            F[:, 0] *= g.pm_k
            z = np.array(self.base.logit_add(name, F, n_classes), float, copy=True)
            if g.U_pm is not None and g._cur_i is not None and len(g._cur_i) == len(F):
                i = g._cur_i
                z[:, 1] += g.U_pm[i, g.pos[i].astype(int)]
            return z
        z = self.base.logit_add(name, F, n_classes)
        if name == "throw" and getattr(g, "lp", None) and g.lp.get("ezc40") and getattr(g, "_lp_ez", None) is not None                 and len(g._lp_ez) == len(F):
            z = np.array(z, float, copy=True)          # v2.2: completion (column 0) on end-zone throws 21-40 out
            z[:, 0] += g.lp["ezc40"] * g._lp_ez
        if name == "dropback" and getattr(self.g, "U_scr", None) is not None and self.g._cur_i is not None                 and len(self.g._cur_i) == len(F):
            i = self.g._cur_i
            p = self.g.pos[i].astype(int)
            sh = np.where(self.g.qb_out[i, p], 0.0, self.g.U_scr[i, p])
            z = np.array(z, float, copy=True)
            z[:, 2] += sh
        ta = getattr(g, "ta", None)
        if name == "dropback" and ta:
            # v2.3 step 2 (docs/v23_catch_rate_plan.md, variant C2): logit shift on the throwaway class (column 3)
            z = np.array(z, float, copy=True)
            z[:, 3] += ta
        return z

    def apply(self, name, u, F):
        k = self.g.run_k
        if name == "run_yards" and k != 1.0:
            F = np.array(F, float, copy=True)
            F[:, 0] *= k                       # run matchup (offense run + opponent run defense), shrunk
        return self.base.apply(name, u, F)

    def __getattr__(self, k):
        return getattr(self.base, k)


def f4_index(yl, togo, qtr, clock, sd):
    """Cell index of remeasure.f4_cell, vectorised: ((zone x 2 + to go) x 5 + score) x 4 + time."""
    z = np.where(yl <= 20, 0, np.where(yl <= 40, 1, np.where(yl <= 60, 2, 3)))
    t = (togo > 2).astype(int)
    b = np.where(sd <= -9, 0, np.where(sd < 0, 1, np.where(sd == 0, 2, np.where(sd <= 8, 3, 4))))
    ph = np.where(qtr <= 2, 0, np.where(qtr == 3, 1, np.where((qtr == 4) & (clock > 300), 2, 3)))
    return ((z * 2 + t) * 5 + b) * 4 + ph


class _RecR(np.ndarray):
    """Ratings array that records the play rows of the 4th-down model's read (engine.Game reads column 6 only
    there: F4 = R[i[f4], p[f4], 6]); v2.2 catch-up go term needs those rows."""

    def __getitem__(self, key):
        out = np.ndarray.__getitem__(self.view(np.ndarray), key)
        if isinstance(key, tuple) and len(key) == 3 and isinstance(key[2], (int, np.integer)) and key[2] == 6:
            g = getattr(self, "_g", None)
            if g is not None:
                g._f4_i = np.asarray(key[0])
        return out


class Game3(E.Game):
    def __init__(self, *a, usage=None, **k):
        super().__init__(*a, **k)
        self.usage = usage
        if usage is not None:
            n = self.n
            self.U_car = np.ascontiguousarray(np.broadcast_to(usage["car"], (n, 2, 4, NS)))
            self.U_tgt = np.ascontiguousarray(np.broadcast_to(usage["tgt"], (n, 2, 4, NS)))
            self.U_onm = np.ascontiguousarray(np.broadcast_to(usage["onm"], (n, 2, NS)))
            self.cut = usage["cut"]
            self.onf = onfield_table()
            self.touch = np.zeros(n, np.int16)   # the carrier / target drawn for the current play
            self._cur_i = None
            self.run_k = float(usage.get("run_k", 1.0))
            self.pm_k = float(usage.get("pm_k", 1.0))            # pass/run mix: proe scale and per-game shifts
            self.U_pm = None
            if usage.get("pm_shift") is not None:
                self.U_pm = np.ascontiguousarray(np.broadcast_to(usage["pm_shift"], (n, 2)), dtype=float)
            self.exit = None          # availability: team plays after which each slot player is out (0 = inactive)
            if usage.get("exit") is not None:
                self.exit = np.ascontiguousarray(np.broadcast_to(usage["exit"], (n, 2, NS)), dtype=float)
            # replacement (2026-12-05): (NS, NS) map; an out player's touch share x repl[k, d] and on-field weight
            # x repl[k, d] go to depth slot d (next man up), the rest to everyone in proportion
            self.repl = None
            if usage.get("repl") is not None:
                self.repl = np.asarray(usage["repl"], float)
            self.gl_q = None
            if usage.get("gl_q") is not None:
                self.gl_q = np.ascontiguousarray(np.broadcast_to(usage["gl_q"], (n, 2)), dtype=float)
                self.gl_car, self.gl_tgt = np.asarray(usage["gl_car"], float), np.asarray(usage["gl_tgt"], float)
            self.cu = usage.get("cu")          # v2.2 catch-up (dict: s_per, lead_run) or None
            self.f4p = usage.get("f4p")        # v2.2 4th-down patch (2, 160) or None
            self.cr = usage.get("cr")          # v2.2 catch-rate fix (dict k / b by slot group) or None
            self.target_fix = bool(usage.get("tf"))   # v2.3 step 1: reverse targets on nullified throws (off by default)
            self.ta = usage.get("ta")          # v2.3 step 2: dropback throwaway logit shift (off by default)
            if ((self.cu and self.cu.get("go_t9")) or self.f4p is not None) and self.R is not None:
                rr = np.asarray(self.R).view(_RecR)
                rr._g = self
                self.R = rr
            self.lp = usage.get("lp")          # v2.2 long-play fix (dict: air40, air60, run_t, run_c) or None
            pm = self.pm_k != 1.0 or self.U_pm is not None
            if usage.get("yac_shift") is not None or usage.get("scr") is not None or usage.get("qb_yds") is not None                     or self.run_k != 1.0 or pm:
                self.P = copy.copy(self.P)
            if usage.get("qb_yds") is not None:
                self.P.q = dict(self.P.q)
                sy, dy = usage["qb_yds"]
                self.P.q["scramble"] = _ShiftQ(self.P.q["scramble"], np.full(8, sy))
                self.P.q["run"] = _ShiftQ(self.P.q["run"], np.array([0.0, dy, dy, 0.0]))
            if usage.get("yac_shift") is not None:
                self.P.q = dict(self.P.q)
                self.P.q["yac"] = _ShiftQ(self.P.q["yac"], usage["yac_shift"])
            if usage.get("scr") is not None:
                self.U_scr = np.ascontiguousarray(np.broadcast_to(usage["scr"], (n, 2)), dtype=float)
            if usage.get("scr") is not None or self.run_k != 1.0 or pm or (self.lp and self.lp.get("ezc40")) or self.cu or usage.get("f4p") is not None or usage.get("cr") or usage.get("ta"):
                if not isinstance(self.P.tt, _TT):
                    self.P = copy.copy(self.P)
                    self.P.tt = _TT(self.P.tt, self)
            if self.lp:
                self.P = copy.copy(self.P)
                self.P.q = dict(self.P.q)
                self.P.q["air"] = _LongQ(self.P.q["air"], self, "air", self.lp)
                self.P.q["run"] = _LongQ(self.P.q["run"], self, "run", self.lp)

    def kneel_check(self, i):
        kneel = super().kneel_check(i)
        cu = getattr(self, "cu", None)
        if self.usage is None or not cu or not cu.get("s_per"):
            return kneel
        # v2.2 catch-up: kneel when the trailing team could not get the scores it needs in the time left after the
        # kneels (v1's victory rule is the one-score case)
        p = self.pos[i]
        sd = self.sd(i)
        downs_left = 5 - self.down[i]
        t_def = self.to[i, 1 - p]
        burn = downs_left * E.RULES["kneel_play_secs"] + np.maximum(0, downs_left - 1 - t_def) * E.RULES["kneel_runoff_secs"]
        need = np.ceil(np.maximum(sd, 0) / 8.0)
        ext = (self.qtr[i] >= 4) & (sd >= 9) & (self.clock[i] - burn <= (need - 1) * cu["s_per"]) & (self.yl[i] < 99)
        return kneel | ext

    def play_kneel(self, i):
        if self.usage is not None:
            p = self.pos[i]
            qb = self.qb_slot(i)
            self.padd(i, p, qb, "rush_att")
            self.padd(i, p, qb, "rush_yds", -1)
        return super().play_kneel(i)

    def team_F(self, i, kind):
        if self.usage is not None:
            self._cur_i = i
        return super().team_F(i, kind)

    def bucket(self, i):
        return bucket(self.qtr[i], self.hsecs(i), self.gsecs(i), self.sd(i), self.down[i], self.togo[i], self.yl[i],
                      self.cut)

    # ---- personnel: draw the touch first, then personnel and on-field players that include him
    def personnel(self, i, X, is_pass):
        if self.usage is None:
            return super().personnel(i, X, is_pass)
        P = self.P
        p = self.pos[i].astype(int)
        n = len(i)
        b = self.bucket(i)
        passing = np.asarray(is_pass) > 0
        W = np.where(passing[:, None], self.U_tgt[i, p, b], self.U_car[i, p, b]).copy()
        qo = self.qb_out[i, p]                           # starter out: QB2 runs with his share
        W[qo, E.QB2] = W[qo, E.QB1]
        W[qo, E.QB1] = 0.0
        off = None
        if self.exit is not None:
            off = self.T[i, p, E.TS["plays"]][:, None] >= self.exit[i, p]
            if self.repl is not None:
                n0 = W[:, 2:].sum(1)
                W = W + (W * off) @ self.repl
                W[off] = 0.0
                n1 = W[:, 2:].sum(1)        # QB shares held fixed: the non-QB players fill the out player's part
                W[:, 2:] *= np.where(n1 > 0, n0 / np.maximum(n1, 1e-12), 1.0)[:, None]
            W[off] = 0.0
        if passing.any():
            W[passing, :2] = 0.0
        if self.gl_q is not None:
            yl = self.yl[i]
            g = ~passing & (yl <= GL_YL)
            if g.any():
                Wg = W[g] * self.gl_car
                q = self.gl_q[i[g], p[g]]
                adj = ~qo[g] & np.isfinite(q)
                rest = Wg[:, 2:].sum(1)
                ok = adj & (rest > 0)
                Wg[ok, 2:] *= ((1 - q[ok]) / rest[ok])[:, None]
                Wg[ok, 0] = q[ok]
                Wg[ok, 1] = 0.0
                keep = ~ok & ~qo[g]                       # starter in without a share: plain QB1 weight
                Wg[keep, 0] = W[g][keep, 0]
                W[g] = Wg
            r = passing & (yl <= RZ_YL)
            if r.any():
                W[r] *= self.gl_tgt
        none = W.sum(1) <= 0
        if off is not None and none.any():       # everyone with a share is out: the first available player
            for pos, m in (("WR", none & passing), ("RB", none & ~passing)):
                for r in np.flatnonzero(m):
                    av = [k for k in E.POS_SLOTS[pos] if not off[r, k]]
                    W[r, av[0] if av else E.POS_SLOTS[pos][0]] = 1.0
        else:
            W[none & passing, E.POS_SLOTS["WR"][0]] = 1.0
            W[none & ~passing, E.POS_SLOTS["RB"][0]] = 1.0
        ut = self.u(i)
        t = E._choose(W, ut)
        self.touch[i] = t
        self.trace_on and self.tr(i, "touch", W / W.sum(1, keepdims=True), ut, np.array(E.SLOTS)[t])
        us = self.usit(i)
        Pm = E._softmax(np.column_stack([X, is_pass, onehot(us, N_US)[:, 1:]]) @ P.coef["personnel"].T)
        counts_all = np.asarray(PERSONNEL)                  # (groups, 3)
        tpos = POS_OF_SLOT[t]
        need_col = np.array([PCOL.get(x, -1) for x in tpos])
        ok = np.ones_like(Pm, bool)
        has = need_col >= 0
        ok[has] = counts_all[:, need_col[has]].T >= 1
        Pm = np.where(ok, Pm, 0.0)
        Pm = Pm / Pm.sum(1, keepdims=True)
        u = self.u(i)
        g = E._choose(Pm, u)
        self.trace_on and self.tr(i, "personnel", Pm, u, np.array(PERSONNEL_NAMES)[g])
        on = np.zeros((n, NS), bool)
        counts = counts_all[g]
        U = self.u(i, 12)
        G = -np.log(-np.log(U))
        onm = self.U_onm[i, p]
        if off is not None:
            if self.repl is not None:
                onm = onm + (onm * off) @ self.repl
            onm = np.where(off, 0.0, onm)
        col = 0
        for pi, pos in enumerate(["RB", "TE", "WR"]):
            sl = E.POS_SLOTS[pos]
            need = counts[:, pi]
            gg = G[:, col:col + len(sl)]
            col += len(sl)
            for nv in np.unique(need):
                m = need == nv
                if nv <= 0:
                    continue
                if nv >= len(sl):
                    on[np.ix_(np.where(m)[0], sl)] = True
                    continue
                w = self.onf[pos].get(str(int(nv)), self.onf[pos]["1"])[us[m]] * onm[m][:, sl]
                with np.errstate(divide="ignore"):
                    keys = np.log(w) + gg[m]
                forced = (t[m][:, None] == np.asarray(sl)[None, :])
                keys = np.where(forced, np.inf, keys)
                top = np.argsort(-keys, axis=1)[:, :nv]
                rows = np.where(m)[0]
                on[rows[:, None], np.asarray(sl)[top]] = True
        self.rec_usage(i, 0, (on.astype(np.int64) << np.arange(NS)).sum(1))
        return g, on

    # ---- run: the carrier drawn in personnel(); run type restricted to his kind
    def play_run(self, i):
        if self.usage is None:
            return super().play_run(i)
        P = self.P
        p = self.pos[i]
        X = self.situ(i)
        g, on = self.personnel(i, X, np.zeros(len(i)))
        car = self.touch[i].astype(np.int64)
        u = self.u(i, 6)
        Prt = E._softmax(np.column_stack([X, onehot(g, 7)]) @ P.coef["run_type"].T)
        kind = np.where(car <= E.QB2, 1, np.where(POS_OF_SLOT[car] == "RB", 0, 3))
        allow = np.zeros_like(Prt, bool)
        allow[kind == 0, 0] = True
        allow[kind == 3, 3] = True
        allow[kind == 1, 1] = True
        allow[kind == 1, 2] = True
        Prt = np.where(allow, Prt, 0.0)
        Prt = Prt / Prt.sum(1, keepdims=True)
        rt = E._choose(Prt, u[:, 0])
        self.trace_on and self.tr(i, "run_type", Prt, u[:, 0], np.array(E.RUN_TYPES)[rt])
        yl = self.yl[i].astype(int)
        self.rec_usage(i, 1, car)
        zone = E.zone7(yl)
        short = (self.togo[i] <= 2).astype(int)
        u_run = P.tt.apply("run_yards", u[:, 2], self.team_F(i, "run")) if self.has_r else u[:, 2]
        self._lp_yl = yl
        gain = P.q["run"].draw(u_run, rt, zone, short).astype(int)
        self._lp_yl = None
        self.trace_on and self.tr(i, "run_yards", None, u[:, 2], gain, extra=[f"table run[{E.RUN_TYPES[a]},z{b},s{c}]" for a, b, c in zip(rt, zone, short)])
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
        qr = car <= E.QB2
        self.note_qb_play(i[qr], np.ones(qr.sum(), int))
        self.tadd(i[fum], p[fum], "fumbles")
        self.resolve(i, gain, kind="run", carrier=car, fumble_lost=lost, fam=0, u_extra=u[:, 5],
                     desc_fn=lambda k: f"{E.SLOTS[car[k]]} {E.RUN_TYPES[rt[k]].replace('_', ' ')} run for {gain[k]}")

    # ---- pass: the target drawn in personnel(); v1 throw() then picks exactly him
    def throw(self, i, X, on, pt, pres, blitz, man, sh, qb, u, Fp=None):
        if self.usage is not None:
            on = np.zeros_like(on)
            on[np.arange(len(i)), self.touch[i]] = True
        self._lp_yl = self.yl[i].astype(int)
        self._lp_ez = None
        self._thr_i = i
        try:
            return super().throw(i, X, on, pt, pres, blitz, man, sh, qb, u, Fp)
        finally:
            self._lp_yl = self._lp_ez = self._thr_i = None


def simulate(n: int = 10000, seed: int = 0, params=None, seeds=None, playoff=False, log_sample: int = 20,
             trace: bool = False, record_snaps: bool = False, record_usage: bool = False, ratings=None, usage=None):
    """engine.simulate with the usage hook (``usage=None``: identical to v1)."""
    P = params or E.Params()
    g = Game3(P, n if seeds is None else len(seeds), seed=seed, seeds=seeds, playoff=playoff,
              log_sample=log_sample, trace=trace, ratings=ratings, usage=usage)
    if record_snaps:
        g.snap_rec = []
    if record_usage:
        g.usage_rec = []
    return g.run()
