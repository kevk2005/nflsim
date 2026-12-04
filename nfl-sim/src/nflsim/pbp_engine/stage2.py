"""Stage 2 checks and backtest: real matchups with walk-forward team strength.

    python -m nflsim.pbp_engine.stage2 [--quick]          # writes diagnostics/pbp_stage2.md (+ .json, trace)

Checks (main config, fit on 2023-25): every real regular-season game is simulated with both teams'
pregame ratings and tendencies (``--per-game`` sims each), the results are merged into one SimResult and
the Stage 1 checks run on it unchanged, plus:
  - spread of outcomes: SD of margin and total, blowouts (21+), one-score games (8 or less), team
    pass-attempt SD; 2023-25 and 2025+
  - current-rule targets (2025+, wider tolerances): points, drives, drive start, kickoff stats, plays,
    dropbacks, pass and rush attempts
  - leading team's pace in the Q4 last 2:00 (snap within 8 s)
Backtest (holdout configs: 2025 fit on 2022-24, 2026 fit on 2023-25; kickoff tables may use 2025 data):
every 2025 and 2026-to-date game, ``--holdout-sims`` each, vs the nflverse closing lines (no-vig
moneyline, spread, total), the old engine's walk-forward predictions and the results.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
import tomllib
from dataclasses import fields

import numpy as np
import polars as pl

from . import cache
from . import data as D
from . import team_ratings as TR
from . import team_tendencies as TN
from .engine import RCOLS, TS, Params, SimResult, simulate
from .rng import sim_seeds

OUT = D.ROOT / "diagnostics" / "pbp_stage2.md"
QUICK_OUT = cache.DIR / "stage2_quick.md"
HOLDOUT_CFG = {2025: D.ROOT / "config" / "holdout" / "pbp_engine_2025.toml",
               2026: D.ROOT / "config" / "holdout" / "pbp_engine_2026.toml"}
CHECK_SEASONS = [2023, 2024, 2025]
CURRENT = [2025, 2026]
CURRENT_TOL_X = 1.5          # 2025+ has ~450 games vs 816: standard errors ~1.35x, tolerances 1.5x


# --------------------------------------------------------------------------- inputs
def schedule(seasons, types=("REG",), before: dt.date | None = None, played: bool = True) -> pl.DataFrame:
    fr = [pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet") for s in seasons]
    s = pl.concat(fr, how="diagonal_relaxed").filter(pl.col("game_type").is_in(list(types)))
    s = s.with_columns(gday=pl.col("gameday").str.to_date(), neutral=(pl.col("location") == "Neutral").cast(int))
    if before is not None:
        s = s.filter(pl.col("gday") < before)
    if played:
        s = s.filter(pl.col("home_score").is_not_null())
    return s.sort(["gday", "game_id"])


def _side_params(cfg: dict) -> dict:
    names = [f.name for f in fields(TR.SideParams)]
    return {k: TR.SideParams(**{a: cfg["team_ratings"][k][a] for a in names if a in cfg["team_ratings"][k]})
            for k in ("pass", "run")}


def _tend_tuned(cfg: dict) -> dict:
    return {k: {"params": {a: cfg["team_tendencies"][k][a] for a in ("K", "halflife", "season_carry", "coach_carry")}}
            for k in TN.KINDS}


def game_inputs(games: pl.DataFrame, cfg: dict, data_before: dt.date) -> tuple[np.ndarray, pl.DataFrame]:
    """(G, 2, 8) ratings per game (home row 0, away row 1; columns engine.RCOLS) and a per-game info frame
    (qb_change flags). Every value is walk-forward: it uses games before that game only."""
    key = cache.value_key(str(data_before), cfg["team_ratings"], cfg["team_tendencies"], cfg["call_pass"]["coef"],
                          cfg["fourth_down"]["coef"], cfg["clock"]["runoff"]["q"])
    rt = cache.get_or_make("s2_rtab", key, lambda: TR.build_table(_side_params(cfg), before=data_before), kind="parquet")
    obs = TN.load_observations(data_before, cfg)
    tt = cache.get_or_make("s2_ttab", key, lambda: TN.build_table(obs, _tend_tuned(cfg)), kind="parquet")
    tt = TN.add_league_pace(tt, obs, cfg.get("team_terms", {}).get("league_pace"))   # walk-forward league tempo
    j = (rt.select("game_id", "team", "off_pass", "def_pass", "off_run", "def_run", "qb_change")
         .join(tt.select("game_id", "team", *TN.KINDS), on=["game_id", "team"], how="left"))
    g = games.select("game_id", "home_team", "away_team", "neutral")
    h = g.join(j, left_on=["game_id", "home_team"], right_on=["game_id", "team"], how="left")
    a = g.join(j, left_on=["game_id", "away_team"], right_on=["game_id", "team"], how="left")
    R = np.zeros((g.height, 2, len(RCOLS)))
    for side, fr in ((0, h), (1, a)):
        for c, col in enumerate(RCOLS):
            if col == "home":
                R[:, side, c] = (1 - fr["neutral"].to_numpy()) if side == 0 else 0.0
            else:
                R[:, side, c] = fr[col].fill_null(0.0).to_numpy()
    info = g.select("game_id").with_columns(
        qb_change_home=h["qb_change"].fill_null(False), qb_change_away=a["qb_change"].fill_null(False),
        rated=(h["off_pass"].is_not_null() & a["off_pass"].is_not_null()))
    return R, info


# --------------------------------------------------------------------------- simulation
def merge(rs: list[SimResult]) -> SimResult:
    off = 0
    snaps, usage, diag = [], [], {}
    for r in rs:
        if r.snaps is not None:
            sn = r.snaps.copy()
            sn[:, 0] += off
            snaps.append(sn)
        if r.usage is not None:
            usage.append(r.usage)
        for k, v in r.diag.items():
            if isinstance(v, dict):   # {key: [count, sum]} tallies
                tgt = diag.setdefault(k, {})
                for kk, vv in v.items():
                    tgt[kk] = [a + b for a, b in zip(tgt[kk], vv)] if kk in tgt else list(vv)
            else:
                diag[k] = diag[k] + v if k in diag else (v.copy() if isinstance(v, np.ndarray) else v)
        off += len(r.score)
    return SimResult(seeds=np.concatenate([r.seeds for r in rs]), score=np.concatenate([r.score for r in rs]),
                     team=np.concatenate([r.team for r in rs]), player=np.concatenate([r.player for r in rs]),
                     ot=np.concatenate([r.ot for r in rs]), steps=max(r.steps for r in rs), diag=diag,
                     snaps=np.vstack(snaps) if snaps else None, usage=np.vstack(usage) if usage else None)


def run_games(P: Params, R: np.ndarray, n_per: int, seed: int, playoff=None, snaps=False, usage=False,
              chunk: int = 30000, keep=True):
    """Simulate n_per games of every matchup in R (G, 2, k). Returns (merged SimResult or None, game index per
    sim, per-game summary dict). Sim s of game g uses seed sim_seeds(seed, G * n_per)[g * n_per + s]."""
    G = len(R)
    seeds = sim_seeds(seed, G * n_per)
    gidx = np.repeat(np.arange(G), n_per)
    po = np.zeros(G, bool) if playoff is None else np.asarray(playoff, bool)
    parts, margin, total, home_pts = [], np.zeros(G * n_per), np.zeros(G * n_per), np.zeros(G * n_per)
    for flag in (False, True):
        idx = np.where(po[gidx] == flag)[0]
        for a in range(0, len(idx), chunk):
            sl = idx[a:a + chunk]
            r = simulate(seeds=seeds[sl], params=P, ratings=R[gidx[sl]], playoff=flag, log_sample=0,
                         record_snaps=snaps, record_usage=usage)
            margin[sl], total[sl], home_pts[sl] = r.margin, r.total, r.score[:, 0]
            if keep:
                parts.append((sl, r))
    merged = None
    if keep:
        order = np.argsort(np.concatenate([sl for sl, _ in parts]))
        merged = merge([r for _, r in parts])
        if len(parts) > 1:   # put sims back in game order (snaps keep their own sim ids, consistent with score)
            perm = order
            merged = SimResult(seeds=merged.seeds[perm], score=merged.score[perm], team=merged.team[perm],
                               player=merged.player[perm], ot=merged.ot[perm], steps=merged.steps, diag=merged.diag,
                               snaps=_remap_snaps(merged.snaps, perm), usage=merged.usage)
    M = margin.reshape(G, n_per)
    T = total.reshape(G, n_per)
    summ = {"wp": (M > 0).mean(1) + 0.5 * (M == 0).mean(1), "margin": M.mean(1), "total": T.mean(1),
            "margin_sd": M.std(1), "total_sd": T.std(1), "home_pts": home_pts.reshape(G, n_per).mean(1)}
    return merged, gidx, summ


def _remap_snaps(snaps, perm):
    if snaps is None:
        return None
    inv = np.empty(len(perm), int)
    inv[perm] = np.arange(len(perm))
    out = snaps.copy()
    out[:, 0] = inv[snaps[:, 0].astype(int)]
    return out


# --------------------------------------------------------------------------- checks
def real_spread(games: pl.DataFrame, d: pl.DataFrame) -> dict:
    from .situational import _real_team_games
    m = (games["home_score"] - games["away_score"]).to_numpy().astype(float)
    t = (games["home_score"] + games["away_score"]).to_numpy().astype(float)
    tg = _real_team_games(d.filter(pl.col("game_id").is_in(games["game_id"].to_list())))
    return _spread(m, t, tg["att"].to_numpy().astype(float), (games["home_score"].to_numpy() + games["away_score"].to_numpy()) / 2,
                   games["overtime"].to_numpy().astype(float))


def sim_spread(r: SimResult) -> dict:
    return _spread(r.margin.astype(float), r.total.astype(float), r.team[..., TS["pass_att"]].ravel().astype(float),
                   r.score.mean(1), r.ot.astype(float))


def _spread(m, t, att, pts, ot) -> dict:
    am = np.abs(m)
    return {"points_per_team": float(np.mean(pts)), "margin_sd": float(m.std()), "total_sd": float(t.std()),
            "blowout_rate": float((am >= 21).mean()), "one_score_rate": float((am <= 8).mean()),
            "two_score_rate": float(((am >= 9) & (am <= 16)).mean()), "tie_rate": float((m == 0).mean()),
            "ot_rate": float(np.mean(ot)), "pass_att_sd": float(att.std()), "abs_margin_mean": float(am.mean()),
            "n_games": int(len(m))}


SPREAD_ROWS = [("points_per_team", "Points per team", 0.04, "{:.1f}"), ("margin_sd", "SD of margin", 0.06, "{:.1f}"),
               ("total_sd", "SD of total", 0.06, "{:.1f}"), ("abs_margin_mean", "Average winning margin", 0.06, "{:.1f}"),
               ("blowout_rate", "Blowouts (final margin 21+)", 0.15, "{:.1%}"),
               ("one_score_rate", "One-score games (8 or less)", 0.08, "{:.1%}"),
               ("two_score_rate", "Two-score games (9-16)", 0.12, "{:.1%}"),
               ("ot_rate", "Overtime rate", 0.35, "{:.1%}"), ("tie_rate", "Tie rate", None, "{:.2%}"),
               ("pass_att_sd", "SD of team pass attempts", 0.08, "{:.1f}")]


def spread_table(Rs: dict, Ss: dict, labels: dict) -> tuple[list[str], list[str]]:
    keys = list(Rs)
    head = "| Check | " + " | ".join(f"{labels[k]} real | sim | diff" for k in keys) + " | Tolerance | OK |"
    lines = [head, "|---|" + "---:|---:|---:|" * len(keys) + "---:|:--:|"]
    misses = []
    for key, lab, tol, fmt in SPREAD_ROWS:
        cells, ok = [], "n/a" if tol is None else "yes"
        for k in keys:
            a, b = Rs[k][key], Ss[k][key]
            rel = (b - a) / a if a else np.nan
            t = tol if k == keys[0] or tol is None else tol * CURRENT_TOL_X
            if tol is not None and abs(rel) > t:
                ok = "**no**"
                misses.append(f"{lab} ({labels[k]}): real {fmt.format(a)}, sim {fmt.format(b)} ({rel:+.1%}, tolerance {t:.0%})")
            cells.append(f"{fmt.format(a)} | {fmt.format(b)} | {rel:+.1%}")
        tl = "info" if tol is None else f"±{tol:.0%} / ±{tol * CURRENT_TOL_X:.0%}"
        lines.append(f"| {lab} | " + " | ".join(cells) + f" | {tl} | {ok} |")
    return lines, misses


CURRENT_CHECKS = [("points_per_team", "Points per team", 0.04), ("drives_per_team", "Drives per team", 0.03),
                  ("drive_start_own_yl", "Average drive start (own yard line)", 0.04),
                  ("ko_touchback_rate_2025rules", "Kickoff touchback rate", 0.10),
                  ("ko_return_td_per_game_2025rules", "Kickoff-return TDs per game", 0.5),
                  ("plays_per_team", "Offensive plays per team", 0.03), ("dropbacks_per_team", "Dropbacks per team", 0.04),
                  ("pass_att_per_team", "Pass attempts per team", 0.04), ("rush_att_per_team", "Rush attempts per team", 0.04),
                  ("first_downs_per_team", "First downs per team", 0.04)]


def current_table(T, S) -> tuple[list[str], list[str]]:
    lines = ["| Check | Real (2025+) | Simulated | Diff | Tolerance | OK |", "|---|---:|---:|---:|---:|:--:|"]
    misses = []
    for key, lab, tol in CURRENT_CHECKS:
        a, b = float(T.get(key, np.nan)), float(S.get(key, np.nan))
        rel = (b - a) / a if a else np.nan
        t = tol * CURRENT_TOL_X
        ok = "yes" if abs(rel) <= t else "**no**"
        if ok != "yes":
            misses.append(f"{lab} (2025+): real {a:.4g}, sim {b:.4g} ({rel:+.1%}, tolerance {t:.0%})")
        fmt = "{:.1%}" if "rate" in key else "{:.3g}"
        lines.append(f"| {lab} | {fmt.format(a)} | {fmt.format(b)} | {rel:+.1%} | ±{t:.0%} | {ok} |")
    return lines, misses


def q4_lead_pace(d: pl.DataFrame, r: SimResult) -> list[str]:
    """Leading offense (up 1-8) in the Q4 last 2:00: share of next snaps within 8 s, and mean gap."""
    from .situational import real_snaps, sim_snaps
    out = ["| Offense | Real: within 8 s | Sim | Real mean gap | Sim | Real snaps |", "|---|---:|---:|---:|---:|---:|"]
    R, S = real_snaps(d), sim_snaps(r.snaps)
    for sb, lab in ((4, "up 1-8"), (5, "up 9-16"), (2, "down 1-8"), (3, "tied")):
        sel = (pl.col("tb") == 4) & (pl.col("sb") == sb) & pl.col("gap").is_not_null() & (pl.col("gap") >= 0) & (pl.col("gap") < 90)
        a, b = R.filter(sel)["gap"].to_numpy(), S.filter(sel)["gap"].to_numpy()
        if len(a) < 30 or len(b) < 30:
            continue
        out.append(f"| {lab} | {(a <= 8).mean():.0%} | {(b <= 8).mean():.0%} | {a.mean():.1f} s | {b.mean():.1f} s | {len(a)} |")
    return out


def transmission(g: pl.DataFrame, R: np.ndarray, r: SimResult, gidx: np.ndarray, per: int, d: pl.DataFrame) -> list[str]:
    """How much of the real link between pregame matchup ratings and team-game results the engine reproduces:
    regress each team-game stat on [own pass matchup, own run matchup, home], real vs sim (same games)."""
    keys = ("pass_yds", "dropbacks", "sacks", "pass_att", "ints", "pass_cmp", "rush_yds", "rush_att")
    sim = {k: np.stack([np.bincount(gidx, r.team[:, s, TS[k]].astype(float), minlength=len(R)) / per for s in (0, 1)], 1)
           for k in keys}
    pts = np.stack([np.bincount(gidx, r.score[:, s].astype(float), minlength=len(R)) / per for s in (0, 1)], 1)
    f = d.filter(pl.col("game_id").is_in(g["game_id"].to_list()) & pl.col("kind").is_in(["pass", "run"]) & ~pl.col("two_pt")
                 & pl.col("down").is_not_null())
    agg = f.group_by(["game_id", "posteam"]).agg(
        dropbacks=(pl.col("qb_dropback").fill_null(0) == 1).sum(), sacks=(pl.col("sack").fill_null(0) == 1).sum(),
        pass_att=((pl.col("kind") == "pass") & (pl.col("sack").fill_null(0) == 0) & (pl.col("qb_scramble").fill_null(0) == 0)).sum(),
        pass_cmp=(pl.col("complete_pass").fill_null(0) == 1).sum(), ints=(pl.col("interception").fill_null(0) == 1).sum(),
        pass_yds=pl.col("passing_yards").fill_null(0).sum(), rush_yds=pl.col("rushing_yards").fill_null(0).sum(),
        rush_att=(pl.col("kind") == "run").sum())
    real = {k: np.zeros((g.height, 2)) for k in keys}
    for s_, col in ((0, "home_team"), (1, "away_team")):
        j = g.select("game_id", pl.col(col).alias("posteam")).join(agg, on=["game_id", "posteam"], how="left")
        for k in keys:
            real[k][:, s_] = j[k].fill_null(0).to_numpy()
    rpts = np.stack([g["home_score"].to_numpy(), g["away_score"].to_numpy()], 1).astype(float)
    o = RCOLS.index
    rp = np.stack([R[:, 0, o("off_pass")] + R[:, 1, o("def_pass")], R[:, 1, o("off_pass")] + R[:, 0, o("def_pass")]], 1)
    rr = np.stack([R[:, 0, o("off_run")] + R[:, 1, o("def_run")], R[:, 1, o("off_run")] + R[:, 0, o("def_run")]], 1)
    hm = np.stack([R[:, 0, o("home")], np.zeros(len(R))], 1)
    X = np.column_stack([np.ones(rp.size), rp.ravel(), rr.ravel(), hm.ravel()])

    def coef(y):
        return np.linalg.lstsq(X, np.asarray(y, float).ravel(), rcond=None)[0]

    q = lambda a, b: a / np.maximum(b, 1)  # noqa: E731
    rows = [("Points", rpts, pts), ("Yards per pass attempt", q(real["pass_yds"], real["pass_att"]), q(sim["pass_yds"], sim["pass_att"])),
            ("Completion %", q(real["pass_cmp"], real["pass_att"]), q(sim["pass_cmp"], sim["pass_att"])),
            ("Sack rate", q(real["sacks"], real["dropbacks"]), q(sim["sacks"], sim["dropbacks"])),
            ("INT rate", q(real["ints"], real["pass_att"]), q(sim["ints"], sim["pass_att"])),
            ("Yards per carry", q(real["rush_yds"], real["rush_att"]), q(sim["rush_yds"], sim["rush_att"])),
            ("Dropbacks", real["dropbacks"], sim["dropbacks"])]
    out = ["| Team-game stat | Pass matchup: real | sim | Run matchup: real | sim | Home: real | sim |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for nm, a, b in rows:
        ca, cb = coef(a), coef(b)
        out.append(f"| {nm} | {ca[1]:.3g} | {cb[1]:.3g} | {ca[2]:.3g} | {cb[2]:.3g} | {ca[3]:.3g} | {cb[3]:.3g} |")
    return out


# --------------------------------------------------------------------------- backtest
def no_vig(ml_home, ml_away) -> np.ndarray:
    def imp(x):
        x = np.asarray(x, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(x < 0, -x / (-x + 100), 100 / (x + 100))
    ph, pa = imp(ml_home), imp(ml_away)
    return ph / (ph + pa)


def _metrics(p, margin, total, y_home, y_margin, y_total) -> dict:
    ok = np.isfinite(p) & (y_margin != 0)
    pc = np.clip(p[ok], 1e-4, 1 - 1e-4)
    yy = y_home[ok]
    out = {"n": int(ok.sum()), "brier": float(np.mean((pc - yy) ** 2)),
           "log_loss": float(-np.mean(yy * np.log(pc) + (1 - yy) * np.log(1 - pc)))}
    if margin is not None:
        mm = np.isfinite(margin)
        out["margin_mae"] = float(np.mean(np.abs(margin[mm] - y_margin[mm])))
        out["margin_rmse"] = float(np.sqrt(np.mean((margin[mm] - y_margin[mm]) ** 2)))
        out["margin_slope"] = float(np.polyfit(margin[mm], y_margin[mm], 1)[0]) if margin[mm].std() > 0 else np.nan
    if total is not None:
        tm = np.isfinite(total)
        out["total_mae"] = float(np.mean(np.abs(total[tm] - y_total[tm])))
        out["total_rmse"] = float(np.sqrt(np.mean((total[tm] - y_total[tm]) ** 2)))
        out["total_slope"] = float(np.polyfit(total[tm], y_total[tm], 1)[0]) if total[tm].std() > 0 else np.nan
    return out


ANCHOR_ITERS = 8          # updates after the first run
ANCHOR_SOLVE_SIMS = 300   # sims per game while solving; the final run uses the full count with the solved shifts
ANCHOR_TOL = 0.25         # points per team
ANCHOR_SLOPE0 = 57.0      # starting guess: team points per EPA/play added to both offense ratings


def anchor(P: Params, R: np.ndarray, target_home, target_away, n_per: int, seed: int, playoff=None, first=None, log=print):
    """Market anchor (design doc, optional layer): shift each team's offense efficiency (the same EPA/play on its
    pass and run offense ratings, so every rating term carries it) until the simulated mean home and away points
    equal the market's: home = (total + spread) / 2, away = (total - spread) / 2. Players, matchups, tendencies
    and game flow are untouched. Common random numbers (same seeds every iteration); the reported run is the
    last solver evaluation. ``first``: the independent run's summary (d = 0), reused as iteration 0.
    Returns (shifts (G, 2), summary, |error| (G, 2))."""
    G = len(R)
    io, ir = RCOLS.index("off_pass"), RCOLS.index("off_run")
    tgt = np.column_stack([target_home, target_away]).astype(float)
    ok = np.isfinite(tgt).all(1)
    d = np.zeros((G, 2))
    slope = np.full((G, 2), ANCHOR_SLOPE0)
    prev = None
    s = first
    for it in range(ANCHOR_ITERS + 1):
        if s is None:
            Ra = R.copy()
            Ra[:, :, io] += d
            Ra[:, :, ir] += d
            _, _, s = run_games(P, Ra, n_per, seed, playoff=playoff, keep=False)
        pts = np.column_stack([s["home_pts"], s["total"] - s["home_pts"]])
        err = np.where(ok[:, None], tgt - pts, 0.0)
        if prev is not None:   # one slope pooled over all games (per-game secants are too noisy)
            dd, dp = d - prev[0], pts - prev[1]
            if (dd ** 2).sum() > 0:
                slope[:] = np.clip((dp * dd).sum() / (dd ** 2).sum(), 15.0, 150.0)
        log(f"    anchor iteration {it}: max |error| {np.abs(err).max():.2f}, mean |error| {np.abs(err).mean():.3f} points")
        if np.abs(err).max() < ANCHOR_TOL or it == ANCHOR_ITERS:
            break
        prev = (d.copy(), pts.copy())
        d = d + err / slope
        s = None
    return d, s, np.abs(err)


def backtest(season: int, sims: int, seed: int, data_before: dt.date, log=print, with_anchor: bool = True) -> pl.DataFrame:
    cfg_path = HOLDOUT_CFG[season]
    cfg = tomllib.load(open(cfg_path, "rb"))
    P = Params(cfg_path)
    games = schedule([season], types=("REG", "WC", "DIV", "CON", "SB"), before=data_before)
    R, info = game_inputs(games, cfg, data_before)
    t0 = time.time()
    po = (games["game_type"] != "REG").to_numpy()
    _, _, s = run_games(P, R, sims, seed + season, playoff=po, keep=False)
    log(f"  holdout {season}: {games.height} games x {sims} sims in {time.time() - t0:.0f} s")
    anc = {}
    if with_anchor:
        sp, tl = games["spread_line"].cast(pl.Float64).to_numpy(), games["total_line"].cast(pl.Float64).to_numpy()
        th, ta = (tl + sp) / 2, (tl - sp) / 2
        dsh, _, _ = anchor(P, R, th, ta, ANCHOR_SOLVE_SIMS, seed + season, playoff=po, log=log)
        Ra = R.copy()
        for c in ("off_pass", "off_run"):
            Ra[:, :, RCOLS.index(c)] += dsh
        _, _, sa = run_games(P, Ra, sims, seed + season, playoff=po, keep=False)
        err = np.abs(np.column_stack([th - sa["home_pts"], ta - (sa["total"] - sa["home_pts"])]))
        err = np.where(np.isfinite(err), err, 0.0)
        log(f"  anchored final run ({sims} sims): mean |error| {err.mean():.2f} points per team")
        anc = dict(anc_wp=pl.Series(sa["wp"]), anc_margin=pl.Series(sa["margin"]), anc_total=pl.Series(sa["total"]),
                   anc_shift_home=pl.Series(dsh[:, 0]), anc_shift_away=pl.Series(dsh[:, 1]),
                   anc_err=pl.Series(err.max(1)))
    out = games.select("game_id", "season", "week", "game_type", "gday", "home_team", "away_team", "neutral",
                       "home_score", "away_score", "home_moneyline", "away_moneyline", "spread_line", "total_line")
    out = out.with_columns(new_wp=pl.Series(s["wp"]), new_margin=pl.Series(s["margin"]), new_total=pl.Series(s["total"]),
                           new_margin_sd=pl.Series(s["margin_sd"]), new_total_sd=pl.Series(s["total_sd"]),
                           qb_change=(info["qb_change_home"] | info["qb_change_away"]), rated=info["rated"], **anc,
                           mkt_wp=pl.Series(no_vig(games["home_moneyline"].to_numpy(), games["away_moneyline"].to_numpy())),
                           **{f"r_{c}_{side}": pl.Series(R[:, k, j]) for k, side in ((0, "h"), (1, "a"))
                              for j, c in enumerate(RCOLS) if c != "home"})
    old = pl.read_parquet(D.PROCESSED / "wf_predictions.parquet").select(
        "game_id", pl.col("sim_wp").alias("old_wp"), pl.col("sim_margin").alias("old_margin"),
        pl.col("sim_total").alias("old_total"))
    return out.join(old, on="game_id", how="left")


def backtest_tables(bt: pl.DataFrame) -> list[str]:
    y_m = (bt["home_score"] - bt["away_score"]).to_numpy().astype(float)
    y_t = (bt["home_score"] + bt["away_score"]).to_numpy().astype(float)
    y_h = (y_m > 0).astype(float)
    lines = []

    def block(mask, title):
        b = bt.filter(pl.Series(mask))
        ym, yt, yh = y_m[mask], y_t[mask], y_h[mask]
        has_old = b["old_wp"].is_not_null().to_numpy()
        has_mkt = b["mkt_wp"].is_not_null().to_numpy() & b["spread_line"].is_not_null().to_numpy() & b["total_line"].is_not_null().to_numpy()
        both = has_old & has_mkt
        f = lambda c: b[c].cast(pl.Float64).fill_null(np.nan).to_numpy()  # noqa: E731
        rows = [("New engine", _metrics(f("new_wp")[both], f("new_margin")[both], f("new_total")[both], yh[both], ym[both], yt[both]))]
        if "anc_wp" in b.columns:
            rows.append(("New engine, market anchor on", _metrics(f("anc_wp")[both], f("anc_margin")[both], f("anc_total")[both],
                                                                  yh[both], ym[both], yt[both])))
        rows += [
                ("Old engine", _metrics(f("old_wp")[both], f("old_margin")[both], f("old_total")[both], yh[both], ym[both], yt[both])),
                ("Market (no-vig ML, spread, total)", _metrics(f("mkt_wp")[both], f("spread_line")[both], f("total_line")[both],
                                                              yh[both], ym[both], yt[both]))]
        lines.extend([f"\n#### {title}: {int(both.sum())} games with market lines and an old-engine prediction "
                      f"(of {len(b)})\n",
                      "| Predictor | Brier (win) | Log loss | Margin MAE | Margin RMSE | Margin slope | Total MAE | Total RMSE | Total slope |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for nm, m in rows:
            lines.append(f"| {nm} | {m['brier']:.4f} | {m['log_loss']:.4f} | {m['margin_mae']:.2f} | {m['margin_rmse']:.2f} | "
                         f"{m['margin_slope']:.2f} | {m['total_mae']:.2f} | {m['total_rmse']:.2f} | {m['total_slope']:.2f} |")
        # distance to the market
        mk = lambda c: f(c)[both]  # noqa: E731
        lines.extend(["", "| vs market (same games) | WP mean abs gap | WP corr | Margin mean abs gap (vs spread) | Margin corr | "
                  "Total mean abs gap | Total corr | Mean total minus line |", "|---|---:|---:|---:|---:|---:|---:|---:|"])
        cmp_rows = [("New engine", "new_wp", "new_margin", "new_total")]
        if "anc_wp" in b.columns:
            cmp_rows.append(("New engine, market anchor on", "anc_wp", "anc_margin", "anc_total"))
        for nm, w, mg, tt in cmp_rows + [("Old engine", "old_wp", "old_margin", "old_total")]:
            lines.append(f"| {nm} | {np.mean(np.abs(mk(w) - mk('mkt_wp'))):.1%} | {np.corrcoef(mk(w), mk('mkt_wp'))[0, 1]:.3f} | "
                         f"{np.mean(np.abs(mk(mg) - mk('spread_line'))):.2f} | {np.corrcoef(mk(mg), mk('spread_line'))[0, 1]:.3f} | "
                         f"{np.mean(np.abs(mk(tt) - mk('total_line'))):.2f} | {np.corrcoef(mk(tt), mk('total_line'))[0, 1]:.3f} | "
                         f"{np.mean(mk(tt) - mk('total_line')):+.2f} |")

    allm = np.ones(bt.height, bool)
    for nm, m in (("2025 and 2026 to date, all games", allm),
                  ("2025", (bt["season"] == 2025).to_numpy()), ("2026 to date", (bt["season"] == 2026).to_numpy()),
                  ("Games where a starting QB differs from the team's recent starter", bt["qb_change"].to_numpy()),
                  ("Games with the regular starting QBs", ~bt["qb_change"].to_numpy())):
        if m.sum() >= 20:
            block(m, nm)
    return lines


# --------------------------------------------------------------------------- report
def main(argv=None):
    from .exits import exits_report
    from .situational import endgame_report, report as situational_report
    from . import usage as U
    from .validate import WHY, _real_key, cached_real_targets, compare, pass_rate_table, sim_values
    ap = argparse.ArgumentParser(description="Stage 2 checks and backtest")
    ap.add_argument("--as-of", default=dt.date.today().isoformat())
    ap.add_argument("--per-game", type=int, default=25, help="sims per real game for the checks")
    ap.add_argument("--holdout-sims", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--skip-backtest", action="store_true")
    a = ap.parse_args(argv)
    as_of = dt.date.fromisoformat(a.as_of)
    per, hs = (5, 150) if a.quick else (a.per_game, a.holdout_sims)
    out = QUICK_OUT if a.quick else OUT
    P = Params()
    cfg = P.c
    log = print
    body, misses, J = [], [], {}

    # ---- 2023-25 matchups (checks)
    g3 = schedule(CHECK_SEASONS, before=as_of)
    R3, _ = game_inputs(g3, cfg, as_of)
    t0 = time.time()
    with cache.step("stage2 checks sim", per=per):
        r3, gidx3, _ = run_games(P, R3, per, a.seed, snaps=True, usage=True)
    secs = time.time() - t0
    log(f"2023-25: {g3.height} games x {per} sims in {secs:.0f} s")
    d3 = D.load_pbp(as_of, 3)
    gc = schedule(CURRENT, before=as_of)
    Rc, _ = game_inputs(gc, cfg, as_of)
    rc, _, _ = run_games(P, Rc, per, a.seed + 1, snaps=True)
    dc = D.load_pbp(as_of, seasons=CURRENT)
    Rs = {"3": real_spread(g3, d3), "c": real_spread(gc, dc)}
    Ss = {"3": sim_spread(r3), "c": sim_spread(rc)}
    J["spread"] = {"real": Rs, "sim": Ss}
    sp_lines, sp_miss = spread_table(Rs, Ss, {"3": "2023-25", "c": "2025+"})
    misses += sp_miss
    body += ["\n## Spread of outcomes (real matchups, walk-forward ratings)\n",
             f"Each real regular-season game simulated {per} times with both teams' pregame ratings and tendencies. "
             f"2023-25: {g3.height} games; 2025+: {gc.height} games (tolerances 1.5x wider).\n"] + sp_lines
    # 2025+ current-rule targets
    Tc = cached_real_targets(as_of, CURRENT)
    Sc = sim_values(rc)
    c_lines, c_miss = current_table(Tc, Sc)
    misses += c_miss
    body += ["\n## Current-rule and volume checks vs 2025+ (2025 and 2026 to date)\n",
             "Points, drives and drive start depend on the 2025 kickoff rules; volume drives props. "
             f"Tolerances are the Stage 1 ones x{CURRENT_TOL_X} for the smaller sample.\n"] + c_lines
    J["current"] = {"real": {k: Tc.get(k) for k, *_ in CURRENT_CHECKS}, "sim": {k: Sc.get(k) for k, *_ in CURRENT_CHECKS}}
    # transmission
    body += ["\n## How much team strength the engine carries (2023-25)\n",
             "Each team-game stat regressed on the team's pregame pass matchup (its offense + the opposing defense, EPA per "
             "dropback), run matchup and home. Real games vs the same games simulated (sim = mean of its sims). Equal "
             "coefficients mean the engine turns ratings into results the way real games do.\n"] + transmission(g3, R3, r3, gidx3, per, d3)
    # Q4 pace
    body += ["\n## Pace in the Q4 last 2:00 (2023-25)\n", "Seconds of game clock to the same offense's next snap.\n"] + q4_lead_pace(d3, r3)
    # Stage 1 checks on the 2023-25 matchups
    T3 = cached_real_targets(as_of)
    S3 = sim_values(r3)
    J["core_sim"] = {k: (float(v) if np.ndim(v) == 0 else None) for k, v in S3.items()}
    core_lines, core_miss = compare(T3, S3)
    misses += [f"[2023-25 table] {m}" for m in core_miss]
    sit_lines, sit_flags, _ = situational_report(d3, r3)
    eg_lines, eg_flags = endgame_report(d3, r3)
    ex_lines, ex_flags = exits_report(cfg["qb_exit"], r3)
    ru = cache.get_or_make("real_usage", _real_key(as_of, U), lambda: U.real_usage(as_of))
    us_lines, us_flags = U.report(ru, U.sim_usage(r3.usage))
    misses += [f"Situational: {f}" for f in sit_flags] + [f"End of half: {f}" for f in eg_flags] + \
              [f"QB exits: {f}" for f in ex_flags] + [f"Depth slots: {f}" for f in us_flags]
    body += ["\n## Stage 1 checks on the real 2023-25 matchups (vs 2023-25)\n"] + core_lines + pass_rate_table(T3, S3) + \
            sit_lines + eg_lines + ex_lines + us_lines

    # ---- backtest
    bt_lines = []
    if not a.skip_backtest:
        bts = []
        with cache.step("stage2 backtest", sims=hs):
            for season in (2025, 2026):
                bts.append(backtest(season, hs, a.seed, as_of, log=log))
        bt = pl.concat(bts, how="diagonal_relaxed")
        bt.write_parquet(cache.DIR / ("stage2_backtest_quick.parquet" if a.quick else "stage2_backtest.parquet"))
        if not a.quick:
            bt.write_parquet(D.PROCESSED / "pbp_stage2_backtest.parquet")
        cov = {"games": bt.height, "with_moneyline": int(bt["mkt_wp"].is_not_null().sum()),
               "with_spread": int(bt["spread_line"].is_not_null().sum()), "with_total": int(bt["total_line"].is_not_null().sum()),
               "with_old_engine": int(bt["old_wp"].is_not_null().sum()), "qb_change_games": int(bt["qb_change"].sum())}
        J["backtest_coverage"] = cov
        bt_lines = ["\n## Backtest: 2025 and 2026 to date (holdout)\n",
                    f"Holdout configs: 2025 fit on 2022-24, 2026 fit on 2023-25 (kickoff tables use 2025 games: the "
                    f"rules didn't exist before). Ratings and tendencies are walk-forward per game. {hs} sims per game.\n",
                    f"Coverage: {cov['games']} games; nflverse closing lines: moneyline {cov['with_moneyline']}, spread "
                    f"{cov['with_spread']}, total {cov['with_total']}; old-engine walk-forward predictions "
                    f"{cov['with_old_engine']}; games with a QB change {cov['qb_change_games']}.\n",
                    "Margin slope: regression of the real margin on the predicted one (1 = right scale; below 1 = "
                    "predictions too spread out). Win metrics leave out ties."] + backtest_tables(bt)

    head = ["# Play-by-play engine, Stage 2 checks (team strength)\n",
            f"Config fit {P.meta['fit_date']} on seasons {P.meta['seasons']}; ratings and tendencies walk-forward "
            f"(data before {as_of}). Check sims: {len(r3.score):,} (2023-25) + {len(rc.score):,} (2025+); "
            f"{secs:.0f} s for the 2023-25 batch ({secs / len(r3.score) * 1e4:.1f} s per 10,000)."
            + (" **Quick run.**" if a.quick else "") + "\n"]
    text = "\n".join(head + body + bt_lines + ["\n## Checks outside tolerance\n"] + ([f"- {m}" for m in misses] or ["- none"])) + "\n"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    json.dump(J, open(out.with_suffix(".json"), "w"), indent=1, default=float)
    print(text[:3000])
    print("wrote", out)


if __name__ == "__main__":
    main()
