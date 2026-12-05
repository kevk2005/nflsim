"""Forward track v2.1: v2 plus Stage 3 items 1-3 (docs/forward_v21_plan.md, approved 2026-12-05), run beside the
frozen v1 and v2 for the rest of the 2026 season and the playoffs.

    python -m nflsim.pbp_stage3.forward_v21 --week 15                  # Tuesday run
    python -m nflsim.pbp_stage3.forward_v21 --week 15 --saturday       # after Friday's final injury report
    python -m nflsim.pbp_stage3.forward_v21 --freeze pbp-forward-v2.1  # record the fingerprint (once, at the tag)

Model = v2 (forward_v2: QB rule and QB term, snap slots, calibrated plain shares, YAC / scramble / run shrink /
goal line, RB2 anytime-TD calibration, anchor rule) with the live configs of items 1-3:
- availability ([availability_live], 2019-24 without 2021): every RB1-2 / WR1-3 / TE1 is inactive at kickoff with
  P(inactive | no status) (Questionable on Saturday: [q_active]; Out / Doubtful leave the slots as in v2) and has
  the in-game exit hazard; an out player's shares go to the others in proportion with QB shares fixed;
- share calibration [usage_calibration_av_live] (other rates walk-forward, full-availability team-games);
- per-game share variation [share_noise_live]; per-game pass-call shift [pass_mix_live] (k = 1);
- item 1c (exit games out of the snap history) for 2016-25 only: no 2026 participation data and the snap-count
  stand-in failed its check (diagnostics/pbp_stage3_exit_proxy.md), so 2026 exit games stay in the history.
The draws (exits, share multipliers, pass shift) come from their own random streams per game, fixed across the
anchor iterations (common random numbers). Props of a slot player who may sit: over the sims where he is active
at kickoff (books void props of inactive players), p_active = his kickoff probability.

Frozen: config/forward_freeze_v21.json (SHA-256 of every file read). Outputs <FORWARD_OUT>/<season>/v2.1/, same
columns as v2; model = "v2.1". Saved rows are never overwritten.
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
from . import forward_v2 as F2
from . import pass_mix as PM
from . import share_noise as SN
from . import slots as SL
from . import td_calib as TC
from . import tuesday as TU
from . import usage as U

ROOT = D.ROOT
OUT = F2.OUT
CONFIG, S3 = F2.CONFIG, F2.S3
FREEZE = ROOT / "config" / "forward_freeze_v21.json"
SIMS, SEED = F2.SIMS, 2627
MODEL = "v2.1"
SECTIONS = {"availability": "availability_live", "calibration": "usage_calibration_av_live",
            "share_noise": "share_noise_live", "pass_mix": "pass_mix_live"}


def fingerprint() -> dict:
    return F2.fingerprint()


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


class Inputs(F2.Inputs):
    """v2's per-game usage pieces with the v2.1 calibration, plus availability / share noise / pass mix draws."""

    def __init__(self, games: pl.DataFrame, data: U.Data, season: int, seed: int, log=print):
        gids = games["game_id"].to_list()
        t0 = time.time()
        excl = AV.unavailable([s for s in (season - 2, season - 1)
                               if (D.RAW / "participation" / f"{s}.parquet").exists()])
        other = U.other_rates(data, last=season, exclude=excl)
        self.us = U.game_usage(gids, "plain", data=data, other={season: other[season]}, cal_section=SECTIONS["calibration"])
        from . import goal_line as GL
        from . import qb_scramble as QS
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
        # v2.1 additions
        self.av = AV.game_inputs(games, roles_path=U.ROLES[0], section=SECTIONS["availability"])
        self.repl = AV.repl_matrix(SECTIONS["availability"])
        self.conc = SN.concentration(SECTIONS["share_noise"])
        pm = PM.config(SECTIONS["pass_mix"])
        self.pm_k, self.pm_sigma = float(pm["k"]), float(pm["sigma"])
        self.seed = seed
        self.last_exit: dict[int, np.ndarray] = {}
        log(f"  usage inputs {time.time() - t0:.0f} s; other rate {np.round(self.other, 4)}; "
            f"team-games without usage rows: {len(self.missing)}; pass shift sigma {self.pm_sigma:.4f}")

    def p_active(self, key, slot: str) -> float:
        return float(self.av.get(key, (np.ones(len(SLOTS)), None))[0][SLOTS.index(slot)])

    def block(self, games: pl.DataFrame, gi: np.ndarray, sims: int, inactive: dict | None = None) -> dict:
        u = super().block(games, gi, sims, None)
        gid, ht, at = games["game_id"].to_list(), games["home_team"].to_list(), games["away_team"].to_list()
        ex, sh = [], []
        self.last_exit = {}
        for j, i in enumerate(gi):
            keys = ((gid[i], ht[i]), (gid[i], at[i]))
            gk = int(hashlib.sha256(gid[i].encode()).hexdigest()[:8], 16)      # stream id per game (stable)
            r_ex = np.random.default_rng([self.seed, 7, gk, sims])
            e = np.stack([AV.draw_exit(*self.av.get(k, (np.ones(len(SLOTS)), np.zeros(len(SLOTS)))), sims, r_ex)
                          for k in keys], axis=1)
            ex.append(e)
            self.last_exit[int(i)] = e
            r_sn = np.random.default_rng([self.seed, 11, gk, sims])
            sl = slice(j * sims, (j + 1) * sims)
            for s_, k in enumerate(keys):
                c_, t_ = SN.draw(self.us[k]["car"], self.us[k]["tgt"], sims, r_sn, self.conc)
                u["car"][sl, s_], u["tgt"][sl, s_] = c_, t_
            sh.append(PM.draw_shift(self.pm_sigma, sims, np.random.default_rng([self.seed, 13, gk, sims])))
        u["exit"] = np.concatenate(ex)
        u["repl"] = self.repl
        u["pm_k"] = self.pm_k
        u["pm_shift"] = np.concatenate(sh)
        return u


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
    log(f"v2.1 {'Saturday' if saturday else 'Tuesday'} week {week}: {games.height} games; roles {U.ROLES[0].name} "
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
    dsh, err = F2.anchor(P, R, games, inp, th, ta, po, seed + week, log)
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
    s = F2.summary(F2.run(P, Ra, games, inp, sims, seed + week + 1, po, keep=keep))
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
    ap = argparse.ArgumentParser(description="Forward track v2.1 predictions for one week")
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
        print(f"v2.1 files differ from frozen version {tag}: {diff}")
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
