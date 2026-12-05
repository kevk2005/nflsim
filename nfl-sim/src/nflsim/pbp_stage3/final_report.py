"""Final-mode report before the v2.1 freeze: plain (Stage 3 as in v2) vs plain_av_dir_pm (v2.1 model = items 1-3).

    python -m nflsim.pbp_stage3.final_report --runtime "68 min"

Reads diagnostics/stage3/final/usage_{ctl,chg}_{plain,plain_av_dir_pm}.parquet (remeasure --mode final: 500 sims per
game, anchors re-solved under each variant's own engine and usage, 300 sims, Stage 2's 9-iteration rule) and the
solved anchors (diagnostics/stage3/cache/anchor3_*.npz). Control + QB-change team-games; 2019-22 and 2023-24 apart
(backtest configs: fit 2019-22). Writes diagnostics/pbp_stage3_final_v21.md.
"""
from __future__ import annotations

import argparse

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import backtest as B
from . import props_check as PC
from . import remeasure as RM

V = ("plain", "plain_av_dir_pm")
PER = {"2019-22": (2019, 2020, 2021, 2022), "2023-24": (2023, 2024)}
TEAM = ["team_points", "team_plays", "team_dropbacks", "team_pass_att", "team_designed_runs", "team_pass_rate",
        "team_pass_yds", "team_targets"]
PROPS = ["QB1_pass_att", "QB1_pass_yds", "QB1_rush_yds", "RB1_rush_att", "RB1_rush_yds", "RB1_targets", "RB1_rec_yds",
         "RB2_rush_att", "RB2_rush_yds", "RB2_targets"] + [f"{s}_{st}" for s in ("WR1", "WR2", "WR3", "TE1")
                                                           for st in ("targets", "rec", "rec_yds")]
COMPOSITE = [p for p in PROPS if not p.startswith("QB1")]     # the usage props (the items' target)
TOL = {"margin_sd": 0.06, "total_sd": 0.06, "blowout": 0.15, "onescore": 0.08, "ot": 0.35}


def load(all_sides: bool = False) -> dict:
    """Per variant: control rows + QB-change rows (only the QB-change sides unless all_sides: the game-level rows
    sit on the home side of every game)."""
    out = {}
    for v in V:
        raw = {g: pl.read_parquet(B.OUT / "final" / f"usage_{g}_{v}.parquet") for g in PC.GROUPS}
        out[v] = pl.concat([raw[g] if all_sides else RM._grp({(g, v): raw[g]}, g, v) for g in PC.GROUPS],
                           how="diagonal_relaxed")
    return out


def stat_table(d: dict, rng) -> list[str]:
    md = ["| stat | seasons | n | bias plain -> v2.1 | VR | calib. slope | CRPS v2.1 - plain (SE) |", "|---|---|---:|---|---|---|---|"]
    for st in TEAM + PROPS:
        for lab, ss in PER.items():
            m = [RM._sc(d[v], st, ss, rng) for v in V]
            if not all(m):
                continue
            c = [RM._crps_tg(d[v], st, ss) for v in V]
            j = c[0].join(c[1], on=["game_id", "team"], suffix="_x")
            x = (j["crps_x"] - j["crps"]).to_numpy()
            se = x.std(ddof=1) / np.sqrt(len(x))
            flag = " **" if abs(x.mean()) > 2 * se else ""
            md.append(f"| {st} | {lab} | {m[1]['n']} | " + " -> ".join(f"{q['bias']:+.3g}" for q in m) + " | "
                      + " -> ".join(f"{q['vr']:.2f}" for q in m) + " | " + " -> ".join(f"{q['slope']:.2f}" for q in m)
                      + f" | {x.mean():+.4f} ({se:.4f}){flag} |")
    return md


def composite(d: dict) -> list[str]:
    """Per team-game sum of CRPS over the usage props, each scaled by plain's mean CRPS (the plain vs bucketed rule)."""
    md = ["| seasons | team-games | scaled CRPS sum plain | v2.1 | v2.1 - plain (SE) |", "|---|---:|---:|---:|---|"]
    for lab, ss in PER.items():
        tot = {}
        base = None
        for v in V:
            x = d[v].filter(pl.col("season").is_in(list(ss)) & pl.col("stat").is_in(COMPOSITE) & pl.col("crps").is_not_nan()
                            & pl.col("actual").is_not_null())
            if base is None:
                base = dict(x.group_by("stat").agg(pl.col("crps").mean()).iter_rows())
            x = x.with_columns(sc=pl.col("crps") / pl.col("stat").replace_strict(base, default=None))
            tot[v] = x.group_by("game_id", "team").agg(pl.col("sc").sum())
        j = tot[V[0]].join(tot[V[1]], on=["game_id", "team"], suffix="_x")
        dl = (j["sc_x"] - j["sc"]).to_numpy()
        md.append(f"| {lab} | {j.height} | {j['sc'].mean():.3f} | {j['sc_x'].mean():.3f} | {dl.mean():+.4f} ({dl.std(ddof=1) / np.sqrt(len(dl)):.4f}) |")
    return md


def game_level(d: dict) -> list[str]:
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet", columns=["game_id", "home_score", "away_score", "overtime"])
                     for s in range(2019, 2025)])
    md = ["| seasons | check | real | plain | v2.1 | tolerance |", "|---|---|---:|---:|---:|---|"]
    for lab, ss in list(PER.items()) + [("2019-24", tuple(range(2019, 2025)))]:
        sims, ids = {}, None
        for v in V:
            x = d[v].filter(pl.col("stat").str.starts_with("game_") & (pl.col("side") == 0) & pl.col("season").is_in(list(ss)))
            w = x.unique(["game_id", "stat"]).pivot(on="stat", index="game_id", values=["mean", "var"])
            gm, gv = (lambda s, w=w: w[f"mean_{s}"].to_numpy()), (lambda s, w=w: w[f"var_{s}"].to_numpy())
            sims[v] = {"margin_sd": float(np.sqrt(gv("game_margin").mean() + gm("game_margin").var())),
                       "total_sd": float(np.sqrt(gv("game_total").mean() + gm("game_total").var())),
                       "blowout": gm("game_blowout").mean(), "onescore": gm("game_onescore").mean(), "ot": gm("game_ot").mean()}
            ids = set(w["game_id"].to_list())
        r = sch.filter(pl.col("game_id").is_in(list(ids)))
        m = (r["home_score"] - r["away_score"]).to_numpy().astype(float)
        t = (r["home_score"] + r["away_score"]).to_numpy().astype(float)
        R = {"margin_sd": m.std(), "total_sd": t.std(), "blowout": (np.abs(m) >= 21).mean(), "onescore": (np.abs(m) <= 8).mean(),
             "ot": r["overtime"].fill_null(0).to_numpy().mean()}
        for k in TOL:
            f = "{:.2f}" if k.endswith("sd") else "{:.1%}"
            cells = " | ".join(f"{f.format(sims[v][k])} ({(sims[v][k] - R[k]) / R[k]:+.1%})" for v in V)
            md.append(f"| {lab} (n {r.height}) | {k} | {f.format(R[k])} | {cells} | ±{TOL[k]:.0%} |")
    return md


def anchors() -> list[str]:
    """Solve diagnostics from the anchor caches written by this run (newest first per group / variant)."""
    files = sorted((B.OUT / "cache").glob("anchor3_*.npz"), key=lambda p: p.stat().st_mtime)
    md = ["| solve | iterations | max / mean abs error at the last iteration (points) | solve time |", "|---|---:|---|---:|"]
    for f in files[-4:]:
        z = np.load(f)
        e, t = z["errs"], z["times"]
        md.append(f"| {f.stem} ({len(z['d'])} games) | {len(t)} | {e[-1][0]:.2f} / {e[-1][1]:.3f} | {t.sum() / 60:.1f} min |")
    return md


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default="")
    a = ap.parse_args(argv)
    d = load()
    rng = np.random.default_rng(7)
    md = ["# v2.1 freeze check: final mode, plain vs v2.1 (2026-12-05)", "",
          "plain = Stage 3 as in v2; v2.1 = plain + availability (proportional, QB fixed; item 1c slots) + per-game "
          "share variation + pass/run mix (backtest configs, fit 2019-22). Final mode: 500 sims per game, anchors "
          "re-solved under each variant's own engine and usage (300 sims, Stage 2's rule), common seeds. Control + "
          f"QB-change team-games. Runtime: {a.runtime}.", "",
          "## Anchors", "", *anchors(), "",
          "## Usage props, composite (one-SE rule as the plain vs bucketed decision)", "", *composite(d), "",
          "## Team stats and props (** = beyond 2 SE)", "", *stat_table(d, rng), "",
          "## Stage 2 game-level checks (all control + QB-change games)", "", *game_level(load(all_sides=True))]
    out = D.ROOT / "diagnostics" / "pbp_stage3_final_v21.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
