"""Stage 3 item 1: screen re-measure of prop widths with the usage hook: python -m nflsim.pbp_stage3.remeasure

Variants (same games, anchor shifts and sim seeds, so the comparison uses common random numbers):
  v1        engine3 with usage=None (bit-identical to the v1 engine)
  plain     engine3 with walk-forward overall touch shares (no buckets)
  bucketed  engine3 with walk-forward bucket shares
All three match sims to real players by the walk-forward snap slots (item 0), so the v1 numbers here differ
from diagnostics/pbp_stage3_props_width_screen.md (depth-chart slots).

Per (team-game, stat): sim mean, variance, 10th / 90th percentiles, F(y-), F(y) and the CRPS of the sim
sample at the actual value. Trailing game scripts ("@trail"): sims where the team finished down by TRAIL or
more, scored against team-games that actually finished that way (the sim's conditional distribution vs the
real one).

Plain vs bucketed (user rule): one-SE on the per-team-game sum of CRPS over the RB1/RB2, WR1-3, TE1 props
(carries, targets, receptions, rushing / receiving yards, TDs, also trailing), each stat scaled by its v1
mean CRPS; 2019-22 decides, 2023-24 is the check. Plain is the simpler model.
"""
from __future__ import annotations

import argparse
import datetime as dt
import inspect
import time

import numpy as np
import polars as pl

from nflsim.pbp_engine import stage2 as S
from nflsim.pbp_engine import team_ratings as TR
from nflsim.pbp_engine.data import ROOT
from nflsim.pbp_engine.engine import TS

from . import backtest as B
from . import engine3 as E3
from . import props_check as PC
from . import usage as U

VARIANTS = ["v1", "plain", "bucketed"]
TRAIL = 9
PROP_STATS = ([f"{s}_{st}" for s in ("RB1", "RB2") for st in ("rush_att", "rush_yds", "rush_td", "targets", "rec",
                                                               "rec_yds", "rec_td")]
              + [f"{s}_{st}" for s in ("WR1", "WR2", "WR3", "TE1") for st in ("targets", "rec", "rec_yds", "rec_td")])
SHARE_STATS = [f"{s}_carry_share" for s in ("RB1", "RB2")] + [f"{s}_target_share" for s in ("RB1", "RB2", "WR1", "WR2",
                                                                                              "WR3", "TE1")]
TEAM_STATS = ["team_points", "team_plays", "team_dropbacks", "team_designed_runs", "team_pass_rate", "team_pass_yds",
              "QB1_pass_yds", "QB1_rush_att", "QB1_rush_yds"]
MD = ROOT / "diagnostics" / "pbp_stage3_usage_screen.md"


def crps(x: np.ndarray, y: float) -> float:
    xs = np.sort(x)
    n = len(xs)
    i = np.arange(1, n + 1)
    return float(np.abs(xs - y).mean() - (2 * i - n - 1) @ xs / n ** 2)


def _summ(x: np.ndarray, y) -> tuple:
    x = x[np.isfinite(x)]
    base = PC._summ(x, y)
    c = crps(x, y) if len(x) >= 10 and y is not None and np.isfinite(y) else np.nan
    return base + (c,)


def _w(items, sims, flag):
    """items = [(game row, seeds, Rg, usage pair or None, [actuals side 0, side 1], [trailing side 0, side 1])]."""
    seeds = np.concatenate([it[1] for it in items])
    Rr = np.concatenate([np.repeat(it[2][None], sims, axis=0) for it in items])
    usage = None
    if items[0][3] is not None:
        usage = {k: np.concatenate([np.repeat(np.stack([it[3][0][k], it[3][1][k]])[None], sims, axis=0) for it in items])
                 for k in ("car", "tgt", "onm")}
        usage["cut"] = items[0][3][2]
    r = E3.simulate(seeds=seeds, params=B._P, ratings=Rr, playoff=flag, log_sample=0, usage=usage)
    out = []
    for k, it in enumerate(items):
        sl = slice(k * sims, (k + 1) * sims)
        pts = r.team[sl][:, :, TS["points"]]
        sides = []
        for side in (0, 1):
            v = PC.sim_stats(r.player[sl], r.team[sl], side)
            a = it[4][side]
            res = {st: _summ(x, a.get(st)) for st, x in v.items()}
            tr = (pts[:, side] - pts[:, 1 - side]) <= -TRAIL
            if tr.sum() >= 20:
                for st in PROP_STATS:
                    res[f"{st}@trail"] = _summ(v[st][tr], a.get(st) if it[5][side] else None)
            sides.append(res)
        out.append((it[0], sides))
    return out


def code_key() -> str:
    return "".join(inspect.getsource(f) for f in (crps, _summ, _w)) + PC.sim_code() + inspect.getsource(E3) + \
        inspect.getsource(U) + U.S3_CFG.read_text() + E3.ONFIELD_CFG.read_text()


def run_variant(group: str, variant: str, mode: str, ex, log=print) -> pl.DataFrame:
    """variant: v1 / plain / bucketed, with suffix _tue for the Tuesday-information player set."""
    if variant.endswith("_tue"):
        from . import tuesday as TU
        keep = U.ROLES[0]
        U.ROLES[0] = TU.OUT
        try:
            return _run_variant(group, variant, variant[:-4], mode, ex, log)
        finally:
            U.ROLES[0] = keep
    return _run_variant(group, variant, variant, mode, ex, log)


def _run_variant(group: str, variant: str, base: str, mode: str, ex, log=print) -> pl.DataFrame:
    job = PC.GROUPS[group]
    c = B.cached_anchor(job, mode)
    if c is None:
        raise SystemExit(f"no cached {mode} anchor shift for {job}")
    games, R, shift, gap, d, W = c
    po = (games["game_type"] != "REG").to_numpy()
    sims, G = B.MODES[mode]["sims"], games.height
    key = B._hash("remeasure", B.anchor_key(games, R, gap, None, po, mode), sims, variant, code_key(), str(U.ROLES[0]),
                  U.ROLES[0].stat().st_mtime)
    out_dir = B.OUT / mode
    kf, of = out_dir / f"usage_{group}_{variant}.key", out_dir / f"usage_{group}_{variant}.parquet"
    if kf.exists() and kf.read_text() == key and of.exists():
        log(f"{group}/{variant}: inputs unchanged, using {of.name}")
        return pl.read_parquet(of)
    t0 = time.time()
    gid, ht, at = games["game_id"].to_list(), games["home_team"].to_list(), games["away_team"].to_list()
    act = PC.actuals(gid, slots=U.snap_slot_table(gid))
    am = {}
    for g, tt, st, y in zip(act["game_id"], act["team"], act["stat"], act["actual"]):
        am.setdefault((g, tt), {})[st] = y
    hs, as_ = games["home_score"].to_numpy(), games["away_score"].to_numpy()
    usage, miss = None, 0
    if base != "v1":
        usage = U.game_usage(gid, base)
        cut = U.cutoffs()
        blank = {"car": np.zeros((4, 14)), "tgt": np.zeros((4, 14)), "onm": np.ones(14)}
        for k in range(G):
            for t in (ht[k], at[k]):
                if (gid[k], t) not in usage:
                    usage[(gid[k], t)] = blank
                    miss += 1
    log(f"{group}/{variant}: inputs {time.time() - t0:.0f} s ({miss} team-games without usage rows)")
    Ra = B.apply_shift(R, d, W)
    seeds = np.concatenate([S.sim_seeds(B.SEED + a, (min(G, a + B.CHUNK) - a) * sims) for a in range(0, G, B.CHUNK)])
    futs = []
    t1 = time.time()
    for blk, flag in B._blocks(po, sims, ex._max_workers):
        items = [(int(k), seeds[k * sims:(k + 1) * sims], Ra[k],
                  None if usage is None else (usage[(gid[k], ht[k])], usage[(gid[k], at[k])], cut),
                  [am.get((gid[k], ht[k]), {}), am.get((gid[k], at[k]), {})],
                  [hs[k] - as_[k] <= -TRAIL, as_[k] - hs[k] <= -TRAIL]) for k in blk]
        futs.append(ex.submit(_w, items, sims, flag))
    rows = []
    for f in futs:
        for gi, sides in f.result():
            for side in (0, 1):
                team = ht[gi] if side == 0 else at[gi]
                for st, vals in sides[side].items():
                    rows.append((gid[gi], team, side, int(games["season"][gi]), st) + tuple(float(x) for x in vals))
    log(f"{group}/{variant}: sims {time.time() - t1:.0f} s")
    sch = {"game_id": pl.String, "team": pl.String, "side": pl.Int64, "season": pl.Int64, "stat": pl.String} | \
        {c: pl.Float64 for c in ("mean", "var", "p10", "p90", "f_lo", "f_hi", "n_sims", "crps")}
    df = pl.DataFrame(rows, schema=sch, orient="row")
    act2 = act.with_columns(stat=pl.col("stat") + "@trail")
    df = df.join(pl.concat([act, act2]), on=["game_id", "team", "stat"], how="left")
    tr = {(g, ht[k]): hs[k] - as_[k] <= -TRAIL for k, g in enumerate(gid)} | \
         {(g, at[k]): as_[k] - hs[k] <= -TRAIL for k, g in enumerate(gid)}
    df = df.with_columns(actual=pl.when(pl.col("stat").str.ends_with("@trail") & ~pl.struct("game_id", "team").map_elements(
        lambda r: bool(tr[(r["game_id"], r["team"])]), return_dtype=pl.Boolean)).then(None).otherwise(pl.col("actual")))
    df = df.with_columns(group=pl.lit(group), variant=pl.lit(variant))
    if group == "chg":
        tg = TR.add_qb_flags(TR.load_team_games()).select("game_id", pl.col("posteam").alias("team"), "qb_change")
        df = df.join(tg, on=["game_id", "team"], how="left")
    else:
        df = df.with_columns(qb_change=pl.lit(False))
    out_dir.mkdir(parents=True, exist_ok=True)
    df.write_parquet(of)
    kf.write_text(key)
    return df


# --------------------------------------------------------------------------- report
def _sel(dfs: dict) -> dict:
    return {"control": {v: dfs[("ctl", v)] for v in VARIANTS},
            "QB-change": {v: dfs[("chg", v)].filter(pl.col("qb_change")) for v in VARIANTS}}


def crps_compare(sel: dict, seasons, stats) -> dict:
    """Per group: one-SE comparison of the per-team-game scaled CRPS sum (bucketed - plain, and each vs v1)."""
    out = {}
    for g, dv in sel.items():
        base = dv["v1"].filter(pl.col("season").is_in(list(seasons)) & pl.col("stat").is_in(stats)
                               & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
        scale = dict(base.group_by("stat").agg(pl.col("crps").mean()).iter_rows())
        tot = {}
        for v, d in dv.items():
            x = d.filter(pl.col("season").is_in(list(seasons)) & pl.col("stat").is_in(stats) & pl.col("crps").is_not_nan()
                         & pl.col("actual").is_not_null())
            x = x.with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(scale, default=None))
            tot[v] = x.group_by("game_id", "team").agg(pl.col("sc").sum()).sort("game_id", "team")
        j = tot["v1"].rename({"sc": "v1"}).join(tot["plain"].rename({"sc": "plain"}), on=["game_id", "team"]).join(
            tot["bucketed"].rename({"sc": "bucketed"}), on=["game_id", "team"])
        res = {"n": j.height, "mean": {v: j[v].mean() for v in VARIANTS}}
        for a, b in (("bucketed", "plain"), ("plain", "v1"), ("bucketed", "v1")):
            dlt = (j[a] - j[b]).to_numpy()
            res[f"{a}-{b}"] = (dlt.mean(), dlt.std(ddof=1) / np.sqrt(len(dlt)))
        out[g] = res
    return out


def _m(d, st, seasons, rng):
    return PC.metrics(d.filter((pl.col("stat") == st) & pl.col("season").is_in(list(seasons))), rng)


def report(dfs: dict, runtime: str) -> list[str]:
    rng = np.random.default_rng(B.SEED)
    sel = _sel(dfs)
    st_ = U.settings("plain"), U.settings("bucketed")
    md = [f"# Stage 3 item 1: usage hook, screen re-measure ({dt.date.today().isoformat()})", "",
          f"{B.MODES['screen']['sims']} sims per game, cached screen anchor shifts, common sim seeds across variants. "
          "All variants match sims to players by walk-forward snap slots. QB-change: the side with the new starter. "
          f"Trailing (@trail): team finished down {TRAIL}+ (sim: its own sims that finished that way). Runtime: {runtime}.",
          "", f"Usage settings (config [usage_shares], fit 2019-22): plain {st_[0]}; bucketed {st_[1]} "
          "(prior, halflife, last-season weight, K1, K2 per kind).", ""]
    stats_all = PROP_STATS + [f"{s}@trail" for s in PROP_STATS]
    md += ["## Decision: plain vs bucketed (one-SE, scaled CRPS summed per team-game; lower is better)", "",
           "| seasons | group | team-games | v1 | plain | bucketed | bucketed - plain (SE) | plain - v1 (SE) | bucketed - v1 (SE) |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    dec = {}
    for lab, ss in (("2019-22", PC.FIT), ("2023-24", PC.CHECK)):
        cmp_ = crps_compare(sel, ss, stats_all)
        for g, r in cmp_.items():
            f = lambda k: f"{r[k][0]:+.3f} ({r[k][1]:.3f})"  # noqa: E731
            md.append(f"| {lab} | {g} | {r['n']} | {r['mean']['v1']:.3f} | {r['mean']['plain']:.3f} | "
                      f"{r['mean']['bucketed']:.3f} | {f('bucketed-plain')} | {f('plain-v1')} | {f('bucketed-v1')} |")
            if lab == "2019-22":
                dec[g] = r["bucketed-plain"]
    md.append("")
    for g, (m, se) in dec.items():
        md.append(f"- {g}, 2019-22: bucketed - plain = {m:+.3f}, SE {se:.3f}: "
                  + ("bucketed better by more than 1 SE" if m < -se else "within 1 SE or worse: plain (simpler)"))
    md.append("")
    for lab, ss in (("2019-22", PC.FIT), ("2023-24", PC.CHECK)):
        md += [f"## {lab}: VR and bias by stat (v1 / plain / bucketed)", ""]
        for g, dv in sel.items():
            md += [f"### {g}", "", "| stat | team-games | VR v1 | VR plain | VR bucketed | bias v1 | bias plain | bias bucketed | "
                   "PIT 10-90 v1 / plain / bucketed |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for st in SHARE_STATS + PROP_STATS + [f"{s}@trail" for s in PROP_STATS] + TEAM_STATS:
                ms = [_m(dv[v], st, ss, rng) for v in VARIANTS]
                if not all(ms):
                    continue
                md.append(f"| {st} | {ms[0]['n']} | " + " | ".join(f"{m['vr']:.2f}" for m in ms) + " | "
                          + " | ".join(f"{m['bias']:+.3g}" for m in ms) + " | "
                          + " / ".join(f"{m['pit_cover']:.2f}" for m in ms) + " |")
            md.append("")
    md += ["## Median VR by layer (2019-24)", "", "| layer | group | v1 | plain | bucketed |", "|---|---|---:|---:|---:|"]
    for g, dv in sel.items():
        for layer in ("volume", "share", "efficiency", "outcome"):
            cells = []
            for v in VARIANTS:
                vr = [m["vr"] for st in PC.STATS if PC.LAYER[st][0] == layer and st not in ("team_points",)
                      for m in [_m(dv[v], st, PC.FIT + PC.CHECK, rng)] if m]
                cells.append(f"{np.median(vr):.2f}" if vr else "")
            md.append(f"| {layer} | {g} | " + " | ".join(cells) + " |")
    md.append("")
    return md


def availability(dfs: dict, variants) -> list[str]:
    """Report item 3: RB carry-share error in team-games where RB1 or RB2 didn't play or played < 35% of the
    snaps vs the rest. Excess = squared error minus sim variance (what a too-narrow sim leaves unexplained)."""
    rng = np.random.default_rng(B.SEED)
    md = ["## Report item 3: availability and the RB carry-share gap (2019-24)", "",
          "Affected = RB1 (walk-forward snap slot) was inactive or played under 35% of the snaps (most a teammate "
          "played: left early or lost the role), or RB2 was inactive (a normal RB2 often plays under 35%). Share of excess = the affected games' part of the total "
          "squared error beyond the sim variance.", "",
          "| group | variant | stat | affected share of team-games | VR affected | VR normal | VR all | share of excess from affected |",
          "|---|---|---|---:|---:|---:|---:|---:|"]
    for g, gname in (("ctl", "control"), ("chg", "QB-change")):
        for v in variants:
            d = dfs[(g, v)]
            if g == "chg":
                d = d.filter(pl.col("qb_change"))
            r1 = d.filter(pl.col("stat") == "RB1_rush_att").select("game_id", "team", p1=pl.col("played"))
            r2 = d.filter(pl.col("stat") == "RB2_rush_att").select("game_id", "team", p2=pl.col("played"))
            pl_ = r1.join(r2, on=["game_id", "team"], how="full", coalesce=True).with_columns(
                rb1=pl.col("p1").is_in(["none", "low"]).fill_null(False), rb2=(pl.col("p2") == "none").fill_null(False))
            for st in ("RB1_carry_share", "RB2_carry_share", "RB1_rush_att", "RB1_rush_yds"):
                x = d.filter((pl.col("stat") == st) & pl.col("actual").is_not_null() & pl.col("mean").is_not_nan()).join(
                    pl_, on=["game_id", "team"], how="left").with_columns(
                    aff=(pl.col("rb1").fill_null(False) | pl.col("rb2").fill_null(False)))
                if x.height < 50:
                    continue
                e = ((x["actual"] - x["mean"]) ** 2 - x["var"]).to_numpy()
                a = x["aff"].to_numpy()
                ma, mn, mall = (PC.metrics(x.filter(pl.col("aff") == f), rng) for f in (True, False)), None, None
                ma, mn = list(ma)
                mall = PC.metrics(x, rng)
                md.append(f"| {gname} | {v} | {st} | {a.mean():.2f} | {ma['vr']:.2f} | {mn['vr']:.2f} | {mall['vr']:.2f} | "
                          f"{e[a].sum() / e.sum():.2f} |")
                r1m, r2m = x["rb1"].fill_null(False).to_numpy(), x["rb2"].fill_null(False).to_numpy()
                md.append(f"| | | of which RB1 out / < 35% | {r1m.mean():.2f} | | | | {e[r1m].sum() / e.sum():.2f} |")
                md.append(f"| | | of which RB2 inactive (RB1 played) | {(r2m & ~r1m).mean():.2f} | | | | "
                          f"{e[r2m & ~r1m].sum() / e.sum():.2f} |")
    md.append("")
    return md


def tuesday_section(dfs: dict, pairs) -> list[str]:
    """Report item 4: the same sims scored with ruled-out players removed vs Tuesday information."""
    rng = np.random.default_rng(B.SEED)
    md = ["## Report item 4: information timing (ruled-out players removed vs Tuesday information), 2019-24", "",
          "Tuesday: no injury report, so players ruled out later stay in their slots (their real stats are 0). "
          "QB1 is the actual starter in both.", "",
          "| group | model | stat | VR ruled-out removed | VR Tuesday | bias removed | bias Tuesday |", "|---|---|---|---:|---:|---:|---:|"]
    notes = []
    for g, gname in (("ctl", "control"), ("chg", "QB-change")):
        for v in pairs:
            a, b = dfs[(g, v)], dfs[(g, v + "_tue")]
            if g == "chg":
                a, b = a.filter(pl.col("qb_change")), b.filter(pl.col("qb_change"))
            for st in ("RB1_rush_att", "RB2_rush_att", "WR1_targets", "WR2_targets", "WR3_targets", "TE1_targets",
                       "WR1_rec_yds", "RB1_rush_yds", "team_points"):
                ma, mb = (PC.metrics(x.filter(pl.col("stat") == st), rng) for x in (a, b))
                if ma and mb:
                    md.append(f"| {gname} | {v} | {st} | {ma['vr']:.2f} | {mb['vr']:.2f} | {ma['bias']:+.3g} | {mb['bias']:+.3g} |")
        for v in pairs:
            a, b = dfs[(g, v)], dfs[(g, v + "_tue")]
            if g == "chg":
                a, b = a.filter(pl.col("qb_change")), b.filter(pl.col("qb_change"))
            stats = PROP_STATS
            sc = dict(a.filter(pl.col("stat").is_in(stats) & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
                      .group_by("stat").agg(pl.col("crps").mean()).iter_rows())
            t = [x.filter(pl.col("stat").is_in(stats) & pl.col("crps").is_not_nan() & pl.col("actual").is_not_null())
                 .with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(sc, default=None))
                 .group_by("game_id", "team").agg(pl.col("sc").sum()) for x in (a, b)]
            j = t[0].join(t[1], on=["game_id", "team"], suffix="_t")
            dl = (j["sc_t"] - j["sc"]).to_numpy()
            notes.append(f"- {gname}, {v}: scaled CRPS per team-game, Tuesday minus ruled-out removed {dl.mean():+.3f} "
                      f"(SE {dl.std(ddof=1) / np.sqrt(len(dl)):.3f}, {len(dl)} team-games; the cost of not knowing the injury report)")
    md += [""] + notes
    md.append("")
    return md


def load(variants) -> dict:
    dfs = {}
    for v in variants:
        for g in PC.GROUPS:
            f = B.OUT / "screen" / f"usage_{g}_{v}.parquet"
            if f.exists():
                dfs[(g, v)] = pl.read_parquet(f)
    return dfs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=B.WORKERS)
    ap.add_argument("--variants", nargs="*", default=VARIANTS)
    ap.add_argument("--report-only", action="store_true", help="report from the stored parquets (no key check)")
    ap.add_argument("--runtime", default="")
    a = ap.parse_args(argv)
    t0 = time.time()
    if a.report_only:
        dfs = load(VARIANTS + [v + "_tue" for v in VARIANTS])
        runtime = a.runtime
    else:
        dfs = {}
        with B.make_pool(max(1, min(a.workers, int(B.free_mem_gb() // B.MEM_PER_WORKER_GB)))) as ex:
            for v in a.variants:
                for g in PC.GROUPS:
                    dfs[(g, v)] = run_variant(g, v, "screen", ex)
        runtime = f"{time.time() - t0:.0f} s"
        print(f"runtime {runtime}")
        dfs = load(VARIANTS + [v + "_tue" for v in VARIANTS]) | dfs
    if all((g, v) in dfs for g in PC.GROUPS for v in VARIANTS):
        md = report(dfs, runtime) + availability(dfs, VARIANTS)
        tue = [v for v in VARIANTS if all((g, v + "_tue") in dfs for g in PC.GROUPS)]
        if tue:
            md += tuesday_section(dfs, tue)
        MD.write_text(chr(10).join(md) + chr(10))
        print(f"wrote {MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
