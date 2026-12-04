"""Situational checks: does the simulated offense play like a real one when the score and clock matter?

Three standing tables, real vs simulated, by offense score margin (7 bands) x game-clock band (5 bands):
  1. dropback rate, all downs
  2. dropback rate on 1st & 10 (the cleanest "default to the run?" test)
  3. pace: seconds of game clock from one snap to the same offense's next snap on the same drive
plus
  4. pass volume: team pass attempts by final margin (what drives passing props)

    python -m nflsim.pbp_engine.situational [--sims 20000]     # standalone
    (also run as part of python -m nflsim.pbp_engine.validate)

Both sides use the same definitions: a "snap" is a run/pass call (incl. penalty no-plays, excl. kneels,
spikes, 2-pt tries and aborted snaps); score margin and clock are the offense's at the snap.
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import numpy as np
import polars as pl

from . import data as D
from .engine import SNAP_COLS, TS, Params, simulate
from .features import SCORE_BAND_NAMES, TIME_BAND_NAMES, score_band, time_band

FINAL_BAND_NAMES = ["lost by 17+", "lost by 9-16", "lost by 1-8", "tied", "won by 1-8", "won by 9-16", "won by 17+"]

# standing-check tolerances (cells with at least MIN_N real snaps)
MIN_N = 300
TOL_DROPBACK = 0.08      # 8 percentage points
TOL_PACE = 4.0           # seconds
TOL_VOLUME = 0.08        # 8% of mean pass attempts, final-margin bands with 100+ real team-games


def _frame(game, q, clock, sd, down, togo, pos, isp, drive=None) -> pl.DataFrame:
    df = pl.DataFrame({"g": np.asarray(game, float), "q": np.asarray(q, float), "c": np.asarray(clock, float),
                       "sd": np.asarray(sd, float), "down": np.asarray(down, float), "togo": np.asarray(togo, float),
                       "pos": np.asarray(pos, float), "p": np.asarray(isp, float),
                       "drv": np.zeros(len(game)) if drive is None else np.asarray(drive, float)})
    same = ((pl.col("g").shift(-1) == pl.col("g")) & (pl.col("q").shift(-1) == pl.col("q"))
            & (pl.col("pos").shift(-1) == pl.col("pos")) & (pl.col("drv").shift(-1) == pl.col("drv")))
    df = df.with_columns(gap=pl.when(same).then(pl.col("c") - pl.col("c").shift(-1)))
    return df.with_columns(sb=pl.Series(score_band(df["sd"].to_numpy())),
                           tb=pl.Series(time_band(df["q"].to_numpy(), df["c"].to_numpy())))


def real_snaps(d: pl.DataFrame) -> pl.DataFrame:
    d = d.sort(["game_id", "play_id"])
    r = d.filter(pl.col("kind").is_in(["pass", "run", "np_pass", "np_run"]) & pl.col("down").is_not_null()
                 & (pl.col("aborted_play").fill_null(0) == 0) & ~pl.col("two_pt"))
    k = r["kind"].to_numpy()
    isp = np.where(k == "np_pass", 1, np.where(k == "np_run", 0, r["qb_dropback"].fill_null(0).to_numpy()))
    return _frame(r["game_id"].rank("dense").to_numpy(), r["qtr"].to_numpy(), r["clock"].to_numpy(),
                  r["sd"].to_numpy(), r["down"].to_numpy(), r["togo"].to_numpy(),
                  (r["posteam"] == r["home_team"]).cast(int).to_numpy(), isp,
                  r["fixed_drive"].fill_null(-1).to_numpy())


def sim_snaps(snaps: np.ndarray) -> pl.DataFrame:
    c = {k: j for j, k in enumerate(SNAP_COLS)}
    a = snaps[np.lexsort((-snaps[:, c["clock"]], snaps[:, c["qtr"]], snaps[:, c["sim"]]))]
    return _frame(a[:, c["sim"]], a[:, c["qtr"]], a[:, c["clock"]], a[:, c["sd"]], a[:, c["down"]], a[:, c["togo"]],
                  a[:, c["pos"]], a[:, c["dropback"]])


def _band_table(R, S, sel, val, title, fmt, tol) -> tuple[list[str], float, list[str]]:
    lines = [f"\n#### {title}\n", "| Offense | " + " | ".join(TIME_BAND_NAMES) + " |", "|---|" + "---:|" * len(TIME_BAND_NAMES)]
    worst, flags = 0.0, []
    for b, lab in enumerate(SCORE_BAND_NAMES):
        cells = []
        for t in range(len(TIME_BAND_NAMES)):
            x, y = (f.filter(sel & (pl.col("sb") == b) & (pl.col("tb") == t))[val].drop_nulls() for f in (R, S))
            if len(x) < 60 or len(y) < 60:
                cells.append("–")
                continue
            a, s = float(x.mean()), float(y.mean())
            mark = ""
            if len(x) >= MIN_N:
                worst = max(worst, abs(a - s))
                if abs(a - s) > tol:
                    mark = " ⚠"
                    flags.append(f"{lab}, {TIME_BAND_NAMES[t]}: real {fmt(a)}, sim {fmt(s)}")
            cells.append(f"{fmt(a)} / {fmt(s)}{mark} <sub>{len(x)}</sub>")
        lines.append(f"| {lab} | " + " | ".join(cells) + " |")
    return lines, worst, flags


def _real_team_games(d: pl.DataFrame) -> pl.DataFrame:
    """Per team-game pass attempts and dropbacks (same definitions as validate.py), with final margin."""
    two = pl.col("two_pt")
    att = (pl.col("kind").is_in(["pass", "spike"]) & ~two & (pl.col("sack").fill_null(0) == 0)).cast(int)
    dbk = (pl.col("kind").is_in(["pass", "run"]) & ~two & (pl.col("qb_dropback").fill_null(0) == 1)).cast(int)
    tg = (d.filter(pl.col("posteam").is_not_null())
          .group_by(["game_id", "posteam"]).agg(att=att.sum(), dbk=dbk.sum(), home=pl.col("home_team").first()))
    fin = d.group_by("game_id").agg(h=pl.col("total_home_score").max(), a=pl.col("total_away_score").max())
    tg = tg.join(fin, on="game_id")
    return tg.with_columns(margin=pl.when(pl.col("posteam") == pl.col("home")).then(pl.col("h") - pl.col("a"))
                           .otherwise(pl.col("a") - pl.col("h")))


def pass_volume(d: pl.DataFrame, r) -> tuple[list[str], list[str]]:
    rt = _real_team_games(d)
    ra, rd, rm = rt["att"].to_numpy(), rt["dbk"].to_numpy(), rt["margin"].to_numpy()
    sa = r.team[..., TS["pass_att"]].ravel()
    sdk = r.team[..., TS["dropbacks"]].ravel()
    sm = np.column_stack([r.margin, -r.margin]).ravel()
    rb, sb = score_band(rm), score_band(sm)
    lines = ["\n#### Team pass attempts by final margin (real / sim)\n",
             "| Final margin | Share of team-games | Mean pass att | SD pass att | 40+ attempts | Mean dropbacks |",
             "|---|---:|---:|---:|---:|---:|"]
    flags = []
    for b in list(range(len(FINAL_BAND_NAMES))) + [-1]:
        mr, ms = (np.ones(len(ra), bool), np.ones(len(sa), bool)) if b < 0 else (rb == b, sb == b)
        lab = "all" if b < 0 else FINAL_BAND_NAMES[b]
        if mr.sum() < 20:
            lines.append(f"| {lab} | {mr.mean():.1%} / {ms.mean():.1%} | – | – | – | – |")
            continue
        a, s = ra[mr].mean(), sa[ms].mean()
        mark = ""
        if mr.sum() >= 100 and abs(s - a) / a > TOL_VOLUME:
            mark = " ⚠"
            flags.append(f"pass attempts when {lab}: real {a:.1f}, sim {s:.1f}")
        lines.append(f"| {lab} | {mr.mean():.1%} / {ms.mean():.1%} | {a:.1f} / {s:.1f}{mark} | {ra[mr].std():.1f} / "
                     f"{sa[ms].std():.1f} | {(ra[mr] >= 40).mean():.0%} / {(sa[ms] >= 40).mean():.0%} | "
                     f"{rd[mr].mean():.1f} / {sdk[ms].mean():.1f} |")
    cr, cs = np.corrcoef(ra, rm)[0, 1], np.corrcoef(sa, sm)[0, 1]
    lines.append(f"\nCorrelation of team pass attempts with final margin: real {cr:.2f}, sim {cs:.2f}. "
                 "Sim margins are narrower than real (identical teams), so the band shares differ by design; "
                 "compare the per-band means.")
    return lines, flags


def report(d: pl.DataFrame, r) -> tuple[list[str], list[str], dict]:
    """Markdown lines, flagged cells, and summary numbers for validate.py."""
    R, S = real_snaps(d), sim_snaps(r.snaps)
    out = ["\n### Situational play: score margin x game clock (real / sim, real snap count)\n",
           f"Cells with {MIN_N}+ real snaps are checked: ⚠ marks a dropback-rate gap over {TOL_DROPBACK:.0%} points "
           f"or a pace gap over {TOL_PACE:.0f} s. '–' = fewer than 60 snaps."]
    summ, flags = {}, []
    for sel, val, title, fmt, tol, key in [
        (pl.lit(True), "p", "Dropback rate, all downs", lambda v: f"{100 * v:.0f}%", TOL_DROPBACK, "dropback_all"),
        ((pl.col("down") == 1) & (pl.col("togo") == 10), "p", "Dropback rate on 1st & 10", lambda v: f"{100 * v:.0f}%",
         TOL_DROPBACK, "dropback_1st10"),
        ((pl.col("gap") >= 0) & (pl.col("gap") < 90), "gap",
         "Pace: game-clock seconds from a snap to the same offense's next snap (same drive)", lambda v: f"{v:.0f}s",
         TOL_PACE, "pace"),
    ]:
        lines, worst, fl = _band_table(R, S, sel, val, title, fmt, tol)
        out += lines
        summ[key] = worst
        flags += [f"{title}: {f}" for f in fl]
    lines, fl = pass_volume(d, r)
    out += lines
    flags += fl
    return out, flags, summ


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--as-of", default=dt.date.today().isoformat())
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    r = simulate(a.sims, seed=a.seed, params=Params(), log_sample=0, record_snaps=True)
    lines, flags, summ = report(D.load_pbp(dt.date.fromisoformat(a.as_of), 3), r)
    text = "\n".join(lines + ["\n#### Flagged cells\n"] + ([f"- {f}" for f in flags] or ["- none"])) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
