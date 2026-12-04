"""Does the simulation give each offense the right mix of plays?

Walk-forward over completed games (models fit before each week), independent
mode, baseline vs comboA. Per team-game it records the simulated mean of
plays, dropbacks, designed runs, targeted passes, sacks, scrambles(+kneels)
and compares them with what the team actually ran (same play classification
as the drive templates in players.build_play_tables).

  python diagnostics/play_mix.py run [--seasons 2025 2026] [--sims 500]
  python diagnostics/play_mix.py report
"""
from __future__ import annotations

import argparse
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "diagnostics" / "out"
OUT.mkdir(parents=True, exist_ok=True)
P = ROOT / "data" / "processed"
VARIANTS = {"base": "none", "comboA": "pass_volume,qb_rush,low_tail,practice"}
_W = {}


def _init(n):
    import warnings
    warnings.filterwarnings("ignore")
    from nflsim.pipeline import load_context
    _W["ctx"], _W["n"] = load_context(), n


def run_week(args):
    season, week, gids = args
    from nflsim.fixes import Fixes
    from nflsim.pipeline import simulate_game
    from nflsim.team_model import fit_team_model
    ctx = _W["ctx"]
    g = ctx.games[ctx.games["game_id"].isin(gids)]
    cutoff = g["gameday"].min()
    tm = fit_team_model(cutoff, ctx.drives, ctx.pat, ctx.gf)
    rows = []
    for gid in gids:
        for var, spec in VARIANTS.items():
            sg = simulate_game(ctx, gid, _W["n"], seed=zlib.crc32(gid.encode()), cutoff=cutoff,
                               team_model=tm, mode="independent", qb_exits=False, pass_shock=0.0,
                               fixes=Fixes.parse(spec))
            ps = sg.players
            for side, tp in ps.teams.items():
                t, st = ps.team_plays[side], ps.stats[side]
                qbs = [k for k, p in enumerate(tp.position) if p == "QB"]
                qb_rush = st["rush_att"][:, qbs].sum(1) if qbs else np.zeros(ps.n_sims)
                rows.append({"game_id": gid, "season": season, "week": week, "variant": var,
                             "team": tp.team,
                             "plays": t["plays"].mean(), "dropbacks": t["dropbacks"].mean(),
                             "designed_runs": t["designed_runs"].mean(), "targets": t["targets"].mean(),
                             "sacks": st["sacks"].sum(1).mean(),
                             "db_share_sd": (t["dropbacks"] / np.maximum(t["plays"], 1)).std(),
                             "dropbacks_sd": t["dropbacks"].std(), "plays_sd": t["plays"].std()})
    return pd.DataFrame(rows)


def actuals(seasons):
    import polars as pl
    from nflsim.players import KNEEL, PASS, PASS_NT, RUN, SACK, SCRAM
    out = []
    for s in seasons:
        p = pl.read_parquet(ROOT / "data" / "raw" / "pbp" / f"{s}.parquet").filter(
            pl.col("play_type").is_in(["pass", "run", "qb_kneel", "qb_spike"])
            & (pl.col("two_point_attempt").fill_null(0) == 0) & pl.col("posteam").is_not_null()).select(
            ["game_id", "posteam", "play_type", "qb_kneel", "qb_spike", "sack", "qb_scramble",
             "receiver_player_id", "air_yards", "pass_location", "run_location", "shotgun", "no_huddle"]).to_pandas()
        p["kind"] = np.select(
            [p["qb_kneel"] == 1, p["qb_spike"] == 1, p["sack"] == 1, p["qb_scramble"] == 1,
             p["play_type"] == "run", p["receiver_player_id"].notna()],
            [KNEEL, PASS_NT, SACK, SCRAM, RUN, PASS], PASS_NT)
        k = p["kind"]
        a = pd.DataFrame({"game_id": p["game_id"], "team": p["posteam"], "plays": 1,
                          "dropbacks": k.isin([PASS, PASS_NT, SACK, SCRAM]).astype(int),
                          "designed_runs": (k == RUN).astype(int), "targets": (k == PASS).astype(int),
                          "sacks": (k == SACK).astype(int),
                          "deep": ((k == PASS) & (p["air_yards"] >= 20)).astype(int)})
        out.append(a.groupby(["game_id", "team"]).sum().reset_index())
    return pd.concat(out, ignore_index=True)


def run(a):
    games = pd.read_parquet(P / "games.parquet")
    test = games[games["season"].isin(a.seasons) & games["label_home_score"].notna()]
    weeks = [(int(s), int(w), list(x["game_id"])) for (s, w), x in test.groupby(["season", "week"])]
    t0, out = time.time(), []
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.sims,)) as ex:
        for i, df in enumerate(ex.map(run_week, weeks)):
            out.append(df)
            print(f"{i + 1}/{len(weeks)} weeks, {time.time() - t0:.0f}s", flush=True)
    d = pd.concat(out, ignore_index=True)
    d.to_parquet(OUT / "play_mix_sim.parquet", index=False)
    actuals(a.seasons).to_parquet(OUT / "play_mix_actual.parquet", index=False)
    print("saved")


def report(_=None):
    s = pd.read_parquet(OUT / "play_mix_sim.parquet")
    act = pd.read_parquet(OUT / "play_mix_actual.parquet")
    for d in (s, act):
        d["db_share"] = d["dropbacks"] / d["plays"]
        d["sack_rate"] = d["sacks"] / d["dropbacks"]
        d["target_rate"] = d["targets"] / d["dropbacks"]
    j = s.merge(act, on=["game_id", "team"], suffixes=("", "_act"))
    cols = ["plays", "dropbacks", "designed_runs", "targets", "sacks", "db_share", "sack_rate", "target_rate"]
    pd.set_option("display.width", 220)
    for v, x in j.groupby("variant"):
        print(f"\n== {v}: {x['game_id'].nunique()} games, {len(x)} team-games")
        r = []
        for c in cols:
            r.append({"stat": c, "sim": x[c].mean(), "actual": x[c + "_act"].mean(),
                      "corr_game": x[c].corr(x[c + "_act"]),
                      "sd_sim_means": x[c].std(), "sd_actual": x[c + "_act"].std()})
        print(pd.DataFrame(r).round(3).to_string(index=False))
        # team level, season-to-date: does the sim rank teams' tendencies right?
        tt = x.groupby(["season", "team"])[[c for c in cols[:5]] + [c + "_act" for c in cols[:5]]].sum()
        tt = tt[x.groupby(["season", "team"]).size() >= 8]
        for c in ("db_share", "sack_rate"):
            num, den = {"db_share": ("dropbacks", "plays"), "sack_rate": ("sacks", "dropbacks")}[c]
            sim_, act_ = tt[num] / tt[den], tt[num + "_act"] / tt[den + "_act"]
            print(f"  team-season {c}: corr {sim_.corr(act_):.3f}, mean abs err {(sim_ - act_).abs().mean():.3f}, "
                  f"sim spread {sim_.std():.3f} vs actual {act_.std():.3f}")
        tp = (tt["plays"] / x.groupby(["season", "team"]).size()).dropna()
        ta = (tt["plays_act"] / x.groupby(["season", "team"]).size()).dropna()
        print(f"  team-season plays/game: corr {tp.corr(ta):.3f}, sim spread {tp.std():.2f} vs actual {ta.std():.2f}")
        z = (x["dropbacks_act"] - x["dropbacks"]) / x["dropbacks_sd"]
        print(f"  dropbacks: actual sd of game residual {(x['dropbacks_act'] - x['dropbacks']).std():.2f} "
              f"vs mean sim sd {x['dropbacks_sd'].mean():.2f}; |z|>1.645: {(z.abs() > 1.645).mean():.3f} (want .10)")
    j[j.variant == "comboA"].to_parquet(OUT / "play_mix_joined.parquet", index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("--seasons", nargs="+", type=int, default=[2025, 2026])
    r.add_argument("--sims", type=int, default=500)
    r.add_argument("--workers", type=int, default=2)
    sp.add_parser("report")
    a = ap.parse_args()
    {"run": run, "report": report}[a.cmd](a)
