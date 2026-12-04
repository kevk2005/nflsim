"""Forward test: frozen-engine, market-anchored predictions saved before each remaining 2026 week.

    python -m nflsim.refresh                                   # new data, lines and depth charts first
    python -m nflsim.pbp_engine.forward --week 14              # before the week's first unplayed game

Writes forward_test/<season>/week<NN>_games.csv and week<NN>_props.csv (committed to git: the commit time
is the proof the predictions came before kickoff), and week<NN>_prop_pctl.csv: the 1st-99th percentile of
every prop stat (P(over) at any line for the market comparison; added 2026-12-04, the other two files are
unchanged byte for byte). Only games not yet played and not yet started on the
run date are predicted; a later run for the same week adds games, it never overwrites a saved one.

Frozen engine: FREEZE lists the git tag and the SHA-256 of every engine source file and the config. The
run refuses to start if any of them changed (``--unfrozen`` runs anyway and marks every row frozen=false).

Games: anchor-on (each team's offense efficiency shifted until mean points match the market spread and
total, stage2.anchor), the market lines used, win probability, mean margin / total / plays per team.
Props: per player mapped from the pregame depth chart (fit.slot_ranks over processed/roles.parquet) for
QB1, RB1-2, WR1-3, TE1: mean, median, 10th/90th percentile of the main stats, P(anytime TD).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import tomllib
from pathlib import Path

import numpy as np
import polars as pl

from . import data as D
from . import stage2 as S
from .engine import PS, Params, SLOTS, TS
from .fit import slot_ranks

ROOT = D.ROOT
# FORWARD_OUT (environment): write somewhere else, e.g. the VPS's forward-results worktree
OUT = Path(os.environ["FORWARD_OUT"]) if os.environ.get("FORWARD_OUT") else ROOT / "forward_test"
CONFIG = ROOT / "config" / "pbp_engine.toml"
FREEZE = ROOT / "config" / "forward_freeze.json"
ENGINE_FILES = sorted((ROOT / "src" / "nflsim" / "pbp_engine").glob("*.py"))
SIMS = 4000
SEED = 2026
PCTLS = list(range(1, 100))
PCTL_COLS = [f"p{q:02d}" for q in PCTLS]
PROP_SLOTS = ["QB1", "RB1", "RB2", "WR1", "WR2", "WR3", "TE1"]
PROP_STATS = {"QB1": ["pass_att", "pass_cmp", "pass_yds", "pass_td", "pass_int", "rush_att", "rush_yds"],
              "RB": ["rush_att", "rush_yds", "targets", "rec", "rec_yds"],
              "WR": ["targets", "rec", "rec_yds", "rush_yds"], "TE": ["targets", "rec", "rec_yds"]}


def _sha(p) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def fingerprint() -> dict:
    files = [p for p in ENGINE_FILES if p.name != "forward.py"] + [CONFIG]
    return {str(p.relative_to(ROOT)).replace("\\", "/"): _sha(p) for p in files}


def freeze(tag: str) -> None:
    FREEZE.write_text(json.dumps({"tag": tag, "frozen_at": dt.date.today().isoformat(), "files": fingerprint()},
                                 indent=1) + "\n")


def frozen_ok() -> tuple[bool, str, list[str]]:
    f = json.loads(FREEZE.read_text())
    now = fingerprint()
    diff = sorted(k for k in set(now) | set(f["files"]) if now.get(k) != f["files"].get(k))
    return not diff, f["tag"], diff


def week_games(season: int, week: int, today: dt.date) -> pl.DataFrame:
    g = S.schedule([season], types=("REG", "WC", "DIV", "CON", "SB"), played=False)
    return g.filter((pl.col("week") == week) & pl.col("home_score").is_null() & (pl.col("gday") >= today))


def depth_slots(game_ids: list[str]) -> pl.DataFrame:
    roles = pl.read_parquet(D.PROCESSED / "roles.parquet").filter(pl.col("game_id").is_in(game_ids))
    rk = slot_ranks(roles)
    rows = [(g, t, p, SLOTS[rk[(g, p)]]) for g, t, p in zip(roles["game_id"], roles["team"], roles["player_id"])
            if rk.get((g, p), -1) >= 0]
    sl = pl.DataFrame(rows, schema=["game_id", "team", "player_id", "slot"], orient="row").unique(["game_id", "team", "slot"])
    names = pl.read_parquet(D.RAW / "players" / "players.parquet").select(pl.col("gsis_id").alias("player_id"),
                                                                         pl.col("display_name").alias("player"))
    return sl.join(names, on="player_id", how="left")


def predict(season: int, week: int, today: dt.date, sims: int = SIMS, seed: int = SEED, log=print,
            with_pctl: bool = False):
    games = week_games(season, week, today)
    if games.height == 0:
        return (None, None, None) if with_pctl else (None, None)
    cfg = tomllib.load(open(CONFIG, "rb"))
    P = Params(CONFIG)
    R, info = S.game_inputs(games, cfg, today)
    sp = games["spread_line"].cast(pl.Float64).to_numpy()
    tl = games["total_line"].cast(pl.Float64).to_numpy()
    th, ta = (tl + sp) / 2, (tl - sp) / 2
    po = (games["game_type"] != "REG").to_numpy()
    dsh, _, _ = S.anchor(P, R, th, ta, S.ANCHOR_SOLVE_SIMS, seed + week, playoff=po, log=log)
    dsh = np.where(np.isfinite(dsh), dsh, 0.0)
    Ra = R.copy()
    for c in ("off_pass", "off_run"):
        Ra[:, :, S.RCOLS.index(c)] += dsh
    r, gidx, s = S.run_games(P, Ra, sims, seed + week, playoff=po, keep=True)
    G = games.height
    plays = (r.team[:, :, TS["plays"]]).reshape(G, sims, 2).mean(1) if "plays" in TS else np.full((G, 2), np.nan)
    gm = games.select("game_id", "season", "week", "gday", "home_team", "away_team", "spread_line", "total_line").with_columns(
        anc_wp=pl.Series(s["wp"]), anc_margin=pl.Series(s["margin"]), anc_total=pl.Series(s["total"]),
        anc_home_pts=pl.Series(s["home_pts"]), anc_margin_sd=pl.Series(s["margin_sd"]), anc_total_sd=pl.Series(s["total_sd"]),
        plays_home=pl.Series(plays[:, 0]), plays_away=pl.Series(plays[:, 1]),
        shift_home=pl.Series(dsh[:, 0]), shift_away=pl.Series(dsh[:, 1]),
        has_lines=pl.Series(np.isfinite(sp) & np.isfinite(tl)),
        qb_change=(info["qb_change_home"] | info["qb_change_away"]))
    # props: (G, sims, 2, slots, stats)
    PLg = r.player.reshape(G, sims, 2, r.player.shape[2], r.player.shape[3])
    ds = depth_slots(games["game_id"].to_list())
    rows, prow = [], []
    for gi, (gid, ht, at) in enumerate(zip(games["game_id"], games["home_team"], games["away_team"])):
        for side, team in ((0, ht), (1, at)):
            for slot in PROP_SLOTS:
                who = ds.filter((pl.col("game_id") == gid) & (pl.col("team") == team) & (pl.col("slot") == slot))
                x = PLg[gi, :, side, SLOTS.index(slot)]
                base = dict(game_id=gid, team=team, slot=slot, player_id=who["player_id"][0] if who.height else None,
                            player=who["player"][0] if who.height else None)
                stats = PROP_STATS["QB1"] if slot == "QB1" else PROP_STATS[slot[:2]]
                for st in stats:
                    v = x[:, PS[st]]
                    q10, q50, q90 = np.quantile(v, [0.1, 0.5, 0.9])
                    rows.append({**base, "stat": st, "mean": float(v.mean()), "median": float(q50),
                                 "p10": float(q10), "p90": float(q90), "p_over_line": None})
                    prow.append({**base, "stat": st, **dict(zip(PCTL_COLS, np.percentile(v, PCTLS).astype(float)))})
                td = (x[:, PS["rush_td"]] + x[:, PS["rec_td"]]) >= 1
                rows.append({**base, "stat": "anytime_td", "mean": float(td.mean()), "median": None, "p10": None,
                             "p90": None, "p_over_line": None})
    props = pl.DataFrame(rows, infer_schema_length=None).drop("p_over_line")
    if with_pctl:
        return gm, props, pl.DataFrame(prow, infer_schema_length=None)
    return gm, props


def save_pctl(pct: pl.DataFrame, season: int, week: int, stamp: dict) -> Path:
    """Percentile file, separate from the games/props files (which save() writes exactly as before)."""
    d = OUT / str(season)
    d.mkdir(parents=True, exist_ok=True)
    fq = d / f"week{week:02d}_prop_pctl.csv"
    pct = pct.with_columns(**{k: pl.lit(v) for k, v in stamp.items()})
    if fq.exists():   # never overwrite: add only games not saved yet
        old = pl.read_csv(fq, infer_schema_length=None)
        pct = pl.concat([old, pct.filter(~pl.col("game_id").is_in(old["game_id"].unique().to_list()))
                         .cast({k: v for k, v in old.schema.items() if k in pct.columns}, strict=False)],
                        how="diagonal_relaxed")
    pct.write_csv(fq, float_precision=4)
    return fq


def save(gm: pl.DataFrame, props: pl.DataFrame, season: int, week: int, stamp: dict) -> tuple:
    d = OUT / str(season)
    d.mkdir(parents=True, exist_ok=True)
    fg, fp = d / f"week{week:02d}_games.csv", d / f"week{week:02d}_props.csv"
    gm = gm.with_columns(**{k: pl.lit(v) for k, v in stamp.items()})
    props = props.with_columns(**{k: pl.lit(v) for k, v in stamp.items()})
    if fg.exists():   # never overwrite a saved prediction: add only new games
        old_g = pl.read_csv(fg, infer_schema_length=None)
        new = ~gm["game_id"].is_in(old_g["game_id"].to_list())
        gm = pl.concat([old_g, gm.filter(new).cast(old_g.schema, strict=False)], how="diagonal_relaxed")
        old_p = pl.read_csv(fp, infer_schema_length=None)
        props = pl.concat([old_p, props.filter(~pl.col("game_id").is_in(old_g["game_id"].to_list()))
                          .cast({k: v for k, v in old_p.schema.items() if k in props.columns}, strict=False)],
                          how="diagonal_relaxed")
    gm.write_csv(fg, float_precision=4)
    props.write_csv(fp, float_precision=4)
    return fg, fp


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Save frozen-engine forward-test predictions for one week")
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--week", type=int)
    ap.add_argument("--sims", type=int, default=SIMS)
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(),
                    help="run date: only games on or after it, data before it")
    ap.add_argument("--unfrozen", action="store_true", help="run even if the engine changed (rows marked frozen=false)")
    ap.add_argument("--freeze", metavar="TAG", help="record the current engine + config as frozen under this git tag")
    a = ap.parse_args(argv)
    if a.freeze:
        freeze(a.freeze)
        print(f"frozen as {a.freeze}: {FREEZE}")
        return 0
    ok, tag, diff = frozen_ok()
    if not ok and not a.unfrozen:
        print(f"engine differs from frozen version {tag}: {diff}")
        return 1
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    gm, props, pct = predict(a.season, a.week, a.today, a.sims, with_pctl=True)
    if gm is None:
        print("no unplayed games that week on or after", a.today)
        return 0
    stamp = {"engine": tag, "frozen": ok, "commit": commit, "predicted_on": a.today.isoformat(), "sims": a.sims}
    fg, fp = save(gm, props, a.season, a.week, stamp)
    save_pctl(pct, a.season, a.week, stamp)
    print(gm.select("game_id", "spread_line", "total_line", "anc_margin", "anc_total", "anc_wp", "plays_home", "plays_away"))
    print(f"saved {fg} and {fp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
