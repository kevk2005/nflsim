"""Stage 3 item 0: depth slots from snap counts for every season: python -m nflsim.pbp_stage3.slots [--fit]

The pregame player set per team-game stays the one in processed/roles.parquet (depth chart minus players
ruled out, plus players active in the team's previous game). Within each position (RB, FB, WR, TE) players are
re-ranked by a walk-forward estimate of their offensive snap share; QBs keep the chart order (the starter
comes from the QB layer). The estimate uses only earlier games the player was active in (PFR snap counts:
an active special-teams-only game counts as 0 snaps; a game without a snap-count row was missed and is left
out, not counted as 0):

    est = (sum_k w_k pct_k + M x imputed) / (sum_k w_k + M),   w_k = 0.5^(k / halflife) x (carry if last season)

over the player's previous games k = 0, 1, ... (most recent first; this season and last only). ``imputed``
is the league-average snap share for the player's position and chart rank in earlier seasons (rookies and
players without history). halflife, carry and M are fit on 2019-22 by next-game snap-share error.
--onfield refits the engine's on-field slot weights on the snap slots (config/pbp_stage3_onfield.toml).
Output: data/processed/stage3_roles.parquet (game_id, team, player_id, position, rank, rank_chart, snap_est,
src), with ``rank`` the snap-based rank.
"""
from __future__ import annotations

import argparse
import datetime as dt
import itertools
import os
from pathlib import Path
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.data import ROOT

from .backtest import S3_CFG

# NFLSIM_S3_ROLES: read another snap-slot table everywhere (e.g. the corrected-availability holdout table,
# stage3/roster_status.py); default unchanged. Set before import (spawned workers inherit it).
OUT = Path(os.environ["NFLSIM_S3_ROLES"]) if os.environ.get("NFLSIM_S3_ROLES") else D.PROCESSED / "stage3_roles.parquet"
# depth-chart roles the snap slots are built from. Walk-forward splits whose fit seasons include 2025 (s >= 2026) use the
# status-corrected table (roster_status.py: 2025-26 rows without inactive / Out / Doubtful "ghost" players; other
# seasons identical), as the 2025-26 holdout runs do.
ROLES_SRC = D.PROCESSED / "roles.parquet"
if int(os.environ.get("NFLSIM_WF_SEASON") or 0) >= 2026:
    ROLES_SRC = D.PROCESSED / "roles_status_ho.parquet"
if not os.environ.get("NFLSIM_S3_ROLES") and os.environ.get("NFLSIM_WF_SEASON"):   # walk-forward split: its own table
    OUT = D.PROCESSED / "wf" / f"stage3_roles_{int(os.environ['NFLSIM_WF_SEASON'])}.parquet"
POSITIONS = ("RB", "FB", "WR", "TE")
SEASONS = list(range(2016, 2027))
from . import walkforward as _WF2
FIT = _WF2.fit((2019, 2020, 2021, 2022))
GRID = {"halflife": [0.5, 1, 1.5, 2, 3, 6, None], "carry": [0.0, 0.25, 0.5, 1.0], "M": [0.1, 0.25, 0.5, 1, 2]}


def snap_rows() -> pl.DataFrame:
    """(player_id, game_id, team, gameday, season, pct) for every active player-game (RB/FB/WR/TE/QB)."""
    ids = pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "pfr_id").drop_nulls().unique("pfr_id")
    sc = pl.concat([pl.read_parquet(D.RAW / "snap_counts" / f"{s}.parquet",
                                    columns=["game_id", "pfr_player_id", "team", "offense_pct", "season"])
                    for s in SEASONS if (D.RAW / "snap_counts" / f"{s}.parquet").exists()], how="diagonal_relaxed")
    sc = sc.join(ids, left_on="pfr_player_id", right_on="pfr_id", how="inner").rename({"gsis_id": "player_id"})
    sc = sc.join(_gamedays(), on="game_id", how="inner").unique(["game_id", "player_id"])
    return sc.select("player_id", "game_id", "team", "gameday", pl.col("season").cast(pl.Int32),
                     pl.col("offense_pct").cast(pl.Float64).alias("pct")).sort(["player_id", "gameday", "game_id"])


def _gamedays() -> pl.DataFrame:
    g = pl.read_parquet(D.PROCESSED / "games.parquet") if (D.PROCESSED / "games.parquet").exists() else None
    if g is None or "gameday" not in g.columns:
        from nflsim.pbp_engine import stage2 as S
        g = S.schedule(SEASONS, types=("REG", "WC", "DIV", "CON", "SB"))
        return g.select("game_id", pl.col("gday").cast(pl.Date).alias("gameday"))
    return g.select("game_id", pl.col("gameday").cast(pl.Date))


def history_rows(sc: pl.DataFrame, drop_exits: bool | None = None, exits: pl.DataFrame | None = None) -> pl.DataFrame:
    """Snap rows for the walk-forward history: with [snap_slots] exits_out (item 1c, 2026-12-05) a player's
    injury-exit games are left out, like missed games (a 20% injury game no longer lowers his estimate).
    exits: (player_id, game_id) to leave out instead of the participation-based exits (exit-proxy check)."""
    if exits is not None:
        return sc.join(exits.select("player_id", "game_id"), on=["player_id", "game_id"], how="anti")
    if drop_exits is None:
        drop_exits = bool(tomllib.loads(S3_CFG.read_text()).get("snap_slots", {}).get("exits_out", False))
    if not drop_exits:
        return sc
    from . import availability as AV
    seasons = sorted(int(x) for x in sc["season"].unique().to_list()
                     if (D.RAW / "participation" / f"{int(x)}.parquet").exists())
    ex = AV.exit_games(seasons, roles_path=ROLES_SRC)
    return sc.join(ex, on=["player_id", "game_id"], how="anti")


def history(sc: pl.DataFrame) -> dict:
    """player_id -> (gameday ordinals, seasons, pcts), sorted by date."""
    out = {}
    for (pid,), g in sc.group_by(["player_id"], maintain_order=True):
        out[pid] = (np.array([d.toordinal() for d in g["gameday"]]), g["season"].to_numpy(), g["pct"].to_numpy())
    return out


def impute_table(roles: pl.DataFrame, sc: pl.DataFrame) -> dict:
    """(season, position, chart rank) -> mean snap share of players in that chart slot in earlier seasons."""
    x = roles.join(sc.select("game_id", "player_id", "pct"), on=["game_id", "player_id"], how="left").with_columns(
        season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32), pct=pl.col("pct").fill_null(0.0),
        rk=pl.col("rank").clip(1, 5))
    by = x.group_by("season", "position", "rk").agg(s=pl.col("pct").sum(), n=pl.len())
    out = {}
    for s in SEASONS:
        prev = by.filter(pl.col("season") < s).group_by("position", "rk").agg(pl.col("s").sum(), pl.col("n").sum())
        for pos, rk, ss, n in prev.iter_rows():
            out[(s, pos, rk)] = ss / n if n else 0.0
    return out


def estimate(hist: dict, pid: str, day: int, season: int, imputed: float, halflife, carry: float, M: float) -> float:
    h = hist.get(pid)
    if h is None:
        return imputed
    d, se, pct = h
    k = np.searchsorted(d, day)            # games strictly before this date
    if k == 0:
        return imputed
    lo = max(0, k - 40)
    d_, se_, p_ = d[lo:k], se[lo:k], pct[lo:k]
    keep = (season - se_) <= 1
    if not keep.any():
        return imputed
    p_, se_ = p_[keep][::-1], se_[keep][::-1]
    age = np.arange(len(p_))
    w = (0.5 ** (age / halflife) if halflife else np.ones(len(p_))) * np.where(se_ == season, 1.0, carry)
    return float((w @ p_ + M * imputed) / (w.sum() + M))


def _params() -> dict:
    q = tomllib.loads(S3_CFG.read_text()).get("snap_slots")
    if q is None:
        raise SystemExit("no [snap_slots] in config/pbp_stage3.toml: run python -m nflsim.pbp_stage3.slots --fit")
    return {"halflife": None if q["halflife_none"] else q["halflife"], "carry": q["carry"], "M": q["M"]}


def fit(log=print) -> dict:
    """Grid search on 2019-22: squared error of the next-game snap share, active skill players."""
    roles = pl.read_parquet(ROLES_SRC).filter(pl.col("position").is_in(POSITIONS))
    sc = snap_rows()
    hist = history(sc)
    imp = impute_table(roles, sc)
    ev = roles.join(sc.select("game_id", "player_id", "pct", "gameday", "season"), on=["game_id", "player_id"], how="inner")
    ev = ev.filter(pl.col("season").is_in(list(FIT)))
    _WF2.record("snap_slots", ev["season"].to_numpy())   # data coverage (split only)
    rows = [(p, g.toordinal(), s, imp.get((s, pos, min(max(rk, 1), 5)), 0.2), y)
            for p, g, s, pos, rk, y in zip(ev["player_id"], ev["gameday"], ev["season"], ev["position"], ev["rank"], ev["pct"])]
    y = np.array([r[4] for r in rows])
    seas = np.array([r[2] for r in rows])
    res = {}
    for hl, c, M in itertools.product(*GRID.values()):
        e = np.array([estimate(hist, p, d, s, im, hl, c, M) for p, d, s, im, _ in rows])
        res[(hl, c, M)] = (e - y) ** 2
        log(f"  halflife {hl} carry {c} M {M}: RMSE {np.sqrt(res[(hl, c, M)].mean()):.4f}")
    best = min(res, key=lambda k: res[k].mean())
    # one-SE rule (paired, by season blocks of player-games): simplest = no halflife / carry 0 / smallest M first
    order = sorted(res, key=lambda k: (k[0] is not None, k[0] or 0, k[1], k[2]))
    chosen = best
    for k in order:
        dlt = res[k] - res[best]
        se = dlt.std(ddof=1) / np.sqrt(len(dlt))
        if dlt.mean() <= se:
            chosen = k
            break
    per_season = {int(s): float(np.sqrt(res[chosen][seas == s].mean())) for s in FIT}
    return {"best": best, "chosen": chosen, "rmse": float(np.sqrt(res[chosen].mean())), "per_season": per_season,
            "n": len(y), "chart_rank_rmse": float(np.sqrt(((np.array([r[3] for r in rows]) - y) ** 2).mean()))}


def build(params: dict | None = None, log=print, roles_path=None, out=None, drop_exits: bool | None = None,
          exits: pl.DataFrame | None = None) -> pl.DataFrame:
    p = params or _params()
    out_path = out or OUT
    roles = pl.read_parquet(roles_path or ROLES_SRC)
    sc = snap_rows()
    hist = history(history_rows(sc, drop_exits, exits))
    imp = impute_table(roles.filter(pl.col("position").is_in(POSITIONS)), sc)
    gd = _gamedays()
    r = roles.join(gd, on="game_id", how="left").with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32))
    est = []
    for pid, g, s, pos, rk in zip(r["player_id"], r["gameday"], r["season"], r["position"], r["rank"]):
        if pos not in POSITIONS or g is None:
            est.append(None)
            continue
        im = imp.get((s, pos, min(max(rk, 1), 5)), 0.2)
        est.append(estimate(hist, pid, g.toordinal(), s, im, p["halflife"], p["carry"], p["M"]))
    r = r.with_columns(snap_est=pl.Series(est, dtype=pl.Float64), rank_chart=pl.col("rank"))
    r = r.with_columns(rank=pl.when(pl.col("position").is_in(POSITIONS))
                       .then(pl.struct(e=-pl.col("snap_est"), c=pl.col("rank_chart")).rank("ordinal")
                             .over(["game_id", "team", "position"]))
                       .otherwise(pl.col("rank_chart")).cast(pl.Int64))
    out = r.select("game_id", "team", "player_id", "position", "rank", "rank_chart", "snap_est", "src")
    out.write_parquet(out_path)
    log(f"wrote {out_path}: {out.height} rows")
    return out


def write_config(f: dict):
    hl, c, M = f["chosen"]
    raw = S3_CFG.read_text()
    if "\n[snap_slots]" in raw:
        raw = raw.split("\n[snap_slots]")[0].rstrip("\n") + "\n"
    raw += (f"\n[snap_slots]\n# Item 0: walk-forward snap share for depth-slot ranks (stage3/slots.py); fit on 2019-22 by\n"
            f"# next-game snap-share error, simplest within one SE of the best {f['best']}.\n"
            f"fit_date = \"{dt.date.today().isoformat()}\"\nfit_seasons = {list(FIT)}\n"
            f"halflife = {hl if hl is not None else 0}\nhalflife_none = {'true' if hl is None else 'false'}\n"
            f"carry = {c}\nM = {M}\nrmse = {f['rmse']:.4f}\nrmse_chart_rank_table = {f['chart_rank_rmse']:.4f}\n")
    tomllib.loads(raw)
    S3_CFG.write_text(raw)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", action="store_true")
    ap.add_argument("--onfield", action="store_true", help="refit the on-field slot weights on the snap slots")
    a = ap.parse_args(argv)
    if a.fit:
        f = fit()
        print(f)
        write_config(f)
    if a.fit or not OUT.exists():
        build()
    if a.onfield:
        fit_onfield()
    return 0



# --------------------------------------------------------------------------- on-field weights on snap slots
ONFIELD_CFG = ROOT / "config" / "pbp_stage3_onfield.toml"
from . import walkforward as _WF
if _WF.SEASON:
    ONFIELD_CFG = _WF.onfield_cfg()


def fit_onfield(log=print) -> dict:
    """The engine's on-field slot weights (fit.build's Plackett-Luce block, same plays: the holdout 2025 config's
    seasons) refit with the snap-based slots. Written to config/pbp_stage3_onfield.toml."""
    from nflsim.pbp_engine import fit as F
    from nflsim.pbp_engine.features import N_US, USAGE_SITU_NAMES, usage_situ
    from nflsim.pbp_engine.tomlw import dumps
    from .backtest import CFG
    meta = tomllib.load(open(CFG, "rb"))["meta"]
    as_of = dt.date.fromisoformat(meta["as_of"])
    d = F.prepare(as_of, len(meta["seasons"]))
    roles = pl.read_parquet(OUT).filter(pl.col("game_id").is_in(d["game_id"].unique().to_list()))
    rk = F.slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    calls = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                     & (pl.col("aborted_play").fill_null(0) == 0))
    pp = calls.filter(pl.col("n_rb").is_not_null() & ((pl.col("n_rb") + pl.col("n_te") + pl.col("n_wr")) == 5))
    slot_lists = [[rk.get((g, p), -1) for p in (ids or "").split(";")]
                  for g, ids in zip(pp["game_id"], pp["offense_players"])]
    us_pp = usage_situ(*(pp[c].to_numpy() for c in ("qtr", "clock", "sd", "down", "togo", "yl")))

    def onfield_w(sl, rows, n):
        freq = np.zeros(len(sl))
        for r in rows:
            for x in slot_lists[r]:
                if x in sl:
                    freq[sl.index(x)] += 1
        p = np.clip(freq / max(len(rows), 1), 0.002, 0.998)
        return np.round(F._pl_calibrate(p, n), 5).tolist()

    on_field = {}
    for pos, sl in F.POS_SLOTS.items():
        nv = pp[{"RB": "n_rb", "TE": "n_te", "WR": "n_wr"}[pos]].to_numpy()
        tab = {}
        for n in sorted(set(nv.tolist())):
            if n <= 0 or n >= len(sl):
                continue
            pooled = onfield_w(sl, np.where(nv == n)[0], n)
            tab[str(n)] = [onfield_w(sl, np.where((nv == n) & (us_pp == k))[0], n)
                           if ((nv == n) & (us_pp == k)).sum() >= F.MIN_ONFIELD else pooled for k in range(N_US)]
        on_field[pos] = tab
        log(f"  on-field {pos}: counts {list(tab)}")
    sec = {"meta": {"fit_date": dt.date.today().isoformat(), "plays_as_of": meta["as_of"], "seasons": meta["seasons"],
                    "slots": "snap-based (data/processed/stage3_roles.parquet, stage3/slots.py)", "n_plays": int(pp.height)},
           "on_field": {"slots": {k: [F.SLOTS[i] for i in v] for k, v in F.POS_SLOTS.items()}, "odds_weights": on_field,
                        "key": "position -> count on the field -> [usage situation] -> slot weights",
                        "situations": USAGE_SITU_NAMES}}
    ONFIELD_CFG.write_text(dumps(sec))
    log(f"wrote {ONFIELD_CFG.relative_to(ROOT)} ({pp.height} plays)")
    return sec


if __name__ == "__main__":
    raise SystemExit(main())


# --------------------------------------------------------------------------- item 1c report
def exit_history_report(log=print) -> list[str]:
    """Returning starters after an injury exit: walk-forward rank with the exit game in the history (before) vs
    left out (after), against the actual snap rank in his return game; plus next-game snap-share RMSE."""
    from nflsim.pbp_engine.fit import slot_ranks
    from nflsim.pbp_engine.engine import SLOTS as SL_
    from . import availability as AV
    scratch = ROOT / "diagnostics" / "stage3" / "item1c"
    scratch.mkdir(parents=True, exist_ok=True)
    before = build(log=lambda *a: None, out=scratch / "roles_before.parquet", drop_exits=False)
    after = build(log=lambda *a: None, out=scratch / "roles_after.parquet", drop_exits=True)
    sc = snap_rows()
    seasons = list(range(2019, 2025))
    ex = AV.exit_games(seasons, roles_path=ROLES_SRC)
    bp = before.filter(pl.col("position").is_in(POSITIONS))
    rk = slot_ranks(bp.select("game_id", "team", "player_id", "position", "rank"))
    top = {"RB1", "WR1", "WR2", "WR3", "TE1"}
    ex = ex.join(bp.select("game_id", "player_id", "team", "position", "rank"), on=["game_id", "player_id"], how="inner")
    ex = ex.with_columns(slot=pl.Series([SL_[rk[(g, p)]] if rk.get((g, p), -1) >= 0 else None
                                         for g, p in zip(ex["game_id"], ex["player_id"])], dtype=pl.Utf8))
    ex = ex.filter(pl.col("slot").is_in(list(top)))
    # his next active game (same season)
    s2 = sc.select("player_id", "game_id", "gameday", "season").sort("player_id", "gameday")
    s2 = s2.with_columns(next_gid=pl.col("game_id").shift(-1).over("player_id", "season"))
    ex = ex.join(s2.select("player_id", "game_id", "next_gid"), on=["player_id", "game_id"], how="left").drop_nulls("next_gid")
    act = bp.select("game_id", "team", "player_id", "position").join(sc.select("game_id", "player_id", "pct"),
                                                                    on=["game_id", "player_id"], how="left")
    act = act.with_columns(pct=pl.col("pct").fill_null(0.0)).with_columns(
        arank=pl.col("pct").rank("ordinal", descending=True).over("game_id", "team", "position"))
    rows = []
    for p, g, g2, slot, r0 in ex.select("player_id", "game_id", "next_gid", "slot", "rank").iter_rows():
        a = act.filter((pl.col("game_id") == g2) & (pl.col("player_id") == p))
        b_ = before.filter((pl.col("game_id") == g2) & (pl.col("player_id") == p))
        f_ = after.filter((pl.col("game_id") == g2) & (pl.col("player_id") == p))
        if a.height == 0 or b_.height == 0 or f_.height == 0:
            continue
        rows.append((p, g2, int(g2[:4]), slot, r0, int(a["arank"][0]), float(a["pct"][0]), int(b_["rank"][0]),
                     int(f_["rank"][0]), float(b_["snap_est"][0]), float(f_["snap_est"][0])))
    d = pl.DataFrame(rows, schema=["player_id", "game_id", "season", "slot", "rank_exit", "rank_actual", "pct", "rank_before",
                                   "rank_after", "est_before", "est_after"], orient="row")
    md = [f"Returning starters: players in RB1, WR1-3 or TE1 when they had an injury exit (2019-24) and their next "
          f"active game the same season ({d.height} return games). Rank = within his position. Mis-slotted = "
          f"walk-forward rank differs from his actual snap rank in the return game.", "",
          "| seasons | return games | mis-slotted before | after | demoted below his pre-exit rank: before | after | "
          "snap-share RMSE before | after |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for lab, ss in (("2019-22", (2019, 2020, 2021, 2022)), ("2023-24", (2023, 2024)), ("2019-24", tuple(seasons))):
        x = d.filter(pl.col("season").is_in(list(ss)))
        if x.height == 0:
            continue
        mb = int((x["rank_before"] != x["rank_actual"]).sum())
        ma = int((x["rank_after"] != x["rank_actual"]).sum())
        db = int((x["rank_before"] > x["rank_exit"]).sum())
        da = int((x["rank_after"] > x["rank_exit"]).sum())
        rb = float(np.sqrt(((x["est_before"] - x["pct"]) ** 2).mean()))
        ra = float(np.sqrt(((x["est_after"] - x["pct"]) ** 2).mean()))
        md.append(f"| {lab} | {x.height} | {mb} | {ma} | {db} | {da} | {rb:.4f} | {ra:.4f} |")
    # all player-games: next-game snap-share RMSE (the slots fit criterion), active skill players 2019-24
    ev = act.join(sc.select("game_id", "player_id"), on=["game_id", "player_id"], how="semi").with_columns(
        season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32)).filter(pl.col("season").is_between(2019, 2024))
    j = ev.join(before.select("game_id", "player_id", e0="snap_est"), on=["game_id", "player_id"]).join(
        after.select("game_id", "player_id", e1="snap_est"), on=["game_id", "player_id"])
    md += ["", "| seasons | active player-games | snap-share RMSE before | after | rank changed |", "|---|---:|---:|---:|---:|"]
    j2 = j.join(before.select("game_id", "player_id", r0="rank"), on=["game_id", "player_id"]).join(
        after.select("game_id", "player_id", r1="rank"), on=["game_id", "player_id"])
    for lab, ss in (("2019-22", (2019, 2020, 2021, 2022)), ("2023-24", (2023, 2024))):
        x = j2.filter(pl.col("season").is_in(list(ss)))
        md.append(f"| {lab} | {x.height} | {np.sqrt(((x['e0'] - x['pct']) ** 2).mean()):.4f} | "
                  f"{np.sqrt(((x['e1'] - x['pct']) ** 2).mean()):.4f} | {int((x['r0'] != x['r1']).sum())} |")
    log("\n".join(md))
    return md
