"""v2.2 long-play fix: before / after evaluation (user 2026-12-05).  python -m nflsim.pbp_stage3.v22_eval

Variants (remeasure, screen, 989 games):
  before        plain_av_dir_pm_gs0        v2.1 on Part C's screen anchors, 200 sims
  after         plain_av_dir_pm_gs0_lp3    + backtest long-play fix, same anchors (clean before / after for props)
  live          plain_av_dir_pm_gs5_lp4    live fix + live shared factor, same anchors (era check)
  candidate     plain_av_dir_pm_gs4_lp3_rs backtest fix + shared factor 0.047, anchors re-solved (points, TDs,
                margins, TD calibration, RB2 layer)
  logged        ..._gs0_rz / _gs0_lp3_rz / _gs0_lp4_rz (50 sims, play logs): rates by zone, TDs by distance.
Props: bias (sim mean - actual), spread ratio (mean squared error / mean sim variance) and calibration slope
(actual on sim mean), team-games with an actual; bootstrap over games (300) for SEs and the paired after - before
difference; 'worse' = |bias|, |ratio - 1| or |slope - 1| up by more than 1 SE. Writes diagnostics/pbp_stage3_v22_eval.md.
"""
from __future__ import annotations

import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import backtest as B
from . import longplay_fit as LF
from . import props_check as PC
from . import spread_diag as SD
from . import usage as U

MD = D.ROOT / "diagnostics" / "pbp_stage3_v22_eval.md"
V0, V1, VL, VC = "plain_av_dir_pm_gs0", "plain_av_dir_pm_gs0_lp3", "plain_av_dir_pm_gs5_lp4", "plain_av_dir_pm_gs4_lp3_rs"
LOGGED = {"lp0": "plain_av_dir_pm_gs0_rz", "backtest fix": "plain_av_dir_pm_gs0_lp3_rz", "live fix": "plain_av_dir_pm_gs0_lp4_rz"}
ERAS = {"2019-22": (2019, 2022), "2023-24": (2023, 2024)}
PROPS = ["QB1_pass_yds"] + [f"{s}_{k}" for s in ("WR1", "WR2", "WR3", "TE1") for k in ("rec_yds", "rec")] + \
        ["RB1_rush_yds", "RB2_rush_yds"]
CATCH = ("WR1", "WR2", "WR3", "TE1")


def load(v):
    """remeasure output; anytime-TD rows get their 0/1 actual back from the stored fractions (f_lo = P(sim < y)
    is > 0 only when y = 1; a sim certain to score with y = 1 reads as 0, negligible)."""
    d = SD.load("screen", v)
    if d is None:
        return None
    return d.with_columns(actual=pl.when(pl.col("stat").str.ends_with("_anytd")).then(
        pl.when(pl.col("f_lo").is_null()).then(None).otherwise((pl.col("f_lo") > 1e-9).cast(pl.Float64))).otherwise(pl.col("actual")))


def _prop_rows(d, st, era):
    a, b = ERAS[era]
    x = d.filter((pl.col("stat") == st) & pl.col("season").is_between(a, b) & pl.col("actual").is_not_null()).unique(
        ["game_id", "team"]).select("game_id", "team", "mean", "var", "actual")
    return x


def _catch_rows(d, s, era):
    a, b = ERAS[era]
    x = d.filter(pl.col("stat").is_in([f"{s}_rec", f"{s}_targets"]) & pl.col("season").is_between(a, b)).unique(
        ["game_id", "team", "stat"]).pivot(on="stat", index=["game_id", "team"], values=["mean", "actual"])
    x = x.filter(pl.col(f"actual_{s}_targets") > 0)
    return x.select("game_id", "team", mean=pl.col(f"mean_{s}_rec") / pl.col(f"mean_{s}_targets"),
                    actual=pl.col(f"actual_{s}_rec") / pl.col(f"actual_{s}_targets"), w=pl.col(f"actual_{s}_targets"))


def _m(m, y, v=None, w=None):
    w = np.ones_like(y) if w is None else w
    bias = float(np.average(m - y, weights=w))
    vr = float(np.average((y - m) ** 2, weights=w) / np.average(v, weights=w)) if v is not None else np.nan
    mm = np.average(m, weights=w)
    sl = float(np.average((m - mm) * (y - np.average(y, weights=w)), weights=w) / np.average((m - mm) ** 2, weights=w))
    return np.array([bias, vr, sl])


RULE = "effect"                      # "effect" (user 2026-12-05) or "se" (paired-SE rule used before)
BIAS_TOL = {"yds": 1.0, "rec": 0.1, "catch": 0.01}


def prop_compare(d0, d1, era, rng):
    out = []
    keys = [(st, None) for st in PROPS] + [(f"{s}_catch_rate", s) for s in CATCH]
    for st, s in keys:
        if s is None:
            x0, x1 = _prop_rows(d0, st, era), _prop_rows(d1, st, era)
        else:
            x0, x1 = _catch_rows(d0, s, era), _catch_rows(d1, s, era)
        j = x0.join(x1, on=["game_id", "team"], suffix="_1")
        m0, m1, y = j["mean"].to_numpy(), j["mean_1"].to_numpy(), j["actual"].to_numpy()
        v0 = j["var"].to_numpy() if "var" in j.columns else None
        v1 = j["var_1"].to_numpy() if "var_1" in j.columns else None
        w = j["w"].to_numpy().astype(float) if "w" in j.columns else None
        g = j["game_id"].to_numpy()
        ug = np.unique(g)
        idx = {u: np.where(g == u)[0] for u in ug}
        f0, f1 = _m(m0, y, v0, w), _m(m1, y, v1, w)
        bs = []
        for _ in range(300):
            k = np.concatenate([idx[u] for u in rng.choice(ug, len(ug))])
            a0 = _m(m0[k], y[k], None if v0 is None else v0[k], None if w is None else w[k])
            a1 = _m(m1[k], y[k], None if v1 is None else v1[k], None if w is None else w[k])
            bs.append(np.concatenate([a0, a1]))
        bs = np.array(bs)
        dev = lambda z: np.column_stack([np.abs(z[:, 0]), np.abs(z[:, 1] - 1), np.abs(z[:, 2] - 1)])
        dd = dev(bs[:, 3:]) - dev(bs[:, :3])
        diff = dev(f1[None])[0] - dev(f0[None])[0]
        se = np.nanstd(dd, axis=0)
        if RULE == "se":
            worse = [bool(diff[q] > se[q]) for q in range(3) if not (q == 1 and s is not None)]
        else:
            # user rule 2026-12-05: bias further from zero by more than BIAS_TOL (1 yard; receptions / catch rate
            # thresholds are my scaling, see BIAS_TOL), or slope further from 1 by more than 0.03; CRN SEs not used
            tol = BIAS_TOL["catch" if s is not None else ("rec" if st.endswith("_rec") else "yds")]
            # effect-size screen (bias > tol, slope > 0.03); amended 2026-12-05: a screen hit fails outright when
            # it is worse by > 2 SE; otherwise it is "minor" and fails only if it shows in both eras or has a
            # plausible mechanism (judged in the report; cu_eval lists minors in both eras)
            hit = [bool(diff[0] > tol), bool(diff[2] > 0.03)]
            big = [hit[0] and diff[0] > 2 * se[0], hit[1] and diff[2] > 2 * se[2]]
            worse = "fail" if any(big) else ("minor" if any(hit) else False)
            out.append((st, len(y), f0, f1, se, worse))
            continue
        out.append((st, len(y), f0, f1, se, any(worse)))
    return out


def td_tables(d, era):
    """Sim / actual TD totals by slot and anytime-TD calibration bins (predicted vs actual)."""
    a, b = ERAS[era]
    x = d.filter(pl.col("season").is_between(a, b) & pl.col("actual").is_not_null())
    rows = {}
    for lab, sts in (("RB1 rush TD", ["RB1_rush_td"]), ("RB2 rush TD", ["RB2_rush_td"]), ("RB rec TD", ["RB1_rec_td", "RB2_rec_td"]),
                     ("WR1 rec TD", ["WR1_rec_td"]), ("WR2 rec TD", ["WR2_rec_td"]), ("TE1 rec TD", ["TE1_rec_td"])):
        y = x.filter(pl.col("stat").is_in(sts)).unique(["game_id", "team", "stat"])
        rows[lab] = (float(y["mean"].sum()) / max(float(y["actual"].sum()), 1e-9), y.height)
    bins = {}
    for s in ("RB1", "RB2", "WR1", "TE1"):
        y = x.filter(pl.col("stat") == f"{s}_anytd").unique(["game_id", "team"])
        p, o = y["mean"].to_numpy(), y["actual"].to_numpy()
        e = np.array([0, .1, .2, .3, .4, .5, 1.0])
        k = np.digitize(p, e[1:-1])
        bins[s] = [(f"{e[i]:.1f}-{e[i + 1]:.1f}", int((k == i).sum()), float(p[k == i].mean()) if (k == i).any() else np.nan,
                    float(o[k == i].mean()) if (k == i).any() else np.nan) for i in range(len(e) - 1)]
        bins[s].append(("Brier", len(p), float(np.mean((p - o) ** 2)), np.nan))
    return rows, bins


def rb2_layer(d, era):
    a_, b_ = tomllib.loads(U.S3_CFG.read_text())["td_calibration"]["RB2"]
    a, b = ERAS[era]
    y = d.filter((pl.col("stat") == "RB2_anytd") & pl.col("season").is_between(a, b) & pl.col("actual").is_not_null()).unique(["game_id", "team"])
    p, o = np.clip(y["mean"].to_numpy(), 1e-4, 1 - 1e-4), y["actual"].to_numpy()
    q = 1 / (1 + np.exp(-(a_ + b_ * np.log(p / (1 - p)))))
    rng = np.random.default_rng(5)
    g = y["game_id"].to_numpy()
    ug = np.unique(g)
    idx = {u: np.where(g == u)[0] for u in ug}
    d0 = (q - o) ** 2 - (p - o) ** 2
    bs = [d0[np.concatenate([idx[u] for u in rng.choice(ug, len(ug))])].mean() for _ in range(300)]
    return float(np.mean((p - o) ** 2)), float(np.mean((q - o) ** 2)), float(d0.mean()), float(np.std(bs)), float(p.mean()), float(o.mean())


def main(argv=None) -> int:
    rng = np.random.default_rng(11)
    sch, sc = SD.real()
    md = ["# v2.2 long-play fix: before / after (2026-12-05)", ""]
    # 1. logged: rates by zone, TDs by distance, era gap
    tg, _ = LF.sim_tallies(LOGGED["lp0"])
    gids = tg["game_id"].unique().to_list()
    import nflsim.pbp_stage3.redzone_diag as RZ
    real = RZ.real_lp(gids)
    md += ["## Rates by zone and TDs from 21+ yards (50 sims, play logs)", "",
           "| era | metric | real | before | backtest fix | live fix | 2023-24 gap closed: backtest | live |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for era, (a, b) in ERAS.items():
        T = tg.filter(pl.col("season").is_between(a, b)).select("game_id", "team")
        Rm = LF.metrics(LF.per_game(real, T, "real"))
        Sm = {k: LF.metrics(LF.per_game(LF.sim_tallies(v)[1], T, "mean")) for k, v in LOGGED.items()}
        for mk in Rm:
            r0, r1, r2, rr = Sm["lp0"][mk], Sm["backtest fix"][mk], Sm["live fix"][mk], Rm[mk]
            gap = lambda z: f"{(z - r0) / (rr - r0):+.0%}" if era == "2023-24" and abs(rr - r0) > 1e-9 else ""
            md.append(f"| {era} | {mk} | {rr:.4f} | {r0:.4f} | {r1:.4f} | {r2:.4f} | {gap(r1)} | {gap(r2)} |")
    # 2. team totals and margins: before (Part C anchors) vs candidate (re-solved)
    md += ["", "## Team scoring and margins (200 sims)", "",
           "| era | variant | points / team | rushing TDs | passing TDs | FG made | margin SD | margin noise | total noise | cov | blowout | one-score |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for v, lab in ((V0, "before (v2.1)"), (V1, "fix, same anchors"), (VC, "candidate: fix + shared 0.047, re-solved")):
        d = load(v)
        if d is None:
            continue
        P = SD.by_period(d, sch, sc)
        for era in ERAS:
            s = P[era]
            R = s["real"]
            if v == V0:
                md.append(f"| {era} | real | {R['points']:.2f} | {R['tm_rush_td']:.3f} | {R['tm_pass_td']:.3f} | {R['tm_fg_made']:.3f} | "
                          f"{R['margin_sd']:.2f} | {R['margin_sd_within']:.2f} | {R['total_sd_within']:.2f} | {R['cov_within']:+.1f} | "
                          f"{R['blowout']:.1%} | {R['onescore']:.1%} |")
            md.append(f"| {era} | {lab} | {s['points']:.2f} | {s['tm_rush_td']:.3f} | {s['tm_pass_td']:.3f} | {s['tm_fg_made']:.3f} | "
                      f"{s['margin_sd']:.2f} ({(s['margin_sd'] / R['margin_sd'] - 1):+.1%}) | {s['margin_sd_within']:.2f} | "
                      f"{s['total_sd_within']:.2f} | {s['cov_within']:+.1f} | {s['blowout']:.1%} ({s['blowout'] / R['blowout'] - 1:+.0%}) | "
                      f"{s['onescore']:.1%} ({s['onescore'] / R['onescore'] - 1:+.0%}) |")
    # 3. props
    d0 = load(V0)
    for d1, title in ((load(V1), "fix on the same anchors"), (load(VC), "candidate, anchors re-solved (points back at the market)")):
        md += ["", f"## Yardage props, before (v2.1) vs {title}: bias / spread ratio / calibration slope; SE of the paired change", ""]
        for era in ERAS:
            md += [f"### {era}", "", "| prop | n | bias before | after | spread ratio before | after | slope before | after | SE (bias, ratio, slope) | worse > 1 SE |",
                   "|---|---:|---:|---:|---:|---:|---:|---:|---|---|"]
            for st, n, f0, f1, se, worse in prop_compare(d0, d1, era, rng):
                md.append(f"| {st} | {n} | {f0[0]:+.2f} | {f1[0]:+.2f} | {f0[1]:.2f} | {f1[1]:.2f} | {f0[2]:.2f} | {f1[2]:.2f} | "
                          f"{se[0]:.2f}, {se[1]:.2f}, {se[2]:.2f} | {'**yes**' if worse else 'no'} |")
            md.append("")
    # 4. TD calibration
    md += ["## TD calibration by position (sim / actual TDs; anytime-TD bins)", ""]
    for era in ERAS:
        tabs = {lab: td_tables(load(v), era) for v, lab in ((V0, "before"), (VC, "candidate"))}
        md += [f"### {era}", "", "| slot | before | candidate |", "|---|---:|---:|"]
        for k in tabs["before"][0]:
            md.append(f"| {k} | {tabs['before'][0][k][0]:.2f} | {tabs['candidate'][0][k][0]:.2f} |")
        md += ["", "| slot | bin | n | before predicted | candidate predicted | actual |", "|---|---|---:|---:|---:|---:|"]
        for s in ("RB1", "RB2", "WR1", "TE1"):
            for (bl, n, p0, o0), (_, n1, p1, o1) in zip(tabs["before"][1][s], tabs["candidate"][1][s]):
                if bl == "Brier":
                    md.append(f"| {s} | Brier | {n} | {p0:.4f} | {p1:.4f} | |")
                elif n >= 20:
                    md.append(f"| {s} | {bl} | {n} | {p0:.3f} | {p1:.3f} | {o0:.3f} |")
        md.append("")
    # 5. RB2 layer
    md += ["## RB2 anytime-TD layer ([td_calibration] RB2), on the candidate", "",
           "| era | Brier raw | Brier with layer | change | SE | mean predicted raw | actual |", "|---|---:|---:|---:|---:|---:|---:|"]
    dc = load(VC)
    for era in ERAS:
        b0, b1, dd, se, pm, om = rb2_layer(dc, era)
        md.append(f"| {era} | {b0:.4f} | {b1:.4f} | {dd:+.4f} | {se:.4f} | {pm:.3f} | {om:.3f} |")
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
