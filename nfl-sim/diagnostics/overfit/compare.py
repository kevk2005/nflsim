"""Overfitting check: in-sample (full 2023-25 fit vs 2023-25) vs held-out (2023-24 fit vs 2025) vs real drift
(2025 vs 2023-24), for every Stage 1 check. Writes diagnostics/overfit/results.parquet.

    PYTHONPATH=src python diagnostics/overfit/compare.py [--sims 20000] [--boot 30]
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import time
from pathlib import Path

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine import validate as V
from nflsim.pbp_engine.engine import PS, QB2, Params, simulate
from nflsim.pbp_engine.exits import fit_qb_exits, margin_bin
from nflsim.pbp_engine.features import SCORE_BAND_NAMES, TIME_BAND_NAMES, USAGE_SITU_NAMES, score_band
from nflsim.pbp_engine.fit import SLOTS
from nflsim.pbp_engine import situational as SI
from nflsim.pbp_engine import usage as U

HERE = Path(__file__).parent
AS_OF = dt.date(2026, 12, 3)
KICKOFF_KEYS = {"ko_touchback_rate_2025rules", "ko_return_td_per_game_2025rules", "onside_per_game"}
_orig_load = D.load_pbp


# ------------------------------------------------------------------ data
def load_all() -> pl.DataFrame:
    return _orig_load(AS_OF, seasons=[2023, 2024, 2025])


_orig_ftn, _orig_part = D.load_ftn, D.load_participation


class use_frame:
    """Make every D.load_pbp(as_of, n) call (no explicit seasons) return ``df``. With ``mp`` (bootstrap game id ->
    original id), FTN and participation are remapped to the bootstrap ids too."""

    def __init__(self, df, mp=None):
        self.df, self.mp = df, mp

    def __enter__(self):
        df, mp = self.df, self.mp

        def f(as_of, n_seasons=3, include_current=False, seasons=None):
            return df if seasons is None else _orig_load(as_of, n_seasons, include_current, seasons)
        D.load_pbp = f
        if mp is not None:
            def remap(fn):
                return lambda seasons: fn(seasons).rename({"game_id": "orig"}).join(mp, on="orig").drop("orig")
            D.load_ftn, D.load_participation = remap(_orig_ftn), remap(_orig_part)

    def __exit__(self, *a):
        D.load_pbp, D.load_ftn, D.load_participation = _orig_load, _orig_ftn, _orig_part


def resample(df: pl.DataFrame, rng, remap=True) -> pl.DataFrame:
    g = df["game_id"].unique().sort().to_numpy()
    pick = rng.choice(g, len(g), replace=True)
    m = pl.DataFrame({"game_id": pick, "_b": np.arange(len(pick))})
    out = df.join(m, on="game_id")
    if remap:
        out = out.with_columns(pl.col("game_id") + "_b" + pl.col("_b").cast(pl.Utf8))
    return out.drop("_b").sort(["game_id", "play_id"])


# ------------------------------------------------------------------ real side: one dict of metric -> value
def real_metrics(d: pl.DataFrame, usage_frame: pl.DataFrame | None = None, roles=None, part=None, mp=None) -> dict:
    M = {}
    with use_frame(d, mp):
        T = V.real_targets(AS_OF)
    for sec, items in V.CHECKS:
        for key, lab, tol in items:
            if key in T:
                M[("core", sec, lab)] = float(T[key])
    tab = T["_pass_by_dd"]
    labs = ["1", "2-3", "4-6", "7-10", "11-15", "16+"]
    for dn in range(4):
        for t in range(len(labs)):
            M[("pass_by_dd", "pass rate", f"down {dn + 1}, {labs[t]} to go")] = (tab[dn, t, 0], tab[dn, t, 1])
    # situational
    R = SI.real_snaps(d)
    for nm, sel, val in [("dropback all downs", pl.lit(True), "p"),
                         ("dropback 1st & 10", (pl.col("down") == 1) & (pl.col("togo") == 10), "p"),
                         ("pace (s)", (pl.col("gap") >= 0) & (pl.col("gap") < 90), "gap")]:
        for b, bl in enumerate(SCORE_BAND_NAMES):
            for t, tl in enumerate(TIME_BAND_NAMES):
                x = R.filter(sel & (pl.col("sb") == b) & (pl.col("tb") == t))[val].drop_nulls().to_numpy()
                M[("situational", nm, f"{bl} | {tl}")] = (float(x.mean()) if len(x) else np.nan, len(x))
    rt = SI._real_team_games(d)
    ra, rb = rt["att"].to_numpy(), score_band(rt["margin"].to_numpy())
    for b, lab in enumerate(SI.FINAL_BAND_NAMES):
        M[("pass_volume", "pass att by final margin", lab)] = (float(ra[rb == b].mean()) if (rb == b).any() else np.nan,
                                                              int((rb == b).sum()))
    M[("pass_volume", "pass att by final margin", "all")] = (float(ra.mean()), len(ra))
    # end of half
    E = SI._real_endgame(d)
    ng = E["games"]
    for b in range(4):
        for t in (0, 1):
            a = E["late_kick"][b, t]
            M[("endgame", "kick share 1st-3rd down", f"{SI.KICK_LABELS[b]}, TO {'yes' if t else 'no'}")] = (
                a[0] / max(a.sum(), 1), int(a.sum()))
    M[("endgame", "time expired in FG range / game", "all")] = (E["expired_fg"][0], ng)
    M[("endgame", "time expired in FG range / game", "with a TO left")] = (E["expired_fg"][1], ng)
    for b in range(4):
        a = E["comp_to"][b]
        M[("endgame", "TO after in-bounds completion", SI.COMP_LABELS[b])] = (a[0] / max(a.sum(), 1), int(a.sum()))
    for a in range(2):
        for z in (1, 0):
            x = E["shot"][a, z]
            lab = f"{['one play left', 'no TO 7-20 s'][a]}, {'in range' if z else 'outside range'}"
            M[("endgame", "shot throws / game", lab)] = (x[0] / ng, ng)
            M[("endgame", "shot completion", lab)] = (x[1] / max(x[0], 1), int(x[0]))
            M[("endgame", "shot air yards", lab)] = (x[2] / max(x[0], 1), int(x[0]))
    # usage
    with use_frame(usage_frame if usage_frame is not None else d):
        Ur = U.real_usage(AS_OF)
    for kind, den in (("on", "snaps"), ("carries", None), ("targets", None)):
        slots = U.USE_SLOTS if kind != "carries" else [0, 1, 2, 3, 4, 5, 6, 7, 11, 12]
        for k, sn in [(slice(None), "all")] + list(enumerate(USAGE_SITU_NAMES)):
            a = Ur[kind][k]
            a = a.sum(0) if a.ndim == 2 else a
            n = float(np.sum(Ur[den][k])) if den else a.sum()
            for x in slots:
                M[("usage", kind, f"{sn} | {SLOTS[x]}")] = (a[x] / max(n, 1), int(n))
    # QB exits
    if roles is not None:
        dp = d.join(part, on=["game_id", "play_id"], how="left") if part is not None else d
        X = fit_qb_exits(dp, roles)
        tg = X["n_team_games"]
        R3 = np.asarray(X["real_exits_by_cause_margin_qtr"], float)
        M[("exits", "exits / team-game", "all")] = (R3.sum() / tg, tg)
        for k, nm in enumerate(["rest", "injury", "bench"]):
            M[("exits", "exits / team-game", nm)] = (R3[k].sum() / tg, tg)
        for b, nm in enumerate(["close (0-3)", "one score (4-8)", "two scores (9-16)", "17+"]):
            M[("exits", "exits / team-game by margin", nm)] = (R3[:, b].sum() / tg, tg)
        for q in range(4):
            M[("exits", "exits / team-game by quarter", f"Q{q + 1}")] = (R3[:, :, q].sum() / tg, tg)
        M[("exits", "share of exits in close games", "close (0-3)")] = (R3[:, 0].sum() / max(R3.sum(), 1), int(R3.sum()))
        M[("exits", "backup QB share of pass att", "after permanent exit")] = (X["real_backup_att_share_permanent"], tg)
    return M


# ------------------------------------------------------------------ sim side
def sim_metrics(r) -> dict:
    M = {}
    S = V.sim_values(r)
    for sec, items in V.CHECKS:
        for key, lab, tol in items:
            if key in S:
                M[("core", sec, lab)] = float(S[key])
    tab = S["_pass_by_dd"]
    labs = ["1", "2-3", "4-6", "7-10", "11-15", "16+"]
    for dn in range(4):
        for t in range(len(labs)):
            M[("pass_by_dd", "pass rate", f"down {dn + 1}, {labs[t]} to go")] = (tab[dn, t, 0], tab[dn, t, 1])
    Ss = SI.sim_snaps(r.snaps)
    for nm, sel, val in [("dropback all downs", pl.lit(True), "p"),
                         ("dropback 1st & 10", (pl.col("down") == 1) & (pl.col("togo") == 10), "p"),
                         ("pace (s)", (pl.col("gap") >= 0) & (pl.col("gap") < 90), "gap")]:
        for b, bl in enumerate(SCORE_BAND_NAMES):
            for t, tl in enumerate(TIME_BAND_NAMES):
                x = Ss.filter(sel & (pl.col("sb") == b) & (pl.col("tb") == t))[val].drop_nulls().to_numpy()
                M[("situational", nm, f"{bl} | {tl}")] = (float(x.mean()) if len(x) else np.nan, len(x))
    from nflsim.pbp_engine.engine import TS
    sa = r.team[..., TS["pass_att"]].ravel()
    sb = score_band(np.column_stack([r.margin, -r.margin]).ravel())
    for b, lab in enumerate(SI.FINAL_BAND_NAMES):
        M[("pass_volume", "pass att by final margin", lab)] = (float(sa[sb == b].mean()) if (sb == b).any() else np.nan,
                                                              int((sb == b).sum()))
    M[("pass_volume", "pass att by final margin", "all")] = (float(sa.mean()), len(sa))
    ng = len(r.score)
    lk, ct, sh = r.diag["late_kick"], r.diag["comp_to"], r.diag["shot"]
    for b in range(4):
        for t in (0, 1):
            a = lk[b, t]
            M[("endgame", "kick share 1st-3rd down", f"{SI.KICK_LABELS[b]}, TO {'yes' if t else 'no'}")] = (
                a[0] / max(a.sum(), 1), int(a.sum()))
    ex = r.diag["expired_fg"] / ng
    M[("endgame", "time expired in FG range / game", "all")] = (ex[0], ng)
    M[("endgame", "time expired in FG range / game", "with a TO left")] = (ex[1], ng)
    for b in range(4):
        a = ct[b]
        M[("endgame", "TO after in-bounds completion", SI.COMP_LABELS[b])] = (a[0] / max(a.sum(), 1), int(a.sum()))
    for a in range(2):
        for z in (1, 0):
            y = sh[a, z]
            lab = f"{['one play left', 'no TO 7-20 s'][a]}, {'in range' if z else 'outside range'}"
            M[("endgame", "shot throws / game", lab)] = (y[0] / ng, ng)
            M[("endgame", "shot completion", lab)] = (y[1] / max(y[0], 1), int(y[0]))
            M[("endgame", "shot air yards", lab)] = (y[2] / max(y[0], 1), int(y[0]))
    Su = U.sim_usage(r.usage)
    for kind, den in (("on", "snaps"), ("carries", None), ("targets", None)):
        slots = U.USE_SLOTS if kind != "carries" else [0, 1, 2, 3, 4, 5, 6, 7, 11, 12]
        for k, sn in [(slice(None), "all")] + list(enumerate(USAGE_SITU_NAMES)):
            a = Su[kind][k]
            a = a.sum(0) if a.ndim == 2 else a
            n = float(np.sum(Su[den][k])) if den else a.sum()
            for x in slots:
                M[("usage", kind, f"{sn} | {SLOTS[x]}")] = (a[x] / max(n, 1), int(n))
    tg = 2 * ng
    R3 = r.diag["qb_exit"]
    M[("exits", "exits / team-game", "all")] = (R3.sum() / tg, tg)
    for k, nm in enumerate(["rest", "injury", "bench"]):
        M[("exits", "exits / team-game", nm)] = (R3[k].sum() / tg, tg)
    for b, nm in enumerate(["close (0-3)", "one score (4-8)", "two scores (9-16)", "17+"]):
        M[("exits", "exits / team-game by margin", nm)] = (R3[:, b].sum() / tg, tg)
    for q in range(4):
        M[("exits", "exits / team-game by quarter", f"Q{q + 1}")] = (R3[:, :, q].sum() / tg, tg)
    M[("exits", "share of exits in close games", "close (0-3)")] = (R3[:, 0].sum() / max(R3.sum(), 1), int(R3.sum()))
    att = r.player[..., PS["pass_att"]]
    M[("exits", "backup QB share of pass att", "after permanent exit")] = (float(att[..., QB2].sum() / att.sum()), tg)
    return M


def scalar(key, x):
    """pass_by_dd entries are (count, n): convert to a rate; others are (value, n) or plain floats."""
    if key[0] == "pass_by_dd":
        return (x[0] / x[1] if x[1] else np.nan), x[1]
    if isinstance(x, tuple):
        return float(x[0]), x[1]
    return float(x), np.nan


# ------------------------------------------------------------------ tolerances (as in the standing checks)
def tolerance(key, n2325) -> tuple[float | None, str]:
    fam, grp, lab = key
    if fam == "core":
        for sec, items in V.CHECKS:
            for k, l, tol in items:
                if l == lab and sec == grp:
                    return tol, "rel"
    if fam == "pass_by_dd":
        return (None, "abs") if n2325 >= 400 else ("skip", "abs")
    if fam == "situational":
        if n2325 < SI.MIN_N:
            return "skip", "abs"
        return (SI.TOL_PACE if "pace" in grp else SI.TOL_DROPBACK), "abs"
    if fam == "pass_volume":
        return (SI.TOL_VOLUME, "rel") if n2325 >= 100 else ("skip", "rel")
    if fam == "endgame":
        if grp == "kick share 1st-3rd down":
            return (0.15, "abs") if n2325 >= 80 else ("skip", "abs")
        if grp == "TO after in-bounds completion":
            return (0.15, "abs") if n2325 >= 100 else ("skip", "abs")
        if grp == "time expired in FG range / game":
            return (0.03 if lab == "all" else None), "abs"
        return None, ("rel" if "air" in grp or "per game" in grp or "/ game" in grp else "abs")
    if fam == "usage":
        return (U.TOL_SNAP if grp == "on" else U.TOL_SHARE, "abs") if n2325 >= U.MIN_N else ("skip", "abs")
    if fam == "exits":
        if grp == "exits / team-game" and lab == "all" or grp.startswith("backup"):
            return 0.25, "rel"
        return None, ("abs" if "share" in grp else "rel")
    return None, "rel"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=20000)
    ap.add_argument("--boot", type=int, default=30)
    a = ap.parse_args(argv)
    t0 = time.time()
    d_all = load_all()
    d25, d2324 = d_all.filter(pl.col("season") == 2025), d_all.filter(pl.col("season") < 2025)
    part = D.load_participation([2023, 2024, 2025])
    roles = pl.read_parquet(D.PROCESSED / "roles.parquet").filter(pl.col("game_id").is_in(d_all["game_id"].unique().to_list()))
    real = {}
    for nm, df in (("r2325", d_all), ("r2324", d2324), ("r25", d25)):
        real[nm] = real_metrics(df, roles=roles, part=part)
        print(nm, "done", round(time.time() - t0), file=sys.stderr)
    # bootstrap 2025 (games resampled; ids remapped so games stay distinct)
    rng = np.random.default_rng(7)
    boots = []
    for j in range(a.boot):
        b = resample(d25, rng)
        orig_ids = b["game_id"].str.replace(r"_b\d+$", "")
        bu = b.with_columns(game_id=orig_ids)  # usage joins participation on the real game id
        mp = pl.DataFrame({"game_id": b["game_id"], "orig": orig_ids}).unique()
        rb_ = roles.rename({"game_id": "orig"}).join(mp, on="orig").drop("orig")
        pb = part.rename({"game_id": "orig"}).join(mp, on="orig").drop("orig")
        boots.append(real_metrics(b, usage_frame=bu, roles=rb_, part=pb, mp=mp))
        print("boot", j, round(time.time() - t0), file=sys.stderr)
    sims = {}
    for nm, P in (("s_full", Params()), ("s_ho", Params(HERE / "pbp_engine_2023_24.toml"))):
        r = simulate(a.sims, seed=2026, params=P, record_snaps=True, record_usage=True)
        sims[nm] = sim_metrics(r)
        print(nm, "done", round(time.time() - t0), file=sys.stderr)
    rows = []
    for key in real["r2325"]:
        if key[0] == "core" and any(key[2] == l for s, it in V.CHECKS for k, l, _ in it if k in KICKOFF_KEYS):
            continue
        v = {nm: scalar(key, real[nm][key]) for nm in real}
        s = {nm: scalar(key, sims[nm].get(key, (np.nan, 0))) for nm in sims}
        bvals = np.array([scalar(key, B[key])[0] if key in B else np.nan for B in boots], float)
        se = float(np.nanstd(bvals, ddof=1)) if np.isfinite(bvals).sum() > 5 else np.nan
        tol, kind = tolerance(key, v["r2325"][1] if np.isfinite(v["r2325"][1]) else 1e9)
        if tol == "skip":
            continue
        rows.append({"family": key[0], "group": key[1], "check": key[2], "tol": tol, "kind": kind,
                     "r2325": v["r2325"][0], "r2324": v["r2324"][0], "r25": v["r25"][0],
                     "n2325": v["r2325"][1], "n25": v["r25"][1],
                     "s_full": s["s_full"][0], "s_ho": s["s_ho"][0], "se25": se})
    df = pl.DataFrame(rows, infer_schema_length=None)
    df.write_parquet(HERE / "results.parquet")
    print("rows", df.height, "secs", round(time.time() - t0))


if __name__ == "__main__":
    main()
