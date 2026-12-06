"""Props scoreboard (user 2026-12-06): score any version / variant against closing lines. Report only, results only,
no recommendation; 2026 is never used to accept or reject a change (props rule v2.1).

    python -m nflsim.pbp_stage3.props_scoreboard                                   # reference rows, weeks 1-7
    python -m nflsim.pbp_stage3.props_scoreboard --weeks 1 7 --add J1=<predictions dir> [--add NAME=DIR ...]

A version = a locked predictions directory (blind / backtest lock: predictions_anchored.parquet + lock.json).
Reference rows: v1, v2.1, v2.2 (refit), all on the same corrected 2026 player set and walk-forward ratings
(diagnostics/stage3/backtest_*/predictions). Note: the "v1" backtest is the v1 engine plus v2's Stage 3 QB term
(diagnostics/pbp_qb_yards_ladder.md); forward v1's own QB handling differs on QB-change games.

Per market (pushes excluded, players who played; lines = closing snapshots, blind_eval.props_report):
- model - market log loss, and 50/50 blend - market log loss, each with the SE of the per-row difference;
- side picking: model side = over if model P(over) > market P(over). Won = share of picks that won; base = the same
  mix of sides picked at random given the market's base rates (n_over x over rate + n_under x under rate) / n;
  skill = won - base, SE = sqrt(won (1 - won) / n). Market-implied = the market's own probability for the picked side.
Each version is scored on its own matched set (n per row); versions with the same player set match almost exactly.
Writes diagnostics/pbp_props_scoreboard_w<a>-<b>.md.
"""
from __future__ import annotations

import contextlib
import io
import sys

import numpy as np

from nflsim.pbp_engine import data as D

from . import blind_eval as BE

REFERENCE = {"v1": D.ROOT / "diagnostics" / "stage3" / "backtest_v1" / "predictions",
             "v2.1": D.ROOT / "diagnostics" / "stage3" / "backtest_v21" / "predictions",
             "v2.2": D.ROOT / "diagnostics" / "stage3" / "backtest_v22refit" / "predictions"}
EPS = 1e-4
SIDE_MARKETS = ("receiving_yards", "receptions", "rushing_yards", "rush_attempts")


def _ll_rows(p, y):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    y = np.asarray(y, float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def score(lock_dir, weeks=(1, 7)):
    BE.LOCK, BE.SUFFIX = lock_dir, "_v2"
    BE.PROPS_WEEKS = tuple(weeks)
    with contextlib.redirect_stdout(io.StringIO()):
        BE.props_report()
    R = BE.LAST["R"]
    out = {}
    for mkt in BE.MARKET_STAT:
        x = R[R.market == mkt]
        if not len(x):
            continue
        y, pm, pmod = x.y.values.astype(float), x.p_market.values, x.p_model.values
        lm, lk, lb = _ll_rows(pmod, y), _ll_rows(pm, y), _ll_rows(0.5 * (pmod + pm), y)
        n = len(y)
        r = {"n": n, "ll_model": (lm - lk).mean(), "ll_model_se": (lm - lk).std(ddof=1) / np.sqrt(n),
             "ll_blend": (lb - lk).mean(), "ll_blend_se": (lb - lk).std(ddof=1) / np.sqrt(n)}
        if mkt in SIDE_MARKETS:
            over = pmod > pm
            base_o = y.mean()
            won = (y[over].sum() + (1 - y[~over]).sum()) / n
            base = (over.sum() * base_o + (~over).sum() * (1 - base_o)) / n
            r.update(over_rate=base_o, n_over=int(over.sum()), won=won, base=base, skill=won - base,
                     skill_se=np.sqrt(won * (1 - won) / n), mkt_implied=(pm[over].sum() + (1 - pm[~over]).sum()) / n)
        out[mkt] = r
    return out


def report(versions: dict, weeks=(1, 7)) -> list[str]:
    res = {lab: score(d, weeks) for lab, d in versions.items()}
    labs = list(res)
    md = [f"# Props scoreboard, 2026 weeks {weeks[0]}-{weeks[1]} vs closing lines (report only; results only, no recommendation)",
          "", __doc__.split("\n\n")[2].replace("\n", " "), "",
          "## Log loss vs the market (lower is better; > 0 = the market is better); SE of the per-row difference", "",
          "| market | " + " | ".join(f"n {x} | model - market {x} | blend - market {x}" for x in labs) + " |",
          "|---|" + "---:|---:|---:|" * len(labs)]
    for mkt in BE.MARKET_STAT:
        cells = []
        for lab in labs:
            r = res[lab].get(mkt)
            cells += ["", "", ""] if r is None else [str(r["n"]), f"{r['ll_model']:+.4f} ({r['ll_model_se']:.4f})",
                                                    f"{r['ll_blend']:+.4f} ({r['ll_blend_se']:.4f})"]
        md.append(f"| {mkt}{' (QB: low sample)' if mkt in BE.QB_MARKETS else ''} | " + " | ".join(cells) + " |")
    md += ["", "## Side picking vs the base rate", "",
           "Won = share of the model's picks that won; base = same mix of sides at random; skill = won - base (SE); "
           "market = the market's implied probability for the picked sides.", "",
           "| market | over rate | " + " | ".join(f"{x}: over picks / n | won | base | skill (SE) | market" for x in labs) + " |",
           "|---|---:|" + "---|---:|---:|---:|---:|" * len(labs)]
    for mkt in SIDE_MARKETS:
        cells, orate = [], ""
        for lab in labs:
            r = res[lab].get(mkt)
            if r is None or "won" not in r:
                cells += ["", "", "", "", ""]
                continue
            orate = f"{r['over_rate']:.1%}"
            cells += [f"{r['n_over']} / {r['n']}", f"{r['won']:.1%}", f"{r['base']:.1%}",
                      f"{r['skill']:+.1%} ({r['skill_se']:.1%})", f"{r['mkt_implied']:.1%}"]
        md.append(f"| {mkt} | {orate} | " + " | ".join(cells) + " |")
    return md


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    weeks = (int(a[a.index("--weeks") + 1]), int(a[a.index("--weeks") + 2])) if "--weeks" in a else (1, 7)
    versions = dict(REFERENCE)
    for i, x in enumerate(a):
        if x == "--add":
            k, v = a[i + 1].split("=", 1)
            versions[k] = __import__("pathlib").Path(v)
    md = report(versions, weeks)
    out = D.ROOT / "diagnostics" / f"pbp_props_scoreboard_w{weeks[0]:02d}-{weeks[1]:02d}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
