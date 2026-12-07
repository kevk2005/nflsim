"""Stage 3 / forward v2: P(active | Questionable on the final injury report).  python -m nflsim.pbp_stage3.q_active [--write]

Saturday re-run (docs/forward_v2_design.md): Out / Doubtful players are removed; Questionable players stay in,
active in each sim with this probability. Rate per position group (RB, WR, TE) and final practice status
(did not participate / limited / full / none), shrunk toward the group's pooled rate with K reports; active =
any offensive or special-teams snap in that game (snap_counts). Fit 2019-22 regular season + playoffs; checked
on 2023-24 by log loss against one pooled rate.
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from .backtest import S3_CFG
from . import walkforward as _WF
FIT = _WF.fit((2019, 2020, 2021, 2022))   # walk-forward split: s-3..s-1 (walkforward.py)

GROUPS = ("RB", "WR", "TE")
PRACTICE = {"Did Not Participate In Practice": "dnp", "Limited Participation in Practice": "limited",
            "Full Participation in Practice": "full"}
K = 20


def table(seasons) -> pl.DataFrame:
    pid = pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "pfr_id").drop_nulls()
    fr = []
    for s in seasons:
        inj = pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet").filter(
            (pl.col("report_status") == "Questionable") & pl.col("position").is_in(["RB", "FB", "WR", "TE"]))
        sn = pl.read_parquet(D.RAW / "snap_counts" / f"{s}.parquet").with_columns(
            played=(pl.col("offense_snaps").fill_null(0) + pl.col("st_snaps").fill_null(0)) > 0).join(
            pid, left_on="pfr_player_id", right_on="pfr_id", how="inner").group_by("season", "week", "team", "gsis_id").agg(
            pl.col("played").any())
        inj = inj.with_columns(pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32))
        x = inj.join(sn, on=["season", "week", "team", "gsis_id"], how="left").with_columns(pl.col("played").fill_null(False))
        fr.append(x.select("season", "week", "team", "gsis_id",
                           grp=pl.when(pl.col("position") == "FB").then(pl.lit("RB")).otherwise(pl.col("position")),
                           prac=pl.col("practice_status").replace_strict(PRACTICE, default="none"),
                           y=pl.col("played").cast(pl.Float64)))
    return pl.concat(fr)


def fit(t: pl.DataFrame) -> dict:
    pool = t.group_by("grp").agg(pl.col("y").mean().alias("p0"))
    p0 = dict(zip(pool["grp"], pool["p0"]))
    c = t.group_by("grp", "prac").agg(pl.col("y").sum().alias("x"), pl.len().alias("n"))
    out = {g: {} for g in GROUPS}
    for g, pr, x, n in c.iter_rows():
        out[g][pr] = (x + K * p0[g]) / (n + K)
    for g in GROUPS:
        out[g]["pooled"] = p0[g]
    return out


def predict(t: pl.DataFrame, rates: dict) -> np.ndarray:
    return np.array([rates[g].get(pr, rates[g]["pooled"]) for g, pr in zip(t["grp"], t["prac"])])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    tr, ck = table(FIT), table(_WF.check((2023, 2024)))
    _WF.record("q_active", tr["season"].to_numpy())   # data coverage (split only)
    r = fit(tr)
    one = float(tr["y"].mean())
    y = ck["y"].to_numpy()
    ll = lambda p: -(y * np.log(p) + (1 - y) * np.log(1 - p))
    d = ll(np.clip(predict(ck, r), 1e-3, 1 - 1e-3)) - ll(np.full(len(y), one))
    print(f"Questionable WR/RB/TE reports: 2019-22 {tr.height} (active {tr['y'].mean():.3f}), 2023-24 {ck.height} (active {y.mean():.3f})")
    for g in GROUPS:
        print(f"  {g}: " + ", ".join(f"{k} {v:.3f}" for k, v in sorted(r[g].items())))
    print(f"2023-24 log loss per report vs one pooled rate: {d.mean():+.4f} (SE {d.std(ddof=1) / np.sqrt(len(d)):.4f})")
    if a.write:
        raw, NL = S3_CFG.read_text(), chr(10)
        if NL + "[q_active]" in raw:
            pre, post = raw.split(NL + "[q_active]", 1)
            nxt = post.find(NL + "[")
            raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
        lines = ["", "[q_active]",
                 "# P(active | Questionable on the final report) by position group and final practice status, shrunk to the",
                 f"# group's pooled rate with K = {K} reports (stage3/q_active.py). Fit 2019-22; active = any off/ST snap.",
                 f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(FIT)}"]
        lines += [f"{g} = {{ " + ", ".join(f'{k} = {v:.4f}' for k, v in sorted(r[g].items())) + " }" for g in GROUPS]
        raw = raw.rstrip(NL) + NL + NL.join(lines) + NL
        tomllib.loads(raw)
        S3_CFG.write_text(raw)
        print("wrote [q_active]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
