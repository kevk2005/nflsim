"""TD fix variant A, player goal-line lift (docs/td_variant_a_plan.md; report only, nothing adopted).

    NFLSIM_WF_SEASON=<s> python -m nflsim.pbp_stage3.td_gla fit      # beta from the split's F screens (baseline)
    NFLSIM_WF_SEASON=<s> NFLSIM_S3_HOLDOUT=<s> python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4 \
        --variants plain_av_dir_pm_gs4_cu12_tf_gla
    python -m nflsim.pbp_stage3.td_gla report [--runtime "..."]       # rule v2.4 + TD calibration report

remeasure applies `apply` when the variant has the token _gla (split runs only).
"""
from __future__ import annotations

import json
import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.fit import SLOTS

from . import walkforward as W

BASE = "plain_av_dir_pm_gs4_cu12_tf"
CAND = BASE + "_gla"
PSEUDO = 5.0
BUCKETS = (2, 3)            # usage buckets: 2 short yardage / goal line, 3 red zone
TD_SLOTS = ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1"]
MECH = ("RB1_rush_yds", "RB2_rush_yds", "TE1_rec", "TE1_rec_yds")     # entered in the plan before the runs
MD = D.ROOT / "diagnostics" / "pbp_td_variant_a.md"


def _o(col="game_id"):
    return pl.col(col).str.slice(0, 4).cast(pl.Int64) * 100 + pl.col(col).str.slice(5, 2).cast(pl.Int64)


def lift_table(slots: pl.DataFrame) -> pl.DataFrame:
    """(game_id, team, slot, player_id, lift) for the given slot table; pre-game history only (previous season + this
    season before the game); same definition as td_diag_report.lift_rows."""
    seasons = sorted({int(g[:4]) for g in slots["game_id"].unique().to_list()})
    years = sorted({y for s in seasons for y in (s - 1, s)})
    pbp = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{y}.parquet",
                                     columns=["game_id", "posteam", "yardline_100", "play_type", "qb_kneel", "qb_scramble",
                                              "two_point_attempt", "receiver_player_id", "rusher_player_id"])
                     for y in years], how="diagonal_relaxed").filter(pl.col("two_point_attempt").fill_null(0) == 0)
    run = pbp.filter((pl.col("play_type") == "run") & (pl.col("qb_kneel").fill_null(0) == 0) &
                     (pl.col("qb_scramble").fill_null(0) == 0) & pl.col("rusher_player_id").is_not_null()).select(
        "game_id", "posteam", "yardline_100", pl.col("rusher_player_id").alias("player_id"))
    pas = pbp.filter((pl.col("play_type") == "pass") & pl.col("receiver_player_id").is_not_null()).select(
        "game_id", "posteam", "yardline_100", pl.col("receiver_player_id").alias("player_id"))
    t = pl.concat([run, pas]).with_columns(i10=(pl.col("yardline_100") <= 10).cast(pl.Int64))
    team = t.group_by("game_id", "posteam").agg(T=pl.len(), T10=pl.col("i10").sum())
    pg = t.group_by("game_id", "posteam", "player_id").agg(x=pl.len(), x10=pl.col("i10").sum()).join(
        team, on=["game_id", "posteam"]).with_columns(o=_o(), season=pl.col("game_id").str.slice(0, 4).cast(pl.Int64))
    pg = pg.sort("player_id", "o")
    out = []
    for s in seasons:      # window per test season: s-1 and s (before the game)
        w = pg.filter(pl.col("season").is_in([s - 1, s])).sort("player_id", "o").with_columns(
            [(pl.col(c).cum_sum().over("player_id")).alias(f"a{c}") for c in ("x", "x10", "T", "T10")]).select(
            "player_id", "o", "ax", "ax10", "aT", "aT10").sort("o")
        sl = slots.filter(pl.col("game_id").str.slice(0, 4).cast(pl.Int64) == s).with_columns(o=_o()).sort("o")
        j = sl.join_asof(w, on="o", by="player_id", strategy="backward", allow_exact_matches=False).fill_null(0)
        out.append(j.with_columns(lift=(pl.col("ax10") + PSEUDO) / (pl.col("ax") / pl.col("aT").clip(1) * pl.col("aT10") + PSEUDO)))
    return pl.concat(out).select("game_id", "team", "slot", "player_id", "lift")


def _state(s: int):
    return W.OUT_DIR / str(s) / "fit" / "td_gla.json"


def beta(s: int | None = None) -> float:
    s = s or W.SEASON
    assert s, "variant _gla runs only inside a walk-forward split (NFLSIM_WF_SEASON)"
    return float(json.loads(_state(s).read_text())["beta"])


def apply(usage: dict, gid: list[str], b: float, slots: pl.DataFrame) -> dict:
    """Multiply each slot's share in the scoring-area buckets by lift^b and rescale each bucket row to its old total."""
    lt = lift_table(slots.filter(pl.col("game_id").is_in(gid)))
    m: dict = {}
    for g, t, sl, L in zip(lt["game_id"], lt["team"], lt["slot"], lt["lift"]):
        m.setdefault((g, t), {}).setdefault(SLOTS.index(sl), []).append(float(L))
    for key, u in usage.items():
        mult = np.ones(len(SLOTS))
        for k, Ls in m.get(key, {}).items():
            mult[k] = float(np.exp(np.mean(np.log(Ls)))) ** b       # several players in an overflow slot: geometric mean
        for kind in ("car", "tgt"):
            a = u[kind]
            for bk in BUCKETS:
                tot = a[bk].sum()
                if tot > 0:
                    a[bk] = a[bk] * mult
                    a[bk] *= tot / a[bk].sum()
    return usage


def _td_rows(d: pl.DataFrame) -> pl.DataFrame:
    """(game_id, team, slot, p, y) anytime-TD rows of a remeasure output. The 0/1 actual comes back from the stored
    fraction f_lo = P(sim < y) (> 0 only when y = 1), as v22_eval.load; the rows carry no played flag, and the slot
    players are the game-day set (Out removed), so no played filter."""
    x = d.filter(pl.col("stat").is_in([f"{s}_anytd" for s in TD_SLOTS]) & pl.col("f_lo").is_not_null())
    return x.unique(["game_id", "team", "stat"]).select(
        "game_id", "team", pl.col("stat").str.replace("_anytd", "").alias("slot"),
        pl.col("mean").clip(1e-4, 1 - 1e-4).alias("p"), y=(pl.col("f_lo") > 1e-9).cast(pl.Float64))


def _logit(p):
    return np.log(p / (1 - p))


def fit_offset(p, y, x) -> tuple[float, float, float]:
    """y ~ Bernoulli(sigmoid(logit p + a + b x)); Newton; returns (a, b, se_b)."""
    off, w = _logit(p), np.zeros(2)
    X = np.c_[np.ones_like(x), x]
    for _ in range(50):
        q = 1 / (1 + np.exp(-(off + X @ w)))
        g = X.T @ (y - q)
        H = (X * (q * (1 - q))[:, None]).T @ X
        step = np.linalg.solve(H, g)
        w += step
        if np.abs(step).max() < 1e-10:
            break
    cov = np.linalg.inv(H)
    return float(w[0]), float(w[1]), float(np.sqrt(cov[1, 1]))


def fit() -> None:
    from . import usage as U
    s = W.SEASON
    assert s, "set NFLSIM_WF_SEASON"
    fs = W.OUT_DIR / str(s) / "fit" / "screen"
    d = pl.concat([pl.read_parquet(fs / f"usage_{g}_{BASE}.parquet") for g in ("chg", "ctl")], how="diagonal_relaxed")
    F = list(W.prior(s))
    d = d.filter(pl.col("season").is_in(F))
    td = _td_rows(d)
    gid = td["game_id"].unique().to_list()
    lt = lift_table(U.snap_slot_table(gid))
    j = td.join(lt.select("game_id", "team", "slot", "lift"), on=["game_id", "team", "slot"], how="left").with_columns(
        pl.col("lift").fill_null(1.0))
    a, b, se = fit_offset(j["p"].to_numpy(), j["y"].to_numpy(), np.log(j["lift"].to_numpy()))
    rec = {"season": s, "fit_seasons": F, "beta": b, "se": se, "intercept": a, "n": j.height,
           "games": len(gid), "source": f"wf/{s}/fit/screen usage_{{chg,ctl}}_{BASE}"}
    _state(s).write_text(json.dumps(rec, indent=1))
    W.record("td_gla", d["season"].to_numpy())
    print(json.dumps(rec))


def _ll(p, y):
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def report(rt: str = "") -> None:
    from . import props_rule_v2 as PR
    md = ["# TD fix variant A (player goal-line lift): report only", "",
          "Plan: `docs/td_variant_a_plan.md` (written before the runs). Baseline `" + BASE + "`, candidate `" + CAND + "`.", ""]
    md += ["## beta per split (fit seasons only)", "", "| split | fit seasons | beta (SE) | player-games |", "|---|---|---|---:|"]
    for s in (2024, 2025, 2026):
        f = _state(s)
        if f.exists():
            r = json.loads(f.read_text())
            md.append(f"| {s} | {r['fit_seasons'][0]}-{r['fit_seasons'][-1]} | {r['beta']:+.3f} ({r['se']:.3f}) | {r['n']} |")
    PR.MECHANISM.update({("A", st) for st in MECH})       # the plan's mechanisms (entered before the runs)
    md += ["", "## Props rule v2.4", ""] + PR.report(BASE, CAND, "A") + [""]
    md += ["## Anytime TD by slot (model P vs actual; game-day slot players)", "",
           "| seasons | slot | n | actual | P base | P cand | log loss cand - base (SE) |", "|---|---|---:|---:|---:|---:|---|"]
    for lab, ss in (("2024-25", (2024, 2025)), ("2026 wk 1-13 (final look)", (2026,))):
        try:
            b0 = pl.concat([_td_rows(pl.read_parquet(W.OUT_DIR / str(s) / "screen" / f"usage_ho_{BASE}.parquet")) for s in ss])
            b1 = pl.concat([_td_rows(pl.read_parquet(W.OUT_DIR / str(s) / "screen" / f"usage_ho_{CAND}.parquet")) for s in ss])
        except FileNotFoundError:
            continue
        j = b0.join(b1.select("game_id", "team", "slot", pl.col("p").alias("p1")), on=["game_id", "team", "slot"])
        for sl in TD_SLOTS + ["all"]:
            x = j if sl == "all" else j.filter(pl.col("slot") == sl)
            y, p0, p1 = x["y"].to_numpy(), x["p"].to_numpy(), x["p1"].to_numpy()
            dl = _ll(p1, y) - _ll(p0, y)
            md.append(f"| {lab} | {sl} | {len(y)} | {y.mean():.3f} | {p0.mean():.3f} | {p1.mean():.3f} | "
                      f"{dl.mean():+.5f} ({dl.std(ddof=1) / np.sqrt(len(y)):.5f}) |")
    if rt:
        md += ["", f"Runtime: {rt}."]
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def main(argv=None) -> int:
    a = argv if argv is not None else sys.argv[1:]
    if a and a[0] == "fit":
        fit()
    elif a and a[0] == "report":
        report(a[a.index("--runtime") + 1] if "--runtime" in a else "")
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
