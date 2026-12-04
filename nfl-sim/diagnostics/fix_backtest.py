"""Walk-forward backtest of the model fixes (src/nflsim/fixes.py), independent mode.

Every game is simulated with models fit on data from before its week (same
protocol as tails.tail_walk_forward). Variants share the per-game seeds, so
differences between them are the fix, not simulation noise.

Per tracked player x stat it records the sim mean / quantiles, the randomized
PIT of the actual result, and P(under) at a book-free "proxy line": the
player's trailing 8-game median of that stat (games strictly before), as
floor(median) + 0.5, for players with 4+ earlier games. The proxy line is the
same for every variant, so Brier / log loss compare like with like. It is not
a sportsbook line: no book data enters the model or this backtest.

Usage (from nfl-sim/):
  python diagnostics/fix_backtest.py run --fixes none --tag base
  python diagnostics/fix_backtest.py run --fixes shrink --tag shrink
  python diagnostics/fix_backtest.py run --mode market_anchored --tag anchored
  python diagnostics/fix_backtest.py slate --fixes shrink --tag shrink
Writes diagnostics/out/fix_<tag>.parquet and fix_slate_<tag>.parquet.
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

STATS = ["pass_yards", "pass_att", "completions", "pass_td", "interceptions", "rush_att", "rush_yards",
         "targets", "receptions", "rec_yards"]
LINE_STATS = ["pass_yards", "pass_att", "completions", "pass_td", "rush_att", "rush_yards", "receptions",
              "rec_yards"]
FGRID = np.round(np.arange(0.85, 1.151, 0.01), 2)     # center-shift multipliers (evaluation only)
PCT = [5, 10, 25, 50, 75, 90, 95]

_W = {}


def _init(mode, fixes_spec, n_sims, qb_exits, shrink_params=None, ratings_spec="none", rating_opts=None):
    import warnings
    warnings.filterwarnings("ignore")
    if shrink_params:   # tuning only (--shrink-params), on seasons before the test
        import nflsim.fixes as F
        F.SHRINK_PARAMS = dict(F.SHRINK_PARAMS, **shrink_params)
    from nflsim.fixes import Fixes
    from nflsim.pipeline import load_context
    _W["ctx"] = load_context()
    _W["mode"], _W["fx"], _W["n"], _W["qbx"] = mode, Fixes.parse(fixes_spec), n_sims, qb_exits
    from nflsim.ratings import Ratings
    _W["rt"] = Ratings.parse(ratings_spec)
    if rating_opts:
        from nflsim.ratings import override
        override("qb_accuracy", **rating_opts)
    a = pd.read_parquet(P / "tail_actuals.parquet")
    a["gameday"] = pd.to_datetime(a["gameday"])
    _W["act"] = {g: x.set_index("player_id") for g, x in a.groupby("game_id")}
    _W["hist"] = {k: v.sort_values("gameday") for k, v in a.groupby("player_id")}
    _W["played"] = {g: set(x["player_id"]) for g, x in _W["ctx"].player_games.groupby("game_id")}


def game_seed(game_id: str) -> int:
    return zlib.crc32(game_id.encode())


def proxy_line(hist, pid, stat, before):
    h = hist.get(pid)
    if h is None:
        return np.nan, np.nan, 0
    h = h[h["gameday"] < before].tail(8)
    if len(h) < 4:
        return np.nan, float(h[stat].mean()) if len(h) else np.nan, len(h)
    return float(np.floor(h[stat].median()) + 0.5), float(h[stat].mean()), len(h)


def run_week(args):
    season, week, game_ids = args
    from nflsim.team_model import fit_team_model
    from nflsim.pipeline import simulate_game
    from nflsim.backtest import _roles_from_model
    ctx = _W["ctx"]
    g = ctx.games[ctx.games["game_id"].isin(game_ids)]
    cutoff = g["gameday"].min()
    tm = fit_team_model(cutoff, ctx.drives, ctx.pat, ctx.gf)
    rows = []
    for gr in g.itertuples():
        sg = simulate_game(ctx, gr.game_id, _W["n"], seed=game_seed(gr.game_id), cutoff=cutoff,
                           team_model=tm, mode=_W["mode"], qb_exits=_W["qbx"], pass_shock=0.0,
                           fixes=_W["fx"], ratings=_W["rt"])
        act = _W["act"].get(gr.game_id)
        played = _W["played"].get(gr.game_id, set())
        rng = np.random.default_rng(game_seed(gr.game_id) + 1)
        for side, tp in sg.players.teams.items():
            usage = _roles_from_model(tp)
            st, A = sg.players.stats[side], sg.players.active[side]
            for k, pid in enumerate(tp.ids):
                a_ = A[:, k]
                if a_.mean() < 0.1 or pid not in played or act is None or pid not in act.index:
                    continue
                pos = tp.position[k]
                for stat in STATS:
                    if stat in ("pass_yards", "pass_att", "completions", "pass_td", "interceptions") and pos != "QB":
                        continue
                    if stat in ("targets", "receptions", "rec_yards") and pos == "QB":
                        continue
                    x = st[stat][a_, k].astype(float)
                    if not x.any():
                        continue
                    y = float(act.at[pid, stat])
                    u = rng.random()
                    line, trail, ntr = proxy_line(_W["hist"], pid, stat, gr.gameday)
                    r = {"game_id": gr.game_id, "season": season, "week": week, "team": tp.team,
                         "player_id": pid, "position": pos, "rank": int(tp.rank[k]), "usage_role": usage.get(k, ""),
                         "is_qb1": k == tp.qb_idx, "stat": stat, "p_active": float(a_.mean()),
                         "mean": float(x.mean()), "sd": float(x.std()), "actual": y,
                         "pit": float((x < y).mean() + u * (x == y).mean()),
                         "trail": trail, "ntrail": ntr, "line": line}
                    for p_, v in zip(PCT, np.percentile(x, PCT)):
                        r[f"p{p_}"] = float(v)
                    if np.isfinite(line):
                        r["p_under"] = float((x < line).mean())
                        r["p_under_f"] = [float((x * f < line).mean()) for f in FGRID]
                    rows.append(r)
    return pd.DataFrame(rows)


def run(args):
    from nflsim.ingest import PROCESSED  # noqa: F401
    games = pd.read_parquet(P / "games.parquet")
    test = games[games["season"].isin(args.seasons) & games["label_home_score"].notna()]
    if args.limit:
        test = test[test["week"] <= args.limit]
    weeks = [(int(s), int(w), list(x["game_id"])) for (s, w), x in test.groupby(["season", "week"])]
    t0 = time.time()
    out = []
    with ProcessPoolExecutor(args.workers, initializer=_init,
                             initargs=(args.mode, args.fixes, args.sims, args.qb_exits == "on",
                                       _kv(args.shrink_params), args.ratings,
                                       _kv(args.rating_opts))) as ex:
        for i, df in enumerate(ex.map(run_week, weeks)):
            out.append(df)
            if i % 10 == 0:
                print(f"{i + 1}/{len(weeks)} weeks, {time.time() - t0:.0f}s", flush=True)
    d = pd.concat(out, ignore_index=True)
    d["tag"], d["mode"], d["fixes"], d["ratings"] = args.tag, args.mode, args.fixes, args.ratings
    d.to_parquet(OUT / f"fix_{args.tag}.parquet", index=False)
    print(f"saved fix_{args.tag}.parquet: {len(d)} rows, {test['game_id'].nunique()} games, {time.time() - t0:.0f}s")


# --------------------------------------------------------------------------- #
# This week's slate vs the book (book used only for the comparison)
# --------------------------------------------------------------------------- #
def book_main_lines() -> pd.DataFrame:
    from nflsim.markets import PLAYER_MARKETS
    pp = pd.read_parquet(P / "prop_snapshots.parquet")
    pp = pp[pp["player_id"].notna() & pp["fair_prob"].notna() & pp["side"].isin(["over", "under"])
            & pp["market"].map(PLAYER_MARKETS).notna()].copy()
    pp["t"] = pd.to_datetime(pp["snapshot_ts"], utc=True, format="mixed").fillna(
        pd.to_datetime(pp["pulled_at"], utc=True, format="mixed"))
    pp = pp[pp["t"] < pd.to_datetime(pp["commence_time"], utc=True)]
    pp = pp[pp["t"] == pp.groupby(["game_id", "book", "market_key"])["t"].transform("max")]
    un = pp[pp["side"] == "under"]
    c = (un.groupby(["game_id", "player_id", "player_raw", "market", "point"])
         .agg(book_under=("fair_prob", "median"), nbooks=("book", "nunique")).reset_index())
    c["d50"] = (c["book_under"] - .5).abs()
    c = c.sort_values(["nbooks", "d50"], ascending=[False, True]).drop_duplicates(["game_id", "player_id", "market"])
    c["stat"] = c["market"].map(PLAYER_MARKETS)
    return c.drop(columns="d50")


def slate(args):
    import warnings
    warnings.filterwarnings("ignore")
    from nflsim.fixes import Fixes
    from nflsim.pipeline import load_context, simulate_game
    ctx = load_context()
    a = pd.read_parquet(P / "tail_actuals.parquet")
    a["gameday"] = pd.to_datetime(a["gameday"])
    hist = {k: v.sort_values("gameday") for k, v in a.groupby("player_id")}
    lines = book_main_lines()
    gday = ctx.games.set_index("game_id")["gameday"]
    fx = Fixes.parse(args.fixes)
    from nflsim.ratings import Ratings
    rows = []
    for gid, L in lines.groupby("game_id"):
        sg = simulate_game(ctx, gid, args.sims, seed=0, mode=args.mode, qb_exits=args.qb_exits == "on",
                           pass_shock=0.0, fixes=fx, ratings=Ratings.parse(args.ratings))
        for r in L.itertuples():
            x = sg.players.player_stat(r.player_id, r.stat)
            if x is None:
                continue
            act = sg.players.player_active(r.player_id)
            xa = x[act].astype(float)
            if len(xa) < 0.02 * args.sims:
                continue
            _, trail, ntr = proxy_line(hist, r.player_id, r.stat, gday[gid])
            rows.append({"game_id": gid, "player": r.player_raw, "player_id": r.player_id, "stat": r.stat,
                         "line": r.point, "book_under": r.book_under, "nbooks": r.nbooks,
                         "model_under": float((xa < r.point).mean()), "sim_mean": float(xa.mean()),
                         "sim_median": float(np.median(xa)), "p_active": float(act.mean()),
                         "trail": trail, "ntrail": ntr})
    d = pd.DataFrame(rows)
    d["gap"] = d["model_under"] - d["book_under"]
    d["tag"] = args.tag
    d.to_parquet(OUT / f"fix_slate_{args.tag}.parquet", index=False)
    print(f"saved fix_slate_{args.tag}.parquet: {len(d)} markets; unders {(d.gap > 0).sum()} / overs {(d.gap < 0).sum()}")


def _num(v):
    try:
        return float(v)
    except ValueError:
        return v


def _kv(spec):
    return {k: _num(v) for k, v in (x.split("=") for x in spec.split(",") if x)} if spec else None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "slate"])
    ap.add_argument("--fixes", default="none")
    ap.add_argument("--ratings", default="none", help="e.g. qb_accuracy")
    ap.add_argument("--rating-opts", default="", help="backtests: sim_mode=target,sim_mult=0.8")
    ap.add_argument("--mode", default="independent")
    ap.add_argument("--qb-exits", default="off", choices=["on", "off"])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--seasons", type=int, nargs="*", default=[2024, 2025, 2026])
    ap.add_argument("--sims", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--shrink-params", default="", help="tuning: k_share=20,k_bins=10")
    ap.add_argument("--limit", type=int, default=0, help="only weeks <= this (quick tests)")
    a = ap.parse_args(argv)
    if a.cmd == "slate" and a.sims == 2000:
        a.sims = 10000
    (run if a.cmd == "run" else slate)(a)


if __name__ == "__main__":
    main()
