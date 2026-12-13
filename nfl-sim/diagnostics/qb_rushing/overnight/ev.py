"""Overnight evaluation (aggregates only).
  python ev.py decide <root> <cand_job> <base_job> [<ref_job_for_R2b>]   -> rule checks (plan 2026-12-13)
  python ev.py passing <root> <cand_job> <base_job>                      -> passing rules
  python ev.py audit <root> <job> [<before_job>]                         -> realism table (2024-25)
  python ev.py close <root> <job>                                        -> 2026 closing lines, report only
"""
import glob
import sys

import numpy as np
import pandas as pd

Q = "C:/Users/kevin/AppData/Local/Temp/claude/s/129638788627/scratchpad/qbr"
WF = "C:/Users/kevin/nflsim-site-atd/nfl-sim/data/processed/prop_wf_props_noexits.parquet"
SNAP = "C:/Users/kevin/nflsim/nfl-sim/data/processed/prop_snapshots.parquet"
_cache = {}


def load(root, job):
    if (root, job) in _cache:
        return _cache[(root, job)]
    rows = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{root}/{job}/rows_*.parquet"))], ignore_index=True)
    sims = {}
    for f in sorted(glob.glob(f"{root}/{job}/sims_*.npz")):
        z = np.load(f)
        sims.update({k: z[k] for k in z.files})
    _cache[(root, job)] = (rows, sims)
    return rows, sims


def se(x):
    x = np.asarray(x, float)
    return x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan


def qb_frame(root, job):
    rows, sims = load(root, job)
    act = pd.read_parquet(f"{Q}/actuals_x.parquet").rename(columns={"pid": "player_id"})
    d = rows[rows["slot"] == "QB1"].merge(act, on=["game_id", "player_id"], how="left", suffixes=("", "_a"))
    d = d[d["attempts"].fillna(0) >= 10].copy()
    d["type"] = pd.cut(d["prior_nonkneel"], [-1, 2.5, 4.5, 99], labels=["pocket", "middle", "mobile"])
    d["type"] = d["type"].cat.add_categories("no history").fillna("no history")
    d["set"] = np.select([d["season"] <= 2023, d["season"] <= 2025], ["2022-23", "2024-25"], "2026 wk 1-13")
    S = lambda r, c: sims[f"{r.game_id}|{r.team}|QB1|{c}"].astype(float)
    for c in ["pass_att", "completions", "pass_yards", "rush_att", "rush_yards", "scr_att", "scr_yds", "kn_att", "kn_yds"]:
        d[f"m_{c}"] = [S(r, c).mean() for r in d.itertuples()]
    d["m_des_yds"] = d["m_rush_yards"] - d["m_scr_yds"] - d["m_kn_yds"]
    d["a_des_yds"] = d["y_designed"] + d["y_sneak_or_short"]
    for c, a in [("pass_att", "attempts"), ("pass_yards", "passing_yards"), ("rush_yards", "rushing_yards")]:
        d[f"cov_{c}"] = [np.quantile(S(r, c), .1) <= getattr(r, a) <= np.quantile(S(r, c), .9) for r in d.itertuples()]
    return d


GAPS = {"scrambles": ("m_scr_att", "n_scramble"), "rushing yards": ("m_rush_yards", "rushing_yards"),
        "rush attempts": ("m_rush_att", "carries"), "designed-run yards": ("m_des_yds", "a_des_yds"),
        "pass attempts": ("m_pass_att", "attempts"), "completions": ("m_completions", "completions"),
        "passing yards": ("m_pass_yards", "passing_yards")}
TY = ["pocket", "middle", "mobile"]


def gap(d, st, ty, lab):
    z = d[(d["set"] == st) & ((d["type"] == ty) | (ty == "all"))]
    m, a = GAPS[lab]
    e = z[m] - z[a]
    return e.mean(), se(e), len(z)


def cov(d, st, ty, c):
    z = d[(d["set"] == st) & ((d["type"] == ty) | (ty == "all"))]
    return z[f"cov_{c}"].mean(), np.sqrt(0.16 / len(z))


def decide(root, cand, base, ref=None):
    c, b = qb_frame(root, cand), qb_frame(root, base)
    r = qb_frame(root, ref) if ref else None
    out, ok_all = [], True
    sets = sorted(set(c["set"]) - {"2026 wk 1-13"})
    out += [f"#### {cand} vs {base}" + (f" (and vs {ref})" if ref else ""), "",
            "| set | check | QB type | baseline gap (SE) | candidate gap | rule | pass |", "|---|---|---|---|---|---|---|"]
    ref_frame = r if ref else b
    for st in sets:
        checks = []
        for lab in ["scrambles", "rushing yards"]:
            for ty in ["pocket", "mobile"]:
                gb, sb, _ = gap(ref_frame, st, ty, lab); gc, _, _ = gap(c, st, ty, lab)
                checks.append((lab, ty, gb, sb, gc, "|c| <= 0.5|b|", abs(gc) <= 0.5 * abs(gb)))
            gb, sb, _ = gap(ref_frame, st, "middle", lab); gc, _, _ = gap(c, st, "middle", lab)
            checks.append((lab, "middle", gb, sb, gc, "|c| <= |b| + 1 SE", abs(gc) <= abs(gb) + sb))
        for lab in ["pass attempts", "completions", "passing yards"]:
            for ty in TY:
                gb, sb, _ = gap(ref_frame, st, ty, lab); gc, _, _ = gap(c, st, ty, lab)
                checks.append((lab, ty, gb, sb, gc, "|c| <= |b| + 1 SE", abs(gc) <= abs(gb) + sb))
        for cc, lab in [("pass_att", "coverage pass att"), ("pass_yards", "coverage pass yds")]:
            for ty in TY:
                vb, sb = cov(ref_frame, st, ty, cc); vc, _ = cov(c, st, ty, cc)
                checks.append((lab, ty, vb, sb, vc, "|c-.8| <= |b-.8| + 1 SE", abs(vc - .8) <= abs(vb - .8) + sb))
        if ref:   # R2b extra rules vs R1b
            gb, sb, _ = gap(r, st, "pocket", "designed-run yards"); gc, _, _ = gap(c, st, "pocket", "designed-run yards")
            checks.append(("designed-run yards", "pocket", gb, sb, gc, "|c| <= 0.5|R1b|", abs(gc) <= 0.5 * abs(gb)))
            gb, sb, _ = gap(r, st, "mobile", "rushing yards"); gc, _, _ = gap(c, st, "mobile", "rushing yards")
            checks.append(("rushing yards", "mobile", gb, sb, gc, "|c| <= |R1b| + 1 SE", abs(gc) <= abs(gb) + sb))
        for lab, ty, gb, sb, gc, rule, ok in checks:
            ok_all &= bool(ok)
            out.append(f"| {st} | {lab} | {ty} | {gb:+.2f} ({sb:.2f}) | {gc:+.2f} | {rule} | {'yes' if ok else '**no**'} |")
    out += ["", f"**Verdict {cand}: {'PASS' if ok_all else 'FAIL'}** "
            f"(failed checks: {sum(1 for l in out if l.endswith('**no** |'))})", ""]
    return out, ok_all, c


def passing(root, cand, base):
    c, b = qb_frame(root, cand), qb_frame(root, base)
    out, ok_all = [f"#### {cand} vs {base}", "",
                   "| set | check | QB type | baseline | candidate | rule | pass |", "|---|---|---|---|---|---|---|"], True
    for st in sorted(set(c["set"]) - {"2026 wk 1-13"}):
        for cc, lab in [("pass_att", "coverage pass att"), ("pass_yards", "coverage pass yds")]:
            vb, _ = cov(b, st, "all", cc); vc, _ = cov(c, st, "all", cc)
            ok = abs(vc - .8) < abs(vb - .8); ok_all &= ok
            out.append(f"| {st} | {lab} | all | {vb:.3f} | {vc:.3f} | toward 0.80 | {'yes' if ok else '**no**'} |")
        for lab in ["pass attempts", "completions", "passing yards"]:
            for ty in TY:
                gb, sb, _ = gap(b, st, ty, lab); gc, _, _ = gap(c, st, ty, lab)
                ok = abs(gc) <= abs(gb) + sb; ok_all &= ok
                out.append(f"| {st} | {lab} | {ty} | {gb:+.2f} ({sb:.2f}) | {gc:+.2f} | |c| <= |b| + 1 SE | {'yes' if ok else '**no**'} |")
    out += ["", f"**Verdict {cand}: {'PASS' if ok_all else 'FAIL'}**", ""]
    return out, ok_all, c


MK = {"pass_attempts": ("QB1", "pass_att"), "completions": ("QB1", "completions"), "passing_yards": ("QB1", "pass_yards"),
      "passing_tds": ("QB1", "pass_td"), "rush_attempts": (None, "rush_att"), "rushing_yards": (None, "rush_yards"),
      "receptions": (None, "receptions"), "receiving_yards": (None, "rec_yards")}
STARTERS = ["QB1", "RB1", "WR1", "WR2", "TE1"]


def market_rows(root, job, seasons=(2024, 2025)):
    """Model P(over) at the walk-forward median and fixed lines (prop_wf), coverage, bias; starters, played."""
    rows, sims = load(root, job)
    wf = pd.read_parquet(WF)
    wf = wf[wf["season"].isin(seasons) & wf["played"] & wf["role"].isin(STARTERS) & wf["market"].isin(list(MK))]
    r = rows[rows["season"].isin(seasons)][["game_id", "team", "slot", "player_id"]]
    j = wf.merge(r, left_on=["game_id", "player_id", "role"], right_on=["game_id", "player_id", "slot"], how="inner")
    j = j[[MK[m][0] in (None, s) for m, s in zip(j["market"], j["slot"])]]
    key = j["game_id"] + "|" + j["team_y" if "team_y" in j else "team"] + "|" + j["slot"] + "|" + j["market"].map(lambda m: MK[m][1])
    keep = [k in sims for k in key]
    j, key = j[keep].copy(), key[keep]
    pv, lo, hi, mean = [], [], [], []
    for k, ln in zip(key, j["line"]):
        s = sims[k].astype(float)
        pv.append((s > ln).mean()); lo.append(np.quantile(s, .1)); hi.append(np.quantile(s, .9)); mean.append(s.mean())
    j["p"], j["q10"], j["q90"], j["m"] = pv, lo, hi, mean
    j["covered"] = (j["actual"] >= j["q10"]) & (j["actual"] <= j["q90"])
    return j


def audit(root, job, before=None):
    out = [f"#### Realism audit: {job}" + (f" (before: {before})" if before else "") + ", 2024-25, starters, independent Mode", "",
           "| market | slot(s) | n (lines) | calibration slope (SE) | worst bin (SE units) | p10-p90 coverage | worst group bias (SE) | passes 1 / 2 / 3 |",
           "|---|---|---:|---|---|---|---|---|"]
    J = {"after": market_rows(root, job)}
    if before:
        J["before"] = market_rows(root, before)
    qbt = pd.read_parquet(f"{Q}/actuals_x.parquet").rename(columns={"pid": "player_id"})[["game_id", "player_id", "prior_nonkneel"]]
    res = {}
    for lab, j in J.items():
        j = j.merge(qbt, on=["game_id", "player_id"], how="left")
        j["grp"] = np.where(j["slot"] == "QB1", pd.cut(j["prior_nonkneel"], [-1, 2.5, 4.5, 99], labels=TY).astype(str), j["slot"])
        for m, x in j.groupby("market"):
            A = np.c_[np.ones(len(x)), x["p"]]
            beta, *_ = np.linalg.lstsq(A, x["y"].to_numpy(float), rcond=None)
            s2 = ((x["y"] - A @ beta) ** 2).sum() / (len(x) - 2)
            sb = np.sqrt(s2 * np.linalg.inv(A.T @ A)[1, 1])
            worst = 0.0
            for lo_ in np.arange(0, 1, .1):
                z = x[(x["p"] >= lo_) & (x["p"] < lo_ + .1 + (lo_ > .85))]
                if len(z) >= 30:
                    worst = max(worst, abs(z["y"].mean() - z["p"].mean()) / max(se(z["y"]), 1e-9))
            # coverage and bias on one row per player-game (median line rows)
            u = x[x["line_type"] == "median"] if (x["line_type"] == "median").any() else x
            covv = u["covered"].mean()
            gb = []
            for g_, z in u.groupby("grp"):
                if len(z) >= 30 and g_ not in ("nan", "None"):
                    e = z["m"] - z["actual"]
                    gb.append((abs(e.mean()) / max(se(e), 1e-9), g_, e.mean()))
            wg = max(gb) if gb else (0, "-", 0)
            res[(lab, m)] = dict(slope=beta[1], sb=sb, worst=worst, cov=covv, wg=wg, n=len(x),
                                 slots=",".join(sorted(x["slot"].unique())))
    for m in sorted({k[1] for k in res}):
        a = res[("after", m)]
        b = res.get(("before", m))
        p1 = 0.8 <= a["slope"] <= 1.2 and a["worst"] <= 2
        p2 = 0.77 <= a["cov"] <= 0.83
        p3 = a["wg"][0] <= 1 or (b is not None and abs(a["wg"][2]) <= 0.5 * abs(b["wg"][2]))
        f = lambda r: (f"{r['slope']:.2f} ({r['sb']:.2f})", f"{r['worst']:.1f}", f"{r['cov']:.2f}",
                       f"{r['wg'][1]} {r['wg'][2]:+.2f} ({r['wg'][0]:.1f} SE)")
        fa = f(a)
        if b is not None and before != job:
            fb = f(b)
            fa = tuple(f"{y} → {x}" for x, y in zip(fa, fb))
        out.append(f"| {m} | {a['slots']} | {a['n']} | {fa[0]} | {fa[1]} | {fa[2]} | {fa[3]} | "
                   f"{'yes' if p1 else 'no'} / {'yes' if p2 else 'no'} / {'yes' if p3 else 'no'} |")
    return out, res


def close(root, job):
    """2026 closing lines (backfill weeks 1-7 closing + week-13 final, QB markets only for week 13): Brier, side hit rate."""
    rows, sims = load(root, job)
    snap = pd.read_parquet(SNAP)
    MM = {"rushing_yards": "rush_yards", "rush_attempts": "rush_att", "passing_yards": "pass_yards", "pass_attempts": "pass_att",
          "completions": "completions", "receptions": "receptions", "receiving_yards": "rec_yards"}
    snap = snap[(snap["pull_kind"] == "closing") & snap["market"].isin(list(MM))]
    snap = snap[pd.to_datetime(snap["snapshot_ts"], utc=True) < pd.to_datetime(snap["commence_time"], utc=True)]
    cl = []
    for (g, p, m), x in snap.dropna(subset=["player_id"]).groupby(["game_id", "player_id", "market"]):
        pt = x["point"].mode()
        if pt.empty:
            continue
        pt = float(pt.iloc[0])
        o = x[(x["point"] == pt) & (x["side"].str.lower() == "over") & x["fair_prob"].notna()]
        if len(o):
            cl.append((g, p, MM[m], pt, float(o["fair_prob"].median())))
    cl = pd.DataFrame(cl, columns=["game_id", "player_id", "stat", "line", "mkt"])
    w13 = pd.read_csv(f"{Q}/qb_closes.csv")
    w13 = w13[(w13["pull"] == "final") & w13["vig_removed"]]
    w13 = w13.assign(stat=w13["stat"].map({"rush_yds": "rush_yards", "rush_att": "rush_att", "pass_yds": "pass_yards",
                                           "pass_att": "pass_att", "pass_cmp": "completions"}))
    cl = pd.concat([cl, w13.rename(columns={"mkt_p_over": "mkt"})[["game_id", "player_id", "stat", "line", "mkt"]]])
    r = rows[(rows["season"] == 2026) & rows["slot"].isin(STARTERS)]
    j = r.merge(cl, on=["game_id", "player_id"], how="inner")
    j = j[j["line"] % 1 != 0]
    key = j["game_id"] + "|" + j["team"] + "|" + j["slot"] + "|" + j["stat"]
    ok = [k in sims for k in key]
    j, key = j[ok].copy(), key[ok]
    j["p"] = [(sims[k].astype(float) > ln).mean() for k, ln in zip(key, j["line"])]
    act = pd.read_parquet(f"{Q}/actuals_all.parquet").rename(columns={"pid": "player_id"})
    qa = pd.read_parquet(f"{Q}/actuals_x.parquet").rename(columns={"pid": "player_id"})[["game_id", "player_id", "attempts", "completions", "passing_yards"]]
    j = j.merge(act[["game_id", "player_id", "carries", "rushing_yards", "receptions", "receiving_yards"]], on=["game_id", "player_id"], how="left")
    j = j.merge(qa, on=["game_id", "player_id"], how="left")
    A = {"rush_yards": "rushing_yards", "rush_att": "carries", "pass_yards": "passing_yards", "pass_att": "attempts",
         "completions": "completions", "receptions": "receptions", "rec_yards": "receiving_yards"}
    j["actual"] = [getattr(rw, A[s]) for rw, s in zip(j.itertuples(), j["stat"])]
    j = j.dropna(subset=["actual"])
    j["y"] = (j["actual"] > j["line"]).astype(float)
    out = [f"#### 2026 closing lines (report only): {job}", "",
           "| market | slot(s) | n | Brier model / market | model's side hit rate (SE) vs break-even |", "|---|---|---:|---|---|"]
    for s, x in j.groupby("stat"):
        side = x["p"] > x["mkt"]
        hit = np.where(side, x["y"], 1 - x["y"])
        be = np.where(side, x["mkt"], 1 - x["mkt"])
        out.append(f"| {s} | {','.join(sorted(x['slot'].unique()))} | {len(x)} | {np.mean((x.p - x.y) ** 2):.3f} / {np.mean((x.mkt - x.y) ** 2):.3f} | "
                   f"{hit.mean():.3f} ({se(hit):.3f}) vs {be.mean():.3f} |")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "decide":
        o, ok, _ = decide(*sys.argv[2:])
    elif cmd == "passing":
        o, ok, _ = passing(*sys.argv[2:])
    elif cmd == "audit":
        o, _ = audit(*sys.argv[2:])
    else:
        o = close(*sys.argv[2:])
    print("\n".join(o))
