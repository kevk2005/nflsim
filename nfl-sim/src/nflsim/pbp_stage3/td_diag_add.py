"""Anytime-TD diagnosis, addendum (user 2026-12-09; report only). Reads td_diag's runs (diagnostics/stage3/td_diag;
2025 on the rule's standard slot table, NFLSIM_S3_ROLES = stage3_roles_status_ho_2025).

    python -m nflsim.pbp_stage3.td_diag_add        # writes diagnostics/pbp_td_diagnosis_addendum.md

1. calibration by slot, raw and with the live [td_calibration] layer (RB2 only)
2. calibration by probability bin, raw and calibrated
3. share of the team's carries / targets inside the 10 and inside the 5, by slot, model vs real
4. where each slot's TDs come from, model vs real: touches inside the 10, TDs per such touch, TDs from outside the 10
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import td_diag_report as R

MD = D.ROOT / "diagnostics" / "pbp_td_diagnosis_addendum.md"
SETS = {"2024-25 pooled": (2024, 2025), "2026 weeks 1-13 (final look)": (2026,)}


def _data(ss):
    ms, rs = zip(*(R.load(s) for s in ss))
    return pl.concat(ms), pl.concat(rs)


def calibrated(d: pl.DataFrame) -> pl.DataFrame:
    a, b = R.TD_CAL["RB2"]
    p = d["p"].to_numpy()
    q = np.where((d["slot"] == "RB2").to_numpy(), R._cal(p, a, b), p)
    return d.with_columns(q=pl.Series(q))


def t_slot(d) -> list[str]:
    out = ["| slot | n | actual | model P raw | with [td_calibration] | ratio actual / raw | ratio / calibrated | slope raw (SE) | slope calibrated |",
           "|---|---:|---:|---:|---:|---:|---:|---|---:|"]
    for g in R.ORDER + ["all slots"]:
        x = d if g == "all slots" else d.filter(pl.col("grp") == g)
        if x.height < 30:
            continue
        p, q, y = x["p"].to_numpy(), x["q"].to_numpy(), x["y"].to_numpy()
        b, se = R.slope(p, y)
        out.append(f"| {g} | {x.height} | {y.mean():.3f} | {p.mean():.3f} | {q.mean():.3f} | {y.mean() / p.mean():.2f} | "
                   f"{y.mean() / q.mean():.2f} | {b:.2f} ({se:.2f}) | {R.slope(q, y)[0]:.2f} |")
    return out


def t_bins(d) -> list[str]:
    out = ["| P bin | n raw | model P raw | actual | actual - raw (SE) | n calibrated | calibrated P | actual | actual - calibrated (SE) |",
           "|---|---:|---:|---:|---|---:|---:|---:|---|"]
    p, q, y = d["p"].to_numpy(), d["q"].to_numpy(), d["y"].to_numpy()
    for lo, hi in zip(R.BINS[:-1], R.BINS[1:]):
        cells = []
        for v in (p, q):
            k = (v >= lo) & (v < hi)
            if k.sum() < 20:
                cells.append("- | - | - | -")
                continue
            se = np.sqrt(y[k].mean() * (1 - y[k].mean()) / k.sum())
            cells.append(f"{k.sum()} | {v[k].mean():.3f} | {y[k].mean():.3f} | {y[k].mean() - v[k].mean():+.3f} ({se:.3f})")
        out.append(f"| {lo:.2f}-{min(hi, 1):.2f} | " + " | ".join(cells) + " |")
    return out


def _shares(d, cols):
    g = d.with_columns(grp=pl.col("slot").replace_strict(R.GROUP)).group_by("grp").agg([pl.col(c).sum() for c in cols])
    return g.with_columns([pl.col(c) / pl.col(c).sum() for c in cols])


def t_zone(m, r) -> list[str]:
    cols = ["car", "i10_car", "i5_car", "tgt", "i10_tgt", "i5_tgt"]
    j = _shares(m, cols).join(_shares(r, cols), on="grp", suffix="_r")
    out = ["Share of the team's designed carries / targets by slot (model = sims' play log; real = pbp, same slot labels).", "",
           "| slot | carries all: model / real | inside 10 | inside 5 | targets all: model / real | inside 10 | inside 5 |",
           "|---|---|---|---|---|---|---|"]
    for g in R.ORDER:
        x = j.filter(pl.col("grp") == g)
        if x.height:
            x = x.row(0, named=True)
            out.append(f"| {g} | " + " | ".join(f"{x[c]:.3f} / {x[c + '_r']:.3f}" for c in cols) + " |")
    n_m = m.select("game_id", "team").unique().height
    tot = lambda d, c: d[c].sum() / n_m
    out += ["", f"Per team-game, model / real: carries inside 10 {tot(m, 'i10_car'):.2f} / {tot(r, 'i10_car'):.2f}, inside 5 "
            f"{tot(m, 'i5_car'):.2f} / {tot(r, 'i5_car'):.2f}; targets inside 10 {tot(m, 'i10_tgt'):.2f} / {tot(r, 'i10_tgt'):.2f}, "
            f"inside 5 {tot(m, 'i5_tgt'):.2f} / {tot(r, 'i5_tgt'):.2f}."]
    return out


def t_source(m, r) -> list[str]:
    def agg(d):
        return d.with_columns(grp=pl.col("slot").replace_strict(R.GROUP)).group_by("grp").agg(
            td=pl.col("td").sum(), i10_td=pl.col("i10_td").sum(), i10=(pl.col("i10_car") + pl.col("i10_tgt")).sum(),
            i5=(pl.col("i5_car") + pl.col("i5_tgt")).sum())
    n = m.select("game_id", "team").unique().height
    j = agg(m).join(agg(r), on="grp", suffix="_r")
    out = ["Per team-game, model / real. 'TDs from outside the 10' = all TDs minus TDs on plays snapped inside the 10.", "",
           "| slot | TDs | touches inside 10 | TDs per inside-10 touch | TDs inside 10 | TDs from outside the 10 | touches inside 5 |",
           "|---|---|---|---|---|---|---|"]
    for g in R.ORDER:
        x = j.filter(pl.col("grp") == g)
        if not x.height:
            continue
        x = x.row(0, named=True)
        f = lambda k: f"{x[k] / n:.3f} / {x[k + '_r'] / n:.3f}"
        conv = f"{x['i10_td'] / max(x['i10'], 1e-9):.3f} / {x['i10_td_r'] / max(x['i10_r'], 1e-9):.3f}"
        out.append(f"| {g} | {f('td')} | {f('i10')} | {conv} | {f('i10_td')} | "
                   f"{(x['td'] - x['i10_td']) / n:.3f} / {(x['td_r'] - x['i10_td_r']) / n:.3f} | {f('i5')} |")
    return out


def _logfit(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(60):
        q = 1 / (1 + np.exp(-X @ b))
        H = (X * (q * (1 - q))[:, None]).T @ X
        b += np.linalg.solve(H + 1e-9 * np.eye(len(b)), X.T @ (y - q))
    q = 1 / (1 + np.exp(-X @ b))
    H = (X * (q * (1 - q))[:, None]).T @ X
    return b, np.sqrt(np.diag(np.linalg.inv(H)))


def t_flat(m, r) -> list[str]:
    """Within each slot, split the model's P into the team's expected TDs (sum of the slot means) and the player's
    share of them; regress the model's logit P and the real outcome (logistic) on both logs. Ratio actual / model =
    how much of the model's response the outcomes show (1 = right; below 1 = the model's variation is partly noise)."""
    team = m.group_by("game_id", "team").agg(T=pl.col("td").sum())
    d = R.calib_rows(m, r).join(team, on=["game_id", "team"]).with_columns(sh=pl.col("td") / pl.col("T"))
    out = ["| slot | n | SD of log team TDs / log share | team TDs: model / actual (SE) / ratio | share: model / actual (SE) / ratio |",
           "|---|---:|---|---|---|"]
    for g in ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1", "TE2+", "other backups"]:
        x = d.filter((pl.col("grp") == g) & (pl.col("sh") > 0))
        lt, ls = np.log(x["T"].to_numpy()), np.log(x["sh"].to_numpy())
        bm = np.linalg.lstsq(np.column_stack([np.ones(len(lt)), lt, ls]), R._logit(x["p"].to_numpy()), rcond=None)[0]
        ba, se = _logfit(np.column_stack([lt, ls]), x["y"].to_numpy())
        out.append(f"| {g} | {x.height} | {lt.std():.2f} / {ls.std():.2f} | {bm[1]:.2f} / {ba[1]:.2f} ({se[1]:.2f}) / {ba[1] / bm[1]:.2f} | "
                   f"{bm[2]:.2f} / {ba[2]:.2f} ({se[2]:.2f}) / {ba[2] / bm[2]:.2f} |")
    return out


def main(argv=None) -> int:
    md = ["# Anytime-TD diagnosis, addendum (report only, 2026-12-09)", "",
          "Same runs and definitions as `pbp_td_diagnosis.md` (rule v2.4 baseline, walk-forward splits, 200 sims, every play "
          "logged), re-run 2026-12-09 with inside-5 tallies. **2025 now uses the rule's standard slot table** "
          "(`stage3_roles_status_ho_2025`); the Dec 7 report's 2025 run used the plain table, which caused its "
          "'6% of labels differ' flag (explained in `pbp_td_variant_a.md`). 2024 and 2026 reproduce Dec 7 exactly. "
          "[td_calibration] = the live post-hoc layer, RB2 only (a -0.3472, b 0.9349, fit 2019-22); every other slot is "
          "unchanged by it. Slope: logistic(a + b logit P) on the outcomes; above 1 = probabilities too compressed (too flat).", ""]
    for lab, ss in SETS.items():
        m, r = _data(ss)
        d = calibrated(R.calib_rows(m, r))
        md += [f"## {lab}", "", "### 1. Calibration by slot", ""] + t_slot(d)
        md += ["", "### 2. Calibration by probability bin (all 14 slots, player-games)", ""] + t_bins(d)
        md += ["", "### 3. Inside the 10 and inside the 5", ""] + t_zone(m, r)
        md += ["", "### 4. Where each slot's TDs come from", ""] + t_source(m, r) + [""]
        md += ["### 5. Within-slot flatness: team scoring vs player share", ""] + t_flat(m, r) + [""]
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
