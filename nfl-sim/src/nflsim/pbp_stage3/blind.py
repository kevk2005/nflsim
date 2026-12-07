"""Blind 2026 predictions (user 2026-12-06): v2.2 (pbp-v2.2-method = shared factor 0.047 + CU[12]) for every 2026
regular-season game in weeks 1-13, made before any prop line for these games is read.

    python -m nflsim.pbp_stage3.blind run --mode anchored              # weeks 1-13, anchored to the game lines
    python -m nflsim.pbp_stage3.blind run --mode unanchored            # weeks 7-11, no anchor shift
    python -m nflsim.pbp_stage3.blind lock                             # write the locked prediction files

Model and inputs = the v2.2 path checked on the 2025-26 holdout (remeasure variant plain_av_dir_pm_gs4_cu12_rs,
NFLSIM_S3_HOLDOUT=2026): game-level config = config/holdout/pbp_engine_2026.toml (fit on 2023-25, no 2026 game in any
fit); Stage 3 settings fit on 2019-24 or earlier; team ratings / tendencies, usage shares, snap slots, QB ratings,
goal line and scramble inputs walk-forward per game (earlier games only). Pregame facts only: depth chart as of
before gameday minus Out / Doubtful players (roles table), the week's final injury report (availability draws:
P(inactive | status), in-game exits), the starting QB (the game's actual starter = the named starter for played games;
depth-chart QB1 for today's unplayed games). No snap counts, usage or results of the game itself. Anchored: one
offense shift per team so the sim's mean points match the game's spread / total (schedule lines, as live runs);
unanchored: shift 0, the model's own picture. 1000 sims per game.

Outputs (run): diagnostics/stage3/blind/<mode>/dist_<game_id>.pkl per game. lock: forward_test/2026/blind/
predictions_<mode>.parquet (one row per game x team x player x stat: values and counts of the full simulated
distribution over the sims where the player is active at kickoff, p_active) and games_<mode>.parquet (win chance,
mean score, team totals), plus lock.json (time, code commit, inputs). Commit + tag pbp-blind-2026-w01-13.
"""
from __future__ import annotations

import os

os.environ.setdefault("NFLSIM_S3_HOLDOUT", "2026")        # before backtest is imported (here and in workers)

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import polars as pl  # noqa: E402

from nflsim.pbp_engine import stage2 as S  # noqa: E402
from nflsim.pbp_engine.data import ROOT  # noqa: E402
from nflsim.pbp_engine.engine import PS, SLOTS, TS  # noqa: E402

from . import backtest as B  # noqa: E402
from . import engine3 as E3  # noqa: E402
from . import remeasure as RM  # noqa: E402
from . import usage as U  # noqa: E402

assert B.HOLDOUT == 2026
SIMS = 1000
WEEKS = {"anchored": (1, 13), "unanchored": (7, 11)}
VARIANT = {"anchored": "plain_av_dir_pm_gs4_cu12_bla_rs", "unanchored": "plain_av_dir_pm_gs4_cu12_blu_rs"}
DIST_DIR = ROOT / "diagnostics" / "stage3" / "blind"
LOCK_DIR = ROOT / "forward_test" / "2026" / "blind"
# v2 (user 2026-12-06, input-bug fix; NFLSIM_BLIND_FIX=1, set before import so workers see it): the 2026 pregame
# player set drops players whose weekly roster status is not ACT (reserve lists incl. IR / PUP / suspension, game-day
# inactives, practice squad, cut) and everyone Out / Doubtful on the current final injury report (stage3/
# roster_status.py). Every reader of the snap-slot table (usage eval rows, touch slot classes, availability draws)
# uses the corrected table; its non-2026 rows are identical to stage3_roles.parquet. No model parameter changed.
FIX = os.environ.get("NFLSIM_BLIND_FIX") == "1"
if FIX:
    from . import roster_status as RS  # noqa: E402
    from . import slots as SL  # noqa: E402
    SL.OUT = RS.SLOTS_FIX
    U.ROLES[0] = RS.SLOTS_FIX
    DIST_DIR = ROOT / "diagnostics" / "stage3" / "blind_v2"
    LOCK_DIR = ROOT / "forward_test" / "2026" / "blind_v2"
# 2026 BACKTEST (user 2026-12-06; run after the games, not blind; report only, nothing tuned on 2026):
# NFLSIM_BACKTEST=v22refit -> v2.2 method on the 2023-25 refit with corrected 2025 availability
# (config/holdout/pbp_engine_2026_v22.toml); =v21 -> the v2.1 model (variant plain_av_dir_pm_rs, as in the holdout
# check) on its own game config (config/holdout/pbp_engine_2026.toml). Both with the corrected 2026 player set.
BACKTEST = os.environ.get("NFLSIM_BACKTEST") or None
if BACKTEST:
    assert FIX and BACKTEST in ("v22refit", "v21", "v22refit_c1", "v22refit_c2", "v1", "wf26", "wf26_j2"),         "backtest needs NFLSIM_BLIND_FIX=1 and v22refit / v21 / v22refit_c1 / v22refit_c2 / v1"
    if BACKTEST.startswith("v22refit"):
        B.CFG = S.HOLDOUT_CFG[2026] = ROOT / "config" / "holdout" / "pbp_engine_2026_v22.toml"
    if BACKTEST in ("v22refit_c1", "v22refit_c2"):
        # v2.3 step 2 (docs/v23_catch_rate_plan.md): v2.2 refit + V1 target counting fix + C1 / C2, holdout split
        # values from config [catch_rate_v23].ho (fit on the 2025 holdout run; nothing from 2026)
        _tok = {"v22refit_c1": "_tf_cr4", "v22refit_c2": "_tf_ta_cr5"}[BACKTEST]
        VARIANT = {m: v.replace("_cu12_", "_cu12" + _tok + "_") for m, v in VARIANT.items()}
    elif BACKTEST in ("wf26", "wf26_j2"):
        # Phase B props scoreboard (user 2026-12-07; report only): the 2026 walk-forward split (NFLSIM_WF_SEASON=2026:
        # engine and Stage 3 configs fit on 2023-25, rule v2.4 shared fixed constants). wf26 = baseline v2.2 + V1;
        # wf26_j2 = + J2 (completion intercepts and refit YAC shift from the split's [joint_v24], fit on 2023-25).
        assert os.environ.get("NFLSIM_WF_SEASON") == "2026", "wf26 backtests need NFLSIM_WF_SEASON=2026"
        S.HOLDOUT_CFG[2026] = B.CFG          # the split engine config wherever the 2026 holdout config is read
        _tok = {"wf26": "_tf", "wf26_j2": "_tf_cr7_yj2"}[BACKTEST]
        VARIANT = {m: v.replace("_cu12_", "_cu12" + _tok + "_") for m, v in VARIANT.items()}
    elif BACKTEST == "v21":
        VARIANT = {"anchored": "plain_av_dir_pm_rs", "unanchored": "plain_av_dir_pm_rs"}
    elif BACKTEST == "v1":
        # reference run (user 2026-12-06): the frozen v1 engine (remeasure model v1 = usage None; pbp_engine code
        # differs from pbp-forward-v1 only by the off-by-default target fix) on v2.1's game config, same walk-forward
        # ratings, anchors and corrected 2026 player-to-slot mapping as the v2.1 / v2.2 backtests
        VARIANT = {"anchored": "v1_rs", "unanchored": "v1_rs"}
    DIST_DIR = ROOT / "diagnostics" / "stage3" / f"backtest_{BACKTEST}"
    LOCK_DIR = DIST_DIR / "predictions"
INPUT_AS_OF = dt.date(2026, 12, 8)          # data cutoff for the ratings tables (walk-forward per game anyway)
QB_STATS = ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds", "rush_td"]
SKILL_STATS = ["rush_att", "rush_yds", "rush_td", "targets", "rec", "rec_yds", "rec_td"]
TEAM = {"plays": lambda t: t[:, TS["dropbacks"]] + t[:, TS["designed_runs"]],
        "pass_att": lambda t: t[:, TS["pass_att"]], "sacks": lambda t: t[:, TS["sacks"]],
        "dropbacks": lambda t: t[:, TS["dropbacks"]], "rush_att": lambda t: t[:, TS["rush_att"]],
        "designed_runs": lambda t: t[:, TS["designed_runs"]],
        "pass_yds_net": lambda t: t[:, TS["pass_yds"]] - t[:, TS["sack_yds"]], "rush_yds": lambda t: t[:, TS["rush_yds"]],
        "total_yds": lambda t: t[:, TS["pass_yds"]] - t[:, TS["sack_yds"]] + t[:, TS["rush_yds"]],
        "turnovers": lambda t: t[:, TS["ints"]] + t[:, TS["fumbles_lost"]], "ints": lambda t: t[:, TS["ints"]],
        "fumbles_lost": lambda t: t[:, TS["fumbles_lost"]], "points": lambda t: t[:, TS["points"]]}
Q = [0.1, 0.25, 0.5, 0.75, 0.9]


def games_for(mode: str) -> pl.DataFrame:
    a, b = WEEKS[mode]
    g = S.schedule([2026], types=("REG",), played=False)
    return g.filter(pl.col("week").is_between(a, b))


def _inputs_override(mode: str):
    """backtest.inputs for the blind game set (played and today's unplayed games)."""
    import tomllib

    def inputs():
        cfg = tomllib.load(open(B.CFG, "rb"))
        games = games_for(mode)
        R, info = S.game_inputs(games, cfg, INPUT_AS_OF)
        return cfg, games, R, info
    return inputs


def _hist(x: np.ndarray) -> tuple[list, list]:
    v, c = np.unique(np.rint(x).astype(np.int64), return_counts=True)
    return v.tolist(), c.tolist()


def _wd(items, sims, flag):
    """Worker: same simulation as remeasure._w (ratings, usage and its random draws), but keeps every player's full
    distribution (over the sims where he is active at kickoff) and the team totals; written to DIST_DIR/<mode>."""
    seeds = np.concatenate([it[1] for it in items])
    Rr = RM._ratings(items, sims)
    usage = RM._build_usage(items, sims)
    r = E3.simulate(seeds=seeds, params=B._P, ratings=Rr, playoff=flag, log_sample=0, usage=usage)
    out_dir = DIST_DIR / os.environ["NFLSIM_BLIND_MODE"]
    out = []
    for k, it in enumerate(items):
        sl = slice(k * sims, (k + 1) * sims)
        P_, T_ = r.player[sl], r.team[sl]
        ex = usage["exit"][sl] if usage is not None and usage.get("exit") is not None else np.ones((sims, 2, len(SLOTS)))
        players = {}
        for side in (0, 1):
            for s in range(len(SLOTS)):
                act = ex[:, side, s] > 0
                if not act.any():
                    continue
                x = P_[act, side, s]
                stats = QB_STATS if s <= 1 else SKILL_STATS
                if not any(x[:, PS[st]].any() for st in stats):
                    continue
                d = {st: _hist(x[:, PS[st]]) for st in stats}
                d["td"] = _hist(x[:, PS["rush_td"]] + x[:, PS["rec_td"]])
                players[(side, s)] = {"p_active": float(act.mean()), "n_active": int(act.sum()), "dist": d}
        team = {}
        for side in (0, 1):
            for nm, f in TEAM.items():
                v = f(T_[:, side]).astype(float)
                team[(side, nm)] = [float(v.mean())] + [float(q) for q in np.quantile(v, Q)]
        m = r.margin[sl].astype(float)
        game = {"wp_home": float((m > 0).mean() + 0.5 * (m == 0).mean()), "margin_mean": float(m.mean()),
                "total_mean": float(r.total[sl].astype(float).mean()), "ot": float(r.ot[sl].mean()), "sims": sims}
        with open(out_dir / f"dist_{it[0]}.pkl", "wb") as f:
            pickle.dump({"gi": int(it[0]), "players": players, "team": team, "game": game}, f)
        out.append((it[0], [{}, {}]))
    return out


def run(mode: str, workers: int = 4) -> None:
    os.environ["NFLSIM_BLIND_MODE"] = mode
    (DIST_DIR / mode).mkdir(parents=True, exist_ok=True)
    B.inputs = _inputs_override(mode)
    B.OUT = DIST_DIR / "work" / mode if BACKTEST else DIST_DIR / "work"
    B.MODES = {**B.MODES, "screen": {**B.MODES["screen"], "sims": SIMS}}
    RM._w = _wd
    if mode == "unanchored":
        RM.solve_anchor = lambda games, R, po, pair, ex, log=print, mode="screen": (np.zeros((games.height, 2)), {})
    games = games_for(mode)
    print(f"blind {mode}: {games.height} games, weeks {WEEKS[mode]}, {SIMS} sims", flush=True)
    t0 = time.time()
    with B.make_pool(workers) as ex:
        RM.run_variant("ho", VARIANT[mode], "screen", ex)
    gids = games["game_id"].to_list()
    meta = {"mode": mode, "variant": VARIANT[mode], "game_ids": gids, "sims": SIMS, "runtime_s": round(time.time() - t0),
            "finished": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    (DIST_DIR / mode / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"runtime {time.time() - t0:.0f} s", flush=True)


def slot_players(gids: list[str]) -> dict:
    """(game_id, team, slot) -> player_id, as the usage model placed them (eval rows: snap-slot players + starting QB);
    an overflow slot with several players is marked None (its distribution is a sum)."""
    ev = U.Data(U.cutoffs(), log=lambda *a: None).eval_rows(gids)
    out = {}
    for g, t, p, s in zip(ev["game_id"], ev["team"], ev["player_id"], ev["slot"]):
        k = (g, t, int(s))
        out[k] = p if k not in out else None
    return out


def lock() -> None:
    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    info = {"locked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "code_commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
            "model": {None: "pbp-v2.2-method (ed101b8): Stage 3 v2.1 model + shared game factor 0.047 + catch-up CU[12]",
                      "v22refit": "BACKTEST (run after the games, not blind): pbp-v2.2-method on the 2023-25 refit with "
                                  "corrected 2025 availability (config/holdout/pbp_engine_2026_v22.toml)",
                      "v21": "BACKTEST (run after the games, not blind): v2.1 model (plain_av_dir_pm_rs) on its game config",
                      "v1": "BACKTEST (report only): frozen v1 engine (usage None) on v2.1's game config, same "
                            "walk-forward ratings, anchors and corrected player set as the v2.1 / v2.2 backtests",
                      "v22refit_c1": "BACKTEST (report only): v2.2 refit + V1 + v2.3 step 2 C1 (catch-rate intercepts)",
                      "v22refit_c2": "BACKTEST (report only): v2.2 refit + V1 + v2.3 step 2 C2 (throwaway shift + intercepts)",
                      "wf26": "BACKTEST (report only): 2026 walk-forward split (fit 2023-25, rule v2.4 fixed constants), v2.2 + V1 baseline",
                      "wf26_j2": "BACKTEST (report only): 2026 walk-forward split, v2.2 + V1 + J2 (Phase B, fit 2023-25)"}[BACKTEST],
            "input_fix": ("v2: input-bug fix only (pregame availability join: weekly roster status != ACT and current "
                          "Out / Doubtful removed from the 2026 player set; stage3/roster_status.py); no model change. "
                          "Supersedes pbp-blind-2026-w01-13 for evaluation; that tag is kept unchanged.") if FIX else None,
            "game_config": str(B.CFG.relative_to(ROOT)), "inputs": __doc__.split("\n\n")[1].replace("\n", " "), "modes": {}}
    for mode in ("anchored", "unanchored"):
        meta = json.loads((DIST_DIR / mode / "meta.json").read_text())
        gids = meta["game_ids"]
        sp = slot_players(gids)
        g = games_for(mode)
        ht, at = dict(zip(g["game_id"], g["home_team"])), dict(zip(g["game_id"], g["away_team"]))
        rows, grows, missing = [], [], []
        for gi, gid in enumerate(gids):
            f = DIST_DIR / mode / f"dist_{gi}.pkl"
            if not f.exists():
                missing.append(gid)
                continue
            d = pickle.load(open(f, "rb"))
            teams = (ht[gid], at[gid])
            for (side, s), pv in d["players"].items():
                pid = sp.get((gid, teams[side], s))
                for st, (vals, cnt) in pv["dist"].items():
                    rows.append({"game_id": gid, "team": teams[side], "slot": SLOTS[s], "player_id": pid,
                                 "p_active": pv["p_active"], "n_active": pv["n_active"], "stat": st,
                                 "values": vals, "counts": cnt})
            gr = {"game_id": gid, "home_team": ht[gid], "away_team": at[gid], **d["game"]}
            for (side, nm), q in d["team"].items():
                for lab, v in zip(("mean", "p10", "p25", "p50", "p75", "p90"), q):
                    gr[f"{('home', 'away')[side]}_{nm}_{lab}"] = v
            grows.append(gr)
        pl.DataFrame(rows).write_parquet(LOCK_DIR / f"predictions_{mode}.parquet", compression="zstd", compression_level=19)
        pl.DataFrame(grows).write_parquet(LOCK_DIR / f"games_{mode}.parquet")
        info["modes"][mode] = {k: meta[k] for k in ("variant", "sims", "runtime_s", "finished")} | {
            "games": len(grows), "weeks": list(WEEKS[mode]), "missing_games": missing, "player_stat_rows": len(rows)}
    (LOCK_DIR / "lock.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "lock"])
    ap.add_argument("--mode", choices=list(WEEKS), default="anchored")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a.mode, a.workers)
    else:
        lock()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
