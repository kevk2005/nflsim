"""Stage 2: fit the team-strength and tendency terms ([team_terms]) on 2019-2024 plays.

    python -m nflsim.pbp_engine.team_fit --config config/pbp_engine.toml      # rewrites [team_terms] only

Every term is fitted with the config's own Stage 1 model held fixed as the offset, on plays from TERM_SEASONS
(2019-2024; user decision 2026-12-03: nothing from the 2025-26 holdout is used to fit or tune these terms).
A term uses the seasons in that window that have the data its Stage 1 model needs:
  - pass plays (pressure, dropback outcome, throw result, air yards, YAC) and run yards need FTN charting
    (pass type, blitz, QB sneaks): 2022-2024; pressure and dropback outcome also need was_pressure on sacks
    and scrambles, which the 2022 participation data lacks: 2023-2024
  - play call, 4th downs and pace: 2019-2024
Ratings and tendencies for each play are the walk-forward pregame values (games before that game only).
Plays are loaded one season at a time (memory).
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib
from pathlib import Path

import numpy as np
import polars as pl

from . import data as D
from . import team_ratings as TR
from . import team_tendencies as TN
from . import team_terms as TT
from .features import SITU_NAMES, URG_NAMES, air_feats, urgency  # noqa: F401
from .fit import (N_SG, SLOT_GROUP, _np, ay_bucket, need_bucket, onehot, prepare_season, situ_of, zone4, zone7)

TERM_SEASONS = list(range(2019, 2025))
TAIL = {"run_yards": 10, "air_yards": 20, "yac": 10}   # big-play thresholds the tilt's stretch is matched on
DATA_BEFORE = dt.date(2025, 3, 1)          # end of the 2024 season: no 2025 game reaches any input
if TR.WF_SEASON:          # walk-forward split (see team_ratings.WF_SEASON): terms on the 3 prior seasons only
    TERM_SEASONS = list(range(TR.WF_SEASON - 3, TR.WF_SEASON))
    DATA_BEFORE = dt.date(TR.WF_SEASON, 3, 1)


# --------------------------------------------------------------------------- inputs
def _side_params(cfg):
    from .stage2 import _side_params as sp
    return sp(cfg)


def _tend_tuned(cfg):
    from .stage2 import _tend_tuned as tt
    return tt(cfg)


def tables(cfg: dict):
    """Walk-forward rating and tendency tables covering every game before DATA_BEFORE."""
    rtab = TR.build_table(_side_params(cfg), before=DATA_BEFORE)
    obs = TN.load_observations(DATA_BEFORE, cfg)
    ttab = TN.add_league_pace(TN.build_table(obs, _tend_tuned(cfg)), obs, cfg.get("team_terms", {}).get("league_pace"))
    return rtab, ttab


def _rating_F(frame, rtab, run_first=False):
    rp, rr, hm, ok = TT.attach(frame, rtab)
    F = np.column_stack([rr, rp, hm] if run_first else [rp, rr, hm])
    return F, ok


def extract(d: pl.DataFrame, cfg: dict, rtab: pl.DataFrame, ttab: pl.DataFrame) -> dict:
    """Per-term arrays for one season of prepared plays (same definitions as fit.build)."""
    out: dict = {}
    # ---- play call
    calls = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                     & (pl.col("aborted_play").fill_null(0) == 0))
    is_db = np.where(calls["kind"].is_in(["np_pass"]).to_numpy(), 1,
                     np.where(calls["kind"].is_in(["np_run"]).to_numpy(), 0, _np(calls, "qb_dropback"))).astype(int)
    Xc = np.column_stack([situ_of(calls), urgency(_np(calls, "sd"), _np(calls, "qtr"), _np(calls, "clock"),
                                                  _np(calls, "down"))])
    tc, okc = TN.attach(calls, ttab)
    Fc, okr = _rating_F(calls, rtab)
    Lc = TT.late_call_features(_np(calls, "qtr"), _np(calls, "clock"), _np(calls, "sd"), _np(calls, "yl"))
    out["call_pass"] = {"X": Xc, "y": is_db, "proe": tc["proe"], "F": Fc, "L": Lc, "ok": okc & okr,
                        "game_id": calls["game_id"].to_numpy(), "posteam": calls["posteam"].to_numpy()}
    # ---- 4th down
    f4 = d.filter((pl.col("down") == 4) & pl.col("kind").is_in(
        ["pass", "run", "np_pass", "np_run", "punt", "np_punt", "fg", "np_fg"]))
    k4 = f4["kind"].to_numpy()
    y4 = np.where(np.isin(k4, ["punt", "np_punt"]), 1, np.where(np.isin(k4, ["fg", "np_fg"]), 2, 0))
    fg_dist = _np(f4, "yl") + 18
    X4 = np.column_stack([situ_of(f4), np.clip(fg_dist - 50, 0, None) / 10, fg_dist >= 60])
    t4, ok4 = TN.attach(f4, ttab)
    L4 = TT.late_fg_features(_np(f4, "qtr"), _np(f4, "clock"), _np(f4, "sd"), _np(f4, "yl"))
    out["fourth_down"] = {"X": X4, "y": y4, "F": np.column_stack([t4["fourth"], L4]), "ok": ok4}
    # ---- pace
    pf, pkeys, prun = TN.pace_frame(d, cfg)
    tp, okp = TN.attach(pf, ttab)
    out["runoff"] = {"keys": pkeys, "y": prun, "F": tp["pace"][:, None], "ok": okp}

    if "is_screen_pass" not in d.columns or d["is_screen_pass"].is_null().all():
        return out
    # ---- dropbacks (FTN seasons)
    db = d.filter((pl.col("qb_dropback") == 1) & pl.col("kind").is_in(["pass", "run"]) & pl.col("down").is_not_null()
                  & ~pl.col("two_pt"))
    dbf = db.filter(pl.col("is_screen_pass").is_not_null())
    ptype = np.where(dbf["is_screen_pass"].fill_null(False).to_numpy(), 2,
                     np.where(dbf["is_rpo"].fill_null(False).to_numpy(), 3,
                              np.where(dbf["is_play_action"].fill_null(False).to_numpy(), 1, 0)))
    Xs = situ_of(dbf)
    blitz = (dbf["n_blitzers"].fill_null(0).to_numpy() > 0).astype(int)
    mz = dbf["defense_man_zone_type"].fill_null("").to_numpy()
    cov = dbf["defense_coverage_type"].fill_null("").to_numpy()
    has_mz = np.isin(mz, ["MAN_COVERAGE", "ZONE_COVERAGE"])
    man = (mz == "MAN_COVERAGE").astype(int)
    has_sh = np.isin(cov, list(D.SINGLE_HIGH | D.TWO_HIGH))
    sh = np.isin(cov, list(D.SINGLE_HIGH)).astype(int)
    pgrp = D.personnel_group(dbf["n_rb"].fill_null(1).to_numpy(), dbf["n_te"].fill_null(1).to_numpy(),
                             dbf["n_wr"].fill_null(3).to_numpy())
    F_db, ok_db = _rating_F(dbf, rtab)
    out["pass_type"] = {"X": np.column_stack([Xs, onehot(pgrp, 7)]), "y": ptype, "F": F_db, "ok": ok_db}
    sk = dbf.filter(pl.col("sack") == 1)
    pr_ok = sk.height > 0 and sk["was_pressure"].is_not_null().mean() >= 0.5
    has_pr = dbf["was_pressure"].is_not_null().to_numpy() & has_mz & has_sh & pr_ok
    pres = dbf["was_pressure"].fill_null(False).to_numpy().astype(int)
    Xpr = np.column_stack([Xs, blitz, man, sh, onehot(ptype, 4)])
    out["pressure"] = {"X": Xpr, "y": pres, "F": F_db, "ok": has_pr & ok_db}
    sack = _np(dbf, "sack") == 1
    scr = _np(dbf, "qb_scramble") == 1
    no_tgt = (dbf["receiver_player_id"].is_null().to_numpy() & (dbf["kind"] == "pass").to_numpy()
              & (_np(dbf, "incomplete_pass") == 1))
    taway = (dbf["is_throw_away"].fill_null(False).to_numpy() | no_tgt) & ~sack & ~scr
    yo = np.where(sack, 1, np.where(scr, 2, np.where(taway, 3, 0)))
    Xo = np.column_stack([Xs, pres, blitz, man, onehot(ptype, 4)])
    out["dropback"] = {"X": Xo, "y": yo, "F": F_db, "ok": has_pr & ok_db}
    # ---- throws (targeted passes)
    thr = dbf.with_columns(ptype=pl.Series(ptype), pres=pl.Series(pres), blitz=pl.Series(blitz),
                           man=pl.Series(man), sh=pl.Series(sh), has_cov=pl.Series(has_mz & has_sh
                                                                                   & dbf["was_pressure"].is_not_null().to_numpy()))
    thr = thr.filter((pl.col("sack") == 0) & (pl.col("qb_scramble") == 0) & ~pl.Series(taway)
                     & pl.col("air_yards").is_not_null() & (pl.col("rec_slot") >= 2))
    ay = _np(thr, "air_yards")
    yl_t = _np(thr, "yl")
    sgrp = SLOT_GROUP[thr["rec_slot"].to_numpy()]
    pt = thr["ptype"].to_numpy()
    yt = np.where(_np(thr, "interception") == 1, 2, np.where(_np(thr, "complete_pass") == 1, 0, 1))
    Xt = np.column_stack([situ_of(thr), air_feats(ay, yl_t), thr["pres"].to_numpy(), thr["blitz"].to_numpy(),
                          thr["man"].to_numpy(), thr["sh"].to_numpy(), onehot(pt, 4), onehot(sgrp, N_SG)])
    F_t, ok_t = _rating_F(thr, rtab)
    hc = thr["has_cov"].to_numpy()
    out["throw"] = {"X": Xt, "y": yt, "F": F_t, "ok": hc & ok_t}
    out["air_yards"] = {"keys": np.column_stack([sgrp, pt, zone4(yl_t), need_bucket(_np(thr, "down"), _np(thr, "togo"))]),
                        "y": ay, "yl": yl_t, "F": F_t, "ok": ok_t}
    comp = thr.filter(pl.col("complete_pass") == 1)
    cay = _np(comp, "air_yards")
    yac = _np(comp, "yards_after_catch")
    yl_c = _np(comp, "yl")
    F_c, ok_c = _rating_F(comp, rtab)
    out["yac"] = {"keys": np.column_stack([SLOT_GROUP[comp["rec_slot"].to_numpy()], comp["ptype"].to_numpy(), ay_bucket(cay)]),
                  "y": yac, "cap": yl_c - cay, "censored": (_np(comp, "touchdown") == 1) & (cay < yl_c), "F": F_c, "ok": ok_c}
    # ---- runs
    runs = d.filter((pl.col("kind") == "run") & (pl.col("qb_scramble") == 0) & pl.col("down").is_not_null()
                    & (pl.col("aborted_play").fill_null(0) == 0))
    rs_ = runs["rush_slot"].to_numpy()
    sneak = runs["is_qb_sneak"].fill_null(False).to_numpy()
    rtype = np.where(sneak, 2, np.where(np.isin(rs_, [0, 1]), 1, np.where(rs_ >= 6, 3, 0)))
    ry = _np(runs, "yards_gained")
    yl_r = _np(runs, "yl")
    run_td = (_np(runs, "touchdown") == 1) & (runs["td_team"] == runs["posteam"]).fill_null(False).to_numpy() & (ry >= yl_r)
    F_r, ok_r = _rating_F(runs, rtab, run_first=True)
    out["run_yards"] = {"keys": np.column_stack([rtype, zone7(yl_r), (_np(runs, "togo") <= 2).astype(int)]),
                        "y": ry, "cap": yl_r, "censored": run_td, "F": F_r, "ok": ok_r}
    return out


def collect(cfg: dict, seasons=TERM_SEASONS, log=print) -> dict:
    """Arrays for every term, stacked over seasons (each array filtered to rated plays)."""
    rtab, ttab = tables(cfg)
    parts: dict = {}
    for s in seasons:
        d = prepare_season(s, DATA_BEFORE)
        ex = extract(d, cfg, rtab, ttab)
        del d
        for name, a in ex.items():
            ok = a["ok"]
            parts.setdefault(name, []).append({k: (v[ok] if isinstance(v, np.ndarray) and len(v) == len(ok) else v)
                                               for k, v in a.items() if k != "ok"} | {"season": np.full(int(ok.sum()), s)})
        log(f"  {s}: " + ", ".join(f"{k} {int(v['ok'].sum())}" for k, v in ex.items()))
    return {name: {k: np.concatenate([p[k] for p in ps]) for k in ps[0]} for name, ps in parts.items()}


# --------------------------------------------------------------------------- fitting
def home_penalties(seasons=TERM_SEASONS) -> dict:
    """Home-field effect on penalty rates (scrimmage snaps, non-neutral regular-season games): log of the rate
    when the offense is at home over the rate when it is away, for fouls by the offense and by the defense.
    The engine multiplies each foul rate by exp(+-log_ratio / 2), so the league average is unchanged."""
    cols = ["game_id", "season_type", "home_team", "posteam", "defteam", "play_type", "penalty", "penalty_team", "down"]
    fr = []
    for s in seasons:
        p = pl.read_parquet(D.RAW / "pbp" / f"{s}.parquet", columns=cols)
        sch = pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet", columns=["game_id", "location"])
        fr.append(p.filter((pl.col("season_type") == "REG") & pl.col("play_type").is_in(["pass", "run", "no_play"])
                           & pl.col("down").is_not_null()).join(sch, on="game_id"))
    d = pl.concat(fr).filter(pl.col("location") != "Neutral")
    pen, pt = pl.col("penalty").fill_null(0) == 1, pl.col("penalty_team").fill_null("")
    d = d.with_columns(home=(pl.col("posteam") == pl.col("home_team")), o=(pen & (pt == pl.col("posteam"))).cast(int),
                       df=(pen & (pt == pl.col("defteam"))).cast(int))
    out = {}
    for col, nm in (("o", "off"), ("df", "def")):
        h, a = d.filter(pl.col("home"))[col], d.filter(~pl.col("home"))[col]
        out[f"{nm}_log_ratio"] = round(float(np.log(h.mean() / a.mean())), 5)
        out[f"{nm}_se"] = round(float(np.sqrt(1 / h.sum() + 1 / a.sum())), 5)
    out["seasons"] = list(seasons)
    out["note"] = ("log(foul rate with the offense at home / with it away): off = fouls by the offense, def = fouls by "
                   "the defense (so home defenses foul less when def > 0). Pre-snap, live-ball and DPI rates.")
    return out


def fit_terms(cfg: dict, data: dict | None = None, seasons=TERM_SEASONS, log=print) -> dict:
    # league pace level first: the pace feature of the runoff term includes it (same as in the engine inputs)
    lp = TN.tune_league_pace(TN.load_observations(DATA_BEFORE, cfg))
    log(f"  league pace: K {lp['K']}, prior {lp['prior']}, skill {lp['skill_vs_tables']}")
    cfg = {**cfg, "team_terms": {**cfg.get("team_terms", {}), "league_pace": lp}}
    data = data or collect(cfg, seasons, log=log)
    terms: dict = {"features": TT.FEATS, "fit_window": [min(seasons), max(seasons)],
                   "note": "pass / run matchup = offense + defense rating (EPA/play); pass models see [pass matchup, "
                           "run matchup, home], run yards [run matchup, pass matchup, home]; home = +1 offense at home, "
                           "-1 away, 0 neutral. Fitted on 2019-2024 plays (seasons with the needed data) with the Stage 1 "
                           "model held fixed as an offset."}
    used = {}
    for nm in ("pass_type", "pressure", "dropback", "throw"):
        a = data[nm]
        terms[nm] = TT.fit_logit_offset(a["X"], cfg[nm]["coef"], a["y"], a["F"])
        used[nm] = sorted(set(a["season"].tolist()))
    for nm in ("air_yards", "yac", "run_yards"):
        a = data[nm]
        # caps as in the engine: air yards at most 9 yards deep in the end zone (and not behind the own goal
        # line); YAC and runs stop at the goal line. YAC rows with no room (catch at/over the goal line) drop.
        if nm == "air_yards":
            cap, floor = a["yl"] + 9, -(100 - a["yl"]) + 1
        else:
            cap, floor = a["cap"], None
        k = cap > 0
        # start from the normal-score least-squares tilt (no stretch), then match the moments
        g0 = TT.fit_tilt(cfg[nm], a["keys"][k], a["y"][k], a["F"][k], censored=a.get("censored")[k] if "censored" in a else None)
        terms[nm] = TT.fit_tilt_mean(cfg[nm], a["keys"][k], a["y"][k].astype(float), a["F"][k], cap=cap[k],
                                     floor=None if floor is None else floor[k], tail=TAIL[nm],
                                     names=TT.FEATS_RUN if nm == "run_yards" else None, start=g0["gamma"] + [0.0])
        used[nm] = sorted(set(a["season"].tolist()))
    a = data["call_pass"]
    # play call: the team's pass-rate tendency plus the game's matchups (teams lean toward the play type the
    # matchup favors), fitted jointly; game script is in the Stage 1 offset (score, clock, situation)
    terms["call_pass"] = TT.fit_logit_offset(a["X"], cfg["call_pass"]["coef"], a["y"],
                                             np.column_stack([a["proe"], a["F"], a["L"]]),
                                             names=["proe"] + TT.FEATS + TT.LATE_CALL)
    terms["call_pass"]["note"] = ("proe and the matchups need team ratings; the late close-game indicators apply in "
                                  "every game (see team_terms.late_call_features)")
    a = data["fourth_down"]
    terms["fourth_down"] = TT.fit_logit_offset(a["X"], cfg["fourth_down"]["coef"], a["y"], a["F"], names=["fourth"] + TT.LATE_FG)
    terms["fourth_down"]["note"] = ("fourth = team 4th-down aggressiveness (needs ratings); the late-FG indicators "
                                    "apply in every game (Q4, inside the opp 40; see team_terms.late_fg_features)")
    a = data["runoff"]
    terms["runoff"] = TT.fit_tilt(cfg["clock"]["runoff"], a["keys"], a["y"], a["F"], names=["pace"])
    terms["runoff"]["note"] = "normal running-clock runoff only (not out of bounds or the end-of-half table)"
    for nm in ("call_pass", "fourth_down", "runoff"):
        used[nm] = sorted(set(data[nm]["season"].tolist()))
    terms["league_pace"] = lp
    terms["home_penalties"] = home_penalties(seasons)
    used["home_penalties"] = list(seasons)
    terms["seasons_used"] = used
    terms["fit_date"] = dt.date.today().isoformat()
    return terms


def write_terms(path: Path, terms: dict) -> None:
    """Replace the [team_terms] section of a config file, leaving every other section unchanged."""
    from .tomlw import dumps
    text = path.read_text(encoding="utf-8")
    head = "".join(ln for ln in text.splitlines(keepends=True)[:10] if ln.startswith("#"))
    cfg = tomllib.loads(text)
    cfg["team_terms"] = terms
    path.write_text(head + ("\n" if head else "") + dumps(cfg), encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="fit [team_terms] on 2019-2024")
    ap.add_argument("--config", action="append", help="config file(s) to update (default: main + both holdouts)")
    a = ap.parse_args(argv)
    from .stage2 import HOLDOUT_CFG
    from .fit import CONFIG
    paths = [Path(p) for p in a.config] if a.config else [CONFIG, HOLDOUT_CFG[2025], HOLDOUT_CFG[2026]]
    for p in paths:
        cfg = tomllib.load(open(p, "rb"))
        print(p)
        terms = fit_terms(cfg)
        write_terms(p, terms)
        print("  ", {k: v.get("beta", v.get("gamma")) for k, v in terms.items() if isinstance(v, dict) and "n" in v})


if __name__ == "__main__":
    main()
