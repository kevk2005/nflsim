"""Fit and select the Stage 3 QB-rating settings: python -m nflsim.pbp_stage3.fit_qb

Model selection uses only the fit seasons (2019-22): leave one season out (fit on the other three, score
the held season), for each candidate. The score is the error predicting a QB-change team-game's pass
efficiency gap (starter's opponent-adjusted EPA per dropback minus the team's pregame off_pass), per
dropback. The simplest candidate within one standard error (paired, per game) of the best is chosen,
refit on 2019-22, and then scored in-sample (2019-22) and out-of-sample (2023-24). Writes
config/pbp_stage3.toml [qb_ratings] and diagnostics/pbp_stage3_qb_fit.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib
from dataclasses import asdict, replace

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.tomlw import dumps

from . import qb_ratings as Q

HOLDOUT_CFG = ROOT / "config" / "holdout" / "pbp_engine_2025.toml"   # Stage 2 settings for dev checks
from . import walkforward as _WF
if _WF.SEASON:          # walk-forward split: the split's engine config (Stage 2 tuned on F)
    HOLDOUT_CFG = _WF.engine_cfg()
OUT_CFG = ROOT / "config" / "pbp_stage3.toml"
if _WF.SEASON:
    OUT_CFG = _WF.stage3_cfg()
OUT_MD = ROOT / "diagnostics" / "pbp_stage3_qb_fit.md"

# candidates, simplest first (complexity = number of fitted settings); the first within 1 SE of the best wins
CANDIDATES = [
    # name, QBParams overrides, settings held fixed in tuning, lambda mode, intercept
    ("Stage 2 (no QB term)", {}, (), "zero", False),
    ("one prior, lambda = 1", {"prior": "one"}, ("garbage_w",), "one", False),
    ("one prior", {"prior": "one"}, ("garbage_w",), "fit", False),
    ("one prior + backup drop-off c", {"prior": "one"}, ("garbage_w",), "fit", True),
    ("draft-group prior", {"prior": "group"}, ("garbage_w",), "fit", False),
    ("draft-group prior + c", {"prior": "group"}, ("garbage_w",), "fit", True),
    ("draft group + experience prior", {"prior": "group_exp"}, ("garbage_w",), "fit", False),
    ("draft group + experience prior + c", {"prior": "group_exp"}, ("garbage_w",), "fit", True),
    ("draft group + experience + c, garbage weight tuned", {"prior": "group_exp"}, (), "fit", True),
]


def n_settings(over: dict, fixed, lam_mode, intercept) -> int:
    if lam_mode == "zero":
        return 0
    k = 3 + (0 if "garbage_w" in fixed else 1)                 # K, halflife, season_carry (+ garbage_w)
    k += {"one": 1, "group": len(Q.GROUPS), "group_exp": len(Q.GROUPS) + 1}[over.get("prior", "group_exp")]
    return k + (1 if lam_mode == "fit" else 0) + (1 if intercept else 0)


def fit_one(prep, ctx, seasons, over, fixed, lam_mode, intercept, gw_team, log):
    start = replace(Q.QBParams(), garbage_w=gw_team, **over)
    if lam_mode == "zero":
        return start, np.zeros(1), 0.0, 0.0, None
    p, theta = Q.tune(prep, seasons, start, fixed=fixed, log=log)
    ch = Q.change_rows(prep, ctx, p, theta, seasons)
    _WF.record("qb_ratings", ch["season"].to_numpy())   # data coverage (split only)
    if lam_mode == "one":
        lam, c = 1.0, 0.0
    else:
        lam, _, c, _ = Q.fit_lambda(ch, intercept)
    return p, theta, lam, c, ch


def score(prep, ctx, p, theta, lam, c, seasons, lam_mode):
    if lam_mode == "zero":
        ch = Q.change_rows(prep, ctx, Q.QBParams(), np.zeros(5), seasons)
        return Q.gap_loss(ch, 0.0, 0.0), ch
    ch = Q.change_rows(prep, ctx, p, theta, seasons)
    return Q.gap_loss(ch, lam, c), ch


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--use", choices=[c[0] for c in CANDIDATES],
                    help="user override of the one-SE pick (recorded in the config and the report)")
    a = ap.parse_args(argv)
    log = (lambda *x: None) if a.quiet else print
    cfg = tomllib.load(open(HOLDOUT_CFG, "rb"))
    pp = S._side_params(cfg)["pass"]
    ctx = Q.team_context(pp)
    prep = Q.Prep(Q.load_qb_games(), ctx)
    fit_years = list(Q.FIT_SEASONS)
    md = [f"# Stage 3, item 1: QB ratings fit ({dt.date.today().isoformat()})", "",
          f"Fit seasons {Q.FIT_SEASONS[0]}-{Q.FIT_SEASONS[-1]}, check seasons {Q.CHECK_SEASONS[0]}-{Q.CHECK_SEASONS[-1]}. "
          "Score: QB-change team-games, dropback-weighted squared error of the starter's opponent-adjusted EPA per "
          "dropback minus the team's pregame off_pass, per dropback (lower is better).", "",
          "## Model selection: leave one fit season out (2019-22 only)", "",
          "| candidate | fitted settings | CV loss | diff vs best | SE of diff |", "|---|---:|---:|---:|---:|"]
    cv = {}
    for name, over, fixed, lam_mode, icpt in CANDIDATES:
        per = []
        for h in fit_years:
            train = tuple(y for y in fit_years if y != h)
            p, theta, lam, c, _ = fit_one(prep, ctx, train, over, fixed, lam_mode, icpt, pp.garbage_w, lambda *x: None)
            l, _ = score(prep, ctx, p, theta, lam, c, (h,), lam_mode)
            per.append(l)
        cv[name] = np.concatenate(per)
        log(f"  {name}: CV loss {cv[name].sum() / _n_total(prep, ctx, fit_years):.5f}")
    ntot = _n_total(prep, ctx, fit_years)
    best = min(cv, key=lambda k: cv[k].sum())
    chosen = None
    for name, over, fixed, lam_mode, icpt in CANDIDATES:
        d = (cv[name] - cv[best]) / ntot * len(cv[name])
        diff, se = d.mean(), d.std(ddof=1) / np.sqrt(len(d))
        md.append(f"| {name} | {n_settings(over, fixed, lam_mode, icpt)} | {cv[name].sum() / ntot:.5f} | {diff:+.5f} | {se:.5f} |")
        md[-1] += f" <!-- diff/SE {diff / se if se else 0:.3f} -->"
        if chosen is None and lam_mode != "zero" and diff <= se:
            chosen = (name, over, fixed, lam_mode, icpt)
    name, over, fixed, lam_mode, icpt = chosen
    md += ["", f"Best: {best}. Chosen (simplest within one SE of the best): **{name}**.", ""]
    chosen_by = "one-SE rule on 2019-22"
    if a.use and a.use != name:
        name, over, fixed, lam_mode, icpt = next(c for c in CANDIDATES if c[0] == a.use)
        chosen_by = f"user choice {dt.date.today().isoformat()} (one-SE rule picked '{chosen[0]}'; near-tie, fewer settings)"
        md += [f"**User override: {name}** ({chosen_by}).", ""]
    p, theta, lam, c, ch = fit_one(prep, ctx, Q.FIT_SEASONS, over, fixed, lam_mode, icpt, pp.garbage_w, log)
    lam_se = c_se = 0.0
    if lam_mode == "fit":
        _, lam_se, _, c_se = Q.fit_lambda(ch, icpt)
    md += ["## Chosen settings, fit on 2019-22", "", "| setting | value |", "|---|---|"]
    for k, v in asdict(p).items():
        md.append(f"| {k} | {v} |")
    cols = Q.PRIOR_COLS[p.prior]
    for k, v in zip(cols, theta):
        md.append(f"| prior {k} | {v:+.4f} |")
    md += [f"| lambda | {lam:.3f} (SE {lam_se:.3f}) |", f"| backup drop-off c | {c:+.4f} (SE {c_se:.4f}) |", ""]
    md += ["## In-sample (2019-22) vs out-of-sample (2023-24)", "",
           "| seasons | QB-change team-games | Stage 2 loss | Stage 3 loss | diff | SE | mean y | mean prediction |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for lab, ss in (("2019-22 (in-sample)", Q.FIT_SEASONS), ("2023-24 (out-of-sample)", Q.CHECK_SEASONS)):  # noqa
        l0, ch0 = score(prep, ctx, p, theta, 0.0, 0.0, ss, "zero")
        l1, ch1 = score(prep, ctx, p, theta, lam, c, ss, lam_mode)
        g, y, n = Q._gap_arrays(ch1)
        d = (l1 - l0) / n.mean()
        md.append(f"| {lab} | {len(l1)} | {l0.sum() / n.sum():.5f} | {l1.sum() / n.sum():.5f} | {d.mean():+.5f} | "
                  f"{d.std(ddof=1) / np.sqrt(len(d)):.5f} | {np.average(y, weights=n):+.4f} | "
                  f"{np.average(c + lam * g, weights=n):+.4f} |")
    OUT_MD.write_text("\n".join(md) + "\n")
    sec = {"qb_ratings": {"fit_date": dt.date.today().isoformat(), "fit_seasons": list(Q.FIT_SEASONS),
                          "check_seasons": list(Q.CHECK_SEASONS), "candidate": name, "chosen_by": chosen_by,
                          "unit": "opponent-adjusted EPA per dropback vs league mean",
                          "team_rating_config": str(HOLDOUT_CFG.relative_to(ROOT)).replace("\\", "/"),
                          **{k: v for k, v in asdict(p).items() if v is not None}, "halflife_none": p.halflife is None,
                          "exp_cap": Q.EXP_CAP, "prior_cols": cols, "prior_coef": [float(x) for x in theta],
                          "lam": lam, "lam_se": lam_se, "c": c, "c_se": c_se}}
    keep = OUT_CFG.read_text().split("\n[anchor_split]", 1) if OUT_CFG.exists() else []   # other sections stay
    OUT_CFG.write_text(dumps(sec) + ("\n[anchor_split]" + keep[1] if len(keep) == 2 else ""))
    print("\n".join(md))


def _n_total(prep, ctx, years) -> float:
    ch = Q.change_rows(prep, ctx, Q.QBParams(), np.zeros(5), tuple(years))
    return float(Q._gap_arrays(ch)[2].sum())


if __name__ == "__main__":
    main()
