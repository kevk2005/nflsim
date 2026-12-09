"""Report for td_diag.py (anytime-TD diagnosis, report only). Writes diagnostics/pbp_td_diagnosis.md."""
from __future__ import annotations

import datetime as dt
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from .td_diag import OUT

MD = D.ROOT / "diagnostics" / "pbp_td_diagnosis.md"
SPLITS = (2024, 2025, 2026)
GROUP = {"QB1": "QB1", "RB1": "RB1", "RB2": "RB2", "WR1": "WR1", "WR2": "WR2", "WR3": "WR3", "TE1": "TE1",
         "TE2": "TE2+", "TE3": "TE2+", "QB2": "other backups", "RB3": "other backups", "FB": "other backups",
         "WR4": "other backups", "WR5": "other backups", "OTH": "other backups"}
ORDER = ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1", "TE2+", "other backups", "QB1"]
BINS = [0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 1.01]
STARTERS = {"RB1", "WR1", "WR2", "TE1"}
TD_CAL = tomllib.loads((D.ROOT / "config" / "pbp_stage3.toml").read_text())["td_calibration"]
RB1_LAYER = (-0.178, 1.073)          # fit 2019-22, not adopted (config comment, td_calib.py)


def _logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def _cal(p, a, b):
    return 1 / (1 + np.exp(-(a + b * _logit(p))))


def slope(p, y) -> tuple[float, float]:
    """Calibration slope: logistic fit y ~ a + b logit(p). b > 1 = probabilities too compressed (too flat)."""
    z = _logit(p)
    X = np.column_stack([np.ones_like(z), z])
    w = np.array([0.0, 1.0])
    for _ in range(50):
        q = 1 / (1 + np.exp(-X @ w))
        H = (X * (q * (1 - q))[:, None]).T @ X
        w = w + np.linalg.solve(H, X.T @ (y - q))
    q = 1 / (1 + np.exp(-X @ w))
    H = (X * (q * (1 - q))[:, None]).T @ X
    return float(w[1]), float(np.sqrt(np.linalg.inv(H)[1, 1]))


def load(s: int, tag: str = "act") -> tuple[pl.DataFrame, pl.DataFrame]:
    """(model per game-team-slot: p, td, car, tgt, i10_car, i10_tgt, i10_td; real per game-team-slot)."""
    x = pl.read_parquet(OUT / f"{s}_{tag}_sim.parquet").filter(pl.col("stat").str.starts_with("x:"))
    x = x.with_columns(k=pl.col("stat").str.slice(2))
    a = x.filter(~pl.col("k").str.starts_with("i10_") & ~pl.col("k").str.starts_with("i5_")).with_columns(
        slot=pl.col("k").str.split("_").list.get(0), f=pl.col("k").str.split("_").list.get(1))
    b = x.filter(pl.col("k").str.starts_with("i10_") | pl.col("k").str.starts_with("i5_")).with_columns(
        slot=pl.col("k").str.split(":").list.get(1), f=pl.col("k").str.split(":").list.get(0))
    m = pl.concat([a.select("game_id", "team", "slot", "f", "mean"), b.select("game_id", "team", "slot", "f", "mean")])
    m = m.filter(pl.col("slot").is_in(list(GROUP))).pivot(on="f", index=["game_id", "team", "slot"], values="mean").fill_null(0)
    m = m.rename({"anytd": "p"})
    for c in ("td", "car", "tgt", "i10_car", "i10_tgt", "i10_td", "i5_car", "i5_tgt"):
        if c not in m.columns:
            m = m.with_columns(pl.lit(0.0).alias(c))
    m = m.select("game_id", "team", "slot", "p", "td", "car", "tgt", "i10_car", "i10_tgt", "i10_td", "i5_car", "i5_tgt")
    r = pl.read_parquet(OUT / f"{s}_real.parquet")
    return m, r


def calib_rows(m, r) -> pl.DataFrame:
    """Player-game rows: model p vs actual any TD, slot rows the real slot table filled (inner join)."""
    return m.join(r.select("game_id", "team", "slot", pl.col("anytd").alias("y")), on=["game_id", "team", "slot"],
                  how="inner").with_columns(grp=pl.col("slot").replace_strict(GROUP))


def tbl_slot(d: pl.DataFrame) -> list[str]:
    out = ["| slot | n | model P | actual | ratio | calib. slope (SE) |", "|---|---:|---:|---:|---:|---:|"]
    for g in ORDER:
        x = d.filter(pl.col("grp") == g)
        if x.height < 30:
            continue
        p, y = x["p"].to_numpy(), x["y"].to_numpy()
        b, se = slope(p, y)
        out.append(f"| {g} | {x.height} | {p.mean():.3f} | {y.mean():.3f} | {y.mean() / p.mean():.2f} | {b:.2f} ({se:.2f}) |")
    p, y = d["p"].to_numpy(), d["y"].to_numpy()
    b, se = slope(p, y)
    out.append(f"| all slots | {d.height} | {p.mean():.3f} | {y.mean():.3f} | {y.mean() / p.mean():.2f} | {b:.2f} ({se:.2f}) |")
    return out


def tbl_bins(d: pl.DataFrame) -> list[str]:
    out = ["| model P bin | n | model P | actual | actual - model (SE) | starters share of rows |", "|---|---:|---:|---:|---:|---:|"]
    p, y, st = d["p"].to_numpy(), d["y"].to_numpy(), d["grp"].is_in(list(STARTERS)).to_numpy()
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        k = (p >= lo) & (p < hi)
        if k.sum() < 20:
            continue
        se = np.sqrt(y[k].mean() * (1 - y[k].mean()) / k.sum())
        out.append(f"| {lo:.2f}-{min(hi, 1):.2f} | {k.sum()} | {p[k].mean():.3f} | {y[k].mean():.3f} | "
                   f"{y[k].mean() - p[k].mean():+.3f} ({se:.3f}) | {st[k].mean():.0%} |")
    return out


def tbl_counts(m, r) -> list[str]:
    """Who scores: share of the team's offensive TDs by slot group, model (expected) vs real."""
    mm = m.with_columns(grp=pl.col("slot").replace_strict(GROUP)).group_by("grp").agg(td=pl.col("td").sum(),
                                                                                     i10=pl.col("i10_td").sum())
    rr = r.with_columns(grp=pl.col("slot").replace_strict(GROUP)).group_by("grp").agg(td=pl.col("td").sum(),
                                                                                     i10=pl.col("i10_td").sum())
    j = mm.join(rr, on="grp", suffix="_r")
    T, Tr = j["td"].sum(), j["td_r"].sum()
    ng = m.select("game_id", "team").unique().height
    out = [f"Team-games {ng}; offensive TDs per team-game model {T / ng:.2f}, real {Tr / ng:.2f}.", "",
           "| slot | model share of TDs | real share | model TDs / team-game | real |", "|---|---:|---:|---:|---:|"]
    for g in ORDER:
        x = j.filter(pl.col("grp") == g)
        if x.height:
            out.append(f"| {g} | {x['td'][0] / T:.3f} | {x['td_r'][0] / Tr:.3f} | {x['td'][0] / ng:.3f} | {x['td_r'][0] / ng:.3f} |")
    return out


def tbl_i10(m, r) -> list[str]:
    """Share of the team's carries / targets inside the opponent's 10 by slot group vs the same slot's overall share."""
    def shares(d, car, tgt, i10c, i10t):
        g = d.with_columns(grp=pl.col("slot").replace_strict(GROUP)).group_by("grp").agg(
            c=pl.col(car).sum(), t=pl.col(tgt).sum(), ic=pl.col(i10c).sum(), it=pl.col(i10t).sum())
        return g.with_columns(c=pl.col("c") / pl.col("c").sum(), t=pl.col("t") / pl.col("t").sum(),
                              ic=pl.col("ic") / pl.col("ic").sum(), it=pl.col("it") / pl.col("it").sum())
    a = shares(m, "car", "tgt", "i10_car", "i10_tgt")
    b = shares(r, "car", "tgt", "i10_car", "i10_tgt")
    j = a.join(b, on="grp", suffix="_r")
    out = ["| slot | carries inside 10: model | real | overall carries: model | real | targets inside 10: model | real | "
           "overall targets: model | real |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for g in ORDER:
        x = j.filter(pl.col("grp") == g)
        if x.height:
            x = x.row(0, named=True)
            out.append(f"| {g} | {x['ic']:.3f} | {x['ic_r']:.3f} | {x['c']:.3f} | {x['c_r']:.3f} | {x['it']:.3f} | "
                       f"{x['it_r']:.3f} | {x['t']:.3f} | {x['t_r']:.3f} |")
    return out


def tbl_tdcal(ds: dict) -> list[str]:
    a, b = TD_CAL["RB2"]
    out = ["| split | slot | n | actual | model P raw | calibrated | Brier raw | calibrated | diff (SE) | slope raw | calibrated |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s, d in ds.items():
        for sl, (aa, bb), lab in (("RB2", (a, b), "RB2 (live layer)"), ("RB1", RB1_LAYER, "RB1 (not adopted layer)")):
            x = d.filter(pl.col("slot") == sl)
            p, y = x["p"].to_numpy(), x["y"].to_numpy()
            q = _cal(p, aa, bb)
            e0, e1 = (p - y) ** 2, (q - y) ** 2
            dd = e1 - e0
            out.append(f"| {s} | {lab} | {len(p)} | {y.mean():.3f} | {p.mean():.3f} | {q.mean():.3f} | {e0.mean():.4f} | "
                       f"{e1.mean():.4f} | {dd.mean():+.4f} ({dd.std() / np.sqrt(len(dd)):.4f}) | {slope(p, y)[0]:.2f} | "
                       f"{slope(q, y)[0]:.2f} |")
    return out


def tbl_rb2_lead(ds: dict) -> list[str]:
    """RB2 rows where the model's RB2 was the real lead back (more real carries than the model's RB1)."""
    out = ["| split | RB2 rows | RB2 had more real carries than RB1 | those rows: actual | raw P | calibrated P |",
           "|---|---:|---:|---:|---:|---:|"]
    a, b = TD_CAL["RB2"]
    for s, (d, r) in ds.items():
        c = r.filter(pl.col("slot").is_in(["RB1", "RB2"])).pivot(on="slot", index=["game_id", "team"], values="car")
        x = d.filter(pl.col("slot") == "RB2").join(c, on=["game_id", "team"], how="left")
        k = (x["RB2"].fill_null(0) > x["RB1"].fill_null(0)).to_numpy()
        p, y = x["p"].to_numpy(), x["y"].to_numpy()
        out.append(f"| {s} | {len(p)} | {k.mean():.1%} | {y[k].mean():.3f} | {p[k].mean():.3f} | {_cal(p[k], a, b).mean():.3f} |")
    return out


def tbl_inversions(ds: dict) -> list[str]:
    """How often the slot label misses the real lead: RB2 > RB1 carries, WR2/WR3 > WR1 targets, TE2 > TE1 targets."""
    out = ["| split | RB2 more carries than RB1 | WR2 or WR3 more targets than WR1 | TE2 more targets than TE1 |",
           "|---|---:|---:|---:|"]
    for s, (_, r) in ds.items():
        def f(col, top, others):
            w = r.filter(pl.col("slot").is_in([top] + others)).pivot(on="slot", index=["game_id", "team"], values=col).fill_null(0)
            if top not in w.columns:
                return float("nan")
            o = [c for c in others if c in w.columns]
            return float((w.select(pl.max_horizontal(o)).to_series() > w[top]).mean())
        out.append(f"| {s} | {f('car', 'RB1', ['RB2']):.1%} | {f('tgt', 'WR1', ['WR2', 'WR3']):.1%} | {f('tgt', 'TE1', ['TE2']):.1%} |")
    return out


def tbl_active(s: int) -> list[str]:
    ma, r = load(s, "act")
    mc, _ = load(s, "cap")
    da, dc = calib_rows(ma, r), calib_rows(mc, r)
    j = da.join(dc.select("game_id", "team", "slot", pl.col("p").alias("pc")), on=["game_id", "team", "slot"])
    out = ["| slot | n | actual | P capped (live v2.2.1) | P fixed | change | Brier capped | fixed |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for g in ORDER:
        x = j.filter(pl.col("grp") == g)
        if x.height < 30:
            continue
        p, q, y = x["pc"].to_numpy(), x["p"].to_numpy(), x["y"].to_numpy()
        out.append(f"| {g} | {x.height} | {y.mean():.3f} | {p.mean():.3f} | {q.mean():.3f} | {q.mean() - p.mean():+.3f} | "
                   f"{((p - y) ** 2).mean():.4f} | {((q - y) ** 2).mean():.4f} |")
    for lab, gs in (("starters (RB1, WR1, WR2, TE1)", STARTERS), ("backups (RB2, WR3, TE2+, other)", {"RB2", "WR3", "TE2+", "other backups"})):
        x = j.filter(pl.col("grp").is_in(list(gs)))
        p, q, y = x["pc"].to_numpy(), x["p"].to_numpy(), x["y"].to_numpy()
        out.append(f"| **{lab}** | {x.height} | {y.mean():.3f} | {p.mean():.3f} | {q.mean():.3f} | {q.mean() - p.mean():+.3f} | "
                   f"{((p - y) ** 2).mean():.4f} | {((q - y) ** 2).mean():.4f} |")
    pa, ya = j["p"].to_numpy(), j["y"].to_numpy()
    out += ["", f"Calibration slope, all slots: capped {slope(j['pc'].to_numpy(), ya)[0]:.2f}, fixed {slope(pa, ya)[0]:.2f}."]
    return out


def stored_2025() -> list[str]:
    """Sensitivity: the 7 tracked slots from the stored 2025 screen file (the one rule v2.4 Phase B used)."""
    d = pl.read_parquet(D.ROOT / "diagnostics" / "stage3" / "wf" / "2025" / "screen" / "usage_ho_plain_av_dir_pm_gs4_cu12_tf.parquet")
    from .remeasure import td_table
    out = ["| slot | n | model P | actual | calib. slope |", "|---|---:|---:|---:|---:|"]
    for sl in ("RB1", "RB2", "WR1", "WR2", "WR3", "TE1"):
        _, p, y = td_table(d, f"{sl}_anytd", [2025])
        out.append(f"| {sl} | {len(p)} | {p.mean():.3f} | {y.mean():.3f} | {slope(p, y)[0]:.2f} |")
    return out


def lift_rows(s: int) -> pl.DataFrame:
    """Pre-game goal-line lift per player-game of test season s: inside-10 touches (designed carries + targets) over
    the previous season and this season before the game, vs what his overall touch share predicts:
    lift = (x_i10 + 5) / (share_all * team_i10 + 5), team counts over the games he touched the ball."""
    pbp = pl.concat([pl.read_parquet(D.RAW / "pbp" / f"{y}.parquet",
                                     columns=["game_id", "posteam", "yardline_100", "play_type", "qb_kneel", "qb_scramble",
                                              "two_point_attempt", "receiver_player_id", "rusher_player_id"])
                     for y in (s - 1, s)], how="diagonal_relaxed").filter(pl.col("two_point_attempt").fill_null(0) == 0)
    run = pbp.filter((pl.col("play_type") == "run") & (pl.col("qb_kneel").fill_null(0) == 0) &
                     (pl.col("qb_scramble").fill_null(0) == 0) & pl.col("rusher_player_id").is_not_null()).select(
        "game_id", "posteam", "yardline_100", pl.col("rusher_player_id").alias("player_id"))
    pas = pbp.filter((pl.col("play_type") == "pass") & pl.col("receiver_player_id").is_not_null()).select(
        "game_id", "posteam", "yardline_100", pl.col("receiver_player_id").alias("player_id"))
    t = pl.concat([run, pas]).with_columns(i10=(pl.col("yardline_100") <= 10).cast(pl.Int64))
    team = t.group_by("game_id", "posteam").agg(T=pl.len(), T10=pl.col("i10").sum())
    pg = t.group_by("game_id", "posteam", "player_id").agg(x=pl.len(), x10=pl.col("i10").sum()).join(
        team, on=["game_id", "posteam"]).with_columns(
        o=pl.col("game_id").str.slice(0, 4).cast(pl.Int64) * 100 + pl.col("game_id").str.slice(5, 2).cast(pl.Int64))
    pg = pg.sort("player_id", "o").with_columns(
        [pl.col(c).cum_sum().shift(1, fill_value=0).over("player_id").alias(f"c{c}") for c in ("x", "x10", "T", "T10")])
    sl = pl.read_parquet(OUT / f"{s}_slots.parquet")
    o = sl.with_columns(o=pl.col("game_id").str.slice(0, 4).cast(pl.Int64) * 100 + pl.col("game_id").str.slice(5, 2).cast(pl.Int64))
    # prior totals for every slot player, also in games he did not touch the ball: last touched game before this one
    last = pg.select("player_id", "o", "x", "x10", "T", "T10", "cx", "cx10", "cT", "cT10").with_columns(
        ax=pl.col("cx") + pl.col("x"), ax10=pl.col("cx10") + pl.col("x10"), aT=pl.col("cT") + pl.col("T"),
        aT10=pl.col("cT10") + pl.col("T10")).select("player_id", "o", "ax", "ax10", "aT", "aT10").sort("o")
    o = o.sort("o").join_asof(last.with_columns(o=pl.col("o") + 0), on="o", by="player_id", strategy="backward",
                              allow_exact_matches=False).fill_null(0)
    return o.with_columns(lift=(pl.col("ax10") + 5) / (pl.col("ax") / pl.col("aT").clip(1) * pl.col("aT10") + 5)).select(
        "game_id", "team", "slot", "player_id", "lift", pl.col("ax10").alias("prior_i10"))


def tbl_lift(ds: dict) -> list[str]:
    out = ["| seasons | players | lift tercile (range) | n | model P | actual | actual - model (SE) |",
           "|---|---|---|---:|---:|---:|---:|"]
    reg = []
    for lab, ss in ds.items():
        d = pl.concat([calib_rows(*load(s)).join(lift_rows(s), on=["game_id", "team", "slot"]) for s in ss])
        d = d.filter(pl.col("slot") != "QB1")
        for gl, gs in (("starters (RB1, WR1, WR2, TE1)", STARTERS), ("backups (RB2, WR3, TE2+, other)", {"RB2", "WR3", "TE2+", "other backups"})):
            x = d.filter(pl.col("grp").is_in(list(gs)))
            q = np.quantile(x["lift"].to_numpy(), [1 / 3, 2 / 3])
            for i, (lo, hi) in enumerate(((-np.inf, q[0]), (q[0], q[1]), (q[1], np.inf))):
                z = x.filter((pl.col("lift") > lo) & (pl.col("lift") <= hi))
                p, y = z["p"].to_numpy(), z["y"].to_numpy()
                se = np.sqrt(y.mean() * (1 - y.mean()) / len(y))
                rng = f"{z['lift'].min():.2f}-{z['lift'].max():.2f}"
                out.append(f"| {lab} | {gl} | {('low', 'mid', 'high')[i]} ({rng}) | {len(p)} | {p.mean():.3f} | {y.mean():.3f} | "
                           f"{y.mean() - p.mean():+.3f} ({se:.3f}) |")
        p, y, L = d["p"].to_numpy(), d["y"].to_numpy(), np.log(d["lift"].to_numpy())
        X = np.column_stack([np.ones_like(p), _logit(p), L])
        w = np.array([0.0, 1.0, 0.0])
        for _ in range(50):
            qq = 1 / (1 + np.exp(-X @ w))
            H = (X * (qq * (1 - qq))[:, None]).T @ X
            w = w + np.linalg.solve(H, X.T @ (y - qq))
        se = np.sqrt(np.diag(np.linalg.inv(H)))
        reg.append(f"- {lab}: y ~ logit(model P) + log(lift): lift coefficient {w[2]:+.2f} (SE {se[2]:.2f}), "
                   f"logit P coefficient {w[1]:.2f} (SE {se[1]:.2f}); n {len(y)}.")
    return out + [""] + reg


def main():
    L = {s: load(s) for s in SPLITS}
    C = {s: calib_rows(*L[s]) for s in SPLITS}
    pooled = pl.concat([C[2024], C[2025]])
    tm = {s: (OUT / f"{s}_act.timing.txt").read_text().strip() for s in SPLITS}
    tc = {s: (OUT / f"{s}_cap.timing.txt").read_text().strip() for s in (2025, 2026)}
    md = [f"# Anytime-TD diagnosis (report only, {dt.date.today().isoformat()})", "",
          "Model = rule v2.4 baseline on each walk-forward split's test season (plain_av_dir_pm_gs4_cu12_tf = v2.2 + V1; "
          "fit on the 3 prior seasons, shared fixed constants as live v2.2), screen mode, 200 sims per game, same anchors "
          "and seeds as the stored screen files, every play logged (logging does not change the draws: checked, identical). "
          "2024 = 285 games, 2025 = 285, 2026 = weeks 1-13 (180 games; the 2026 split, fit 2023-25). P(any TD) is per slot, "
          "before the post-hoc [td_calibration] layer unless stated. Real side: the same pre-game slot labels (walk-forward "
          "snap slots; QB1 = actual starter), player_stats TDs, pbp plays at the opponent's 10 or closer (designed runs: "
          "kneels and scrambles out; targets: pass plays with a receiver; 2-point tries out). 'other backups' = QB2, RB3, FB, "
          "WR4-5, plus real players outside the 14 slots (TD and share tables only). 2026 has no participation data, so "
          "all slot rows are used everywhere (a slot player who did not play counts as no TD, as in the model, whose P "
          "includes availability).", "",
          f"Runtime: {'; '.join(f'{s} {t}' for s, t in tm.items())}; capped reruns {'; '.join(f'{s} {t}' for s, t in tc.items())}.", "",
          "Calibration slope = b in logistic(a + b logit P) fit to the outcomes; 1 = right spread, above 1 = probabilities "
          "too compressed (too flat), below 1 = too spread out.", ""]
    md += ["## 1. Calibration by slot", ""]
    for lab, d in (("2024-25 pooled", pooled), ("2024", C[2024]), ("2025", C[2025]), ("2026 weeks 1-13", C[2026])):
        md += [f"### {lab}", ""] + tbl_slot(d) + [""]
    md += ["### 2025 sensitivity: stored screen file", "",
           "Today's 2025 rerun does not reproduce the stored 2025 test-season screen file that rule v2.4 Phase B used "
           "(2024 and 2026 reproduce up to worker-count noise). The pre-game slot labels differ on 6% of team-games and "
           "model RB1 carries average 12.2 vs 13.6 (actual 13.6 vs 14.3 under the two label sets): the stored run read "
           "another slot table than today's data/processed/wf/stage3_roles_2025.parquet (rebuilt 04:08, after the stored "
           "run at 03:53; J1 / J2 at 04:31 match the stored baseline, so the Phase B comparison itself is consistent). "
           "Cause not traced yet (report only). The stored file's 7 tracked slots:", ""] + stored_2025() + [""]
    md += ["## 2. Calibration by probability bin (all 14 slots, player-games)", ""]
    for lab, d in (("2024-25 pooled", pooled), ("2026 weeks 1-13", C[2026])):
        md += [f"### {lab}", ""] + tbl_bins(d) + [""]
    md += ["## 3. Who scores: share of offensive TDs by slot", ""]
    for s in SPLITS:
        md += [f"### {s}", ""] + tbl_counts(*L[s]) + [""]
    md += ["## 4. Inside the 10: share of the team's carries and targets by slot, vs overall share", "",
           "Model = the sims' play log; overall shares from the sims' box scores (QB1 carries include scrambles on both "
           "sides). A slot whose real inside-10 share is well above its overall share is a goal-line role the model "
           "lacks (the model's inside-10 shares are its overall shares times one multiplier per slot class).", ""]
    for s in SPLITS:
        md += [f"### {s}", ""] + tbl_i10(*L[s]) + [""]
    md += ["## 5. Slot labels vs the real lead player", "",
           "How often the pre-game label puts the real lead in a backup slot (real carries / targets that game). Those "
           "games put a main scorer on backup-slot shares (and RB2 also gets the post-hoc RB2 TD layer).", ""]
    md += tbl_inversions({s: (C[s], L[s][1]) for s in SPLITS}) + [""]
    md += tbl_rb2_lead({s: (C[s], L[s][1]) for s in SPLITS}) + [""]
    md += ["## 6. [td_calibration] (post-hoc layer, forward outputs only)", "",
           f"Live: RB2 a {TD_CAL['RB2'][0]}, b {TD_CAL['RB2'][1]} (fit 2019-22). RB1 layer a {RB1_LAYER[0]}, b {RB1_LAYER[1]} "
           "was not adopted (2026-12-05); shown for reference.", ""]
    md += tbl_tdcal({"2024": C[2024], "2025": C[2025], "2026 wk 1-13": C[2026]}) + [""]
    md += ["## 7. Active-games fix (share history capped at 2024 snap rows = live v2.2.1, vs fixed)", "",
           "Same sims, seeds and anchors; only the touch-share history differs. 2024 split: no effect by construction "
           "(games <= 2024 unchanged).", ""]
    for s in (2025, 2026):
        md += [f"### {s}", ""] + tbl_active(s) + [""]
    md += ["## 8. Does a player's own goal-line role predict TDs beyond the model?", "",
           "lift = the player's pre-game inside-10 touches (designed carries + targets; previous season + this season "
           "before the game) relative to what his overall touch share predicts, shrunk with 5 pseudo-touches (1 = no "
           "goal-line role beyond his share). The model has no such player term (slot-class multipliers only). If the "
           "model were complete, actual - model would be flat across terciles and the lift coefficient 0.", ""]
    md += tbl_lift({"2024-25": (2024, 2025), "2026 wk 1-13": (2026,)}) + [""]
    MD.write_text("\n".join(md) + "\n")
    print(f"wrote {MD.relative_to(D.ROOT)}")


if __name__ == "__main__":
    main()
