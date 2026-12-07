"""Stage 3 next item 2: per-game share variation (docs/stage3_next_plan.md, approved 2026-12-05).

    python -m nflsim.pbp_stage3.share_noise            # fit 2019-22, check 2023-24, print
    python -m nflsim.pbp_stage3.share_noise --write    # also write [share_noise] to config/pbp_stage3.toml

Per sim, at kickoff, each slot player's touch share is scaled by a multiplier m = X / s with X ~ Gamma(a s, 1/a)
(s = his walk-forward share of the team's touches of that kind, a = the concentration of his kind x slot class):
mean 1, and the normalized shares are about Dirichlet(a x shares) (exactly so when all a are equal). The same m
scales him in all four situation buckets. Classes: carries RB1, RB2, RB3+FB; targets RB1, RB2, RB3+FB, WR1, WR2,
WR3, WR4+, TE1, TE2+. QBs keep their shares. Means are unchanged up to the renormalization. (The plan had one a per
kind x position group; by class the 2019-22 fits differ a lot, e.g. WR1 targets 94 vs WR4+ 25, so a group value
would give WR1 about twice the variance the data has: one a per class, 2026-12-05.)

Fit: composite beta-binomial likelihood (each player's touch count given the team's total N and his share s:
BetaBinomial(N, a s, a (1 - s)), the Dirichlet-multinomial's marginal), on 2019-22 team-games where RB1-2, WR1-3
and TE1 all played the whole game (availability is modelled separately: not counted twice). Shares = the plain
model's walk-forward shares with [usage_calibration_av]. 2023-24 checked against the plain binomial (a = inf).
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib

import numpy as np
import polars as pl
from scipy.optimize import minimize_scalar
from scipy.special import gammaln

from nflsim.pbp_engine.engine import SLOTS

from .backtest import S3_CFG

from . import walkforward as _WF
FIT, CHECK = _WF.fit((2019, 2020, 2021, 2022)), _WF.check((2023, 2024))
# kind -> group -> usage classes (usage.CLS indices: QB1 0, QB2 1, RB1 2, RB2 3, RB3+FB 4, WR1 5, WR2 6, WR3 7,
# WR4+ 8, TE1 9, TE2+ 10)
CLS_IDX = {"RB1": 2, "RB2": 3, "RB3+FB": 4, "WR1": 5, "WR2": 6, "WR3": 7, "WR4+": 8, "TE1": 9, "TE2+": 10}
CLASSES = {0: {c: (CLS_IDX[c],) for c in ("RB1", "RB2", "RB3+FB")}, 1: {c: (i,) for c, i in CLS_IDX.items()}}
SLOT_GROUP = {"RB1": ["RB1"], "RB2": ["RB2"], "RB3+FB": ["RB3", "FB"], "WR1": ["WR1"], "WR2": ["WR2"], "WR3": ["WR3"],
              "WR4+": ["WR4", "WR5"], "TE1": ["TE1"], "TE2+": ["TE2", "TE3"]}
KEYS = [(k, c) for k in (0, 1) for c in CLASSES[k]]
KNAME = {0: "carry", 1: "target"}


LIVE_FIT = (2019, 2020, 2021, 2022, 2023, 2024)   # live refit (forward v2.1), user 2026-12-05


def rows(cal_section: str = "usage_calibration_av") -> pl.DataFrame:
    """Per candidate row (2019-24): season, kind, class, share s, his touches y, team touches N, full availability."""
    from . import availability as AV
    from . import usage as U
    data = U.Data(U.cutoffs(), log=lambda *a: None)
    games = data.t.filter(pl.col("season").is_between(2019, _WF.last()))["game_id"].unique().to_list()
    prep = U.Prep(data, games)
    st = U.settings("plain")
    F, other = U.calibration(cal_section)
    ex = AV.unavailable(range(2019, _WF.last() + 1))
    full = ~np.isin(U._tg_keys(prep), [f"{g}|{t}" for g, t in ex])
    tot = data.t.filter(pl.col("game_id").is_in(games)).group_by("game_id", "team", "kind").len("n")
    T = {(g, t, k): n for g, t, k, n in tot.iter_rows()}
    keys = U._tg_keys(prep)
    cls = prep.ev["cls"].to_numpy()
    out = []
    for kind, name in enumerate(U.KINDS):
        prior, h, c, K1, K2 = st[name]
        S = U._shares(prep, h, c, K1, K2, False, prior)[:, kind, :]
        o = np.array([other[int(x)][kind] for x in prep.tg_season])
        s = U.normalize(prep, S, kind, F[:, kind], o)[:, 0]
        y = prep.Y[:, kind, :].sum(1)
        N = np.array([T.get((*keys[gi].split("|"), kind), 0) for gi in prep.grp], float)
        out.append(pl.DataFrame({"season": prep.tg_season[prep.grp], "kind": np.full(len(s), kind), "cls": cls, "s": s,
                                 "y": y, "N": N, "full": full[prep.grp]}))
    return pl.concat(out)


def _ll(a: float, s, y, N) -> np.ndarray:
    """Beta-binomial log-likelihood per row (without the binomial coefficient)."""
    al, be = a * s, a * (1 - s)
    return gammaln(y + al) + gammaln(N - y + be) - gammaln(N + a) - gammaln(al) - gammaln(be) + gammaln(a)


def _ll_binom(s, y, N) -> np.ndarray:
    return y * np.log(np.maximum(s, 1e-12)) + (N - y) * np.log(np.maximum(1 - s, 1e-12))


def _sel(x: pl.DataFrame, kind: int, grp: str, seasons) -> tuple:
    d = x.filter((pl.col("kind") == kind) & pl.col("cls").is_in(list(CLASSES[kind][grp])) & pl.col("full")
                 & pl.col("season").is_in(list(seasons)) & (pl.col("s") > 0) & (pl.col("s") < 1) & (pl.col("N") > 0)
                 & (pl.col("y") <= pl.col("N")))
    return d["s"].to_numpy(), d["y"].to_numpy(), d["N"].to_numpy(), d.height


def fit(x: pl.DataFrame, seasons=FIT) -> dict:
    _WF.record("share_noise", x.filter(pl.col("full") & pl.col("season").is_in(list(seasons)))["season"].to_numpy())   # coverage
    res = {}
    for kind, grp in KEYS:
        s, y, N, n = _sel(x, kind, grp, seasons)
        r = minimize_scalar(lambda la: -_ll(np.exp(la), s, y, N).sum(), bounds=(np.log(1.0), np.log(1e5)), method="bounded")
        a = float(np.exp(r.x))
        # SE of log a from the curvature
        h = 1e-3
        f = lambda la: -_ll(np.exp(la), s, y, N).sum()
        d2 = (f(r.x + h) - 2 * f(r.x) + f(r.x - h)) / h ** 2
        se = float(1 / np.sqrt(d2)) if d2 > 0 else np.nan
        sc, yc, Nc, nc = _sel(x, kind, grp, CHECK)
        ngf = n
        res[(kind, grp)] = {"a": a, "se_log_a": se, "n_fit": n, "n_check": nc,
                            "dll_fit": float((_ll(a, s, y, N) - _ll_binom(s, y, N)).sum()),
                            "dll_check": float((_ll(a, sc, yc, Nc) - _ll_binom(sc, yc, Nc)).sum()),
                            "dll_check_per_row": float((_ll(a, sc, yc, Nc) - _ll_binom(sc, yc, Nc)).mean()),
                            "a_check": float(np.exp(minimize_scalar(lambda la: -_ll(np.exp(la), sc, yc, Nc).sum(),
                                                                    bounds=(0.0, np.log(1e5)), method="bounded").x))}
        _ = ngf
    return res


def config(section: str = "share_noise") -> dict | None:
    return tomllib.loads(S3_CFG.read_text()).get(section)


def concentration(section: str = "share_noise") -> dict:
    """{(kind, group): a} from the config ([share_noise_live] for forward v2.1)."""
    q = config(section)
    return {(k, g): float(q[KNAME[k]][g]) for k, g in KEYS}


N_AUX = 4000


def _mult(s_all: np.ndarray, kind: int, n: int, rng: np.random.Generator, conc: dict) -> np.ndarray:
    m = np.ones((n, len(SLOTS)))
    for (k, g), a in conc.items():
        if k != kind:
            continue
        for sn in SLOT_GROUP[g]:
            j = SLOTS.index(sn)
            if s_all[j] > 0:
                m[:, j] = rng.gamma(a * s_all[j], 1.0 / (a * s_all[j]), size=n)
    return m


def draw(car: np.ndarray, tgt: np.ndarray, n: int, rng: np.random.Generator, conc: dict) -> tuple[np.ndarray, np.ndarray]:
    """(n, 4, 14) per-sim carry and target shares for one team: each slot player's shares x c m, m = X / s,
    X ~ Gamma(a s, 1 / a), s = his overall share (normal-situation bucket). c (per slot) keeps the mean normalized
    share at s (renormalizing with unequal a moves means by up to ~5%), from N_AUX auxiliary draws. Slots with
    no share keep 0; QBs and untracked shares are not scaled."""
    out = []
    for kind, U_ in ((0, car), (1, tgt)):
        s_all = U_[0]
        tot = s_all.sum()
        ma = _mult(s_all, kind, N_AUX, rng, conc)
        c = np.ones(len(SLOTS))
        for _ in range(4):
            w = s_all * c * ma
            e = (w / w.sum(1, keepdims=True)).mean(0) * tot
            c *= np.where((s_all > 0) & (e > 0), s_all / np.maximum(e, 1e-12), 1.0)
        m = _mult(s_all, kind, n, rng, conc) * c
        out.append(U_[None, :, :] * m[:, None, :])
    return out[0], out[1]


def write(res: dict, live: bool = False) -> None:
    from .availability import _section
    sec, ss = ("share_noise_live", LIVE_FIT) if live else ("share_noise", FIT)
    lines = ["", f"[{sec}]",
             "# Per-game share variation (stage3/share_noise.py): per sim each slot player's carry / target share x m,",
             "# m = X / s, X ~ Gamma(a s, 1 / a) (about Dirichlet(a x shares)); a per kind x slot class fit by composite",
             f"# beta-binomial likelihood on {ss[0]}-{str(ss[-1])[2:]} team-games with full availability (RB1-2, WR1-3, TE1 played",
             f"# throughout), shares = plain walk-forward with [usage_calibration_av{'_live' if live else ''}]"
             + ("; live refit for forward v2.1." if live else "; 2023-24 checked."),
             f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(ss)}"]
    for kind in (0, 1):
        items = [(g, r) for (k, g), r in res.items() if k == kind]
        lines.append(f"{KNAME[kind]} = {{ " + ", ".join(f'"{g}" = {r["a"]:.1f}' for g, r in items) + " }")
        lines.append(f"# {KNAME[kind]}: " + "; ".join(f"{g} SE(log a) {r['se_log_a']:.3f}, 2023-24 own fit {r['a_check']:.1f}"
                                                     for g, r in items))
    S3_CFG.write_text(_section(S3_CFG.read_text(), sec, lines))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--live", action="store_true", help="fit on 2019-24 with [usage_calibration_av_live] -> [share_noise_live]")
    a = ap.parse_args(argv)
    x = rows("usage_calibration_av_live" if a.live else "usage_calibration_av")
    res = fit(x, LIVE_FIT if a.live else FIT)
    for (kind, grp), r in res.items():
        print(f"{KNAME[kind]} / {grp}: a = {r['a']:.1f} (SE of log a {r['se_log_a']:.3f}; rows {r['n_fit']}); "
              f"log-lik gain vs binomial fit seasons {r['dll_fit']:+.1f}, 2023-24 {r['dll_check']:+.1f} "
              f"({r['dll_check_per_row']:+.4f} per row, {r['n_check']} rows); 2023-24 own fit a = {r['a_check']:.1f}")
    if a.write:
        write(res, live=a.live)
        print(f"wrote [share_noise{'_live' if a.live else ''}] to {S3_CFG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# --------------------------------------------------------------------------- screen report
def report(runtime: str, variants=("plain", "plain_av", "plain_av_dir")) -> list[str]:
    from nflsim.pbp_engine import data as D
    from . import availability as A
    from . import remeasure as RM
    dfs = RM.load(list(variants))
    rng = np.random.default_rng(7)
    per = {"2019-22": FIT, "2023-24": CHECK}
    a0, a1, a2 = variants
    x = rows()
    res = fit(x)
    md = [f"# Stage 3 next item 2: per-game share variation (Dirichlet), screen re-measure ({dt.date.today().isoformat()})", "",
          f"{a0} = Stage 3 plain; {a1} = plain + availability (item 1, replacement); {a2} = {a1} + per-game share "
          f"variation. Control + QB-change team-games, 200 sims per game, common seeds (availability draws shared), cached "
          f"screen anchors. Runtime {runtime}.", "",
          "## Fit (2019-22, full-availability team-games; 2023-24 check)", "",
          "Concentration a per kind x slot class (share variance about s (1 - s) / (a + 1) beyond the multinomial). "
          "The plan had one a per position group; by class the fits differ a lot (WR1 targets 94 vs WR4+ 25), so one a "
          "per class. Log-likelihood gain = beta-binomial minus binomial (the current model), summed.", "",
          "| kind | class | a | SE(log a) | rows 2019-22 | log-lik gain 2019-22 | rows 2023-24 | log-lik gain 2023-24 (per row) | a refit on 2023-24 |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for (k, g), r in res.items():
        md.append(f"| {KNAME[k]} | {g} | {r['a']:.1f} | {r['se_log_a']:.3f} | {r['n_fit']} | {r['dll_fit']:+.1f} | {r['n_check']} | "
                  f"{r['dll_check']:+.1f} ({r['dll_check_per_row']:+.4f}) | {r['a_check']:.1f} |")
    md += ["", f"## Props and shares ({a0} -> {a1} -> {a2})", "",
           f"CRPS diff = mean per team-game of {a2} minus the other (negative = {a2} better), with its SE.", "",
           f"| stat | seasons | n | bias | VR | calib. slope | CRPS {a2} - {a0} (SE) | CRPS {a2} - {a1} (SE) |",
           "|---|---|---:|---|---|---|---|---|"]
    flags = []
    stats = A.R_STATS + ["RB2_targets", "RB1_rec_yds", "RB2_target_share", "WR2_target_share", "WR3_target_share",
                         "RB1_target_share"] + A.T_STATS
    for st in stats:
        for lab, ss in per.items():
            m = [RM._sc(A._both(dfs, v), st, ss, rng) for v in variants]
            if not all(m):
                continue
            c = [RM._crps_tg(A._both(dfs, v), st, ss) for v in variants]
            dd = []
            for k in (0, 1):
                j = c[k].join(c[2], on=["game_id", "team"], suffix="_x")
                d_ = (j["crps_x"] - j["crps"]).to_numpy()
                dd.append(f"{d_.mean():+.4f} ({d_.std(ddof=1) / np.sqrt(len(d_)):.4f})")
            md.append(f"| {st} | {lab} | {m[2]['n']} | " + " -> ".join(f"{q['bias']:+.3g}" for q in m) + " | "
                      + " -> ".join(f"{q['vr']:.2f}" for q in m) + " | " + " -> ".join(f"{q['slope']:.2f}" for q in m)
                      + f" | {dd[0]} | {dd[1]} |")
            if m[2]["slope"] < 0.85 and not st.startswith("team"):
                flags.append(f"{st} {lab} {m[2]['slope']:.2f}")
    md += ["", f"Calibration slopes below 0.85 ({a2}): " + (", ".join(flags) if flags else "none"), ""]
    md += ["## Normal games only (the slot player and RB1 played normally)", "",
           "| stat | seasons | n | VR " + " / ".join(variants) + " |", "|---|---|---:|---|"]
    for st in ["RB1_carry_share", "RB2_carry_share", "WR1_target_share", "WR2_target_share", "WR3_target_share",
               "TE1_target_share", "RB1_rush_att", "WR1_targets", "TE1_targets"]:
        sl = st.split("_")[0]
        for lab, ss in per.items():
            vr = []
            for v in variants:
                d = A._both(dfs, v)
                ok = d.filter((pl.col("stat") == f"{sl}_{'rush_att' if sl.startswith('RB') else 'targets'}")
                              & (pl.col("played") == "normal")).select("game_id", "team")
                ok = ok.join(d.filter((pl.col("stat") == "RB1_rush_att") & (pl.col("played") == "normal")).select("game_id", "team"),
                             on=["game_id", "team"])
                dd_ = d.filter(pl.col("stat") == st).join(ok, on=["game_id", "team"])
                q = RM._sc(dd_, st, ss, rng)
                vr.append(q)
            if all(vr):
                md.append(f"| {st} | {lab} | {vr[0]['n']} | " + " / ".join(f"{q['vr']:.2f}" for q in vr) + " |")
    md += ["", "## Anytime TD (predicted vs actual by bin; * = beyond 1 SE)", ""]
    for sl in ("RB1", "RB2", "WR1", "TE1"):
        for lab, ss in per.items():
            for v in (a1, a2):
                _, p, y = RM.td_table(A._both(dfs, v), f"{sl}_anytd", ss)
                bs = float(np.mean((p - y) ** 2))
                bins = []
                for lo, hi in zip(RM.TD_BINS[:-1], RM.TD_BINS[1:]):
                    m_ = (p >= lo) & (p < hi)
                    if m_.sum() >= 10:
                        se = np.sqrt((p[m_] * (1 - p[m_])).sum()) / m_.sum()
                        z = (y[m_].mean() - p[m_].mean()) / se
                        bins.append(f"{lo:.1f}: {p[m_].mean():.2f}/{y[m_].mean():.2f}{'*' if abs(z) > 1 else ''}")
                md.append(f"{'- ' if v == a1 else '  - '}{sl} {lab} {v}: Brier {bs:.4f}, mean {p.mean():.3f} vs {y.mean():.3f}; "
                          + ", ".join(bins))
    REPORT = D.ROOT / "diagnostics" / "pbp_stage3_share_noise_screen.md"
    REPORT.write_text(chr(10).join(md) + chr(10))
    print(f"wrote {REPORT}")
    return md
