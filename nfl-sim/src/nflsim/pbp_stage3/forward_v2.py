"""Forward track v2: the Stage 3 model next to the frozen v1 (docs/forward_v2_design.md, approved 2026-12-05).

    python -m nflsim.pbp_stage3.forward_v2 --week 15                 # Tuesday run (depth chart, no injury report)
    python -m nflsim.pbp_stage3.forward_v2 --week 15 --saturday      # after Friday's final injury report
    python -m nflsim.pbp_stage3.forward_v2 --freeze pbp-forward-v2   # record the fingerprint (once, at the tag)

Model: engine3 with plain walk-forward touch shares (calibrated), snap slots, the Stage 3 QB term (live c), slot YAC
shift (live 2019-24 fit), per-QB scramble rate, run-yards matchup shrink, goal-line / red-zone usage; anchors solved
with engine3 + usage (same targets as v1: the schedule's spread and total at run time); RB2 anytime-TD calibration
on the output. Unplayed games: QB1 by the starter rule (qb_starters); the QB term compares him with the
team's regular starter (team_ratings.add_qb_flags rule) as of the game date.

Tuesday: roles without the injury report (tuesday.build). Saturday: roles with Out / Doubtful removed (the final
report, processed/roles.parquet); Questionable RB/WR/TE in slots RB1-2, WR1-3, TE1-2 are active in each sim with
P(active | group, practice status) ([q_active]); their own props are over the sims where they play (books void
props of inactive players), everyone else's over all sims. Saturday re-simulates only games with an Out, Doubtful
or Questionable slot player.

Frozen: config/forward_freeze_v2.json holds the SHA-256 of every file this run reads (engine, Stage 3 code, roles
builder, configs); the run refuses to start if any differs. Never changed in place: a later fix is a new tag
(v2.1) run separately (user 2026-12-05). Outputs: <FORWARD_OUT or forward_test>/<season>/v2/weekNN[_sat]_*.csv,
same columns as v1 plus model / mode, p_active and mean_cal (calibrated anytime TD). Saved rows are never
overwritten.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import time
import tomllib
from pathlib import Path

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import forward as F1
from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.engine import PS, SLOTS, TS, Params
from nflsim.pbp_engine.fit import slot_ranks

from . import engine3 as E3
from . import goal_line as GL
from . import q_active as QA
from . import qb_ratings as Q
from . import qb_scramble as QS
from . import slots as SL
from . import td_calib as TC
from . import tuesday as TU
from . import usage as U

ROOT = D.ROOT
OUT = Path(os.environ["FORWARD_OUT"]) if os.environ.get("FORWARD_OUT") else ROOT / "forward_test"
CONFIG = ROOT / "config" / "pbp_engine.toml"
S3 = ROOT / "config" / "pbp_stage3.toml"
FREEZE = ROOT / "config" / "forward_freeze_v2.json"
SIMS = 4000
SEED = 2626
SOLVE_SIMS, ITERS, TOL = S.ANCHOR_SOLVE_SIMS, S.ANCHOR_ITERS, S.ANCHOR_TOL
BLOCK = 12000                      # sims per engine call (memory: about 0.35 GB per call)
Q_SLOTS = ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1", "TE2"]


def files() -> list[Path]:
    src = ROOT / "src" / "nflsim"
    return (sorted((src / "pbp_engine").glob("*.py")) + sorted((src / "pbp_stage3").glob("*.py"))
            + [src / "players.py", CONFIG, S3, E3.ONFIELD_CFG])


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def fingerprint() -> dict:
    return {str(p.relative_to(ROOT)).replace("\\", "/"): _sha(p) for p in files()}


def freeze(tag: str) -> None:
    FREEZE.write_text(json.dumps({"tag": tag, "frozen_at": dt.date.today().isoformat(), "files": fingerprint()},
                                 indent=1) + "\n")


def frozen_ok() -> tuple[bool, str, list[str]]:
    if not FREEZE.exists():
        return False, "unfrozen", ["config/forward_freeze_v2.json missing"]
    f = json.loads(FREEZE.read_text())
    now = fingerprint()
    diff = sorted(k for k in set(now) | set(f["files"]) if now.get(k) != f["files"].get(k))
    return not diff, f["tag"], diff


# --------------------------------------------------------------------------- inputs
def live_qb_term(games: pl.DataFrame, cfg: dict, st: pl.DataFrame, log=print) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(G, 2) pass-offense shift c_live + lam x gap where the projected starter differs from the team's regular
    starter, the gap, and the change flags. Ratings as of the game date (walk-forward)."""
    s3 = tomllib.loads(S3.read_text())
    q, c = s3["qb_ratings"], s3["qb_c_live"]["c"]
    p = Q.QBParams(K=q["K"], halflife=None if q["halflife_none"] else q["halflife"], season_carry=q["season_carry"],
                   garbage_w=q["garbage_w"], prior=q["prior"])
    theta = np.array(q["prior_coef"])
    prep = Q.Prep(Q.load_qb_games(), Q.team_context(S._side_params(cfg)["pass"]))
    tg = TR.load_team_games().select("game_id", "posteam", "gdate", "starter")
    sd = dict(zip(zip(st["game_id"], st["team"]), st["qb"]))
    G = games.height
    shift, gap, chg = np.zeros((G, 2)), np.zeros((G, 2)), np.zeros((G, 2), bool)
    for i, (gid, h, a, day, season) in enumerate(zip(games["game_id"], games["home_team"], games["away_team"],
                                                      games["gday"], games["season"])):
        for k, t in ((0, h), (1, a)):
            qb = sd.get((gid, t))
            if qb is None:
                continue
            hist = tg.filter((pl.col("posteam") == t) & (pl.col("gdate") < day))
            row = pl.DataFrame({"game_id": [gid], "posteam": [t], "gdate": [day], "starter": [qb]},
                               schema=hist.schema)
            reg = TR.add_qb_flags(pl.concat([hist, row])).filter(pl.col("game_id") == gid)
            if not reg.height or not reg["qb_change"][0]:
                continue
            rq, o = reg["regular_qb"][0], day.toordinal()
            try:
                rs = []
                for x in (qb, rq):
                    e0, b = prep.rate(x, o, int(season), p)
                    rs.append(e0 + b * float(prep.prior_x(x, int(season), p.prior) @ theta))
            except Exception as e:      # no usable rating: no QB term (logged)
                log(f"  QB term skipped for {gid} {t} ({qb} vs regular {rq}): {e}")
                continue
            gap[i, k] = rs[0] - rs[1]
            shift[i, k] = c + q["lam"] * gap[i, k]
            chg[i, k] = True
            log(f"  QB change {gid} {t}: {qb} for regular {rq}, gap {gap[i, k]:+.3f}, pass-offense shift {shift[i, k]:+.3f}")
    return shift, gap, chg


ROSTERS_WEEKLY = D.RAW / "rosters_weekly"


def fetch_rosters_weekly(season: int) -> Path:
    """nflverse weekly rosters (player status per week: ACT, RES = reserve / IR, CUT, ...) for the QB rule."""
    import nflreadpy as nfl
    from nflsim.ingest import normalize_teams
    ROSTERS_WEEKLY.mkdir(parents=True, exist_ok=True)
    p = ROSTERS_WEEKLY / f"{season}.parquet"
    normalize_teams(nfl.load_rosters_weekly([season]), "rosters").write_parquet(p)
    return p


def qb_starters(games: pl.DataFrame, season: int, week: int, log=print) -> tuple[pl.DataFrame, list[dict]]:
    """Projected starting QB per unplayed team-game (user rule 2026-12-05): the team's regular starter
    (team_ratings.add_qb_flags rule, earlier games only) unless the injury report lists him Out / Doubtful or he has
    a new injury designation (listed with a game status, or practising less than fully, for an injury on any report
    after his last start; "Not injury related" entries ignored; Out / Doubtful counts only on his most recent
    report), or his latest weekly-roster status is RES (reserve: IR, PUP, NFI, suspension); then the depth chart's
    QB1 (its QB2 if QB1 is the regular starter). Fallback: if he did not start the team's most recent game and has
    no injury listing, the most recent game's starter, with an alert. If the depth chart's QB1 differs
    from the regular starter with no injury listing, the regular starter is kept, both are logged and a Discord
    alert is posted. Reports: weeks after his last start up to this week (Tuesday: last week's final report plus any
    for this week; Saturday: this week's final report). Sets usage.PROJECTED so every Stage 3 input uses him.
    Returns (game_id, team, qb, depth_qb1, regular_qb, rule) and the alerts."""
    from nflsim import forward_odds as FO
    gids = games["game_id"].to_list()
    U.PROJECTED.clear()
    st0 = U.starters(gids)                       # unplayed games: the depth chart's QB1
    dc = dict(zip(zip(st0["game_id"], st0["team"]), st0["qb"]))
    roles = pl.read_parquet(U.ROLES[0]).filter(pl.col("game_id").is_in(gids) & (pl.col("position") == "QB"))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    qb2 = {(g, t): p for g, t, p in zip(roles["game_id"], roles["team"], roles["player_id"]) if rk.get((g, p), -1) == 1}
    tg = TR.load_team_games().select("game_id", "posteam", "gdate", "starter")
    inj = pl.read_parquet(D.RAW / "injuries" / f"{season}.parquet").filter(pl.col("week") <= week)
    rf = ROSTERS_WEEKLY / f"{season}.parquet"
    if not rf.exists():
        raise FileNotFoundError(f"{rf} missing: run fetch_rosters_weekly({season}) first")
    ros = pl.read_parquet(rf).filter(pl.col("week") <= week).sort("week")
    roster_status = dict(zip(ros["gsis_id"], ros["status"]))          # each player's latest weekly status
    rows, alerts = [], []
    for gid, h, a, day in zip(gids, games["home_team"], games["away_team"], games["gday"]):
        for t in (h, a):
            d1 = dc.get((gid, t))
            hist = tg.filter((pl.col("posteam") == t) & (pl.col("gdate") < day))
            row = pl.DataFrame({"game_id": [gid], "posteam": [t], "gdate": [day], "starter": [d1]}, schema=hist.schema)
            reg = TR.add_qb_flags(pl.concat([hist, row])).filter(pl.col("game_id") == gid)["regular_qb"]
            r = reg[0] if reg.len() else None
            if r is None:
                rows.append((gid, t, d1, d1, r, "no regular starter: depth chart"))
                continue
            last = hist.filter(pl.col("starter") == r).sort("gdate")["game_id"]
            ls, lw = (int(last[-1].split("_")[0]), int(last[-1].split("_")[1])) if last.len() else (None, 0)
            after = inj.filter((pl.col("gsis_id") == r) & (pl.col("week") > (lw if ls == season else 0))).sort("week")
            injury = after.filter(~pl.coalesce("report_primary_injury", "practice_primary_injury", pl.lit(""))
                                  .str.starts_with("Not injury related"))
            latest = injury.filter(pl.col("week") == injury["week"].max()) if injury.height else injury
            status = latest["report_status"][-1] if latest.height else None    # his most recent report only
            listed = injury.filter(pl.col("report_status").is_not_null() | (pl.col("practice_status").is_not_null()
                                   & ~pl.col("practice_status").str.starts_with("Full"))).height > 0
            recent = hist.filter(pl.col("starter").is_not_null()).sort("gdate")["starter"]
            recent = recent[-1] if recent.len() else None
            if roster_status.get(r) == "RES" or status in ("Out", "Doubtful"):
                qb = d1 if d1 != r else qb2.get((gid, t))
                rule = (f"regular starter {status}" if status in ("Out", "Doubtful") else
                        "regular starter on reserve (IR) in the weekly roster") + ": depth chart"
            elif listed and d1 != r:
                qb, rule = d1, f"regular starter newly listed ({status or 'limited / no practice'}): depth chart QB1"
            elif not listed and recent is not None and recent != r:
                qb = recent
                rule = (f"fallback: regular starter did not start the last game, no injury listing (roster status "
                        f"{roster_status.get(r, 'none')}): last game's starter")
                alerts.append({"game_id": gid, "team": t, "regular": r, "depth_qb1": d1, "qb": qb, "rule": rule})
            else:
                qb, rule = r, "regular starter"
                if d1 != r:
                    rule = "regular starter kept: depth chart QB1 differs with no injury listing"
                    alerts.append({"game_id": gid, "team": t, "regular": r, "depth_qb1": d1, "qb": r, "rule": rule})
            if qb is None:
                qb, rule = d1, rule + " (no QB2 on the depth chart: QB1)"
            rows.append((gid, t, qb, d1, r, rule))
            if qb != d1:
                U.PROJECTED[(gid, t)] = qb
    out = pl.DataFrame(rows, schema={"game_id": pl.Utf8, "team": pl.Utf8, "qb": pl.Utf8, "depth_qb1": pl.Utf8,
                                     "regular_qb": pl.Utf8, "rule": pl.Utf8}, orient="row")
    nm = dict(zip(*pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "display_name")
                  .to_dict(as_series=False).values()))
    for x in out.filter(pl.col("rule") != "regular starter").iter_rows(named=True):
        log(f"  QB {x['game_id']} {x['team']}: {nm.get(x['qb'], x['qb'])} ({x['rule']}; regular "
            f"{nm.get(x['regular_qb'], x['regular_qb'])}, depth-chart QB1 {nm.get(x['depth_qb1'], x['depth_qb1'])})")
    if alerts:
        FO.alert("v2 QB rule alerts:" + chr(10) + chr(10).join(
            f"{x['game_id']} {x['team']}: projected {nm.get(x['qb'], x['qb'])}; regular {nm.get(x['regular'], x['regular'])}, "
            f"depth chart {nm.get(x['depth_qb1'], x['depth_qb1'])} ({x['rule']})" for x in alerts))
    return out, alerts


def slot_players(gids: list[str], st: pl.DataFrame) -> pl.DataFrame:
    """(game_id, team, player_id, slot, player) from the snap-slot table in use; QB1 = usage.starters."""
    roles = pl.read_parquet(U.ROLES[0]).filter(pl.col("game_id").is_in(gids))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    rows = [(g, t, p, SLOTS[rk[(g, p)]]) for g, t, p in zip(roles["game_id"], roles["team"], roles["player_id"])
            if rk.get((g, p), -1) >= 2]
    sl = pl.DataFrame(rows, schema=["game_id", "team", "player_id", "slot"], orient="row").unique(
        ["game_id", "team", "slot"], keep="first")
    sl = pl.concat([sl, st.select("game_id", "team", pl.col("qb").alias("player_id"), slot=pl.lit("QB1"))])
    names = pl.read_parquet(D.RAW / "players" / "players.parquet").select(pl.col("gsis_id").alias("player_id"),
                                                                         pl.col("display_name").alias("player"))
    return sl.join(names, on="player_id", how="left")


def questionable(season: int, week: int, sp: pl.DataFrame) -> pl.DataFrame:
    """Slot players (Q_SLOTS) listed Questionable this week, with P(active)."""
    inj = pl.read_parquet(D.RAW / "injuries" / f"{season}.parquet").filter(
        (pl.col("week") == week) & (pl.col("report_status") == "Questionable"))
    qa = tomllib.loads(S3.read_text())["q_active"]
    x = sp.filter(pl.col("slot").is_in(Q_SLOTS)).join(
        inj.select(pl.col("gsis_id").alias("player_id"), "position", "practice_status"), on="player_id", how="inner")
    p = [qa["RB" if pos in ("RB", "FB") else pos].get(QA.PRACTICE.get(ps, "none"), qa["RB" if pos in ("RB", "FB") else pos]["pooled"])
         if (pos in ("RB", "FB", "WR", "TE")) else 1.0 for pos, ps in zip(x["position"], x["practice_status"])]
    return x.with_columns(p_active=pl.Series(p, dtype=pl.Float64))


class Inputs:
    """Per-game usage pieces for engine3 (built once, expanded per block of sims)."""

    def __init__(self, games: pl.DataFrame, data: U.Data, season: int, log=print):
        gids = games["game_id"].to_list()
        t0 = time.time()
        other = U.other_rates(data, last=season)
        self.us = U.game_usage(gids, "plain", data=data, other={season: other[season]})
        self.sc = QS.game_shift(games)
        self.gl = GL.game_inputs(games, data)
        cfg = tomllib.loads(S3.read_text())
        self.const = dict(cut=U.cutoffs(), yac_shift=np.array(cfg["ypt_calibration_live"]["yac_shift"]),
                          qb_yds=np.array(cfg["qb_scramble"]["qb_yds"]), run_k=float(cfg["run_ypc_shrink"]["k"]))
        if self.gl is not None:
            self.const.update(gl_car=self.gl[1], gl_tgt=self.gl[2])
        self.keys = [(g, t) for g, h, a in zip(gids, games["home_team"], games["away_team"]) for t in (h, a)]
        self.other = other[season]
        blank = {"car": np.zeros((4, len(SLOTS))), "tgt": np.zeros((4, len(SLOTS))), "onm": np.ones(len(SLOTS))}
        self.missing = [k for k in self.keys if k not in self.us]
        for k in self.missing:
            self.us[k] = blank
        log(f"  usage inputs {time.time() - t0:.0f} s; other rate {np.round(self.other, 4)}; "
            f"team-games without usage rows: {len(self.missing)}")

    def block(self, games: pl.DataFrame, gi: np.ndarray, sims: int, inactive: dict | None = None) -> dict:
        """usage for sims of games gi (each repeated sims times). inactive: (game index, side) -> list of
        (slot index, boolean mask over that game's sims) whose touch shares and on-field weight are zeroed."""
        gid, ht, at = games["game_id"].to_list(), games["home_team"].to_list(), games["away_team"].to_list()
        pair = lambda f: np.stack([np.stack([f((gid[i], ht[i])), f((gid[i], at[i]))]) for i in gi])
        u = {c: np.repeat(pair(lambda k: self.us[k][c]), sims, axis=0) for c in ("car", "tgt", "onm")}
        u["scr"] = np.repeat(pair(lambda k: np.asarray(self.sc.get(k, 0.0))), sims, axis=0)
        if self.gl is not None:
            u["gl_q"] = np.repeat(pair(lambda k: np.asarray(self.gl[0].get(k, np.nan))), sims, axis=0)
        for j, i in enumerate(gi):
            for side in (0, 1):
                for sl, off in (inactive or {}).get((i, side), []):
                    rows = j * sims + np.flatnonzero(off)
                    u["car"][rows, side, :, sl] = 0.0
                    u["tgt"][rows, side, :, sl] = 0.0
                    u["onm"][rows, side, sl] = 0.0
        u.update(self.const)
        return u


def run(P, Ra: np.ndarray, games: pl.DataFrame, inp: Inputs, sims: int, seed: int, po: np.ndarray,
        inactive: dict | None = None, keep=None):
    """Simulate sims per game; returns per-game score arrays (G, sims, 2) and, if keep(gi, team, player) is given,
    calls it per block with the block's arrays."""
    G = games.height
    seeds = S.sim_seeds(seed, G * sims).reshape(G, sims)
    score = np.zeros((G, sims, 2))
    per = max(1, BLOCK // sims)
    for flag in (False, True):
        idx = np.flatnonzero(po == flag)
        for a in range(0, len(idx), per):
            gi = idx[a:a + per]
            u = inp.block(games, gi, sims, inactive)
            r = E3.simulate(seeds=seeds[gi].ravel(), params=P, ratings=np.repeat(Ra[gi], sims, axis=0),
                            playoff=bool(flag), log_sample=0, usage=u)
            score[gi] = r.score.reshape(len(gi), sims, 2)
            if keep is not None:
                keep(gi, r.team.reshape(len(gi), sims, 2, -1), r.player.reshape(len(gi), sims, *r.player.shape[1:]))
    return score


def summary(score: np.ndarray) -> dict:
    M = score[:, :, 0] - score[:, :, 1]
    T = score.sum(2)
    return {"wp": (M > 0).mean(1) + 0.5 * (M == 0).mean(1), "margin": M.mean(1), "total": T.mean(1),
            "margin_sd": M.std(1), "total_sd": T.std(1), "home_pts": score[:, :, 0].mean(1)}


def anchor(P, R, games, inp, th, ta, po, seed, log=print, inactive=None):
    """stage2.anchor's solver with engine3 + usage (final-mode rule): one offense shift per team on its pass and
    run ratings until mean points equal the market's; common random numbers; pooled secant slope."""
    io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
    tgt = np.column_stack([th, ta]).astype(float)
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((len(R), 2))
    slope = np.full((len(R), 2), S.ANCHOR_SLOPE0)
    prev, err = None, np.zeros_like(d)
    for it in range(ITERS + 1):
        Ra = R.copy()
        Ra[:, :, io] += d
        Ra[:, :, ir] += d
        s = summary(run(P, Ra, games, inp, SOLVE_SIMS, seed, po, inactive=inactive))
        pts = np.column_stack([s["home_pts"], s["total"] - s["home_pts"]])
        err = np.where(ok[:, None], tgt - pts, 0.0)
        if prev is not None:
            dd, dp = d - prev[0], pts - prev[1]
            if (dd ** 2).sum() > 0:
                slope[:] = np.clip((dp * dd).sum() / (dd ** 2).sum(), 15.0, 150.0)
        log(f"    anchor iteration {it}: max |error| {np.abs(err).max():.2f}, mean |error| {np.abs(err).mean():.3f} points")
        if np.abs(err).max() < TOL or it == ITERS:
            break
        prev = (d.copy(), pts.copy())
        d = d + err / slope
    return d, np.abs(err)


# --------------------------------------------------------------------------- predict
def predict(season: int, week: int, today: dt.date, saturday: bool = False, sims: int = SIMS, seed: int = SEED,
            only: list[str] | None = None, log=print):
    t0 = time.time()
    games = F1.week_games(season, week, today)
    if only is not None:
        games = games.filter(pl.col("game_id").is_in(only))
    if games.height == 0:
        return None
    SL.build(log=lambda *a: None)          # snap-slot history (both modes; Saturday's slots for this week)
    if saturday:
        U.ROLES[0] = SL.OUT
    else:
        TU.build(log=lambda *a: None)
        U.ROLES[0] = TU.OUT
    log(f"v2 {'Saturday' if saturday else 'Tuesday'} week {week}: {games.height} games; roles {U.ROLES[0].name} "
        f"({time.time() - t0:.0f} s)")
    gids = games["game_id"].to_list()
    qbr, _ = qb_starters(games, season, week, log)
    st = U.starters(gids)
    sp = slot_players(gids, st)
    inactive, qtab = {}, None
    if saturday:
        qtab = questionable(season, week, sp)
        inj = pl.read_parquet(D.RAW / "injuries" / f"{season}.parquet").filter(pl.col("week") == week)
        flagged = sp.join(inj.select(pl.col("gsis_id").alias("player_id"), "report_status"), on="player_id").filter(
            pl.col("report_status").is_in(["Out", "Doubtful", "Questionable"]))
        out_now = set(inj.filter(pl.col("report_status").is_in(["Out", "Doubtful"]))["gsis_id"].to_list())
        tue = pl.read_parquet(TU.OUT).filter(pl.col("game_id").is_in(gids) & pl.col("player_id").is_in(list(out_now)))
        changed = set(flagged["game_id"].to_list()) | set(tue["game_id"].to_list())
        games = games.filter(pl.col("game_id").is_in(list(changed)))
        log(f"  Saturday: {games.height} games with an Out / Doubtful / Questionable slot player")
        if games.height == 0:
            return None
        gids = games["game_id"].to_list()
        st, sp = st.filter(pl.col("game_id").is_in(gids)), sp.filter(pl.col("game_id").is_in(gids))
        qtab = qtab.filter(pl.col("game_id").is_in(gids))
    cfg = tomllib.load(open(CONFIG, "rb"))
    P = Params(CONFIG)
    R, info = S.game_inputs(games, cfg, today)
    shift, gap, chg = live_qb_term(games, cfg, st, log)
    R = R.copy()
    R[:, :, S.RCOLS.index("off_pass")] += shift
    data = U.Data(U.cutoffs(), log=lambda *a: None)
    inp = Inputs(games, data, season, log)
    del data
    po = (games["game_type"] != "REG").to_numpy()
    G = games.height
    rng = np.random.default_rng(seed + week + (500 if saturday else 0))
    act_mask = {}
    if saturday and qtab is not None and qtab.height:
        gi_of = {g: i for i, g in enumerate(gids)}
        ht = games["home_team"].to_list()
        for g, t, pid, sl, pa in zip(qtab["game_id"], qtab["team"], qtab["player_id"], qtab["slot"], qtab["p_active"]):
            i, side = gi_of[g], 0 if t == ht[gi_of[g]] else 1
            act_mask[(i, side, sl)] = (pid, pa)
        log(f"  Questionable slot players: {qtab.height}")

    def masks(n):
        out = {}
        for (i, side, sl), (pid, pa) in act_mask.items():
            r = np.random.default_rng([seed, i, side, SLOTS.index(sl), n]).random(n) >= pa      # True = inactive
            out.setdefault((i, side), []).append((SLOTS.index(sl), r))
        return out

    sp_ = games["spread_line"].cast(pl.Float64).to_numpy()
    tl = games["total_line"].cast(pl.Float64).to_numpy()
    th, ta = (tl + sp_) / 2, (tl - sp_) / 2
    t1 = time.time()
    dsh, err = anchor(P, R, games, inp, th, ta, po, seed + week, log, inactive=masks(SOLVE_SIMS))
    log(f"  anchor solved in {time.time() - t1:.0f} s")
    Ra = R.copy()
    for c in ("off_pass", "off_run"):
        Ra[:, :, S.RCOLS.index(c)] += dsh
    fin_inactive = masks(sims)
    td_cal = {k: v for k, v in tomllib.loads(S3.read_text()).get("td_calibration", {}).items() if k in F1.PROP_SLOTS}
    rows, prow = [], []
    plays = np.full((G, 2), np.nan)
    ht_, at_ = games["home_team"].to_list(), games["away_team"].to_list()

    def keep(gi, team, player):
        for j, i in enumerate(gi):
            plays[i] = team[j, :, :, TS["plays"]].mean(0)
            for side, t in ((0, ht_[i]), (1, at_[i])):
                for slot in F1.PROP_SLOTS:
                    who = sp.filter((pl.col("game_id") == gids[i]) & (pl.col("team") == t) & (pl.col("slot") == slot))
                    x = player[j, :, side, SLOTS.index(slot)]
                    pa = 1.0
                    if (i, side, slot) in act_mask:
                        inact = dict(fin_inactive.get((i, side), [])).get(SLOTS.index(slot))
                        pa = act_mask[(i, side, slot)][1]
                        if inact is not None and (~inact).sum() >= 100:
                            x = x[~inact]
                    base = dict(game_id=gids[i], team=t, slot=slot,
                                player_id=who["player_id"][0] if who.height else None,
                                player=who["player"][0] if who.height else None, p_active=pa)
                    stats = F1.PROP_STATS["QB1"] if slot == "QB1" else F1.PROP_STATS[slot[:2]]
                    for stt in stats:
                        v = x[:, PS[stt]]
                        q10, q50, q90 = np.quantile(v, [0.1, 0.5, 0.9])
                        rows.append({**base, "stat": stt, "mean": float(v.mean()), "median": float(q50),
                                     "p10": float(q10), "p90": float(q90), "mean_cal": None})
                        prow.append({**base, "stat": stt, **dict(zip(F1.PCTL_COLS, np.percentile(v, F1.PCTLS).astype(float)))})
                    pt = float(((x[:, PS["rush_td"]] + x[:, PS["rec_td"]]) >= 1).mean())
                    cal = float(TC.apply(pt, *td_cal[slot])) if slot in td_cal else pt
                    rows.append({**base, "stat": "anytime_td", "mean": pt, "median": None, "p10": None, "p90": None,
                                 "mean_cal": cal})

    t2 = time.time()
    s = summary(run(P, Ra, games, inp, sims, seed + week + 1, po, inactive=fin_inactive, keep=keep))
    log(f"  final {G} games x {sims} sims in {time.time() - t2:.0f} s; total {time.time() - t0:.0f} s")
    gm = games.select("game_id", "season", "week", "gday", "home_team", "away_team", "spread_line", "total_line").with_columns(
        anc_wp=pl.Series(s["wp"]), anc_margin=pl.Series(s["margin"]), anc_total=pl.Series(s["total"]),
        anc_home_pts=pl.Series(s["home_pts"]), anc_margin_sd=pl.Series(s["margin_sd"]), anc_total_sd=pl.Series(s["total_sd"]),
        plays_home=pl.Series(plays[:, 0]), plays_away=pl.Series(plays[:, 1]),
        shift_home=pl.Series(dsh[:, 0]), shift_away=pl.Series(dsh[:, 1]),
        anchor_err=pl.Series(err.max(1)), has_lines=pl.Series(np.isfinite(sp_) & np.isfinite(tl)),
        qb_change_home=pl.Series(chg[:, 0]), qb_change_away=pl.Series(chg[:, 1]),
        qb_gap_home=pl.Series(gap[:, 0]), qb_gap_away=pl.Series(gap[:, 1]),
        qb1_home=pl.Series([dict(zip(zip(st["game_id"], st["team"]), st["qb"])).get((g, h)) for g, h in zip(gids, ht_)], dtype=pl.Utf8),
        qb1_away=pl.Series([dict(zip(zip(st["game_id"], st["team"]), st["qb"])).get((g, a)) for g, a in zip(gids, at_)], dtype=pl.Utf8),
        **{f"{c}_{side}": pl.Series([dict(zip(zip(qbr["game_id"], qbr["team"]), qbr[c])).get((g, t)) for g, t in zip(gids, tm)],
                                     dtype=pl.Utf8) for side, tm in (("home", ht_), ("away", at_)) for c in ("depth_qb1", "regular_qb", "rule")})
    gm = gm.rename({f"rule_{x}": f"qb_rule_{x}" for x in ("home", "away")})
    return gm, pl.DataFrame(rows, infer_schema_length=None), pl.DataFrame(prow, infer_schema_length=None)


def _save_one(df: pl.DataFrame, path: Path) -> None:
    if path.exists():       # never overwrite: add only games not saved yet
        old = pl.read_csv(path, infer_schema_length=None)
        new = df.filter(~pl.col("game_id").is_in(old["game_id"].unique().to_list()))
        df = pl.concat([old, new.cast({k: v for k, v in old.schema.items() if k in new.columns}, strict=False)],
                       how="diagonal_relaxed")
    df.write_csv(path, float_precision=4)


def save(gm, props, pct, season: int, week: int, stamp: dict, saturday: bool) -> list[Path]:
    d = OUT / str(season) / "v2"
    d.mkdir(parents=True, exist_ok=True)
    tag = f"week{week:02d}{'_sat' if saturday else ''}"
    out = []
    for df, name in ((gm, "games"), (props, "props"), (pct, "prop_pctl")):
        p = d / f"{tag}_{name}.csv"
        _save_one(df.with_columns(**{k: pl.lit(v) for k, v in stamp.items()}), p)
        out.append(p)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Forward track v2 (Stage 3 model) predictions for one week")
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--week", type=int)
    ap.add_argument("--saturday", action="store_true")
    ap.add_argument("--sims", type=int, default=SIMS)
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--games", nargs="*", help="only these game ids (checks)")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--unfrozen", action="store_true", help="run even if files changed (rows marked frozen=false)")
    ap.add_argument("--freeze", metavar="TAG")
    a = ap.parse_args(argv)
    if a.freeze:
        freeze(a.freeze)
        print(f"frozen as {a.freeze}: {FREEZE}")
        return 0
    ok, tag, diff = frozen_ok()
    if not ok and not a.unfrozen:
        print(f"v2 files differ from frozen version {tag}: {diff}")
        return 1
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    res = predict(a.season, a.week, a.today, a.saturday, a.sims, only=a.games)
    if res is None:
        print("no games to predict")
        return 0
    gm, props, pct = res
    stamp = {"model": "v2", "mode": "saturday" if a.saturday else "tuesday", "engine": tag, "frozen": ok,
             "commit": commit, "predicted_on": a.today.isoformat(), "sims": a.sims}
    print(gm.select("game_id", "spread_line", "total_line", "anc_margin", "anc_total", "anc_wp", "anchor_err",
                    "qb_change_home", "qb_change_away"))
    if not a.no_save:
        for p in save(gm, props, pct, a.season, a.week, stamp, a.saturday):
            print("saved", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
