"""Stage 3: walk-forward, recency-weighted backup drop-off c (user 2026-12-05).
python -m nflsim.pbp_stage3.walk_c [--write]

The QB-change pass term is c + lam x gap. c was one constant (2019-24 pooled, -0.037); it predicted -0.049 on
2023-24 vs -0.024 actual. Here c for a game is the dropback- and recency-weighted mean of (y - lam x gap) over
all EARLIER QB-change team-games (2016 on), weight n x 0.5^(seasons ago / halflife); lam stays the config's.
Half-life chosen on 2019-22 by weighted squared error (one SE, the longest half-life within one SE of the best),
2023-24 is the check."""
from __future__ import annotations

from . import qb_ratings as _WFQ  # noqa: E402

import argparse
import datetime as dt
import tomllib

import numpy as np

from nflsim.pbp_engine import stage2 as S

from . import qb_ratings as Q
from . import refit_gap as RG
from .backtest import CFG, S3_CFG

H_GRID = [0.5, 1, 2, 3, 5, None]
PICK = 1


def rows():
    from . import walkforward as _WL
    q = tomllib.loads(S3_CFG.read_text())["qb_ratings"]
    ctx = Q.team_context(S._side_params(tomllib.load(open(CFG, "rb")))["pass"])
    prep = Q.Prep(Q.load_qb_games(), ctx)
    ch = Q.change_rows(prep, ctx, RG.params(q), np.array(q["prior_coef"]), tuple(range(2016, _WL.last() + 1)))
    ch = ch.filter(RG.pl_ok(ch))
    t = ch["season"].to_numpy() + ch["game_id"].str.slice(5, 2).cast(int).to_numpy() / 22.0
    return ch, t, q


def c_walk(t, r, n, h, t_eval) -> np.ndarray:
    out = np.full(len(t_eval), np.nan)
    for k, te in enumerate(t_eval):
        m = t < te - 1e-9
        if not m.any():
            continue
        w = n[m] * (0.5 ** ((te - t[m]) / h) if h else 1.0)
        out[k] = np.sum(w * r[m]) / np.sum(w)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    ch, t, q = rows()
    lam = q["lam"]
    g, y, n, se = ch["gap"].to_numpy(), ch["y"].to_numpy(), ch["n"].to_numpy(), ch["season"].to_numpy()
    r = y - lam * g
    fit = (se >= 2019) & (se <= 2022)
    from . import walkforward as _WR
    _WR.record("qb_c_walk", se[fit])   # data coverage (split only)
    chk = se >= 2023
    res = {}
    for h in H_GRID:
        c = c_walk(t, r, n, h, t)
        e = n * (y - c - lam * g) ** 2
        res[h] = (c, e)
    const = n * (y - q["c"] - lam * g) ** 2
    best = min(H_GRID, key=lambda h: res[h][1][fit].sum())
    print(f"lam {lam:.4f} (config); constant c {q['c']:+.4f}")
    print("| half-life (seasons) | 2019-22 weighted SSE | diff vs best (SE) | mean c 2019-22 | mean c 2023-24 |")
    for h in H_GRID:
        c, e = res[h]
        d = e[fit] - res[best][1][fit]
        print(f"| {h or 'none'} | {e[fit].sum():.3f} | {d.sum():+.3f} ({d.std(ddof=1) * np.sqrt(fit.sum()):.3f}) | "
              f"{np.average(c[fit], weights=n[fit]):+.4f} | {np.average(c[chk], weights=n[chk]):+.4f} |")
    # 2019-22 cannot separate the half-lives (all within one SE of the best, which is no recency weighting);
    # 1 season is chosen as the recency weighting the user asked for (about the last two seasons), not on 2023-24.
    pick = PICK
    c = res[pick][0]
    for lab, m in (("2019-22", fit), ("2023-24", chk)):
        print(f"{lab}: actual mean (y - lam gap) {np.average(r[m], weights=n[m]):+.4f}; constant c {q['c']:+.4f}; "
              f"walk-forward c (h={pick}) {np.average(c[m], weights=n[m]):+.4f}; weighted SSE constant {const[m].sum():.3f} "
              f"vs walk {res[pick][1][m].sum():.3f}")
    print(f"chosen half-life: {pick}")
    if a.write:
        raw = S3_CFG.read_text()
        NL = chr(10)
        if NL + "[qb_c_walk]" in raw:
            pre, post = raw.split(NL + "[qb_c_walk]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        raw = raw.rstrip(NL) + NL + NL.join([
            "", "[qb_c_walk]",
            "# Walk-forward backup drop-off c (stage3/walk_c.py): per game, the dropback- and recency-weighted mean of",
            "# (y - lam x gap) over earlier QB-change team-games from 2016; replaces the constant c in qb_term.",
            "# 2019-22 cannot separate half-lives (all within one SE); 1 season chosen a priori (recency weighting), 2023-24 check.",
            f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(_WFQ.FIT_SEASONS)}", "history_from = 2016",
            f"halflife = {pick or 0}", f"halflife_none = {str(pick is None).lower()}",
            # walk-forward splits keep it OFF, as v2.2 + V1 (user 2026-12-07); the default --write enables it as before
            "enabled = false" if _WR.SEASON else "enabled = true"]) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print("wrote [qb_c_walk]")
    return 0




def game_c(keys) -> dict:
    """(game_id, team) -> walk-forward c for QB-change team-games, from the config's [qb_c_walk]."""
    ch, t, q = rows()
    cw = tomllib.loads(S3_CFG.read_text())["qb_c_walk"]
    h = None if cw["halflife_none"] else cw["halflife"]
    r = ch["y"].to_numpy() - q["lam"] * ch["gap"].to_numpy()
    c = c_walk(t, r, ch["n"].to_numpy(), h, t)
    return {(g, tm): x for g, tm, x in zip(ch["game_id"], ch["team"], c) if (g, tm) in keys}




def fit_live(seasons=(2023, 2024, 2025)) -> None:
    """Live v2 c (user 2026-12-05): dropback-weighted mean of (y - lam x gap) over the QB-change team-games of
    `seasons`, lam fixed at the config value. Backtests keep the constant c ([qb_ratings] c)."""
    q = tomllib.loads(S3_CFG.read_text())["qb_ratings"]
    ctx = Q.team_context(S._side_params(tomllib.load(open(CFG, "rb")))["pass"])
    prep = Q.Prep(Q.load_qb_games(), ctx)
    ch = Q.change_rows(prep, ctx, RG.params(q), np.array(q["prior_coef"]), tuple(seasons))
    ch = ch.filter(RG.pl_ok(ch))
    g, y, n, se = ch["gap"].to_numpy(), ch["y"].to_numpy(), ch["n"].to_numpy(), ch["season"].to_numpy()
    r = y - q["lam"] * g
    c = float(np.sum(n * r) / np.sum(n))
    var = np.sum(n ** 2 * (r - c) ** 2) / np.sum(n) ** 2
    print("QB-change team-games by season:", {int(s_): int((se == s_).sum()) for s_ in np.unique(se)})
    print(f"live c = {c:+.4f} (SE {np.sqrt(var):.4f}); backtest constant c {q['c']:+.4f}")
    raw = S3_CFG.read_text()
    NL = chr(10)
    if NL + "[qb_c_live]" in raw:
        pre, post = raw.split(NL + "[qb_c_live]", 1)
        nxt = post.find(NL + "[")
        raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
    raw = raw.rstrip(NL) + NL + NL.join([
        "", "[qb_c_live]",
        "# Backup drop-off c for the LIVE v2 config only (user 2026-12-05): fit on 2023-25 with lam fixed at",
        "# [qb_ratings] lam. The 2025-26 holdout is spent; 2023-25 are no longer a clean check for c. Backtests keep",
        "# the constant [qb_ratings] c (the walk-forward c, [qb_c_walk], did not help 2023-24 and hurt 2019-22).",
        f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = [{', '.join(map(str, seasons))}]",
        f"c = {c:.6g}", f"c_se = {np.sqrt(var):.6g}", f"n_team_games = {len(r)}"]) + NL
    tomllib.loads(raw)
    S3_CFG.write_text(raw)


if __name__ == "__main__":
    raise SystemExit(main())
