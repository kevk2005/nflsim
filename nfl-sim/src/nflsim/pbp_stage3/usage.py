"""Stage 3 item 1: touch-based player usage from recorded play-by-play: python -m nflsim.pbp_stage3.usage [--cutoffs] [--tune]

Touches: carries (designed runs: run plays that aren't scrambles or kneels) and targets (pass plays with a
target, sacks excluded); two-point tries and aborted snaps left out. Regular-season plays 2016-24.

Situation buckets (priority order, user spec 2026-12-04):
  2 short yardage / goal line: 3rd/4th-and-2-or-less, or inside the 5
  3 red zone: inside the 20, outside the 5
  1 obvious passing: 3rd/4th-and-3+, 2nd-and-long (to go >= LONG), two-minute (<= TWO_MIN s left in either half),
    trailing late (4th quarter, <= LATE_S s left, down by >= LATE_D)
  0 normal: everything else (1st down, 2nd-and-short/medium)
LONG, TWO_MIN, LATE_S and LATE_D are fit on 2019-22 where real usage shifts most: the gain in log-likelihood of
which depth slot (snap-based slots) gets each touch when slot shares are taken per bucket.

Walk-forward shares (per player and team-game, from the player's earlier active games: snap-count row exists;
games he missed are left out, active games without a touch count): see ``Shares``.
"""
from __future__ import annotations

import argparse
import datetime as dt
import itertools
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.fit import SLOTS, slot_of, slot_ranks

from .backtest import S3_CFG
from . import slots as SL

# every season with play-by-play on disk (walk-forward by season, so adding the live seasons leaves the 2019-24
# backtest values unchanged; forward v2 needs 2025-26 history)
HIST_SEASONS = sorted(int(p.stem) for p in (D.RAW / "pbp").glob("20*.parquet") if int(p.stem) >= 2016)
LAST = HIST_SEASONS[-1] + 1        # tables keyed by season run through the season after the last on disk
# game-time player set (eval rows, sim-to-player slots): the snap-slot table built from the roles with players
# ruled out on the final injury report removed (default), or the Tuesday-information table (stage3/tuesday.py).
# Fitted tables (slot classes of past touches, slot snap means) always use SL.OUT.
ROLES = [SL.OUT]
from . import walkforward as _WF
FIT = _WF.fit((2019, 2020, 2021, 2022))
BUCKETS = ["normal", "passing", "short_goal", "red_zone"]
CLS = ["QB1", "QB2", "RB1", "RB2", "RB3+FB", "WR1", "WR2", "WR3", "WR4+", "TE1", "TE2+", "other"]
_CLS_OF = {"QB1": 0, "QB2": 1, "RB1": 2, "RB2": 3, "RB3": 4, "FB": 4, "WR1": 5, "WR2": 6, "WR3": 7, "WR4": 8,
           "WR5": 8, "TE1": 9, "TE2": 10, "TE3": 10}


def touches(seasons=HIST_SEASONS) -> pl.DataFrame:
    """One row per carry / target: game, team, player, kind (0 carry, 1 target), situation columns."""
    cols = ["game_id", "posteam", "season_type", "yardline_100", "half_seconds_remaining", "game_seconds_remaining",
            "qtr", "down", "ydstogo", "play_type", "qb_kneel", "qb_scramble", "score_differential", "sack",
            "two_point_attempt", "receiver_player_id", "rusher_player_id", "aborted_play"]
    d = pl.concat([D.load_pbp(dt.date(s + 1, 3, 1), seasons=[s]).select(cols) for s in seasons], how="diagonal_relaxed")
    d = d.filter(pl.col("down").is_not_null() & (pl.col("two_point_attempt").fill_null(0) == 0)
                 & (pl.col("aborted_play").fill_null(0) == 0))
    car = d.filter((pl.col("play_type") == "run") & (pl.col("qb_scramble").fill_null(0) == 0)
                   & (pl.col("qb_kneel").fill_null(0) == 0) & pl.col("rusher_player_id").is_not_null()).with_columns(
        player_id=pl.col("rusher_player_id"), kind=pl.lit(0))
    tgt = d.filter((pl.col("play_type") == "pass") & (pl.col("sack").fill_null(0) == 0)
                   & pl.col("receiver_player_id").is_not_null()).with_columns(player_id=pl.col("receiver_player_id"),
                                                                              kind=pl.lit(1))
    keep = ["game_id", "posteam", "player_id", "kind", "yardline_100", "half_seconds_remaining", "game_seconds_remaining",
            "qtr", "down", "ydstogo", "score_differential"]
    return pl.concat([car.select(keep), tgt.select(keep)]).rename({"posteam": "team"}).with_columns(
        pl.col("kind").cast(pl.Int8), season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32))


def bucket_of(t: pl.DataFrame, cut: dict) -> np.ndarray:
    dn, tg, yl = t["down"].to_numpy(), t["ydstogo"].to_numpy(), t["yardline_100"].to_numpy()
    q, hs, gs, sd = (t[c].to_numpy() for c in ("qtr", "half_seconds_remaining", "game_seconds_remaining",
                                               "score_differential"))
    short_goal = ((dn >= 3) & (tg <= 2)) | (yl <= 5)
    red = (yl <= 20) & ~short_goal
    passing = (((dn >= 3) & (tg >= 3)) | ((dn == 2) & (tg >= cut["long"])) | (np.isin(q, [2, 4]) & (hs <= cut["two_min"]))
               | ((q == 4) & (gs <= cut["late_s"]) & (sd <= -cut["late_d"])))
    return np.where(short_goal, 2, np.where(red, 3, np.where(passing, 1, 0)))


def slot_class(t: pl.DataFrame) -> np.ndarray:
    """Snap-based depth slot class of each touch's player (QB1 = the team's actual starter)."""
    roles = pl.read_parquet(SL.OUT).filter(pl.col("game_id").is_in(t["game_id"].unique().to_list()))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    from nflsim.pbp_engine import team_ratings as TR
    tg = TR.add_qb_flags(TR.load_team_games())
    st = {(g, s): 0 for g, s in zip(tg["game_id"], tg["starter"]) if s is not None}
    out = np.full(t.height, len(CLS) - 1)
    for k, (g, p) in enumerate(zip(t["game_id"], t["player_id"])):
        if (g, p) in st:
            out[k] = 0
            continue
        s = rk.get((g, p), -1)
        if s >= 0:
            c = _CLS_OF.get(SLOTS[s])
            out[k] = 1 if SLOTS[s] == "QB1" else (c if c is not None else len(CLS) - 1)
    return out


def bucket_loglik(b: np.ndarray, kind: np.ndarray, cls: np.ndarray, nb: int = 4) -> float:
    ll = 0.0
    for k in (0, 1):
        for j in range(nb):
            m = (kind == k) & (b == j)
            c = np.bincount(cls[m], minlength=len(CLS)).astype(float)
            n = c.sum()
            if n:
                c = c[c > 0]
                ll += float((c * np.log(c / n)).sum())
    return ll


CUT_GRID = {"long": [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 20], "two_min": [60, 120, 180, 240, 300, 360],
            "late_s": [300, 480, 600, 720, 900, 1200, 1500, 1800], "late_d": [1, 4, 7, 9, 12, 15, 17, 19, 22, 25]}


def fit_cutoffs(log=print) -> dict:
    t = touches([s for s in HIST_SEASONS if s in FIT])
    _WF.record("usage_buckets", t["season"].to_numpy())   # data coverage (split only)
    cls = slot_class(t)
    kind = t["kind"].to_numpy()
    base = bucket_loglik(np.zeros(t.height, int), kind, cls, 1)
    cut = {"long": 8, "two_min": 120, "late_s": 600, "late_d": 7}
    prof = {}
    for _ in range(3):
        for k, grid in CUT_GRID.items():
            res = {}
            for v in grid:
                c = dict(cut, **{k: v})
                res[v] = bucket_loglik(bucket_of(t, c), kind, cls)
            cut[k] = max(res, key=res.get)
            prof[k] = {v: round(x - base, 1) for v, x in res.items()}
    b = bucket_of(t, cut)
    share = {BUCKETS[j]: round(float((b == j).mean()), 4) for j in range(4)}
    log(f"cutoffs {cut}; log-likelihood gain over one bucket {bucket_loglik(b, kind, cls) - base:.1f}; touches {t.height}")
    return {"cut": cut, "profile": prof, "share": share, "gain": bucket_loglik(b, kind, cls) - base, "n": t.height}


def write_cutoffs(f: dict):
    raw = S3_CFG.read_text()
    if "\n[usage_buckets]" in raw:
        pre, post = raw.split("\n[usage_buckets]", 1)
        nxt = post.find("\n[")
        raw = pre.rstrip("\n") + "\n" + (post[nxt:] if nxt >= 0 else "")
    c = f["cut"]
    raw = raw.rstrip("\n") + (
        "\n\n[usage_buckets]\n# Touch situation buckets (stage3/usage.py), user spec 2026-12-04; cutoffs fit on 2019-22 where the\n"
        "# depth-slot mix of carries / targets shifts most (log-likelihood gain, coordinate search over CUT_GRID).\n"
        f"fit_date = \"{dt.date.today().isoformat()}\"\nfit_seasons = {list(FIT)}\n"
        f"buckets = {BUCKETS}\n".replace("'", '"') +
        f"long = {c['long']}        # 2nd-and-long: to go >= this\n"
        f"two_min = {c['two_min']}    # seconds left in either half\n"
        f"late_s = {c['late_s']}     # trailing late: 4th quarter, seconds left in the game <= this\n"
        f"late_d = {c['late_d']}       # and down by at least this many points\n"
        f"loglik_gain = {f['gain']:.1f}\n")
    tomllib.loads(raw)
    S3_CFG.write_text(raw)


def cutoffs() -> dict:
    q = tomllib.loads(S3_CFG.read_text())["usage_buckets"]
    return {k: q[k] for k in ("long", "two_min", "late_s", "late_d")}


# --------------------------------------------------------------------------- walk-forward shares
KINDS = ["carry", "target"]
POS_OF_CLS = {0: "QB", 1: "QB", 2: "RB", 3: "RB", 4: "RB", 5: "WR", 6: "WR", 7: "WR", 8: "WR", 9: "TE", 10: "TE"}
H_GRID = [2, 4, 8, 16, None]
C_GRID = [0.0, 0.25, 0.5, 1.0]
K_GRID = [2.5, 5, 10, 20, 40, 80, 160]
K2_GRID = [2.5, 5, 10, 20, 40, 80, 160, 1e9]
CANDIDATES = [   # name, bucketed, prior ("slot" = slot average, "snap" = position touch rate per snap share x snap_est)
    ("plain, slot prior", False, "slot"), ("plain, snap prior", False, "snap"),
    ("bucketed, slot prior", True, "slot"), ("bucketed, snap prior", True, "snap")]


class Data:
    """Touch counts per active player-game and the evaluation rows (each team-game's candidate players)."""

    def __init__(self, cut: dict, log=print):
        t = touches()
        t = t.with_columns(b=pl.Series(bucket_of(t, cut)))
        self.t = t
        x = t.group_by("game_id", "team", "player_id", "kind", "b").len("x")
        n = t.group_by("game_id", "team", "kind", "b").len("n")
        # active player-games = snap rows of every season on disk (input-bug fix 2026-12-07, user: the 2026-12-04
        # build kept snap rows <= 2024 only, so a 2025-26 player-game counted as active only if he touched the ball;
        # zero-touch active games were missing from the share history). Games <= 2024 are unchanged (to 2e-16).
        sc = SL.snap_rows().select("player_id", "game_id", "team", "gameday", "season", "pct")
        extra = x.select("game_id", "team", "player_id").unique().join(sc.select("game_id", "player_id"),
                                                                     on=["game_id", "player_id"], how="anti")
        gd = SL._gamedays()
        extra = extra.join(gd, on="game_id").with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32))
        extra = extra.with_columns(pct=pl.lit(None, pl.Float64))
        act = pl.concat([sc, extra.select(sc.columns)])           # active player-games (snap row, or a touch)
        reg = set(t["game_id"].unique().to_list())
        act = act.filter(pl.col("game_id").is_in(list(reg)))      # history: regular-season games with pbp
        X = np.zeros((act.height, 2, 4))
        N = np.zeros((act.height, 2, 4))
        idx = {(g, p): i for i, (g, p) in enumerate(zip(act["game_id"], act["player_id"]))}
        tm = {}
        for g, tt, k, b, c in n.iter_rows():
            tm.setdefault((g, tt), np.zeros((2, 4)))[k, b] = c
        for i, (g, tt) in enumerate(zip(act["game_id"], act["team"])):
            N[i] = tm.get((g, tt), 0)
        for g, tt, p, k, b, c in x.iter_rows():
            i = idx.get((g, p))
            if i is not None:
                X[i, k, b] = c
        act = act.with_columns(row=pl.int_range(act.height)).sort(["player_id", "gameday", "game_id"])
        self.X, self.N = X, N
        self.act = act
        self.hist = {}
        for (pid,), g in act.group_by(["player_id"], maintain_order=True):
            self.hist[pid] = (np.array([d.toordinal() for d in g["gameday"]]), g["season"].to_numpy(), g["row"].to_numpy())
        log(f"usage data: {t.height} touches, {act.height} active player-games")

    def eval_rows(self, games: list[str]) -> pl.DataFrame:
        """Candidates per team-game: snap-slot players (RB/FB/WR/TE) and the starting QB (carries only)."""
        from nflsim.pbp_engine import team_ratings as TR
        roles = pl.read_parquet(ROLES[0]).filter(pl.col("game_id").is_in(games))
        rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
        r = roles.with_columns(slot=pl.Series([rk.get((g, p), -1) for g, p in zip(roles["game_id"], roles["player_id"])]))
        r = r.filter((pl.col("slot") >= 2)).with_columns(cls=pl.col("slot").map_elements(
            lambda s: _CLS_OF.get(SLOTS[s], 11), return_dtype=pl.Int64))
        qb = starters(games).select("game_id", "team", pl.col("qb").alias("player_id"),
                                    slot=pl.lit(0), cls=pl.lit(0, pl.Int64), snap_est=pl.lit(None, pl.Float64))
        r = pl.concat([r.select("game_id", "team", "player_id", "slot", "cls", "snap_est"), qb], how="diagonal_relaxed")
        r = r.unique(["game_id", "team", "player_id"], keep="first")
        gd = SL._gamedays()
        return r.join(gd, on="game_id").with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32))

    def sums(self, ev: pl.DataFrame, h, c) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Weighted history sums SX, SN (rows, 2, 4) and the weight total, earlier active games only."""
        SX = np.zeros((ev.height, 2, 4))
        SN = np.zeros((ev.height, 2, 4))
        for i, (p, g, s) in enumerate(zip(ev["player_id"], ev["gameday"], ev["season"])):
            hh = self.hist.get(p)
            if hh is None:
                continue
            d, se, rows = hh
            k = np.searchsorted(d, g.toordinal())
            if k == 0:
                continue
            lo = max(0, k - 48)
            se_, rw = se[lo:k][::-1], rows[lo:k][::-1]
            keep = (s - se_) <= 1
            if not keep.any():
                continue
            se_, rw = se_[keep], rw[keep]
            age = np.arange(len(rw))
            w = (0.5 ** (age / h) if h else np.ones(len(rw))) * np.where(se_ == s, 1.0, c)
            SX[i] = np.tensordot(w, self.X[rw], 1)
            SN[i] = np.tensordot(w, self.N[rw], 1)
        return SX, SN

    def slot_tables(self, cls_t: np.ndarray) -> dict:
        """season -> (slot-class average share (12, 2, 4), position touch share per snap share (pos, 2, 4)), from
        earlier seasons: slot average = touches by the slot class / team touches."""
        t = self.t.with_columns(cls=pl.Series(cls_t))
        out = {}
        by = t.group_by("season", "cls", "kind", "b").len("x")
        tot = t.group_by("season", "kind", "b").len("n")
        ng = t.group_by("season").agg(pl.col("game_id").n_unique() * 2).rename({"game_id": "tg"})
        for s in range(2017, LAST + 1):
            prev = by.filter(pl.col("season") < s).group_by("cls", "kind", "b").agg(pl.col("x").sum())
            pn = tot.filter(pl.col("season") < s).group_by("kind", "b").agg(pl.col("n").sum())
            A = np.zeros((len(CLS), 2, 4))
            nn = {(k, b): v for k, b, v in pn.iter_rows()}
            for cl, k, b, v in prev.iter_rows():
                A[cl, k, b] = v / nn[(k, b)]
            out[s] = A
        return out


def snap_rates(data: Data) -> dict:
    """season -> {position: (2,) touch share per unit of snap share} from earlier seasons (active player-games
    with a snap-count row; touches / (team touches x snap share), pooled)."""
    pos = pl.read_parquet(D.RAW / "players" / "players.parquet").select(pl.col("gsis_id").alias("player_id"), "position")
    a = data.act.join(pos, on="player_id", how="left").filter(pl.col("pct").is_not_null() & pl.col("position").is_not_null())
    rows, se, pp, pct = a["row"].to_numpy(), a["season"].to_numpy(), a["position"].to_numpy(), a["pct"].to_numpy()
    xa, na = data.X[rows].sum(2), data.N[rows].sum(2)
    out = {}
    for s_ in range(2017, LAST + 1):
        m0 = se < s_
        out[s_] = {}
        for P in ("QB", "RB", "FB", "WR", "TE"):
            m = m0 & (pp == P)
            den = (na[m] * pct[m][:, None]).sum(0)
            out[s_][P] = np.where(den > 0, xa[m].sum(0) / np.maximum(den, 1e-9), 0.0)
    return out


def estimate(SX, SN, prior_all, rho, K1, K2, bucketed: bool) -> np.ndarray:
    """Shares (rows, 2, 4): overall share shrunk to the prior (K1 team touches), then each bucket shrunk to the
    overall share x the slot's bucket profile rho (K2)."""
    sa = (SX.sum(2) + K1 * prior_all) / (SN.sum(2) + K1)                # (rows, 2)
    if not bucketed:
        return np.repeat(sa[:, :, None], 4, axis=2)
    return (SX + K2 * sa[:, :, None] * rho) / (SN + K2)


class Prep:
    """Everything the shares need for a set of evaluation rows, apart from the (h, carry) history sums."""

    def __init__(self, data: Data, games: list[str]):
        self.data = data
        ev = data.eval_rows(games).sort(["game_id", "team", "slot"])
        self.ev = ev
        tab = data.slot_tables(slot_class(data.t))
        self.rates = snap_rates(data)
        cls, se = ev["cls"].to_numpy(), ev["season"].to_numpy()
        A = np.stack([tab[x][cls[i]] for i, x in enumerate(se)])                  # (rows, 2, 4) slot avg bucket share
        tot = data.t.group_by("season", "kind", "b").len("n")
        # overall slot share: touches over all buckets / team touches over all buckets (bucket-mix weighted)
        mix = {}
        for s_ in range(2017, LAST + 1):
            m = tot.filter(pl.col("season") < s_).group_by("kind", "b").agg(pl.col("n").sum())
            w = np.zeros((2, 4))
            for k, b, v in m.iter_rows():
                w[k, b] = v
            mix[s_] = w / w.sum(1, keepdims=True)
        W = np.stack([mix[x] for x in se])
        self.slot_all = (A * W).sum(2)                                            # (rows, 2)
        self.rho = A / np.maximum(self.slot_all[:, :, None], 1e-9)
        pos = np.array([POS_OF_CLS.get(c, "WR") for c in cls])
        fb = (ev["slot"] == SLOTS.index("FB")).to_numpy()
        pos[fb] = "FB"
        se_ = ev["snap_est"].to_numpy()
        R = np.stack([self.rates[x][p] for x, p in zip(se, pos)])
        self.snap_all = np.where(np.isfinite(se_)[:, None] & (cls != 0)[:, None], R * np.nan_to_num(se_)[:, None], self.slot_all)
        # actual touches in the evaluated game, per row
        x = data.t.filter(pl.col("game_id").is_in(games)).group_by("game_id", "player_id", "kind", "b").len("x")
        key = {(g, p): i for i, (g, p) in enumerate(zip(ev["game_id"], ev["player_id"]))}
        Y = np.zeros((ev.height, 2, 4))
        for g, p_, k, b, c in x.iter_rows():
            i = key.get((g, p_))
            if i is not None:
                Y[i, k, b] = c
        Y[ev["cls"].to_numpy() == 0, 1, :] = 0          # QBs aren't target candidates
        self.Y = Y
        tgk = (ev["game_id"] + "|" + ev["team"]).to_numpy()
        _, self.grp = np.unique(tgk, return_inverse=True)
        self.ng = self.grp.max() + 1
        self.tg_season = np.zeros(self.ng, int)
        self.tg_season[self.grp] = se
        self._sums = {}

    def sums(self, h, c):
        if (h, c) not in self._sums:
            self._sums[(h, c)] = self.data.sums(self.ev, h, c)
        return self._sums[(h, c)]

    def loss(self, S: np.ndarray, kind: int) -> np.ndarray:
        """Per team-game: -sum touches x log(share / sum of the team's candidate shares), one kind."""
        out = np.zeros(self.ng)
        cand = np.ones(len(S), bool) if kind == 0 else (self.ev["cls"].to_numpy() != 0)
        for b in range(4):
            v = np.where(cand, np.maximum(S[:, kind, b], 1e-6), 0.0)
            den = np.bincount(self.grp, weights=v, minlength=self.ng)
            p = v / np.maximum(den[self.grp], 1e-12)
            y = self.Y[:, kind, b]
            out += np.bincount(self.grp, weights=np.where(y > 0, -y * np.log(np.maximum(p, 1e-12)), 0.0), minlength=self.ng)
        return out


def _shares(prep: Prep, h, c, K1, K2, bucketed, prior):
    SX, SN = prep.sums(h, c)
    pa = prep.slot_all if prior == "slot" else prep.snap_all
    return estimate(SX, SN, pa, prep.rho, K1, K2, bucketed)


def tune(prep: Prep, kind: int, bucketed: bool, prior: str, seasons) -> tuple[dict, float]:
    m = np.isin(prep.tg_season, list(seasons))
    best, bl = None, np.inf
    for h, c in itertools.product(H_GRID, C_GRID):
        for K1 in K_GRID:
            for K2 in (K2_GRID if bucketed else [0.0]):
                l_ = prep.loss(_shares(prep, h, c, K1, K2, bucketed, prior), kind)[m].sum()
                if l_ < bl:
                    best, bl = {"halflife": h, "carry": c, "K1": K1, "K2": K2}, l_
    return best, bl


def select(prep: Prep, log=print) -> dict:
    """Leave one fit season out for every candidate and kind; returns per kind the CV table and settings refit
    on all of 2019-22 for each candidate."""
    _WF.record("usage_shares", prep.tg_season[np.isin(prep.tg_season, list(FIT))])   # data coverage (split only)
    out = {}
    for kind in (0, 1):
        cv, full = {}, {}
        for name, bucketed, prior in CANDIDATES:
            per = np.zeros(prep.ng)
            for hold in FIT:
                tr = [x for x in FIT if x != hold]
                p_, _ = tune(prep, kind, bucketed, prior, tr)
                l_ = prep.loss(_shares(prep, p_["halflife"], p_["carry"], p_["K1"], p_["K2"], bucketed, prior), kind)
                m = prep.tg_season == hold
                per[m] = l_[m]
            cv[name] = per[np.isin(prep.tg_season, list(FIT))]
            full[name], _ = tune(prep, kind, bucketed, prior, FIT)
            log(f"  {KINDS[kind]} / {name}: CV log-loss per team-game {cv[name].mean():.3f}; 2019-22 settings {full[name]}")
        out[KINDS[kind]] = {"cv": cv, "settings": full}
    return out


def write_settings(sel: dict):
    raw = S3_CFG.read_text()
    NL = chr(10)
    if NL + "[usage_shares]" in raw:
        raw = raw.split(NL + "[usage_shares]")[0].rstrip(NL) + NL
    lines = ["", "[usage_shares]",
             "# Walk-forward touch shares (stage3/usage.py): overall share shrunk to the prior with K1 team touches,",
             "# bucket share shrunk to overall x the slot's bucket profile with K2; history weight 0.5^(games back /",
             "# halflife), last season x carry. Settings per kind and candidate fit on 2019-22 (log-loss of who got",
             "# each touch among the team's active players); the prior is chosen by the one-SE rule (leave one season",
             "# out); plain vs bucketed is chosen on props in the sims.",
             f"fit_date = \"{dt.date.today().isoformat()}\"", f"fit_seasons = {list(FIT)}"]
    for kind, v in sel.items():
        for name, st in v["settings"].items():
            key = f"{kind}.{name.replace(', ', '_').replace(' ', '_')}"
            lines.append(f"{key} = {{ halflife = {st['halflife'] or 0}, halflife_none = {str(st['halflife'] is None).lower()}, "
                         f"carry = {st['carry']}, K1 = {st['K1']}, K2 = {min(st['K2'], 1e9):.6g} }}")
        lines.append(f"{kind}.chosen_prior_plain = \"{v['chosen']['plain']}\"")
        lines.append(f"{kind}.chosen_prior_bucketed = \"{v['chosen']['bucketed']}\"")
    raw = raw.rstrip(NL) + NL + NL.join(lines) + NL
    tomllib.loads(raw)
    S3_CFG.write_text(raw)


def one_se(cv: dict, names: list[str]) -> str:
    best = min(names, key=lambda n: cv[n].mean())
    for n in names:                       # simplest first
        d = cv[n] - cv[best]
        if d.mean() <= d.std(ddof=1) / np.sqrt(len(d)):
            return n
    return best


LIVE_FIT = (2019, 2020, 2021, 2022, 2023, 2024)   # live (forward v2.1) refits: fit + check seasons (user 2026-12-05)


def fit_calibration(log=print, available: bool = False, write: bool = True, live: bool = False):
    """available: fit on team-games where all six availability slots (RB1-2, WR1-3, TE1) played the whole game
    (no inactive, no injury exit), written to [usage_calibration_av] for the availability model (2026-12-05):
    the shares are then conditional on availability, and the engine's availability draws do the rest.
    live: the same fit on 2019-24 (LIVE_FIT), written to [usage_calibration_av_live] (forward v2.1)."""
    from . import availability as AV
    section = ("usage_calibration_av" if available else "usage_calibration") + ("_live" if live else "")
    fit_seasons = LIVE_FIT if live else FIT
    model = tomllib.loads(S3_CFG.read_text())["usage_shares"]["chosen_model"]
    data = Data(cutoffs(), log=lambda *a: None)
    L = _WF.last()                     # data limit: 2024, or a later split's last fit season
    exclude = AV.unavailable(range(2017, L + 1)) if available else None
    other = other_rates(data, last=L, exclude=exclude)
    games = data.t.filter(pl.col("season").is_between(2019, L))["game_id"].unique().to_list()   # fit + check seasons
    prep = Prep(data, games)
    tg_mask = None
    if exclude:
        tg_mask = ~np.isin(_tg_keys(prep), [f"{g}|{t}" for g, t in exclude])
        log(f"availability-conditional: {int(tg_mask.sum())} of {prep.ng} team-games kept")
    st = settings(model)
    S = {}
    for kind, name in enumerate(KINDS):
        prior, h, c, K1, K2 = st[name]
        S[kind] = _shares(prep, h, c, K1, K2, VARIANTS[model], prior)[:, kind, :]
    F = fit_factors(prep, S, other, seasons=fit_seasons, tg_mask=tg_mask)
    _m = np.isin(prep.tg_season, list(fit_seasons)) & (tg_mask if tg_mask is not None else True)
    _WF.record(section, prep.tg_season[_m])   # data coverage (split only)
    zero = {s_: np.zeros(2) for s_ in other}
    for lab, ss in (("2019-22", FIT), ("2023-24", (2023, 2024))) + ((("2019-24", LIVE_FIT),) if live else ()):
        b0 = class_bias(prep, S, zero, None, ss, tg_mask)
        b1 = class_bias(prep, S, other, F, ss, tg_mask)
        for kind in KINDS:
            log(f"{lab} {kind} bias per team-game (before -> after): " + ", ".join(
                f"{c} {b0[kind][c]:+.2f}->{b1[kind][c]:+.2f}" for c in b0[kind] if c != "other" and abs(b0[kind][c]) + abs(b1[kind][c]) > 0.02))
    if not write:
        return F, other
    raw = S3_CFG.read_text()
    NL = chr(10)
    if NL + f"[{section}]" + NL in raw + NL:
        pre, post = raw.split(NL + f"[{section}]" + NL, 1)
        nxt = post.find(NL + "[")
        raw = pre.rstrip(NL) + NL + (post[nxt + 1:] if nxt >= 0 else "")
    lines = ["", f"[{section}]",
             "# Mean calibration of the touch shares (stage3/usage.py, 2026-12-05): other_rate = share of team carries /",
             "# targets that went to players outside the candidate set, walk-forward mean of the previous 2 seasons",
             f"# (placed on untracked slots); factors per slot class fit on {fit_seasons[0]}-{str(fit_seasons[-1])[2:]} so predicted touches by class match.",
             *(["# Availability model: fit only on team-games where RB1-2, WR1-3 and TE1 all played the whole game",
                "# (stage3/availability.py); the engine's availability draws handle inactives and exits."] if available else []),
             f"fit_date = \"{dt.date.today().isoformat()}\"", f"fit_seasons = {list(fit_seasons)}", f"model = \"{model}\"",
             "other_rate = { " + ", ".join(f'"{s_}" = [{v[0]:.5f}, {v[1]:.5f}]' for s_, v in sorted(other.items())) + " }"]
    for k, kind in enumerate(KINDS):
        cs = [c for c in CLS if c != "other" and not (k == 1 and c in ("QB1", "QB2"))]
        lines.append(f"{kind}_factor = {{ " + ", ".join(f'"{c}" = {F[CLS.index(c), k]:.4f}' for c in cs) + " }")
    raw = raw.rstrip(NL) + NL + NL.join(lines) + NL
    tomllib.loads(raw)
    S3_CFG.write_text(raw)
    log("factors: " + str({KINDS[k]: {c: round(F[CLS.index(c), k], 3) for c in CLS[:11]} for k in (0, 1)}))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cutoffs", action="store_true")
    ap.add_argument("--tune", action="store_true")
    ap.add_argument("--calibrate", action="store_true", help="fit [usage_calibration] for the chosen model")
    ap.add_argument("--calibrate-av", action="store_true", help="fit [usage_calibration_av] (availability model)")
    ap.add_argument("--calibrate-av-live", action="store_true", help="fit [usage_calibration_av_live] on 2019-24")
    a = ap.parse_args(argv)
    if a.cutoffs:
        f = fit_cutoffs()
        for k, v in f["profile"].items():
            print(f"  {k}: " + ", ".join(f"{x}: {g:+.0f}" for x, g in v.items()))
        print("  bucket shares of touches:", f["share"])
        write_cutoffs(f)
    if a.tune:
        data = Data(cutoffs())
        games = data.t.filter(pl.col("season").is_in(list(FIT)))["game_id"].unique().to_list()
        prep = Prep(data, games)
        sel = select(prep)
        for kind, v in sel.items():
            cv = v["cv"]
            v["chosen"] = {"plain": one_se(cv, [n for n, b, _ in CANDIDATES if not b]),
                           "bucketed": one_se(cv, [n for n, b, _ in CANDIDATES if b])}
            best = min(cv, key=lambda n: cv[n].mean())
            print(f"{kind}: best {best}")
            for n in cv:
                d = cv[n] - cv[best]
                print(f"   {n}: CV {cv[n].mean():.4f}, diff vs best {d.mean():+.4f} (SE {d.std(ddof=1) / np.sqrt(len(d)):.4f})")
            print(f"   chosen prior: {v['chosen']}")
        write_settings(sel)
    if a.calibrate:
        fit_calibration()
    if a.calibrate_av:
        fit_calibration(available=True)
    if a.calibrate_av_live:
        fit_calibration(available=True, live=True)
    return 0




# --------------------------------------------------------------------------- engine3 input
VARIANTS = {"plain": False, "bucketed": True}
K1_OVERRIDE: dict = {}       # kind -> K1, for screen tests only (e.g. {"target": 160}); empty = the config


def settings(variant: str) -> dict:
    """Per kind: (prior, halflife, carry, K1, K2) of the config's chosen prior for this variant."""
    q = tomllib.loads(S3_CFG.read_text())["usage_shares"]
    out = {}
    for kind in KINDS:
        name = q[kind][f"chosen_prior_{variant}"]
        st = q[kind][name.replace(", ", "_").replace(" ", "_")]
        out[kind] = (name.split(", ")[1].split(" ")[0], None if st["halflife_none"] else st["halflife"], st["carry"],
                     K1_OVERRIDE.get(kind, st["K1"]), st["K2"])
    return out


def slot_snap_means() -> np.ndarray:
    """Mean walk-forward snap share per depth slot over 2019-22 (the on-field multiplier's denominator)."""
    roles = pl.read_parquet(SL.OUT).filter(pl.col("game_id").str.slice(0, 4).cast(pl.Int32).is_in(list(FIT)))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    s = np.array([rk.get((g, p), -1) for g, p in zip(roles["game_id"], roles["player_id"])])
    e = roles["snap_est"].to_numpy()
    m = np.ones(len(SLOTS))
    for k in range(2, len(SLOTS)):
        x = e[(s == k) & np.isfinite(e)]
        if len(x):
            m[k] = x.mean()
    return m


# --------------------------------------------------------------------------- mean calibration (2026-12-05)
# Touches to players outside the candidate set (unlisted backs, elevated players: 4.0% of carries and 2.8% of
# targets in 2019-22, 2.9% / 1.9% in 2023-24) go to an "other" mass on untracked slots, at the walk-forward
# rate of the previous OTHER_WINDOW seasons; and one factor per slot class and kind (fit 2019-22) removes the
# shrinkage drift of share from the top slots to the low ones.
OTHER_WINDOW = 2
OTHER_SLOTS = {0: {"RB3": 1.0}, 1: {"WR5": 0.62, "RB3": 0.21, "TE3": 0.17}}   # position mix of 2019-22 "other" touches


PROJECTED: dict = {}      # (game_id, team) -> projected starter for unplayed games (forward v2's QB rule)


def starters(games: list[str]) -> pl.DataFrame:
    """(game_id, team, qb): the game's actual starting QB (team_ratings) where known, else the depth-chart QB1 of the
    roles table in use (unplayed games; forward v2). Played games always have the actual starter, so backtests are
    unchanged."""
    from nflsim.pbp_engine import team_ratings as TR
    tga = TR.add_qb_flags(TR.load_team_games()).filter(pl.col("game_id").is_in(games))
    played = set(tga["game_id"].to_list())
    tg = tga.filter(pl.col("starter").is_not_null())
    act = tg.select("game_id", pl.col("posteam").alias("team"), pl.col("starter").alias("qb"))
    roles = pl.read_parquet(ROLES[0]).filter(pl.col("game_id").is_in(games) & (pl.col("position") == "QB"))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    proj = roles.filter(pl.Series([rk.get((g, p), -1) == 0 for g, p in zip(roles["game_id"], roles["player_id"])],
                                  dtype=pl.Boolean)).select("game_id", "team", pl.col("player_id").alias("qb"))
    proj = proj.unique(["game_id", "team"], keep="first").filter(~pl.col("game_id").is_in(list(played)))
    if PROJECTED:
        keys = [k for k in PROJECTED if k[0] in set(games) and k[0] not in played]
        over = pl.DataFrame({"game_id": [k[0] for k in keys], "team": [k[1] for k in keys],
                             "qb": [PROJECTED[k] for k in keys]}, schema={"game_id": pl.Utf8, "team": pl.Utf8, "qb": pl.Utf8})
        proj = pl.concat([proj.join(over.select("game_id", "team"), on=["game_id", "team"], how="anti"), over])
    return pl.concat([act, proj])


def _tg_keys(prep: Prep) -> np.ndarray:
    k = np.empty(prep.ng, object)
    k[prep.grp] = (prep.ev["game_id"] + "|" + prep.ev["team"]).to_numpy()
    return k


def other_rates(data: Data, last: int = 2024, exclude: set | None = None) -> dict:
    """season -> (2,) share of team carries / targets going to non-candidates, from the previous OTHER_WINDOW
    seasons (walk-forward). exclude: (game_id, team) left out (availability-conditional calibration)."""
    games = data.t.filter(pl.col("season") >= 2017)["game_id"].unique().to_list()
    prep = Prep(data, games)
    t = data.t
    keep_tg = np.ones(prep.ng, bool)
    if exclude:
        ex = {f"{g}|{tm}" for g, tm in exclude}
        t = t.filter(~(pl.col("game_id") + "|" + pl.col("team")).is_in(list(ex)))
        keep_tg = ~np.isin(_tg_keys(prep), list(ex))
    tot = t.group_by("season", "kind").len("n")
    T = {(a, k): n for a, k, n in tot.iter_rows()}
    cov = {}
    for k in (0, 1):
        for s_ in np.unique(prep.tg_season):
            m = np.isin(prep.grp, np.flatnonzero((prep.tg_season == s_) & keep_tg))
            cov[(int(s_), k)] = prep.Y[m, k, :].sum()
    out = {}
    for s_ in range(2019, last + 1):
        prev = [x for x in range(s_ - OTHER_WINDOW, s_) if (x, 0) in cov]
        out[s_] = np.array([1 - sum(cov[(x, k)] for x in prev) / sum(T[(x, k)] for x in prev) for k in (0, 1)])
    return out


def normalize(prep: Prep, S: np.ndarray, kind: int, factor: np.ndarray | None, other: np.ndarray) -> np.ndarray:
    """Shares (rows, 4) of one kind -> per team-game shares over candidates x class factor, summing to 1 - other."""
    cls = prep.ev["cls"].to_numpy()
    v = np.maximum(S, 1e-6) * (factor[cls][:, None] if factor is not None else 1.0)
    if kind == 1:
        v = np.where((cls == 0)[:, None], 0.0, v)
    out = np.zeros_like(v)
    for b in range(v.shape[1]):
        den = np.bincount(prep.grp, weights=v[:, b], minlength=prep.ng)
        out[:, b] = v[:, b] / den[prep.grp]
    return out * (1 - other[prep.grp])[:, None]


def fit_factors(prep: Prep, S: dict, other: dict, seasons=FIT, iters=25, tg_mask=None) -> np.ndarray:
    """(classes, 2) multiplicative factors so that predicted touches by slot class = actual over the fit seasons
    (team-games in tg_mask only, if given)."""
    cls = prep.ev["cls"].to_numpy()
    F = np.ones((len(CLS), 2))
    tm = np.isin(prep.tg_season, list(seasons)) & (True if tg_mask is None else tg_mask)
    rows = tm[prep.grp]
    for k in (0, 1):
        o = np.array([other[int(x)][k] for x in prep.tg_season])
        T = np.bincount(prep.grp, weights=prep.Y[:, k, :].sum(1), minlength=prep.ng) / (1 - o)   # team touches
        y = prep.Y[:, k, :].sum(1)
        for _ in range(iters):
            pr = normalize(prep, S[k], k, F[:, k], o)[:, 0] * T[prep.grp]
            a = np.bincount(cls[rows], weights=y[rows], minlength=len(CLS))
            q = np.bincount(cls[rows], weights=pr[rows], minlength=len(CLS))
            F[:, k] *= np.where(q > 0, a / np.maximum(q, 1e-9), 1.0)
        F[:, k] /= F[2 if k == 0 else 5, k]                  # scale-free: RB1 (carries) / WR1 (targets) = 1
    return F


def class_bias(prep: Prep, S: dict, other: dict, F, seasons, tg_mask=None) -> dict:
    """Per kind: predicted minus actual touches per team-game by slot class (data level)."""
    cls = prep.ev["cls"].to_numpy()
    tm = np.isin(prep.tg_season, list(seasons)) & (True if tg_mask is None else tg_mask)
    rows = tm[prep.grp]
    out = {}
    for k in (0, 1):
        o = np.array([other[int(x)][k] for x in prep.tg_season])
        oo = o if other is not None else np.zeros(prep.ng)
        T = np.bincount(prep.grp, weights=prep.Y[:, k, :].sum(1), minlength=prep.ng) / (1 - oo)
        pr = normalize(prep, S[k], k, None if F is None else F[:, k], oo)[:, 0] * T[prep.grp]
        y = prep.Y[:, k, :].sum(1)
        out[KINDS[k]] = {CLS[c]: (pr[rows & (cls == c)].sum() - y[rows & (cls == c)].sum()) / tm.sum()
                         for c in range(len(CLS)) if (rows & (cls == c)).any()}
    return out


def calibration(section: str = "usage_calibration") -> tuple[np.ndarray, dict] | None:
    q = tomllib.loads(S3_CFG.read_text()).get(section)
    if q is None:
        return None
    F = np.ones((len(CLS), 2))
    for k, kind in enumerate(KINDS):
        for c, v in q[f"{kind}_factor"].items():
            F[CLS.index(c), k] = v
    return F, {int(s_): np.array(v) for s_, v in q["other_rate"].items()}


def game_usage(games: list[str], variant: str, data: Data | None = None, calibrate: bool = True,
               goal_line: bool = False, other: dict | None = None, cal_section: str = "usage_calibration",
               cal: tuple | None = None) -> dict:
    """(game_id, team) -> {"car": (4, 14), "tgt": (4, 14), "onm": (14,)} for engine3 (slots by walk-forward snap
    rank; QB1 = the actual starter; empty slots get share 0 and on-field multiplier 0). With the config's
    [usage_calibration]: shares per team-game x slot-class factor, normalized to 1 - other rate, and the other
    rate placed on untracked slots (OTHER_SLOTS). goal_line: carries in the short yardage / goal line bucket use
    the bucketed model's bucket share (its fitted settings), all other situations the variant's shares."""
    data = data or Data(cutoffs(), log=lambda *a: None)
    prep = Prep(data, games)
    st = settings(variant)
    bucketed = VARIANTS[variant]
    cal = (cal if cal is not None else calibration(cal_section)) if calibrate else None
    if cal is not None and other:        # live seasons past the config (forward v2): walk-forward other rates
        cal = (cal[0], {**cal[1], **{int(k): np.asarray(v) for k, v in other.items()}})
    S, other = {}, {}
    for kind, name in enumerate(KINDS):
        prior, h, c, K1, K2 = st[name]
        S[kind] = _shares(prep, h, c, K1, K2, bucketed, prior)[:, kind, :]      # (rows, 4)
        if goal_line and kind == 0:
            pb, hb, cb, K1b, K2b = settings("bucketed")[name]
            S[kind] = S[kind].copy()
            S[kind][:, 2] = _shares(prep, hb, cb, K1b, K2b, True, pb)[:, kind, 2]
        if cal is not None:
            o = np.array([cal[1][int(x)][kind] for x in prep.tg_season])
            S[kind] = normalize(prep, S[kind], kind, cal[0][:, kind], o)
            other[kind] = o
    sm = slot_snap_means()
    ev = prep.ev
    out = {}
    for r, (g, t, sl, se, gi) in enumerate(zip(ev["game_id"], ev["team"], ev["slot"], ev["snap_est"], prep.grp)):
        u = out.setdefault((g, t), {"car": np.zeros((4, len(SLOTS))), "tgt": np.zeros((4, len(SLOTS))),
                                    "onm": np.r_[1.0, 1.0, np.zeros(len(SLOTS) - 2)], "gi": gi})
        # several players can share an overflow slot (RB3 and below, WR5, TE3): their shares add up (bug fix
        # 2026-12-05: they were overwritten, losing ~3.5% of the carry share and inflating everyone else)
        u["car"][:, sl] += S[0][r]
        if sl >= 2:
            u["tgt"][:, sl] += S[1][r]
            u["onm"][sl] = max(u["onm"][sl], max(se if se is not None and np.isfinite(se) else 0.0, 0.01) / sm[sl])
    for u in out.values():
        gi = u.pop("gi")
        if cal is not None:
            for kind, key in ((0, "car"), (1, "tgt")):
                for sn, w in OTHER_SLOTS[kind].items():
                    u[key][:, SLOTS.index(sn)] += other[kind][gi] * w
    return out


def snap_slot_table(games: list[str]) -> pl.DataFrame:
    """(game_id, team, player_id, slot name) by walk-forward snap rank (item 0), for matching sims to players."""
    roles = pl.read_parquet(ROLES[0]).filter(pl.col("game_id").is_in(games))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    s = [rk.get((g, p), -1) for g, p in zip(roles["game_id"], roles["player_id"])]
    return roles.select("game_id", "team", "player_id").with_columns(
        slot=pl.Series([SLOTS[k] if k >= 0 else None for k in s])).drop_nulls("slot")


if __name__ == "__main__":
    raise SystemExit(main())
