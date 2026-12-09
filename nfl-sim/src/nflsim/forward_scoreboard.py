"""Forward scoreboard (report only, user 2026-12-09): the live forward predictions (v1, v2, v2.1, v2.2) graded
against the server's own odds pulls. Results only, no betting columns or recommendations; nothing here is used to
accept or reject a model change (props rule v2.4 is locked).

    python -m nflsim.forward_scoreboard --results <nflsim-forward-results clone> --data <data root> --weeks 13 14

Inputs (read only):
- predictions: <results>/2026/weekNN_{props,prop_pctl}.csv (v1, Tuesday) and <results>/2026/<v>/weekNN_props.csv
  (v2.x Tuesday) / weekNN_sat_props.csv (v2.x Saturday mode); prediction time = the results-repo commit time of the
  file (the files carry only a date);
- odds: <data>/forward_odds/2026/market_props.parquet (kevin's collection: early, close, final pulls);
- results: <data>/raw/player_stats/2026.parquet; kickoffs <data>/raw/schedules/2026.parquet (ET -> UTC, +5 h in Dec).

Grading reuses nflsim.forward_grade (consensus = most common line across books, median no-vig P(over); the sim's
P(over) from the percentile file). Anytime TD: v2.x use the calibrated mean (mean_cal), as their own grader does;
the market side is Yes-only, so its probability keeps the vig.

Tables:
1. Closing-line value (main table). Only runs made BEFORE the early pull (checked per run). Model side at the early
   line = over if sim P(over) > market no-vig P(over). Toward = the close (or final) moved toward that side: the line
   moved in the model's direction, or, at the same line, the no-vig probability did. Unmoved props are left out of
   the share. Probability move = close minus early no-vig P(model side), same-line props only (a moved line has no
   model-free probability translation). SEs: binomial for the share, per-row SD / sqrt(n) for the move.
2. Log loss vs the market and side picking (as diagnostics/pbp_props_scoreboard_w01-07.md), at close and final.
Games that kicked off before the run's prediction time are left out.
"""
from __future__ import annotations

import argparse
import subprocess
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from . import forward_grade as FG
from . import odds_feed as OF

SEASON = 2026
VERSIONS = ("v1", "v2", "v2.1", "v2.2")
EPS = 1e-4
MARKETS = {"rec_yds": "receiving yards", "rec": "receptions", "rush_yds": "rushing yards", "rush_att": "rush attempts",
           "pass_yds": "passing yards", "pass_att": "pass attempts", "pass_cmp": "completions", "pass_td": "passing TDs",
           "pass_int": "interceptions", "anytime_td": "anytime TD (market keeps vig)"}


def commit_time(results: Path, rel: str) -> pd.Timestamp | None:
    out = subprocess.run(["git", "-C", str(results), "log", "--diff-filter=A", "--format=%cI", "--", rel],
                         capture_output=True, text=True).stdout.split()
    return pd.Timestamp(out[-1]).tz_convert("UTC") if out else None


def kickoffs(data: Path) -> pd.Series:
    s = pd.read_parquet(data / "raw" / "schedules" / f"{SEASON}.parquet")
    ko = pd.to_datetime(s["gameday"] + " " + s["gametime"]).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    return pd.Series(ko.array, index=s["game_id"].to_numpy())


def runs(results: Path, week: int) -> list[dict]:
    out = []
    for v in VERSIONS:
        base = f"{SEASON}" if v == "v1" else f"{SEASON}/{v}"
        for mode, stem in (("tuesday", f"week{week:02d}"), ("saturday", f"week{week:02d}_sat")):
            rel = f"{base}/{stem}_props.csv"
            if (results / rel).exists():
                out.append({"version": v, "mode": mode, "props": results / rel,
                            "pctl": results / f"{base}/{stem}_prop_pctl.csv", "made": commit_time(results, rel)})
    return out


class _Mapper:
    def __init__(self, data: Path):
        self.m = OF.PlayerMapper(roles=pd.read_parquet(data / "processed" / "roles.parquet"),
                                 rosters=pd.read_parquet(data / "raw" / "rosters" / f"{SEASON}.parquet"))

    def __call__(self):
        return self.m


def grade_run(run: dict, week: int, data: Path, ko: pd.Series) -> tuple[pd.DataFrame, list[str]]:
    sim = pd.read_csv(run["props"])
    late = sorted(g for g in sim["game_id"].unique() if ko.get(g) is not None and ko[g] <= run["made"])
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        s = sim[~sim["game_id"].isin(late)].copy()
        if "mean_cal" in s:          # v2.x: anytime TD priced with the calibrated probability
            td_rows = s["stat"] == "anytime_td"
            s.loc[td_rows, "mean"] = s.loc[td_rows, "mean_cal"]
        s.to_csv(t / f"week{week:02d}_props.csv", index=False)
        pd.read_csv(run["pctl"]).to_csv(t / f"week{week:02d}_prop_pctl.csv", index=False)
        p = FG.grade_props(SEASON, week, t, data)
    if len(p):
        p = p.assign(version=run["version"], mode=run["mode"], week=week)
    return p, late


def prekick_data(data: Path, ko: pd.Series, tmp: Path) -> tuple[Path, int]:
    """Drop prop rows pulled at or after their game's kickoff (in-game odds; user 2026-12-09). Returns the data
    folder to grade from (a filtered temp copy if any row was dropped, else the original) and the count dropped."""
    f = data / "forward_odds" / str(SEASON) / "market_props.parquet"
    m = pd.read_parquet(f)
    k = m["game_id"].map(ko)
    bad = k.notna() & (pd.to_datetime(m["pulled_at"], utc=True) >= pd.to_datetime(k, utc=True))
    if not bad.any():
        return data, 0
    shutil.copytree(data, tmp / "data")
    m[~bad].to_parquet(tmp / "data" / "forward_odds" / str(SEASON) / "market_props.parquet", index=False)
    return tmp / "data", int(bad.sum())


def ll(p, y):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def pull_times(data: Path, week: int) -> dict:
    m = pd.read_parquet(data / "forward_odds" / str(SEASON) / "market_props.parquet", columns=["game_id", "pull", "pulled_at"])
    m = m[m["game_id"].str.startswith(f"{SEASON}_{week:02d}_")]
    return {k: (pd.Timestamp(x.min()), pd.Timestamp(x.max())) for k, x in m.groupby("pull")["pulled_at"]}


def clv(p: pd.DataFrame, to: str) -> pd.DataFrame:
    k = ["version", "mode", "week", "game_id", "player_id", "stat"]
    e = p.loc[p["pull"] == "early", k + ["line", "mkt_p_over", "sim_p_over"]]
    c = p.loc[p["pull"] == to, k + ["line", "mkt_p_over"]]
    j = e.merge(c, on=k, suffixes=("", "_c")).dropna(subset=["mkt_p_over", "sim_p_over"])
    j = j[j["sim_p_over"] != j["mkt_p_over"]].copy()
    side = np.where(j["sim_p_over"] > j["mkt_p_over"], 1.0, -1.0)          # +1 = over
    same = j["line"] == j["line_c"]
    line_mv = np.sign(j["line_c"] - j["line"]) * side                     # line up helps an over
    prob_mv = (j["mkt_p_over_c"] - j["mkt_p_over"]) * side
    j["moved"] = np.where(same, np.sign(prob_mv) != 0, line_mv != 0)
    j["toward"] = np.where(same, prob_mv > 0, line_mv > 0).astype(float)
    j["same_line"] = same
    j["prob_move"] = np.where(same, prob_mv, np.nan)
    return j


def table_clv(j: pd.DataFrame) -> list[str]:
    out = ["| version | market | props with a side | moved | toward model (SE) | same-line props | no-vig move toward model, pts (SE) |",
           "|---|---|---:|---:|---|---:|---|"]
    for (v, stat), x in j.groupby(["version", "stat"]):
        mv = x[x["moved"]]
        n = len(mv)
        sh = mv["toward"].mean() if n else np.nan
        se = np.sqrt(sh * (1 - sh) / n) if n else np.nan
        pm = x["prob_move"].dropna()
        pse = pm.std(ddof=1) / np.sqrt(len(pm)) if len(pm) > 1 else np.nan
        out.append(f"| {v} | {MARKETS.get(stat, stat)} | {len(x)} | {n} | {sh:.1%} ({se:.1%}) | {len(pm)} | "
                   f"{100 * pm.mean():+.2f} ({100 * pse:.2f}) |" if n else
                   f"| {v} | {MARKETS.get(stat, stat)} | {len(x)} | 0 | - | {len(pm)} | - |")
    return out


def table_ll(p: pd.DataFrame, pull: str) -> list[str]:
    out = [f"| version / mode | market | n | model - market log loss (SE) | blend - market (SE) | side won | base | skill (SE) |",
           "|---|---|---:|---|---|---:|---:|---|"]
    x0 = p[(p["pull"] == pull) & p["over"].notna() & p["sim_p_over"].notna() & p["mkt_p_over"].notna()]
    for (v, mode, stat), x in x0.groupby(["version", "mode", "stat"]):
        y = x["over"].to_numpy(float)
        pm, pk = x["sim_p_over"].to_numpy(float), x["mkt_p_over"].to_numpy(float)
        d1, d2 = ll(pm, y) - ll(pk, y), ll(0.5 * (pm + pk), y) - ll(pk, y)
        n = len(y)
        side_over = pm > pk
        won = np.where(side_over, y == 1, y == 0).mean()
        rate = y.mean()
        base = (side_over.sum() * rate + (~side_over).sum() * (1 - rate)) / n
        se = np.sqrt(won * (1 - won) / n)
        sd = lambda d: d.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
        out.append(f"| {v} / {mode} | {MARKETS.get(stat, stat)} | {n} | {d1.mean():+.4f} ({sd(d1):.4f}) | "
                   f"{d2.mean():+.4f} ({sd(d2):.4f}) | {won:.1%} | {base:.1%} | {won - base:+.1%} ({se:.1%}) |")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--weeks", type=int, nargs="+", default=[13])
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "diagnostics" / "forward_scoreboard_w13-14.md")
    ap.add_argument("--rows", type=Path, help="optional per-row parquet (holds lines: keep it out of git)")
    a = ap.parse_args(argv)
    OF.PlayerMapper = _Mapper(a.data)        # mapper on the copied rosters / roles (this process only)
    ko = kickoffs(a.data)
    tmpd = tempfile.TemporaryDirectory()
    a.data, n_post = prekick_data(a.data, ko, Path(tmpd.name))
    allp, notes, clvs, late_clv = [], [], [], []
    notes.append(f"- Prop rows pulled at or after their game's kickoff, dropped before grading: {n_post}")
    for w in a.weeks:
        pt = pull_times(a.data, w)
        notes.append(f"- Week {w} pulls (UTC): " + "; ".join(f"{k} {v[0]:%a %d %H:%M}-{v[1]:%a %d %H:%M}" for k, v in sorted(pt.items())))
        for r in runs(a.results, w):
            p, late = grade_run(r, w, a.data, ko)
            early = pt.get("early", (None,))[0]
            before = early is not None and r["made"] < early
            notes.append(f"- Week {w} {r['version']} {r['mode']}: file committed {r['made']:%a %d %H:%M} UTC; "
                         f"{'before' if before else 'AFTER'} the early pull; games left out (kicked off before): "
                         f"{', '.join(late) if late else 'none'}; graded rows {len(p)}")
            if not len(p):
                continue
            allp.append(p)
            if before and r["mode"] == "tuesday":
                for to in ("close", "final"):
                    if to in set(p["pull"]):
                        clvs.append(clv(p, to).assign(to=to))
            elif r["mode"] == "tuesday":
                for to in ("close", "final"):
                    if to in set(p["pull"]):
                        late_clv.append(clv(p, to).assign(to=to))
    P = pd.concat(allp, ignore_index=True) if allp else pd.DataFrame()
    md = [f"# Forward scoreboard, 2026 weeks {'-'.join(map(str, a.weeks))} (report only; results only, no recommendation)", ""]
    md += ["Forward = predictions frozen and pushed before the games, graded on the server's own odds pulls "
           "(kevin's collection). Not a backtest. Props rule v2.4 is locked; nothing here changes a model.", ""]
    md += ["## Runs and timing", ""] + notes + [""]
    md += ["## 1. Closing-line value (Tuesday runs made before the early pull)", ""]
    if clvs:
        C = pd.concat(clvs, ignore_index=True)
        for to in ("close", "final"):
            x = C[C["to"] == to]
            if len(x):
                md += [f"### early -> {to}", ""] + table_clv(x) + [""]
    else:
        md += ["No run qualifies yet (see timing above).", ""]
    if late_clv:
        C2 = pd.concat(late_clv, ignore_index=True)
        md += ["### Supplementary, NOT clean: Tuesday-mode runs made after the early pull", "",
               "Their prediction could use information from between the early pull and the run (and v1 anchors on "
               "the game lines it saw). Shown only so the method can be checked; not evidence either way.", ""]
        for to in ("close",):
            x = C2[C2["to"] == to]
            if len(x):
                md += [f"#### early -> {to}", ""] + table_clv(x) + [""]
    if len(P):
        for pull in ("close", "final"):
            md += [f"## 2. Log loss and side picks at the {pull} pull", ""] + table_ll(P, pull) + [""]
        md += ["## 3. How many weeks would it take?", "",
               "Rough: weeks for the observed close-pull log-loss difference to reach 2 SE, if the effect and the "
               "per-week row count stayed as observed (SE shrinks with the square root of the rows). An effect near "
               "zero needs effectively forever; a negative difference = model better than the market.", "",
               "| version / mode | market | rows per week | observed model - market | weeks to 2 SE |",
               "|---|---|---:|---:|---:|"]
        x0 = P[(P["pull"] == "close") & P["over"].notna() & P["sim_p_over"].notna() & P["mkt_p_over"].notna()]
        nw = x0.groupby(["version", "mode"])["week"].nunique()
        for (v, mode, stat), x in x0.groupby(["version", "mode", "stat"]):
            if stat not in ("rec_yds", "rec", "rush_yds", "rush_att", "anytime_td"):
                continue
            y = x["over"].to_numpy(float)
            d = ll(x["sim_p_over"], y) - ll(x["mkt_p_over"], y)
            per = len(d) / nw[(v, mode)]
            wk = (2 * d.std(ddof=1) / abs(d.mean())) ** 2 / per if d.mean() != 0 else np.inf
            md.append(f"| {v} / {mode} | {MARKETS[stat]} | {per:.0f} | {d.mean():+.4f} | {wk:,.0f} |")
        md.append("")
    a.out.write_text("\n".join(md) + "\n", encoding="utf-8")
    if len(P) and a.rows:
        P.to_parquet(a.rows, index=False)
    print(a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
