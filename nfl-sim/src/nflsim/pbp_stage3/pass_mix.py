"""Stage 3 next item 3: pass/run mix (docs/stage3_next_plan.md, approved 2026-12-05).

    python -m nflsim.pbp_stage3.pass_mix            # fit 2019-22, check 2023-24, print
    python -m nflsim.pbp_stage3.pass_mix --write    # also write [pass_mix] to config/pbp_stage3.toml

Two parts on the play-call model (Stage 1 call_pass logit + Stage 2 team terms: proe, matchups, home, late
close-game indicators; config/pbp_engine.toml [team_terms.call_pass]):
- k: a scale on the team pass-tendency term (beta_proe x proe), fit by maximum likelihood on 2019-22 calls with
  the other terms fixed (k = 1: as Stage 2; kept at 1 unless the fit moves it by more than 1 SE and the 2023-24
  fit is on the same side of 1). A scale on the
  matchup terms is fit alongside for the report only.
- sigma: a per-game pass-rate shift on the logit scale, delta ~ N(0, sigma^2), drawn per sim and team at kickoff
  and added to every pass call. Fit on neutral situations (quarters 1-3, score within 14): per team-game the
  one-step logit residual d = sum(y - p) / sum(p (1 - p)) with sampling variance v = 1 / sum(p (1 - p));
  d ~ N(0, sigma^2 + v) by maximum likelihood (2019-22), 2023-24 checked. Game script is in the Stage 1 offset
  (score, clock, down / distance), so delta is what script does not explain; the Stage 2 game-level checks are
  rerun after (user 2026-12-05).
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib

import numpy as np
import polars as pl
from scipy.optimize import minimize, minimize_scalar

from .backtest import S3_CFG

from . import walkforward as _WF
FIT, CHECK = _WF.fit((2019, 2020, 2021, 2022)), _WF.check((2023, 2024))
NEUTRAL_SD = 14


def _sig(z):
    return 1 / (1 + np.exp(-z))


def calls() -> dict:
    """Call-level arrays 2019-24, built as Stage 2's team_fit.collect (same features, walk-forward tables, rated
    plays only), plus quarter and score difference for the neutral filter."""
    from nflsim.pbp_engine import team_fit as TF
    from nflsim.pbp_engine.fit import CONFIG, _np, prepare_season
    from . import walkforward as _W
    from .backtest import CFG as _SPLIT_CFG
    # split: the split's engine config and F only. Default unchanged (live engine config, 2019-24: see backlog)
    cfg = tomllib.load(open(_SPLIT_CFG if _W.SEASON else CONFIG, "rb"))
    rtab, ttab = TF.tables(cfg)
    parts = []
    for s_ in (_W.prior(_W.SEASON) if _W.SEASON else range(2019, 2025)):
        d = prepare_season(s_, TF.DATA_BEFORE)
        a = TF.extract(d, cfg, rtab, ttab)["call_pass"]
        cl = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                      & (pl.col("aborted_play").fill_null(0) == 0))
        ok = a["ok"]
        parts.append({k: v[ok] for k, v in a.items() if isinstance(v, np.ndarray) and len(v) == len(ok) and k != "ok"}
                     | {"qtr": _np(cl, "qtr")[ok], "sd": _np(cl, "sd")[ok], "season": np.full(int(ok.sum()), s_)})
        del d
    a = {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}
    beta = np.asarray(cfg["team_terms"]["call_pass"]["beta"], float)[1]
    z0 = a["X"] @ np.asarray(cfg["call_pass"]["coef"], float)[0]
    return {"z0": z0, "proe": a["proe"] * beta[0], "match": a["F"] @ beta[1:4], "late": a["L"] @ beta[4:],
            "y": a["y"].astype(float), "season": a["season"], "game_id": a["game_id"], "posteam": a["posteam"],
            "neutral": (a["qtr"] <= 3) & (np.abs(a["sd"]) <= NEUTRAL_SD), "beta_proe": float(beta[0])}


def fit_k(c: dict, m: np.ndarray) -> dict:
    y = c["y"][m]

    def nll(v):
        z = c["z0"][m] + v[0] * c["proe"][m] + v[1] * c["match"][m] + c["late"][m]
        return float(-(y * z - np.logaddexp(0, z)).sum())
    r1 = minimize_scalar(lambda k: nll([k, 1.0]), bounds=(0.0, 3.0), method="bounded")
    r2 = minimize(nll, x0=[1.0, 1.0], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-3})
    h = 1e-3
    d2 = (nll([r1.x + h, 1.0]) - 2 * nll([r1.x, 1.0]) + nll([r1.x - h, 1.0])) / h ** 2
    return {"k": float(r1.x), "k_se": float(1 / np.sqrt(d2)), "k_proe_joint": float(r2.x[0]),
            "k_match_joint": float(r2.x[1]), "nll_gain": nll([1.0, 1.0]) - float(r1.fun)}


def residuals(c: dict, k: float) -> pl.DataFrame:
    z = c["z0"] + k * c["proe"] + c["match"] + c["late"]
    p = _sig(z)
    d = pl.DataFrame({"game_id": c["game_id"], "team": c["posteam"], "season": c["season"], "y": c["y"], "p": p,
                      "neutral": c["neutral"]})
    g = d.filter(pl.col("neutral")).group_by("game_id", "team", "season").agg(
        n=pl.len(), s=(pl.col("y") - pl.col("p")).sum(), w=(pl.col("p") * (1 - pl.col("p"))).sum())
    return g.filter(pl.col("w") > 1.0).with_columns(d=pl.col("s") / pl.col("w"), v=1 / pl.col("w"))


def fit_sigma(g: pl.DataFrame) -> dict:
    d, v = g["d"].to_numpy(), g["v"].to_numpy()
    nll = lambda s: 0.5 * (np.log(s ** 2 + v) + d ** 2 / (s ** 2 + v)).sum()
    r = minimize_scalar(nll, bounds=(1e-4, 2.0), method="bounded")
    h = 1e-4
    d2 = (nll(r.x + h) - 2 * nll(r.x) + nll(r.x - h)) / h ** 2
    return {"sigma": float(r.x), "se": float(1 / np.sqrt(d2)), "mom": float(np.sqrt(max((d ** 2 - v).mean(), 0.0))),
            "n": len(d), "mean_d": float(d.mean()), "llr_vs_0": float(nll(1e-4) - r.fun)}


def fit(c: dict) -> dict:
    ftr, chk = np.isin(c["season"], FIT), np.isin(c["season"], CHECK)
    out = {"k": fit_k(c, ftr), "k_check": fit_k(c, chk)}
    for lab, k in (("k1", 1.0), ("kfit", out["k"]["k"])):
        g = residuals(c, k)
        out[lab] = {"fit": fit_sigma(g.filter(pl.col("season").is_in(list(FIT)))),
                    "check": fit_sigma(g.filter(pl.col("season").is_in(list(CHECK))))}
    return out


def write(r: dict) -> None:
    from .availability import _section
    kf, kc = r["k"], r["k_check"]
    use_k = abs(kf["k"] - 1.0) > kf["k_se"] and np.sign(kc["k"] - 1.0) == np.sign(kf["k"] - 1.0)
    k = kf["k"] if use_k else 1.0
    q = r["kfit" if use_k else "k1"]
    lines = ["", "[pass_mix]",
             "# Pass/run mix (stage3/pass_mix.py): k = scale on the team pass-tendency term (beta_proe x proe) in the",
             "# play-call logit, ML on 2019-22 calls (kept at 1 unless it moves by more than 1 SE and 2023-24 agrees on the",
             "# side); sigma = SD of a",
             "# per-game logit shift on every pass call, drawn per sim and team at kickoff, ML on neutral situations",
             f"# (Q1-3, score within {NEUTRAL_SD}) per team-game residuals net of sampling noise. 2023-24 checked.",
             f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(FIT)}",
             f"k = {k:.4f}   # fit {kf['k']:.4f} (SE {kf['k_se']:.4f}); 2023-24 own fit {kc['k']:.4f} (SE {kc['k_se']:.4f})",
             f"sigma = {q['fit']['sigma']:.4f}   # SE {q['fit']['se']:.4f}; 2023-24 own fit {q['check']['sigma']:.4f}"]
    S3_CFG.write_text(_section(S3_CFG.read_text(), "pass_mix", lines))
    print(f"wrote [pass_mix] to {S3_CFG}")


LIVE_FIT = (2019, 2020, 2021, 2022, 2023, 2024)   # live refit (forward v2.1), user 2026-12-05; k stays 1


def write_live(c: dict) -> dict:
    from .availability import _section
    g = residuals(c, 1.0)
    q = fit_sigma(g.filter(pl.col("season").is_in(list(LIVE_FIT))))
    lines = ["", "[pass_mix_live]",
             "# Live refit for forward v2.1 (stage3/pass_mix.py --live): sigma as [pass_mix] on 2019-24 neutral-situation",
             "# team-game residuals; k = 1 (user 2026-12-05: the team pass-tendency scale stays 1).",
             f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(LIVE_FIT)}",
             "k = 1.0000",
             f"sigma = {q['sigma']:.4f}   # SE {q['se']:.4f}; team-games {q['n']}"]
    S3_CFG.write_text(_section(S3_CFG.read_text(), "pass_mix_live", lines))
    print(f"wrote [pass_mix_live] to {S3_CFG}: sigma {q['sigma']:.4f} (SE {q['se']:.4f}, team-games {q['n']})")
    return q


def config(section: str = "pass_mix") -> dict | None:
    return tomllib.loads(S3_CFG.read_text()).get(section)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--live", action="store_true", help="only write [pass_mix_live] (2019-24, k = 1)")
    a = ap.parse_args(argv)
    c = calls()
    if a.live:
        write_live(c)
        return 0
    r = fit(c)
    kf, kc = r["k"], r["k_check"]
    print(f"calls 2019-24 {len(c['y'])}, neutral {int(c['neutral'].sum())}; beta_proe {c['beta_proe']:.3f}")
    print(f"k (proe scale) 2019-22 {kf['k']:.3f} (SE {kf['k_se']:.3f}, log-lik gain {kf['nll_gain']:.1f}); 2023-24 own fit "
          f"{kc['k']:.3f} (SE {kc['k_se']:.3f}); joint 2019-22: proe {kf['k_proe_joint']:.3f}, matchups {kf['k_match_joint']:.3f}; "
          f"2023-24: proe {kc['k_proe_joint']:.3f}, matchups {kc['k_match_joint']:.3f}")
    for lab in ("k1", "kfit"):
        for per in ("fit", "check"):
            q = r[lab][per]
            print(f"sigma ({lab}, {per}): {q['sigma']:.4f} (SE {q['se']:.4f}; moments {q['mom']:.4f}; team-games {q['n']}; "
                  f"mean residual {q['mean_d']:+.4f}; log-lik gain vs 0 {q['llr_vs_0']:.1f})")
    if a.write:
        write(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def draw_shift(sigma: float, n: int, rng: np.random.Generator) -> np.ndarray:
    """(n, 2) per-sim, per-team logit shifts on the pass call."""
    return rng.normal(0.0, sigma, size=(n, 2))
