"""Forward track v2.2 (user 2026-12-06): pbp-v2.2-method (ed101b8) for live use, run beside the frozen v1, v2 and
v2.1 for the rest of the 2026 season and the playoffs.

    python -m nflsim.pbp_stage3.forward_v22 --week 15                  # Tuesday run
    python -m nflsim.pbp_stage3.forward_v22 --week 15 --saturday       # after Friday's final injury report
    python -m nflsim.pbp_stage3.forward_v22 --freeze pbp-forward-v2.2  # record the fingerprint (once, at the tag)

Model = v2.1 (forward_v21: availability, share calibration, share noise, pass mix, all live sections) plus the two
v2.2 pieces, exactly as tested on the 2025-26 holdout and the 2026 backtest:
- shared game factor: per sim one draw z ~ N(0, sd) added to BOTH offenses' pass and run ratings; sd = live value
  [shared_game_factor] sd_live (0.053, fit 2019-25); own random stream (17) per game, fixed across the anchor
  iterations (common random numbers);
- catch-up CU[12]: [catch_up] s_per / lead_run / go_t9 / tr_cmp passed to engine3 (usage["cu"]).
Game-level config: config/pbp_engine_v22.toml = the same fitter on the same data window as v2.1's live config (2023-25
plays, games before 2026-12-03), with the corrected availability (2025-26 players with weekly roster status != ACT
or Out / Doubtful removed; stage3/roster_status.py). Not in v2.2: [catch_rate] (cr2, v2.3), [fourth_down_patch].

Frozen: config/forward_freeze_v22.json. Outputs <FORWARD_OUT>/<season>/v2.2/, same columns as v2.1; model = "v2.2".
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import time
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import forward as F1
from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine.engine import PS, SLOTS, TS, Params

from . import availability as AV
from . import engine3 as E3
from . import forward_v2 as F2
from . import forward_v21 as F21
from . import pass_mix as PM
from . import share_noise as SN
from . import slots as SL
from . import td_calib as TC
from . import tuesday as TU
from . import usage as U

ROOT = D.ROOT
OUT = F2.OUT
S3 = F2.S3
CONFIG = ROOT / "config" / "pbp_engine_v22.toml"
FREEZE = ROOT / "config" / "forward_freeze_v22.json"
SIMS, SEED = F2.SIMS, 2628
MODEL = "v2.2"
SECTIONS = {"availability": "availability_live", "calibration": "usage_calibration_av_live",
            "share_noise": "share_noise_live", "pass_mix": "pass_mix_live"}


def fingerprint() -> dict:
    """v2's file set plus this game config and the availability code the job runs (src/nflsim/live_avail.py)."""
    extra = [CONFIG, ROOT / "src" / "nflsim" / "live_avail.py"]
    return {**F2.fingerprint(), **{str(p.relative_to(ROOT)).replace("\\", "/"): F2._sha(p) for p in extra}}


def freeze(tag: str) -> None:
    FREEZE.write_text(json.dumps({"tag": tag, "frozen_at": dt.date.today().isoformat(), "files": fingerprint()},
                                 indent=1) + "\n")


def frozen_ok() -> tuple[bool, str, list[str]]:
    if not FREEZE.exists():
        return False, "unfrozen", [f"{FREEZE.relative_to(ROOT).as_posix()} missing"]
    f = json.loads(FREEZE.read_text())
    now = fingerprint()
    diff = sorted(k for k in set(now) | set(f["files"]) if now.get(k) != f["files"].get(k))
    return not diff, f["tag"], diff


class Inputs(F21.Inputs):
    """v2.1's inputs plus the v2.2 pieces: catch-up settings for engine3 and the shared game factor's sd."""

    def __init__(self, games: pl.DataFrame, data: U.Data, season: int, seed: int, log=print):
        super().__init__(games, data, season, seed, log)
        cfg = tomllib.loads(S3.read_text())
        self.cu = {k: float(v) for k, v in cfg["catch_up"].items() if k != "fit_date"}
        self.gs = float(cfg["shared_game_factor"]["sd_live"])
        log(f"  v2.2: shared game factor sd {self.gs}; catch-up {self.cu}")

    def block(self, games: pl.DataFrame, gi: np.ndarray, sims: int, inactive: dict | None = None) -> dict:
        u = super().block(games, gi, sims, inactive)
        u["cu"] = self.cu
        return u

    def game_factor(self, gid: str, sims: int) -> np.ndarray:
        gk = int(hashlib.sha256(gid.encode()).hexdigest()[:8], 16)
        return np.random.default_rng([self.seed, 17, gk, sims]).normal(0.0, self.gs, sims)


def run(P, Ra: np.ndarray, games: pl.DataFrame, inp: Inputs, sims: int, seed: int, po: np.ndarray,
        inactive: dict | None = None, keep=None):
    """forward_v2.run with the shared game factor: per sim, z added to both offenses' pass and run ratings."""
    G = games.height
    seeds = S.sim_seeds(seed, G * sims).reshape(G, sims)
    score = np.zeros((G, sims, 2))
    per = max(1, F2.BLOCK // sims)
    io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
    gid = games["game_id"].to_list()
    for flag in (False, True):
        idx = np.flatnonzero(po == flag)
        for a in range(0, len(idx), per):
            gi = idx[a:a + per]
            u = inp.block(games, gi, sims, inactive)
            Rb = np.repeat(Ra[gi], sims, axis=0).copy()
            z = np.concatenate([inp.game_factor(gid[i], sims) for i in gi])
            Rb[:, :, io] += z[:, None]
            Rb[:, :, ir] += z[:, None]
            r = E3.simulate(seeds=seeds[gi].ravel(), params=P, ratings=Rb, playoff=bool(flag), log_sample=0, usage=u)
            score[gi] = r.score.reshape(len(gi), sims, 2)
            if keep is not None:
                keep(gi, r.team.reshape(len(gi), sims, 2, -1), r.player.reshape(len(gi), sims, *r.player.shape[1:]))
    return score


def anchor(P, R, games, inp, th, ta, po, seed, log=print, inactive=None):
    """forward_v2.anchor (same solver and settings) on this module's run."""
    io, ir = S.RCOLS.index("off_pass"), S.RCOLS.index("off_run")
    tgt = np.column_stack([th, ta]).astype(float)
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((len(R), 2))
    slope = np.full((len(R), 2), S.ANCHOR_SLOPE0)
    prev, err = None, np.zeros_like(d)
    for it in range(F2.ITERS + 1):
        Ra = R.copy()
        Ra[:, :, io] += d
        Ra[:, :, ir] += d
        s = F2.summary(run(P, Ra, games, inp, F2.SOLVE_SIMS, seed, po, inactive=inactive))
        pts = np.column_stack([s["home_pts"], s["total"] - s["home_pts"]])
        err = np.where(ok[:, None], tgt - pts, 0.0)
        if prev is not None:
            dd, dp = d - prev[0], pts - prev[1]
            if (dd ** 2).sum() > 0:
                slope[:] = np.clip((dp * dd).sum() / (dd ** 2).sum(), 15.0, 150.0)
        log(f"    anchor iteration {it}: max |error| {np.abs(err).max():.2f}, mean |error| {np.abs(err).mean():.3f} points")
        if np.abs(err).max() < F2.TOL or it == F2.ITERS:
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
    SL.build(log=lambda *a: None)          # snap slots, exit games out of the history where participation exists
    if saturday:
        U.ROLES[0] = SL.OUT
    else:
        TU.build(log=lambda *a: None)
        U.ROLES[0] = TU.OUT
    log(f"v2.2 {'Saturday' if saturday else 'Tuesday'} week {week}: {games.height} games; roles {U.ROLES[0].name} "
        f"({time.time() - t0:.0f} s)")
    gids = games["game_id"].to_list()
    qbr, _ = F2.qb_starters(games, season, week, log)
    st = U.starters(gids)
    sp = F2.slot_players(gids, st)
    if saturday:                            # re-simulate only games with an Out / Doubtful / Questionable slot player
        inj = pl.read_parquet(D.RAW / "injuries" / f"{season}.parquet").filter(pl.col("week") == week)
        flagged = sp.join(inj.select(pl.col("gsis_id").alias("player_id"), "report_status"), on="player_id").filter(
            pl.col("report_status").is_in(["Out", "Doubtful", "Questionable"]))
        out_now = set(inj.filter(pl.col("report_status").is_in(["Out", "Doubtful"]))["gsis_id"].to_list())
        if not TU.OUT.exists():             # a fresh checkout whose first run is a Saturday (no Tuesday table yet)
            TU.build(log=lambda *a: None)
            log(f"  built {TU.OUT.name} (no Tuesday run yet in this checkout)")
        tue = pl.read_parquet(TU.OUT).filter(pl.col("game_id").is_in(gids) & pl.col("player_id").is_in(list(out_now)))
        changed = set(flagged["game_id"].to_list()) | set(tue["game_id"].to_list())
        games = games.filter(pl.col("game_id").is_in(list(changed)))
        log(f"  Saturday: {games.height} games with an Out / Doubtful / Questionable slot player")
        if games.height == 0:
            return None
        gids = games["game_id"].to_list()
        st, sp = st.filter(pl.col("game_id").is_in(gids)), sp.filter(pl.col("game_id").is_in(gids))
    cfg = tomllib.load(open(CONFIG, "rb"))
    P = Params(CONFIG)
    R, info = S.game_inputs(games, cfg, today)
    shift, gap, chg = F2.live_qb_term(games, cfg, st, log)
    R = R.copy()
    R[:, :, S.RCOLS.index("off_pass")] += shift
    data = U.Data(U.cutoffs(), log=lambda *a: None)
    inp = Inputs(games, data, season, seed + week + (500 if saturday else 0), log)
    del data
    po = (games["game_type"] != "REG").to_numpy()
    G = games.height
    sp_ = games["spread_line"].cast(pl.Float64).to_numpy()
    tl = games["total_line"].cast(pl.Float64).to_numpy()
    th, ta = (tl + sp_) / 2, (tl - sp_) / 2
    t1 = time.time()
    dsh, err = anchor(P, R, games, inp, th, ta, po, seed + week, log)
    log(f"  anchor solved in {time.time() - t1:.0f} s")
    Ra = R.copy()
    for c in ("off_pass", "off_run"):
        Ra[:, :, S.RCOLS.index(c)] += dsh
    td_cal = {k: v for k, v in tomllib.loads(S3.read_text()).get("td_calibration", {}).items() if k in F1.PROP_SLOTS}
    rows, prow = [], []
    plays = np.full((G, 2), np.nan)
    ht_, at_ = games["home_team"].to_list(), games["away_team"].to_list()

    def keep(gi, team, player):
        for j, i in enumerate(gi):
            plays[i] = team[j, :, :, TS["plays"]].mean(0)
            ex = inp.last_exit[int(i)]
            for side, t in ((0, ht_[i]), (1, at_[i])):
                for slot in F1.PROP_SLOTS:
                    who = sp.filter((pl.col("game_id") == gids[i]) & (pl.col("team") == t) & (pl.col("slot") == slot))
                    k_ = SLOTS.index(slot)
                    x = player[j, :, side, k_]
                    pa = inp.p_active((gids[i], t), slot)
                    act = ex[:, side, k_] > 0
                    if pa < 1.0 and act.sum() >= 100:
                        x = x[act]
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
    s = F2.summary(run(P, Ra, games, inp, sims, seed + week + 1, po, keep=keep))
    log(f"  final {G} games x {sims} sims in {time.time() - t2:.0f} s; total {time.time() - t0:.0f} s")
    sd = dict(zip(zip(st["game_id"], st["team"]), st["qb"]))
    gm = games.select("game_id", "season", "week", "gday", "home_team", "away_team", "spread_line", "total_line").with_columns(
        anc_wp=pl.Series(s["wp"]), anc_margin=pl.Series(s["margin"]), anc_total=pl.Series(s["total"]),
        anc_home_pts=pl.Series(s["home_pts"]), anc_margin_sd=pl.Series(s["margin_sd"]), anc_total_sd=pl.Series(s["total_sd"]),
        plays_home=pl.Series(plays[:, 0]), plays_away=pl.Series(plays[:, 1]),
        shift_home=pl.Series(dsh[:, 0]), shift_away=pl.Series(dsh[:, 1]),
        anchor_err=pl.Series(err.max(1)), has_lines=pl.Series(np.isfinite(sp_) & np.isfinite(tl)),
        qb_change_home=pl.Series(chg[:, 0]), qb_change_away=pl.Series(chg[:, 1]),
        qb_gap_home=pl.Series(gap[:, 0]), qb_gap_away=pl.Series(gap[:, 1]),
        qb1_home=pl.Series([sd.get((g, h)) for g, h in zip(gids, ht_)], dtype=pl.Utf8),
        qb1_away=pl.Series([sd.get((g, a)) for g, a in zip(gids, at_)], dtype=pl.Utf8),
        **{f"{c}_{side}": pl.Series([dict(zip(zip(qbr["game_id"], qbr["team"]), qbr[c])).get((g, t)) for g, t in zip(gids, tm)],
                                     dtype=pl.Utf8) for side, tm in (("home", ht_), ("away", at_)) for c in ("depth_qb1", "regular_qb", "rule")})
    gm = gm.rename({f"rule_{x}": f"qb_rule_{x}" for x in ("home", "away")})
    return gm, pl.DataFrame(rows, infer_schema_length=None), pl.DataFrame(prow, infer_schema_length=None)


def save(gm, props, pct, season: int, week: int, stamp: dict, saturday: bool) -> list:
    d = OUT / str(season) / MODEL
    d.mkdir(parents=True, exist_ok=True)
    tag = f"week{week:02d}{'_sat' if saturday else ''}"
    out = []
    for df, name in ((gm, "games"), (props, "props"), (pct, "prop_pctl")):
        p = d / f"{tag}_{name}.csv"
        F2._save_one(df.with_columns(**{k: pl.lit(v) for k, v in stamp.items()}), p)
        out.append(p)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Forward track v2.2 predictions for one week")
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
        print(f"v2.2 files differ from frozen version {tag}: {diff}")
        return 1
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    res = predict(a.season, a.week, a.today, a.saturday, a.sims, only=a.games)
    if res is None:
        print("no games to predict")
        return 0
    gm, props, pct = res
    stamp = {"model": MODEL, "mode": "saturday" if a.saturday else "tuesday", "engine": tag, "frozen": ok,
             "commit": commit, "predicted_on": a.today.isoformat(), "sims": a.sims}
    print(gm.select("game_id", "spread_line", "total_line", "anc_margin", "anc_total", "anc_wp", "anchor_err",
                    "qb_change_home", "qb_change_away"))
    if not a.no_save:
        for p in save(gm, props, pct, a.season, a.week, stamp, a.saturday):
            print("saved", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
