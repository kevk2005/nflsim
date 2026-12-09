"""Questionable-player model Q1 / Q2 (docs/questionable_model_plan.md; user 2026-12-09: report only). Data only.

    python -m nflsim.pbp_stage3.q_model [--runtime "..."]     # writes diagnostics/pbp_questionable_model.md

P(plays | Questionable on the final report), WR / RB / TE, "plays" = any offensive or special-teams snap (q_active).
Walk-forward: season s from a fit on s-3 .. s-1, 2021 dropped (the plan's suggested default: follow availability).
- baseline P1: "Questionable = plays" (P = 1; log loss with P clipped at 0.99)
- baseline QA: today's [q_active] (fit 2019-22, from config)
- Q1: q_active's form (position group x final practice status, shrunk to the group rate, K = 20), refit per split
- Q2: ridge logistic on position group, practice status, injury group (10 + other) and DNP x injury group; the penalty
  chosen by leave-one-season-out on the fit seasons only
Primary test 2025 (fit 2022-24). Adoption rule (set in the plan): Q2 replaces Q1 only if its 2025 Brier is lower by
more than 1 SE. 2023 / 2024 reported; 2026 to date a final look. Plus: usage when a Questionable player plays.
"""
from __future__ import annotations

import sys
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import q_active as QA
from .backtest import S3_CFG

INJ = [("hamstring", ("hamstring",)),
       ("knee", ("knee", "acl", "mcl", "pcl", "menisc", "patella")),
       ("ankle", ("ankle", "fibula", "shin", "tibia")),
       ("groin / hip / quad / calf", ("groin", "hip", "quad", "calf", "thigh", "adductor", "glute")),
       ("foot / toe", ("foot", "toe", "heel", "achilles", "plantar")),
       ("shoulder / arm / hand", ("shoulder", "elbow", "wrist", "hand", "finger", "thumb", "forearm", "bicep", "tricep",
                                  "arm", "clavicle")),
       ("back / ribs / chest", ("back", "rib", "chest", "pectoral", "oblique", "abdom", "core", "neck", "lung", "stinger")),
       ("illness", ("illness", "sick", "flu", "covid", "virus")),
       ("concussion", ("concussion", "head")),
       ("rest / personal", ("not injury", "rest", "personal"))]
GROUPS = [g for g, _ in INJ] + ["other"]
PRAC = ["dnp", "limited", "full", "none"]
EVAL = {2023: [2020, 2022], 2024: [2022, 2023], 2025: [2022, 2023, 2024], 2026: [2023, 2024, 2025]}
LAMBDAS = [0.3, 1, 3, 10, 30, 100]
MD = D.ROOT / "diagnostics" / "pbp_questionable_model.md"


def inj_group(txt: str | None) -> str:
    t = (txt or "").lower()
    for g, keys in INJ:
        if any(k in t for k in keys):
            return g
    return "other"


def table(seasons) -> pl.DataFrame:
    """q_active.table + injury group and offensive snaps (for the < 10 snaps check)."""
    pid = pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "pfr_id").drop_nulls()
    out = []
    for s in seasons:
        base = QA.table([s])
        inj = pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet").filter(
            (pl.col("report_status") == "Questionable") & pl.col("position").is_in(["RB", "FB", "WR", "TE"])).select(
            pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "team", "gsis_id", "report_primary_injury").unique(
            ["season", "week", "team", "gsis_id"])
        sn = pl.read_parquet(D.RAW / "snap_counts" / f"{s}.parquet").join(
            pid, left_on="pfr_player_id", right_on="pfr_id", how="inner").group_by("season", "week", "team", "gsis_id").agg(
            off=pl.col("offense_snaps").fill_null(0).sum()).with_columns(pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32))
        x = base.join(inj, on=["season", "week", "team", "gsis_id"], how="left").join(
            sn, on=["season", "week", "team", "gsis_id"], how="left")
        out.append(x.with_columns(ig=pl.col("report_primary_injury").map_elements(inj_group, return_dtype=pl.Utf8).fill_null("other"),
                                  off=pl.col("off").fill_null(0)))
    return pl.concat(out).with_columns(tw=pl.col("team") + "_" + pl.col("season").cast(pl.Utf8) + "_" + pl.col("week").cast(pl.Utf8))


def design(t: pl.DataFrame) -> np.ndarray:
    cols = [np.ones(t.height)]
    for g in ("WR", "TE"):
        cols.append((t["grp"] == g).to_numpy().astype(float))
    for p in ("dnp", "full", "none"):          # limited = reference
        cols.append((t["prac"] == p).to_numpy().astype(float))
    dnp = (t["prac"] == "dnp").to_numpy().astype(float)
    for g in GROUPS[:-1]:                      # other = reference
        z = (t["ig"] == g).to_numpy().astype(float)
        cols.append(z)
        cols.append(z * dnp)
    return np.column_stack(cols)


def ridge(X, y, lam) -> np.ndarray:
    w = np.zeros(X.shape[1])
    P = np.eye(X.shape[1]) * lam
    P[0, 0] = 0.0
    def obj(w):
        z = np.clip(X @ w, -30, 30)
        return float((y * z - np.log1p(np.exp(z))).sum() - 0.5 * w @ P @ w)
    for _ in range(200):
        q = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        g = X.T @ (y - q) - P @ w
        H = (X * (q * (1 - q))[:, None]).T @ X + P + 1e-9 * np.eye(len(w))
        st, t, f0 = np.linalg.solve(H, g), 1.0, obj(w)
        while obj(w + t * st) < f0 - 1e-12 and t > 1e-6:      # step halving: the penalized likelihood must not fall
            t /= 2
        w = w + t * st
        if np.abs(t * st).max() < 1e-9:
            break
    return w


def ll(p, y):
    p = np.clip(p, 1e-6, 0.99)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def q2_fit(tr: pl.DataFrame) -> tuple[np.ndarray, float]:
    seasons = sorted(tr["season"].unique().to_list())
    best = None
    for lam in LAMBDAS:
        loss = []
        for s in seasons:            # leave one fit season out
            a, b = tr.filter(pl.col("season") != s), tr.filter(pl.col("season") == s)
            w = ridge(design(a), a["y"].to_numpy(), lam)
            loss.append(ll(1 / (1 + np.exp(-np.clip(design(b) @ w, -30, 30))), b["y"].to_numpy()).sum())
        tot = float(np.sum(loss))
        assert np.isfinite(tot), f"Q2 leave-one-season-out loss not finite at lambda {lam}"
        if best is None or tot < best[1]:
            best = (lam, tot)
    return ridge(design(tr), tr["y"].to_numpy(), best[0]), best[0]


def boot_se(d: np.ndarray, cl: np.ndarray, B=300, seed=11) -> float:
    u, inv = np.unique(cl, return_inverse=True)
    s, c = np.bincount(inv, weights=d), np.bincount(inv)
    rng = np.random.default_rng(seed)
    return float(np.std([s[i].sum() / c[i].sum() for i in (rng.integers(0, len(u), len(u)) for _ in range(B))], ddof=1))


def qa_config() -> dict:
    q = tomllib.loads(S3_CFG.read_text())["q_active"]
    return {g: dict(q[g]) for g in QA.GROUPS}


def evaluate() -> tuple[list[str], dict]:
    qa = qa_config()
    rows, keep = [], {}
    for s, F in EVAL.items():
        tr, te = table(F), table([s])
        r1 = QA.fit(tr)
        w2, lam = q2_fit(tr)
        y, cl = te["y"].to_numpy(), te["tw"].to_numpy()
        P = {"Questionable = plays": np.ones(len(y)), "[q_active] (fit 2019-22)": QA.predict(te, qa),
             "Q1": QA.predict(te, r1), "Q2": 1 / (1 + np.exp(-np.clip(design(te) @ w2, -30, 30)))}
        keep[s] = (te, P, lam, F)
        for name, p in P.items():
            br, lo = (p - y) ** 2, ll(p, y)
            rows.append((s, name, len(y), y.mean(), p.mean(), br.mean(), boot_se(br, cl), lo.mean(), boot_se(lo, cl)))
    return rows, keep


def usage_section() -> list[str]:
    """Questionable players who played: snap share, targets, carries vs their prior active average (last 6 active
    games, same or previous season, at least 3), minus the same ratio for WR / RB / TE not on the report that week."""
    pid = pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "pfr_id").drop_nulls()
    fr = []
    for s in range(2021, 2027):
        sn = pl.read_parquet(D.RAW / "snap_counts" / f"{s}.parquet").filter(pl.col("game_type") == "REG").join(
            pid, left_on="pfr_player_id", right_on="pfr_id", how="inner").select(
            pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "team", "gsis_id",
            snap=pl.col("offense_pct").fill_null(0), off=pl.col("offense_snaps").fill_null(0))
        st = pl.read_parquet(D.RAW / "player_stats" / f"{s}.parquet").filter(pl.col("season_type") == "REG").select(
            pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), pl.col("player_id").alias("gsis_id"),
            tgt=pl.col("targets").fill_null(0), car=pl.col("carries").fill_null(0))
        x = sn.join(st, on=["season", "week", "gsis_id"], how="left").with_columns(pl.col("tgt").fill_null(0), pl.col("car").fill_null(0))
        fr.append(x)
    g = pl.concat(fr).filter(pl.col("off") > 0).sort("gsis_id", "season", "week").with_columns(
        [pl.col(c).rolling_mean(6, min_samples=3).shift(1).over("gsis_id").alias(f"pr_{c}") for c in ("snap", "tgt", "car")],
        prev_season=pl.col("season").shift(6).over("gsis_id"))
    g = g.filter(pl.col("pr_snap").is_not_null() & (pl.col("prev_season").is_null() | (pl.col("prev_season") >= pl.col("season") - 1)))
    inj = pl.concat([pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet").select(
        pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "gsis_id", "report_status", "practice_status",
        "report_primary_injury", "position") for s in range(2022, 2027)], how="diagonal_relaxed").unique(["season", "week", "gsis_id"])
    pos = pl.concat([pl.read_parquet(D.RAW / "rosters_weekly" / f"{s}.parquet").select(
        pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "gsis_id", pl.col("position").alias("rpos"))
        for s in range(2022, 2027)], how="diagonal_relaxed").unique(["season", "week", "gsis_id"])
    g = g.filter(pl.col("season") >= 2022).join(pos, on=["season", "week", "gsis_id"], how="left").join(
        inj, on=["season", "week", "gsis_id"], how="left").with_columns(
        grp=pl.when(pl.col("rpos") == "FB").then(pl.lit("RB")).otherwise(pl.col("rpos"))).filter(pl.col("grp").is_in(["RB", "WR", "TE"]))
    g = g.with_columns(q=pl.col("report_status") == "Questionable", clean=pl.col("report_status").is_null(),
                       prac=pl.col("practice_status").replace_strict(QA.PRACTICE, default="none"),
                       ham=pl.col("report_primary_injury").fill_null("").str.to_lowercase().str.contains("hamstring"),
                       tw=pl.col("team") + pl.col("season").cast(pl.Utf8) + pl.col("week").cast(pl.Utf8))
    md = ["| seasons | group | n Questionable (played) | snap share ratio Q / control (diff, SE) | targets ratio (diff, SE) | carries ratio (diff, SE) |",
          "|---|---|---:|---|---|---|"]
    for lab, ss in (("2022-25", (2022, 2025)), ("2026 to date", (2026, 2026))):
        h = g.filter(pl.col("season").is_between(*ss))
        ctl = h.filter(pl.col("clean"))
        cases = [("all", pl.lit(True))] + [(f"practice {p}", pl.col("prac") == p) for p in ("dnp", "limited", "full")] + \
                [(f"position {p}", pl.col("grp") == p) for p in ("RB", "WR", "TE")] + [("hamstring", pl.col("ham")), ("not hamstring", ~pl.col("ham"))]
        for name, cond in cases:
            q = h.filter(pl.col("q") & cond)
            if q.height < 10:
                continue
            cells = []
            for c in ("snap", "tgt", "car"):
                cc = ctl.filter(cond) if name.startswith("position") else ctl
                qq = q.filter(pl.col(f"pr_{c}") > 0)
                k = cc.filter(pl.col(f"pr_{c}") > 0)
                rq = (qq[c] / qq[f"pr_{c}"]).to_numpy()
                rk = (k[c] / k[f"pr_{c}"]).to_numpy()
                rng = np.random.default_rng(11)
                tw = qq["tw"].to_numpy()
                u, inv = np.unique(tw, return_inverse=True)
                sums, cnt = np.bincount(inv, weights=rq), np.bincount(inv)
                bs = [sums[i].sum() / cnt[i].sum() for i in (rng.integers(0, len(u), len(u)) for _ in range(300))]
                cells.append(f"{rq.mean():.2f} / {rk.mean():.2f} ({rq.mean() - rk.mean():+.2f}, {np.std(bs, ddof=1):.2f})")
            md.append(f"| {lab} | {name} | {q.height} | " + " | ".join(cells) + " |")
    return md


def main(argv=None) -> int:
    a = argv if argv is not None else sys.argv[1:]
    rt = a[a.index("--runtime") + 1] if "--runtime" in a else ""
    rows, keep = evaluate()
    md = ["# Questionable-player model Q1 / Q2 (report only; plan docs/questionable_model_plan.md)", ""]
    te25, P25 = keep[2025][0], keep[2025][1]
    y25, cl25 = te25["y"].to_numpy(), te25["tw"].to_numpy()
    d = (P25["Q2"] - y25) ** 2 - (P25["Q1"] - y25) ** 2
    se = boot_se(d, cl25)
    pick = "Q2" if d.mean() < -se else "Q1"
    md += [f"**Adoption rule (set in the plan): Q2 replaces Q1 only if its 2025 Brier is lower by more than 1 SE.** "
           f"2025: Q2 - Q1 Brier = {d.mean():+.4f} (SE {se:.4f}), so **{pick}**. Report only: nothing is wired in.", "",
           "Walk-forward: season s fit on s-3 .. s-1 with 2021 dropped (the plan's suggested default, following "
           "availability; affects the 2024 split). Q2's penalty by leave-one-season-out on the fit seasons: " +
           ", ".join(f"{s} lambda {keep[s][2]}" for s in keep) + ".", "",
           "## Scores (player-weeks; SEs bootstrap over team-weeks, 300)", "",
           "| season | model | n | played | mean P | Brier (SE) | log loss (SE) |", "|---|---|---:|---:|---:|---|---|"]
    for s, name, n, yb, pb, br, brse, lo, lose in rows:
        tag = " (final look)" if s == 2026 else (" (primary)" if s == 2025 else "")
        md.append(f"| {s}{tag} | {name} | {n} | {yb:.3f} | {pb:.3f} | {br:.4f} ({brse:.4f}) | {lo:.4f} ({lose:.4f}) |")
    md += ["", "Log loss uses P clipped at 0.99, so \"Questionable = plays\" scores log(100) on every miss.", "",
           "## 2025 calibration by final practice status", "", "| status | n | played | [q_active] | Q1 | Q2 |", "|---|---:|---:|---:|---:|---:|"]
    for p in PRAC:
        m = (te25["prac"] == p).to_numpy()
        if m.sum():
            md.append(f"| {p} | {m.sum()} | {y25[m].mean():.3f} | {P25['[q_active] (fit 2019-22)'][m].mean():.3f} | "
                      f"{P25['Q1'][m].mean():.3f} | {P25['Q2'][m].mean():.3f} |")
    md += ["", "## 2025 calibration by decile of Q2", "", "| decile | n | mean Q2 | played | mean Q1 |", "|---|---:|---:|---:|---:|"]
    q = np.quantile(P25["Q2"], np.linspace(0, 1, 11))
    for i in range(10):
        m = (P25["Q2"] >= q[i]) & ((P25["Q2"] <= q[i + 1]) if i == 9 else (P25["Q2"] < q[i + 1]))
        if m.sum():
            md.append(f"| {i + 1} | {m.sum()} | {P25['Q2'][m].mean():.3f} | {y25[m].mean():.3f} | {P25['Q1'][m].mean():.3f} |")
    md += ["", "## Label check: \"played\" with fewer than 10 offensive snaps (2025)", ""]
    pl_ = te25.filter(pl.col("y") == 1)
    for p in ("dnp", "limited", "full"):
        x = pl_.filter(pl.col("prac") == p)
        if x.height:
            md.append(f"- {p}: {x.height} played, {(x['off'] < 10).mean():.1%} with fewer than 10 offensive snaps")
    oth = np.mean([(keep[s][0]["ig"] == "other").mean() for s in keep])
    md += [f"- Injury text in \"other\" (unmatched, incl. blank): {oth:.1%} of rows on average across the test seasons.", ""]
    md += ["## Usage when a Questionable player plays (report only; decides nothing)", "",
           "Ratio = this game / the player's prior active average (last 6 active regular-season games, at least 3, same or "
           "previous season). Control = WR / RB / TE player-games not on the report that week (same position group for the "
           "position rows; all groups otherwise). Simplification vs the plan: the control is by position group, not the same "
           "slot. SE bootstrap over team-weeks (Questionable side).", ""]
    md += usage_section()
    if rt:
        md += ["", f"Runtime: {rt}."]
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
