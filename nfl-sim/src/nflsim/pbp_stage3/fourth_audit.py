"""4th-down decision audit (user 2026-12-05).  python -m nflsim.pbp_stage3.fourth_audit [variant]
Sim: remeasure logged variant (default plain_av_dir_pm_gs4_cu12_rz = adopted v2.2 so far), tallies f4:<cell>_<call>
from remeasure.rz_counts; real: pbp, same games (2019-24 only; nothing from 2025-26). Cell = field zone (inside 20 /
21-40 / 41-60 / own half) x distance to go (<= 2 / 3+) x offense score (down 9+ / down 1-8 / tied / up 1-8 / up 9+)
x time (H1 / Q3 / Q4 before 5:00 / last 5:00 and OT). Per cell: go / FG / punt shares sim vs real, gap in SE units
(binomial, real n; sim n = tallies x sims). Flag = real n >= MIN_N and |gap| > 2 SE on go share or (zones 20 / 40) FG
share. Shrunk gap (log-odds) = n / (n + K) x own gap + K / (n + K) x mean gap of neighbours (same zone and distance,
adjacent score or time). Writes diagnostics/pbp_stage3_fourth_audit.md.
"""
from __future__ import annotations

import sys

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D

from . import catchup_diag as C
from . import longplay_fit as LF

MD = D.ROOT / "diagnostics" / "pbp_stage3_fourth_audit.md"
VAR = "plain_av_dir_pm_gs4_cu12_rz"
SIMS = 50
MIN_N, K = 40, 40.0
Z = ("z20", "z40", "z60", "zown")
T = ("s", "l")
B = ("t9", "t1", "e", "l1", "l9")
P = ("h1", "q3", "q4a", "q4b")
LAB = {"z20": "inside 20", "z40": "21-40", "z60": "41-60", "zown": "own half", "s": "<=2", "l": "3+",
       "t9": "down 9+", "t1": "down 1-8", "e": "tied", "l1": "up 1-8", "l9": "up 9+",
       "h1": "H1", "q3": "Q3", "q4a": "Q4 >5:00", "q4b": "last 5:00"}


def lo(p):
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return np.log(p / (1 - p))


def tables(var=VAR):
    tg, s = LF.sim_tallies(var)
    tg = tg.filter(pl.col("season") <= 2024)
    r = C.real(tg["game_id"].unique().to_list())
    T_ = tg.select("game_id", "team")
    S_, R_ = LF.per_game(s, T_, "mean"), LF.per_game(r, T_, "real")
    ng = T_.height
    cells = {}
    for z in Z:
        for t in T:
            for b in B:
                for ph in P:
                    k = f"f4:{z}_{t}_{b}_{ph}"
                    sv = np.array([S_.get(f"{k}_{c}", 0.0) for c in ("go", "fg", "punt")]) * ng * SIMS
                    rv = np.array([R_.get(f"{k}_{c}", 0.0) for c in ("go", "fg", "punt")]) * ng
                    cells[(z, t, b, ph)] = (sv, rv)
    return cells, S_, R_, ng


def audit(cells):
    out = {}
    for key, (sv, rv) in cells.items():
        ns, nr = sv.sum(), rv.sum()
        if nr < 1 or ns < 1:
            continue
        res = {"nr": nr, "ns": ns / SIMS}
        for j, c in ((0, "go"), (1, "fg")):
            ps, pr = sv[j] / ns, rv[j] / nr
            p_ = (ps + pr) / 2
            se = np.sqrt(max(p_ * (1 - p_), 1e-4) * (1 / nr + 1 / ns))
            res[c] = (ps, pr, (ps - pr) / se, lo(pr) - lo(ps))
        res["punt"] = (sv[2] / ns, rv[2] / nr)
        out[key] = res
    # shrink log-odds gaps toward neighbours
    for key, res in out.items():
        z, t, b, ph = key
        bi, pi = B.index(b), P.index(ph)
        nb = [(z, t, B[bi + d], ph) for d in (-1, 1) if 0 <= bi + d < len(B)] + \
             [(z, t, b, P[pi + d]) for d in (-1, 1) if 0 <= pi + d < len(P)]
        for c in ("go", "fg"):
            g = [out[n][c][3] for n in nb if n in out and out[n]["nr"] >= MIN_N / 2]
            m = float(np.mean(g)) if g else 0.0
            w = res["nr"] / (res["nr"] + K)
            res[c + "_shr"] = w * res[c][3] + (1 - w) * m
        res["flag_go"] = res["nr"] >= MIN_N and abs(res["go"][2]) > 2
        res["flag_fg"] = res["nr"] >= MIN_N and z in ("z20", "z40") and abs(res["fg"][2]) > 2
    return out


CAP, PSEUDO = 1.5, 0.5


def patch(cells, out):
    """Shift table for the flagged cells: log-odds gap real - sim with PSEUDO added to each call's count (both sides),
    shrunk toward neighbours like audit(), capped at +-CAP. Returns (go, fg) arrays (160) and per-cell notes."""
    gap = {}
    for key, (sv, rv) in cells.items():
        ps, pr = (sv + PSEUDO) / (sv.sum() + 3 * PSEUDO), (rv + PSEUDO) / (rv.sum() + 3 * PSEUDO)
        gap[key] = (lo(pr[0]) - lo(ps[0]), lo(pr[1]) - lo(ps[1]), rv.sum())
    go, fg, notes = np.zeros(160), np.zeros(160), []
    for idx, key in enumerate((z, t, b, ph) for z in Z for t in T for b in B for ph in P):
        r = out.get(key)
        if r is None or not (r["flag_go"] or r["flag_fg"]):
            continue
        z, t, b, ph = key
        bi, pi = B.index(b), P.index(ph)
        nb = [(z, t, B[bi + d], ph) for d in (-1, 1) if 0 <= bi + d < len(B)] + \
             [(z, t, b, P[pi + d]) for d in (-1, 1) if 0 <= pi + d < len(P)]
        w = gap[key][2] / (gap[key][2] + K)
        sh = []
        for j, (flag, arr) in enumerate(((r["flag_go"], go), (r["flag_fg"], fg))):
            if not flag:
                sh.append(None)
                continue
            g_ = [gap[n][j] for n in nb if n in gap and gap[n][2] >= MIN_N / 2]
            v = w * gap[key][j] + (1 - w) * (float(np.mean(g_)) if g_ else 0.0)
            arr[idx] = float(np.clip(v, -CAP, CAP))
            sh.append((v, abs(v) > CAP))
        notes.append((key, sh))
    return go, fg, notes


def write_patch(go, fg, var):
    p = D.ROOT / "config" / "pbp_stage3.toml"
    s = p.read_text()
    if "[fourth_down_patch]" in s:
        s = s[:s.index("[fourth_down_patch]")].rstrip() + "\n"
    f = lambda a: "[" + ", ".join(f"{x:.3f}" for x in a) + "]"
    s += ("\n[fourth_down_patch]\n"
          "# v2.2 (user 2026-12-05): go / FG logit shifts by 4th-down cell, engine3 (usage['f4p'], read via remeasure.F4P).\n"
          "# Cell index ((zone x 2 + to go) x 5 + score) x 4 + time: zone inside 20 / 21-40 / 41-60 / own half; to go <= 2 / 3+;\n"
          "# score down 9+ / down 1-8 / tied / up 1-8 / up 9+; time H1 / Q3 / Q4 before 5:00 / last 5:00 and OT.\n"
          f"# Fit 2026-12-05 on 2019-24 only (pbp_stage3/fourth_audit.py; sim {var} = shared factor + catch-up CU[12],\n"
          f"# so these are residual shifts on top of [catch_up] go_t9): only cells with real n >= {MIN_N} and a gap > 2 SE;\n"
          f"# log-odds gap with {PSEUDO} pseudo-counts per call, shrunk toward neighbouring cells (weight n / (n + {K:.0f})),\n"
          f"# capped at +-{CAP}. Temporary: the 4th-down model needs a score x time x distance interaction (backlog).\n"
          'fit_date = "2026-12-05"\n'
          f"go = {f(go)}\nfg = {f(fg)}\n")
    p.write_text(s)


def main(argv=None) -> int:
    args = [a for a in (argv or sys.argv[1:]) if not a.startswith("--")]
    var = (args or [VAR])[0]
    cells, S_, R_, ng = tables(var)
    out = audit(cells)
    tot = lambda D_, c: sum(v for k, v in D_.items() if k.startswith("f4:") and k.endswith("_" + c))
    md = ["# 4th-down decision audit (2026-12-05)", "", f"Sim {var} (50 sims, play logs); real pbp, same games, 2019-24 only. "
          f"Definitions in src/nflsim/pbp_stage3/fourth_audit.py. Flag: real n >= {MIN_N} and gap > 2 SE.", "",
          "## Totals per team-game", "", "| call | sim | real |", "|---|---:|---:|"]
    for c in ("go", "fg", "punt"):
        md.append(f"| {c} | {tot(S_, c):.3f} | {tot(R_, c):.3f} |")
    md.append(f"| all 4th downs | {sum(tot(S_, c) for c in ('go', 'fg', 'punt')):.3f} | {sum(tot(R_, c) for c in ('go', 'fg', 'punt')):.3f} |")
    nflag = sum(r["flag_go"] or r["flag_fg"] for r in out.values())
    elig = sum(r["nr"] >= MIN_N for r in out.values())
    md += ["", f"Cells with real n >= {MIN_N}: {elig} of {len(out)}; flagged: {nflag} "
           f"(go {sum(r['flag_go'] for r in out.values())}, FG {sum(r['flag_fg'] for r in out.values())}).", "",
           "## Flagged cells", "",
           "| zone | to go | score | time | real n | sim n | go sim | real | z | FG sim | real | z | punt sim | real | go shift (shrunk logit) | FG shift |",
           "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, r in sorted(out.items(), key=lambda kv: -max(abs(kv[1]["go"][2]), abs(kv[1]["fg"][2]))):
        if not (r["flag_go"] or r["flag_fg"]):
            continue
        md.append(f"| {' | '.join(LAB[x] for x in key)} | {r['nr']:.0f} | {r['ns']:.0f} | {r['go'][0]:.3f} | {r['go'][1]:.3f} | {r['go'][2]:+.1f} | "
                  f"{r['fg'][0]:.3f} | {r['fg'][1]:.3f} | {r['fg'][2]:+.1f} | {r['punt'][0]:.3f} | {r['punt'][1]:.3f} | "
                  f"{r['go_shr'] if r['flag_go'] else 0:+.2f} | {r['fg_shr'] if r['flag_fg'] else 0:+.2f} |")
    md += ["", "## All cells with real n >= MIN_N", "",
           "| zone | to go | score | time | real n | go sim | real | z | FG sim | real | z |", "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for key, r in out.items():
        if r["nr"] >= MIN_N:
            md.append(f"| {' | '.join(LAB[x] for x in key)} | {r['nr']:.0f} | {r['go'][0]:.3f} | {r['go'][1]:.3f} | {r['go'][2]:+.1f} | "
                      f"{r['fg'][0]:.3f} | {r['fg'][1]:.3f} | {r['fg'][2]:+.1f} |")
    if "--patch" in (argv or sys.argv[1:]):
        go, fg, notes = patch(cells, out)
        write_patch(go, fg, var)
        ncap = sum(1 for _, sh in notes for x in sh if x is not None and x[1])
        nsh = sum(1 for _, sh in notes for x in sh if x is not None)
        md += ["", f"## Patch table written to config [fourth_down_patch]: {len(notes)} cells, {nsh} shifts "
               f"({sum(1 for _, sh in notes if sh[0] is not None)} go, {sum(1 for _, sh in notes if sh[1] is not None)} FG), "
               f"{ncap} at the +-{CAP} cap", "", "| zone | to go | score | time | go shift | FG shift |", "|---|---|---|---|---:|---:|"]
        for key, sh in notes:
            fmt = lambda x: "" if x is None else (f"{float(np.clip(x[0], -CAP, CAP)):+.2f}" + (" (cap)" if x[1] else ""))
            md.append(f"| {' | '.join(LAB[x] for x in key)} | {fmt(sh[0])} | {fmt(sh[1])} |")
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md[:40]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
