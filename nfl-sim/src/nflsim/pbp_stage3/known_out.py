"""Replacement vs proportional redistribution on known-out games (user 2026-12-05).

    python -m nflsim.pbp_stage3.known_out

Games where a slot player was ruled Out / Doubtful on the final injury report and did not play. The backtests
take such players out of the slots before ranking (processed/roles.parquet), so the redistribution rule never
acts on them there. Here they are put back: roles.parquet + the ruled-out players, re-ranked by the walk-forward
snap estimate (slots.build into a scratch folder), so he has the slot he would have had. Team-games kept: exactly
one modelled slot player (RB1-2, WR1-3, TE1) inactive, and he is the ruled-out one; no in-game exits.

For the remaining players: predicted shares under (a) proportional with the QB share held fixed and (b) the
replacement shares in [availability], scored on their actual touch counts given the team's actual total N with
the item 2 predictive distribution, BetaBinomial(N, a s, a (1 - s)) ([share_noise] a per class; binomial where
no a). This isolates the redistribution rule from game-script noise (the same in both). Per out type: log-lik and
CRPS (touches) summed over the remaining players per team-game, difference (b) - (a) with its SE over
team-games; mean share error of the main teammates. 2019-22 and 2023-24 apart (r fit on 2019-22 surprise
inactives; these games were not used in that fit).
"""
from __future__ import annotations

from pathlib import Path  # noqa: F401

import numpy as np
import polars as pl
from scipy.stats import betabinom, binom

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.engine import SLOTS

from . import availability as AV
from . import share_noise as SN
from . import slots as SL
from . import usage as U

SEASONS = list(range(2019, 2025))
PERIODS = {"2019-22": (2019, 2020, 2021, 2022), "2023-24": (2023, 2024)}


def ruled_out() -> pl.DataFrame:
    """(game_id, team, player_id, position) ruled Out / Doubtful on the final report, with no snap that game."""
    inj = pl.concat([pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet") for s in SEASONS], how="diagonal_relaxed")
    inj = inj.unique(["gsis_id", "season", "week"], keep="last").filter(
        pl.col("report_status").is_in(["Out", "Doubtful"]) & pl.col("position").is_in(["RB", "WR", "TE", "FB"]))
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet") for s in SEASONS], how="diagonal_relaxed")
    tg = pl.concat([sch.select("game_id", "season", "week", team="home_team"), sch.select("game_id", "season", "week", team="away_team")])
    x = inj.select(pl.col("gsis_id").alias("player_id"), pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32),
                   "team", "position").join(tg.with_columns(pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32)),
                                            on=["season", "week", "team"], how="inner")
    played = SL.snap_rows().select("player_id", "game_id").with_columns(p=pl.lit(True))
    x = x.join(played, on=["player_id", "game_id"], how="left").filter(pl.col("p").is_null())
    return x.select("game_id", "team", "player_id", "position").unique()


def augmented_roles(tmp: Path) -> Path:
    roles = pl.read_parquet(D.PROCESSED / "roles.parquet")
    out = ruled_out().join(roles.select("game_id", "player_id"), on=["game_id", "player_id"], how="anti")
    aug = pl.concat([roles, out.with_columns(rank=pl.lit(1, pl.Int64), src=pl.lit("known_out"))
                     .select(roles.columns)], how="vertical_relaxed")
    p_in, p_out = tmp / "roles_aug.parquet", tmp / "stage3_roles_aug.parquet"
    aug.write_parquet(p_in)
    SL.build(roles_path=p_in, out=p_out, log=lambda *a: None)
    return p_out


def _crps_count(N: int, al: float, be: float, y: int, a_inf: bool, s: float) -> float:
    k = np.arange(N + 1)
    F = binom.cdf(k, N, s) if a_inf else betabinom.cdf(k, N, al, be)
    return float(((F - (k >= y)) ** 2).sum())


def _logpmf(N, al, be, y, a_inf, s):
    return float(binom.logpmf(y, N, s) if a_inf else betabinom.logpmf(y, N, al, be))


def evaluate(log=print) -> dict:
    tmp = D.ROOT / "diagnostics" / "stage3" / "known_out"          # scratch (untracked)
    tmp.mkdir(parents=True, exist_ok=True)
    roles_aug = augmented_roles(tmp)
    ro = ruled_out().with_columns(ko=pl.lit(True))
    x = AV.slot_games(SEASONS, roles_path=roles_aug).join(ro.select("game_id", "team", "player_id", "ko"),
                                                          on=["game_id", "team", "player_id"], how="left")
    x = x.with_columns(ko=pl.col("ko").fill_null(False))
    tgs = x.group_by("game_id", "team").agg(n_out=(~pl.col("active")).sum(), n_ko=(pl.col("ko") & ~pl.col("active")).sum(),
                                            n_exit=pl.col("exit").sum())
    tgs = tgs.filter((pl.col("n_out") == 1) & (pl.col("n_ko") == 1) & (pl.col("n_exit") == 0))
    outp = x.filter(pl.col("ko") & ~pl.col("active")).join(tgs.select("game_id", "team"), on=["game_id", "team"])
    log(f"known-out team-games with one modelled slot player out: {outp.height} "
        f"({', '.join(f'{s} {n}' for s, n in outp.group_by('slot').len().sort('slot').iter_rows())})")
    keep = U.ROLES[0]
    U.ROLES[0] = roles_aug
    try:
        data = U.Data(U.cutoffs(), log=lambda *a: None)
        games = outp["game_id"].unique().to_list()
        prep = U.Prep(data, games)
        st = U.settings("plain")
        F, other = U.calibration("usage_calibration_av")
        S = {}
        for kind, name in enumerate(U.KINDS):
            prior, h, c, K1, K2 = st[name]
            Sk = U._shares(prep, h, c, K1, K2, False, prior)[:, kind, :]
            o = np.array([other[int(s_)][kind] for s_ in prep.tg_season])
            S[kind] = U.normalize(prep, Sk, kind, F[:, kind], o)[:, 0]
    finally:
        U.ROLES[0] = keep
    ev = prep.ev.with_columns(row=pl.int_range(pl.len()), gi=pl.Series(prep.grp))
    tot = data.t.filter(pl.col("game_id").is_in(games)).group_by("game_id", "team", "kind").len("n")
    T = {(g, t, k): n for g, t, k, n in tot.iter_rows()}
    av = AV.config()
    conc = SN.concentration()
    cls_name = {i: c for c, i in SN.CLS_IDX.items()}
    res = []
    for g, t, pid, so, season in outp.select("game_id", "team", "player_id", "slot", "season").iter_rows():
        e = ev.filter((pl.col("game_id") == g) & (pl.col("team") == t))
        if e.height == 0 or pid not in e["player_id"].to_list():
            continue
        rows = e["row"].to_numpy()
        slots = [SLOTS[k] for k in e["slot"].to_list()]
        cls = e["cls"].to_numpy()
        j_out = e["player_id"].to_list().index(pid)
        grp = AV.GROUP[so]
        r = av[grp].get(f"replace_{so}", av[grp].get("replace", 0.0))
        dep = [i for i, s_ in enumerate(slots) if s_ == AV.DEPTH[grp]]
        for kind in (0, 1):
            N = T.get((g, t, kind), 0)
            if N == 0:
                continue
            s = S[kind][rows].copy()
            oth = max(1 - s.sum(), 0.0)
            qb = cls <= 1
            his = s[j_out]
            nonqb0 = s[~qb].sum() + oth
            out = {}
            for arm, rr in (("prop", 0.0), ("repl", r)):
                w = s.copy()
                o_ = oth
                if dep:
                    w[dep[0]] += rr * his
                else:
                    o_ += rr * his
                w[j_out] = 0.0
                f = nonqb0 / (w[~qb].sum() + o_)
                w[~qb] *= f
                out[arm] = w
            y = prep.Y[rows, kind, :].sum(1)
            for i in range(len(rows)):
                if i == j_out or qb[i] or (kind == 0 and cls_name.get(int(cls[i]), "") not in ("RB1", "RB2", "RB3+FB")
                                            and out["prop"][i] < 1e-4):
                    continue
                cn = cls_name.get(int(cls[i]))
                a = conc.get((kind, cn))
                rec = {"season": int(season), "out": so if grp == "RB" else grp, "game_id": g, "team": t, "kind": kind,
                       "slot": slots[i], "y": int(y[i]), "N": N}
                for arm, w in out.items():
                    p_ = float(np.clip(w[i], 1e-6, 1 - 1e-6))
                    al, be = (a * p_, a * (1 - p_)) if a else (0, 0)
                    rec[f"s_{arm}"] = p_
                    rec[f"ll_{arm}"] = _logpmf(N, al, be, int(y[i]), a is None, p_)
                    rec[f"crps_{arm}"] = _crps_count(N, al, be, int(y[i]), a is None, p_)
                res.append(rec)
    d = pl.DataFrame(res)
    return {"rows": d, "n_games": outp.height}


def summary(d: pl.DataFrame) -> list[str]:
    md = ["| out | seasons | team-games | log-lik repl - prop (SE) | CRPS repl - prop, touches per team-game (SE) | "
          "main teammate share: actual / prop / repl |", "|---|---|---:|---|---|---|"]
    main = {"RB1": ("RB2", 0), "RB2": ("RB1", 0), "WR": ("WR1", 1), "TE": ("WR1", 1)}
    verdict = {}
    for o in ("RB1", "RB2", "WR", "TE"):
        for lab, ss in PERIODS.items():
            x = d.filter((pl.col("out") == o) & pl.col("season").is_in(list(ss)))
            if x.height == 0:
                continue
            tg = x.group_by("game_id", "team").agg(dll=(pl.col("ll_repl") - pl.col("ll_prop")).sum(),
                                                   dc=(pl.col("crps_repl") - pl.col("crps_prop")).sum())
            n = tg.height
            dll, dc = tg["dll"].to_numpy(), tg["dc"].to_numpy()
            se = lambda v: v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan
            ms, mk = main[o]
            m = x.filter((pl.col("slot") == ms) & (pl.col("kind") == mk))
            sh = (f"{ms} {'carries' if mk == 0 else 'targets'}: {(m['y'] / m['N']).mean():.3f} / {m['s_prop'].mean():.3f} / "
                  f"{m['s_repl'].mean():.3f}") if m.height else ""
            md.append(f"| {o} | {lab} | {n} | {dll.mean():+.3f} ({se(dll):.3f}) | {dc.mean():+.4f} ({se(dc):.4f}) | {sh} |")
            verdict[(o, lab)] = (dc.mean(), se(dc), dll.mean(), se(dll), n)
    return md, verdict


def main(argv=None) -> int:
    r = evaluate()
    md, v = summary(r["rows"])
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
