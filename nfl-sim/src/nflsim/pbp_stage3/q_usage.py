"""Questionable-player usage multipliers U1 / U2 (docs/questionable_usage_plan.md; report only, nothing adopted).

    NFLSIM_WF_SEASON=<s> python -m nflsim.pbp_stage3.q_usage fit         # multipliers from the split's fit seasons
    NFLSIM_WF_SEASON=<s> NFLSIM_S3_HOLDOUT=<s> [NFLSIM_S3_ROLES=...2025 table] python -m nflsim.pbp_stage3.remeasure \
        --mode screen --workers 4 --variants plain_av_dir_pm_gs4_cu12_tf plain_av_dir_pm_gs4_cu12_tf_qu1
    python -m nflsim.pbp_stage3.q_usage report [--runtime "..."]           # rule v2.4 + targeted check

remeasure applies `apply` when the variant has the token _qu1 / _qu2 (split runs only).

Multiplier m (per kind: snap share, targets, carries) = mean over Questionable-who-played of (game / own prior
average, last 6 active games, at least 3, same or previous season) divided by the same mean of the matching
position group's unlisted players (control), on the split's fit seasons only (regular season). U2: per final
practice status (dnp / limited / full), shrunk toward U1 with K = 50 player-games; other statuses use U1.
"""
from __future__ import annotations

import json
import re
import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.fit import SLOTS

from . import q_active as QA
from . import walkforward as W

BASE = "plain_av_dir_pm_gs4_cu12_tf"
CANDS = {"qu1": BASE + "_qu1", "qu2": BASE + "_qu2"}
K_SHRINK = 50.0
KINDS = ("snap", "tgt", "car")
OVERFLOW = {"RB3", "WR5", "TE3"}       # shared with the untracked-touch rate (usage.OTHER_SLOTS): never changed
MECH = ("WR3_rec", "WR3_rec_yds", "RB2_rush_yds", "TE1_rec", "TE1_rec_yds")    # entered in the plan before the runs
MD = D.ROOT / "diagnostics" / "pbp_questionable_usage.md"
TOKEN = re.compile(r"_qu([12])(?=_|$)")


def player_games(seasons) -> pl.DataFrame:
    """RB / WR / TE regular-season player-games with snaps, targets, carries, their prior 6-game averages, report
    status and final practice status (the q_model usage table, any seasons)."""
    pid = pl.read_parquet(D.RAW / "players" / "players.parquet").select("gsis_id", "pfr_id").drop_nulls()
    lo, hi = min(seasons), max(seasons)
    fr = []
    for s in range(lo - 1, hi + 1):
        sn = pl.read_parquet(D.RAW / "snap_counts" / f"{s}.parquet").filter(pl.col("game_type") == "REG").join(
            pid, left_on="pfr_player_id", right_on="pfr_id", how="inner").select(
            pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "team", "gsis_id",
            snap=pl.col("offense_pct").fill_null(0), off=pl.col("offense_snaps").fill_null(0))
        st = pl.read_parquet(D.RAW / "player_stats" / f"{s}.parquet").filter(pl.col("season_type") == "REG").select(
            pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), pl.col("player_id").alias("gsis_id"),
            tgt=pl.col("targets").fill_null(0), car=pl.col("carries").fill_null(0))
        fr.append(sn.join(st, on=["season", "week", "gsis_id"], how="left").with_columns(
            pl.col("tgt").fill_null(0), pl.col("car").fill_null(0)))
    g = pl.concat(fr).filter(pl.col("off") > 0).sort("gsis_id", "season", "week").with_columns(
        [pl.col(c).rolling_mean(6, min_samples=3).shift(1).over("gsis_id").alias(f"pr_{c}") for c in KINDS],
        prev_season=pl.col("season").shift(6).over("gsis_id"))
    g = g.filter(pl.col("pr_snap").is_not_null() & (pl.col("prev_season").is_null()
                                                    | (pl.col("prev_season") >= pl.col("season") - 1)))
    g = g.filter(pl.col("season").is_between(lo, hi))
    inj = pl.concat([pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet").select(
        pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "gsis_id", "report_status", "practice_status")
        for s in range(lo, hi + 1)], how="diagonal_relaxed").unique(["season", "week", "gsis_id"])
    pos = pl.concat([pl.read_parquet(D.RAW / "rosters_weekly" / f"{s}.parquet").select(
        pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "gsis_id", pl.col("position").alias("rpos"))
        for s in range(lo, hi + 1)], how="diagonal_relaxed").unique(["season", "week", "gsis_id"])
    g = g.join(pos, on=["season", "week", "gsis_id"], how="left").join(inj, on=["season", "week", "gsis_id"], how="left")
    return g.with_columns(grp=pl.when(pl.col("rpos") == "FB").then(pl.lit("RB")).otherwise(pl.col("rpos"))).filter(
        pl.col("grp").is_in(["RB", "WR", "TE"])).with_columns(
        q=pl.col("report_status") == "Questionable", clean=pl.col("report_status").is_null(),
        prac=pl.col("practice_status").replace_strict(QA.PRACTICE, default="none"))


def ratios(g: pl.DataFrame, cond=None) -> dict:
    """{kind: (m, n)}: Questionable mean ratio / position-matched control mean ratio."""
    out = {}
    q_all = g.filter(pl.col("q") if cond is None else pl.col("q") & cond)
    for c in KINDS:
        q = q_all.filter(pl.col(f"pr_{c}") > 0)
        ctl = g.filter(pl.col("clean") & (pl.col(f"pr_{c}") > 0)).group_by("grp").agg(
            r=(pl.col(c) / pl.col(f"pr_{c}")).mean())
        q = q.with_columns(rq=pl.col(c) / pl.col(f"pr_{c}")).join(ctl, on="grp", how="inner")
        out[c] = (float(q["rq"].mean() / q["r"].mean()) if q.height else 1.0, q.height)
    return out


def _state(s: int):
    return W.OUT_DIR / str(s) / "fit" / "q_usage.json"


def fit() -> None:
    s = W.SEASON
    assert s, "set NFLSIM_WF_SEASON"
    F = list(W.prior(s))
    g = player_games(F)
    u1 = ratios(g)
    by = {}
    for p in ("dnp", "limited", "full"):
        r = ratios(g, pl.col("prac") == p)
        by[p] = {c: (r[c][1] * r[c][0] + K_SHRINK * u1[c][0]) / (r[c][1] + K_SHRINK) for c in KINDS}
        by[p]["n"] = {c: r[c][1] for c in KINDS}
        by[p]["raw"] = {c: r[c][0] for c in KINDS}
    rec = {"season": s, "fit_seasons": F, "u1": {c: u1[c][0] for c in KINDS}, "n": {c: u1[c][1] for c in KINDS},
           "u2": by, "k_shrink": K_SHRINK, "source": "raw snap_counts, player_stats, injuries, rosters_weekly (REG)"}
    _state(s).write_text(json.dumps(rec, indent=1))
    W.record("q_usage", g["season"].to_numpy())
    print(json.dumps(rec))


def multipliers(variant: str, s: int | None = None):
    """(mult fn (practice) -> {kind: m}) for a _qu1 / _qu2 variant of split s."""
    s = s or W.SEASON
    assert s, "variant _qu1 / _qu2 runs only inside a walk-forward split (NFLSIM_WF_SEASON)"
    r = json.loads(_state(s).read_text())
    two = TOKEN.search(variant).group(1) == "2"
    return lambda prac: {c: (r["u2"][prac][c] if two and prac in r["u2"] else r["u1"][c]) for c in KINDS}


def questionable(gid: list[str], slots: pl.DataFrame) -> pl.DataFrame:
    """(game_id, team, slot, player_id, prac) slot players listed Questionable on that week's final report."""
    seasons = sorted({int(g[:4]) for g in gid})
    inj = pl.concat([pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet").select(
        pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), pl.col("gsis_id").alias("player_id"),
        "report_status", "practice_status") for s in seasons], how="diagonal_relaxed").filter(
        pl.col("report_status") == "Questionable").unique(["season", "week", "player_id"])
    x = slots.filter(pl.col("game_id").is_in(gid) & ~pl.col("slot").is_in(list(OVERFLOW) + ["QB1", "QB2"])).with_columns(
        season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32), week=pl.col("game_id").str.slice(5, 2).cast(pl.Int32))
    return x.join(inj, on=["season", "week", "player_id"], how="inner").with_columns(
        prac=pl.col("practice_status").replace_strict(QA.PRACTICE, default="none")).select(
        "game_id", "team", "slot", "player_id", "prac")


def _move(a: np.ndarray, k: int, m: float, recv: np.ndarray) -> None:
    """Scale column k of a (buckets x slots) by m; the freed (or taken) share goes to the receiving columns in
    proportion to their current shares, bucket by bucket (each bucket's total unchanged)."""
    for b in range(a.shape[0]):
        old = a[b, k]
        if old <= 0:
            continue
        pool = a[b, recv].sum()
        if pool <= 0:
            continue
        a[b, k] = old * m
        a[b, recv] *= 1 + (old - a[b, k]) / pool


def apply(usage: dict, gid: list[str], variant: str, slots: pl.DataFrame) -> dict:
    mult = multipliers(variant)
    q = questionable(gid, slots)
    over = [SLOTS.index(x) for x in OVERFLOW]
    n = 0
    for g, t, sl, prac in zip(q["game_id"], q["team"], q["slot"], q["prac"]):
        u = usage.get((g, t))
        if u is None:
            continue
        k, m = SLOTS.index(sl), mult(prac)
        for kind, key in (("car", "car"), ("tgt", "tgt")):
            a = u[key]
            recv = np.array([j for j in range(len(SLOTS)) if j != k and j not in over and a[:, j].sum() > 0
                             and (key == "car" or j >= 2)], dtype=int)
            if len(recv):
                _move(a, k, m[kind], recv)
        u["onm"][k] *= m["snap"]
        n += 1
    return usage


def _list(s: int):
    return W.OUT_DIR / str(s) / "fit" / "q_usage_list.parquet"


def qlist() -> None:
    """Questionable slot players of the split's screen games, on the slot table the split's runs read (run with the
    same environment as the screen runs)."""
    from . import usage as U
    s = W.SEASON
    d = pl.read_parquet(W.OUT_DIR / str(s) / "screen" / f"usage_ho_{BASE}.parquet")
    gid = d["game_id"].unique().to_list()
    q = questionable(gid, U.snap_slot_table(gid))
    q.write_parquet(_list(s))
    print(f"{s}: {q.height} Questionable slot player-games in {len(gid)} screen games ({U.ROLES[0].name})")


TCHK = ("targets", "rec", "rec_yds", "rush_att", "rush_yds")


def targeted(s_list) -> list[str]:
    """Bias (mean - actual) for the Questionable players' own slot rows and their teammates' slot rows in those
    team-games, baseline vs candidates; SE by team-game."""
    md = []
    for lab, ss in s_list:
        try:
            ql = pl.concat([pl.read_parquet(_list(s)) for s in ss])
            runs = {v: pl.concat([pl.read_parquet(W.OUT_DIR / str(s) / "screen" / f"usage_ho_{v}.parquet") for s in ss],
                                 how="diagonal_relaxed") for v in [BASE] + list(CANDS.values())
                    if all((W.OUT_DIR / str(s) / "screen" / f"usage_ho_{v}.parquet").exists() for s in ss)}
        except FileNotFoundError:
            continue
        own = ql.select("game_id", "team", "slot").unique()
        tg = own.select("game_id", "team").unique()
        md += [f"### {lab}: {own.height} Questionable slot player-games, {tg.height} team-games", "",
               "| rows | stat | n | " + " | ".join(f"bias `{v.replace(BASE, 'base')}` (SE)" for v in runs) + " |",
               "|---|---|---:|" + "---|" * len(runs)]
        for who in ("Questionable player", "teammates"):
            for st in TCHK:
                cells, n = [], 0
                for v, d in runs.items():
                    x = d.filter(pl.col("stat").str.ends_with("_" + st) & ~pl.col("stat").str.contains("@")
                                 & pl.col("actual").is_not_null()).with_columns(
                        slot=pl.col("stat").str.split("_").list.first())
                    x = x.filter(pl.col("slot").is_in([z for z in SLOTS]))
                    if who == "Questionable player":
                        x = x.join(own, on=["game_id", "team", "slot"], how="semi")
                    else:
                        x = x.join(tg, on=["game_id", "team"], how="semi").join(own, on=["game_id", "team", "slot"], how="anti")
                    e = x.with_columns(e=pl.col("mean") - pl.col("actual")).group_by("game_id", "team").agg(pl.col("e").sum(), k=pl.len())
                    tot = e["e"].to_numpy()
                    n = int(e["k"].sum())
                    m = tot.sum() / max(n, 1)
                    se = np.std(tot, ddof=1) * np.sqrt(len(tot)) / max(n, 1) if len(tot) > 1 else float("nan")
                    cells.append(f"{m:+.3f} ({se:.3f})")
                md.append(f"| {who} | {st} | {n} | " + " | ".join(cells) + " |")
        md.append("")
    return md


def report(rt: str = "") -> None:
    from . import props_rule_v2 as PR
    md = ["# Questionable usage multipliers U1 / U2: report only", "",
          "Plan: `docs/questionable_usage_plan.md` (written and approved before the runs). Baseline `" + BASE + "`.", "",
          "## Multipliers per split (fit seasons only)", "",
          "| split | fit seasons | U1 snap / targets / carries (n) | U2 dnp | U2 limited | U2 full |", "|---|---|---|---|---|---|"]
    for s in (2024, 2025, 2026):
        f = _state(s)
        if f.exists():
            r = json.loads(f.read_text())
            u2 = lambda p: " / ".join(f"{r['u2'][p][c]:.2f}" for c in KINDS) + f" (n {r['u2'][p]['n']['tgt']})"
            md.append(f"| {s} | {r['fit_seasons'][0]}-{r['fit_seasons'][-1]} | "
                      + " / ".join(f"{r['u1'][c]:.2f}" for c in KINDS) + f" ({r['n']['tgt']}) | {u2('dnp')} | {u2('limited')} | {u2('full')} |")
    verdict = {}
    for lab, cand in (("U1", CANDS["qu1"]), ("U2", CANDS["qu2"])):
        if not all((W.OUT_DIR / str(s) / "screen" / f"usage_ho_{cand}.parquet").exists() for s in (2024, 2025)):
            md += ["", f"## Props rule v2.4: {lab}", "", "Not run."]
            continue
        PR.MECHANISM.update({(lab, st) for st in MECH})       # the plan's mechanisms (entered before the runs)
        r = PR.report(BASE, cand, lab)
        verdict[lab] = "FAIL" if ": FAIL" in r[0] else "pass"
        md += ["", f"## Props rule v2.4: {lab}", ""] + r
    md += ["", "## Targeted check (report only)", "",
           "Bias = model mean minus actual on the slot rows (screen games); SE by team-game. Questionable player = the "
           "listed player's own slot; teammates = the team's other slot rows in those games.", ""]
    md += targeted([("2024-25", (2024, 2025)), ("2026 weeks 1-13 (final look)", (2026,))])
    if rt:
        md += ["", f"Runtime: {rt}."]
    MD.write_text(chr(10).join(md) + chr(10), encoding="utf-8")
    print(chr(10).join(md))
    print("VERDICTS", verdict)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["fit"]:
        fit()
    elif argv[:1] == ["qlist"]:
        qlist()
    elif argv[:1] == ["report"]:
        report(argv[argv.index("--runtime") + 1] if "--runtime" in argv else "")
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
