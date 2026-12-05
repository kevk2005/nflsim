"""Stage 3 next item 1: non-QB availability (docs/stage3_next_plan.md, approved 2026-12-05).

    python -m nflsim.pbp_stage3.availability            # fit 2019-22, check 2023-24, print
    python -m nflsim.pbp_stage3.availability --write    # also write [availability] to config/pbp_stage3.toml

Slot players RB1, RB2, WR1-3, TE1 (walk-forward snap slots, the roles table in use).

Pre-game (backtests use the final injury report; Out / Doubtful players already left their slots):
- Questionable: active with P(active | group, practice status) ([q_active], fit 2019-22);
- no game status: inactive with a small per-group rate (surprise inactives: late illness, healthy scratches,
  moves during the week), fit here on 2019-22. Inactive = no offensive snap in the participation data.

In-game exits, from participation (each play's offensive players): a player's exit play is his last on-field
play. An exit is an injury-evidenced early stop: his last play comes before EXIT_WINDOW (60%) of the team's
offensive plays and he is listed for an injury the next week (game status, or limited / no practice; "Not
injury related" entries ignored) or does not play the team's next game. Exits are about evenly spread over the
first 60% of plays (2019-22: 39-57 per tenth), while later early stops mix with rest in blowouts, so a constant
hazard per team offensive play is fit on the first 60% (exposure = plays up to the exit or to 60%) and applied
through the whole game. The plan's "under 35% of snaps" cut gives 155 exits in 2019-22; the 60% window 290.

In the engine (engine3 usage key "exit"): per sim, per team, per slot, the number of team plays after which the
player is out (0 = inactive at kickoff, inf = plays the whole game). From then on his touch shares and on-field
weight are 0 and the others' shares take his part in proportion. QB exits stay as in v1.
"""
from __future__ import annotations

import argparse
import datetime as dt
import tomllib

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.engine import SLOTS
from nflsim.pbp_engine.fit import slot_ranks

from . import q_active as QA
from . import slots as SL
from .backtest import S3_CFG

AV_SLOTS = ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1"]
GROUP = {"RB1": "RB", "RB2": "RB", "WR1": "WR", "WR2": "WR", "WR3": "WR", "TE1": "TE"}
GROUPS = ("RB", "WR", "TE")
EXIT_WINDOW = 0.6
FIT, CHECK = (2019, 2020, 2021, 2022), (2023, 2024)


def _injuries(seasons) -> pl.DataFrame:
    fr = []
    for s in seasons:
        f = D.RAW / "injuries" / f"{s}.parquet"
        if f.exists():
            fr.append(pl.read_parquet(f).select(
                pl.col("gsis_id").alias("player_id"), pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32),
                "report_status", "practice_status", "report_primary_injury", "practice_primary_injury"))
    return pl.concat(fr, how="diagonal_relaxed")


def slot_games(seasons, roles_path=None) -> pl.DataFrame:
    """One row per slot player-game: game_id, team, player_id, slot, grp, season, week, status (final report:
    Questionable or none), prac, active, n_team (team offensive plays), last (index of his last on-field play),
    evid (injury next week or missed the next game), exit, exit_play."""
    seasons = list(seasons)
    roles = pl.read_parquet(roles_path or SL.OUT).with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32)).filter(
        pl.col("season").is_in(seasons) & pl.col("position").is_in(["RB", "FB", "WR", "TE"]))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    roles = roles.with_columns(slot=pl.Series([SLOTS[rk[(g, p)]] if rk.get((g, p), -1) >= 0 else None
                                               for g, p in zip(roles["game_id"], roles["player_id"])], dtype=pl.Utf8))
    roles = roles.filter(pl.col("slot").is_in(AV_SLOTS)).select("game_id", "team", "player_id", "slot", "season")
    part = pl.concat([pl.read_parquet(D.RAW / "participation" / f"{s}.parquet",
                                      columns=["nflverse_game_id", "play_id", "possession_team", "offense_players"])
                      .with_columns(pl.col("play_id").cast(pl.Float64))
                      for s in seasons if (D.RAW / "participation" / f"{s}.parquet").exists()])
    part = part.filter(pl.col("possession_team").is_not_null() & (pl.col("possession_team") != "")
                       & pl.col("offense_players").is_not_null() & (pl.col("offense_players") != ""))
    part = part.rename({"nflverse_game_id": "game_id", "possession_team": "team"}).sort("game_id", "team", "play_id")
    part = part.with_columns(k=pl.int_range(pl.len()).over("game_id", "team"))
    n_team = part.group_by("game_id", "team").agg(n_team=pl.len())
    on = part.select("game_id", "team", "k", pl.col("offense_players").str.split(";").alias("player_id")).explode("player_id")
    pg = on.group_by("game_id", "team", "player_id").agg(last=pl.col("k").max())
    x = roles.join(n_team, on=["game_id", "team"], how="inner").join(pg, on=["game_id", "team", "player_id"], how="left")
    sch = pl.concat([pl.read_parquet(D.RAW / "schedules" / f"{s}.parquet") for s in seasons + [max(seasons) + 1]
                     if (D.RAW / "schedules" / f"{s}.parquet").exists()], how="diagonal_relaxed").filter(pl.col("game_type") == "REG")
    tg = pl.concat([sch.select("game_id", "season", "week", "gameday", team="home_team"),
                    sch.select("game_id", "season", "week", "gameday", team="away_team")]).sort("team", "gameday")
    tg = tg.with_columns(next_gid=pl.col("game_id").shift(-1).over("team", "season"),
                         next_week=pl.col("week").shift(-1).over("team", "season"))
    x = x.join(tg.select("game_id", "team", pl.col("week").cast(pl.Int32), "next_gid", pl.col("next_week").cast(pl.Int32)),
               on=["game_id", "team"], how="left")
    inj = _injuries(seasons)
    injury = inj.filter(~pl.coalesce("report_primary_injury", "practice_primary_injury", pl.lit("")).str.starts_with("Not injury"))
    listed = injury.filter(pl.col("report_status").is_not_null() | (pl.col("practice_status").is_not_null()
                                                                    & ~pl.col("practice_status").str.starts_with("Full")))
    lk = listed.select("player_id", "season", pl.col("week").alias("next_week")).unique().with_columns(listed=pl.lit(True))
    sc = SL.snap_rows().select("player_id", pl.col("game_id").alias("next_gid")).with_columns(played_next=pl.lit(True))
    st = inj.unique(["player_id", "season", "week"], keep="last").select(
        "player_id", "season", "week", status=pl.col("report_status").fill_null("none"),
        prac=pl.col("practice_status").replace_strict(QA.PRACTICE, default="none"))
    x = x.join(lk, on=["player_id", "season", "next_week"], how="left").join(sc, on=["player_id", "next_gid"], how="left")
    x = x.join(st, on=["player_id", "season", "week"], how="left").with_columns(
        status=pl.col("status").fill_null("none"), prac=pl.col("prac").fill_null("none"),
        grp=pl.col("slot").replace_strict(GROUP), active=pl.col("last").is_not_null(),
        evid=pl.col("listed").fill_null(False) | (~pl.col("played_next").fill_null(False) & pl.col("next_gid").is_not_null()))
    x = x.with_columns(exit=pl.col("active") & pl.col("evid") & ((pl.col("last") + 1) < EXIT_WINDOW * pl.col("n_team")),
                       exit_play=pl.col("last") + 1)
    return x.with_columns(listed=pl.col("listed").fill_null(False), played_next=pl.col("played_next").fill_null(False))


def unavailable(seasons) -> set:
    """(game_id, team) where a modelled slot player (RB1-2, WR1-3, TE1) was inactive or had an injury exit."""
    x = slot_games(seasons)
    x = x.filter(~pl.col("active") | pl.col("exit")).select("game_id", "team").unique()
    return set(zip(x["game_id"], x["team"]))


def fit(x: pl.DataFrame) -> dict:
    """Per group: hazard per team offensive play (first EXIT_WINDOW of plays) and P(inactive | no game status)."""
    a = x.filter(pl.col("active")).with_columns(
        expo=pl.when(pl.col("exit")).then(pl.col("exit_play")).otherwise(EXIT_WINDOW * pl.col("n_team")))
    out = {}
    for g in GROUPS:
        ag = a.filter(pl.col("grp") == g)
        n_exit, expo = int(ag["exit"].sum()), float(ag["expo"].sum())
        nn = x.filter((pl.col("grp") == g) & (pl.col("status") == "none"))
        out[g] = {"hazard": n_exit / expo, "exits": n_exit, "player_games": ag.height,
                  "p_inactive_none": float((~nn["active"]).mean()), "n_none": nn.height,
                  "p_exit_game": 1 - (1 - n_exit / expo) ** float(ag["n_team"].mean())}
    return out


def config() -> dict | None:
    return tomllib.loads(S3_CFG.read_text()).get("availability")


def game_inputs(games: pl.DataFrame, roles_path=None) -> dict:
    """(game_id, team) -> (p_active (14,), hazard (14,)) from the final injury report of the game's week; slots
    not modelled (QBs, RB3+, WR4+, TE2+) are always active with hazard 0."""
    av, qa = config(), tomllib.loads(S3_CFG.read_text())["q_active"]
    gids = games["game_id"].to_list()
    seasons = sorted({int(g[:4]) for g in gids})
    roles = pl.read_parquet(roles_path or SL.OUT).filter(pl.col("game_id").is_in(gids) & pl.col("position").is_in(["RB", "FB", "WR", "TE"]))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    inj = _injuries(seasons).unique(["player_id", "season", "week"], keep="last")
    stat = {(p, s, w): (r, pr) for p, s, w, r, pr in zip(inj["player_id"], inj["season"], inj["week"], inj["report_status"],
                                                         inj["practice_status"])}
    out = {}
    for g, t, p in zip(roles["game_id"], roles["team"], roles["player_id"]):
        k = rk.get((g, p), -1)
        if k < 0 or SLOTS[k] not in AV_SLOTS:
            continue
        pa, hz = out.setdefault((g, t), (np.ones(len(SLOTS)), np.zeros(len(SLOTS))))
        grp = GROUP[SLOTS[k]]
        r, pr = stat.get((p, int(g[:4]), int(g[5:7])), (None, None))
        if r == "Questionable":
            pa[k] = qa[grp].get(QA.PRACTICE.get(pr, "none"), qa[grp]["pooled"])
        elif r is None:
            pa[k] = 1.0 - av[grp]["p_inactive_none"]
        hz[k] = av[grp]["hazard"]
    return out


def draw_exit(p_active: np.ndarray, hazard: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """(n, 14) team plays after which each slot player is out: 0 = inactive, inf = whole game."""
    u0, u1 = rng.random((n, len(p_active))), rng.random((n, len(p_active)))
    with np.errstate(divide="ignore"):
        k = np.where(hazard > 0, np.floor(np.log(u1) / np.log1p(-np.minimum(hazard, 0.999))), np.inf)
    return np.where(u0 >= p_active, 0.0, k)


def write(res: dict, check: dict) -> None:
    raw, NL = S3_CFG.read_text(), chr(10)
    if NL + "[availability]" in raw:
        pre, post = raw.split(NL + "[availability]", 1)
        nxt = post.find(NL + "[")
        raw = pre.rstrip(NL) + NL + (post[nxt:] if nxt >= 0 else "")
    lines = ["", "[availability]",
             "# Non-QB availability (stage3/availability.py): per group, in-game exit hazard per team offensive play",
             f"# (injury-evidenced early stops before {EXIT_WINDOW:.0%} of the team's plays, constant hazard) and P(inactive |",
             "# no game status on the final report). Questionable players use [q_active]. Fit 2019-22, checked 2023-24.",
             f'fit_date = "{dt.date.today().isoformat()}"', f"fit_seasons = {list(FIT)}", f"exit_window = {EXIT_WINDOW}"]
    for g in GROUPS:
        r, c = res[g], check[g]
        lines.append(f"{g} = {{ hazard = {r['hazard']:.6f}, p_inactive_none = {r['p_inactive_none']:.4f} }}   "
                     f"# 2019-22 exits {r['exits']} / {r['player_games']}, P(exit) per game {r['p_exit_game']:.3f}; "
                     f"2023-24 hazard {c['hazard']:.6f}, P(inactive | none) {c['p_inactive_none']:.4f}")
    S3_CFG.write_text(raw.rstrip(NL) + NL + NL.join(lines) + NL)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    x = slot_games(FIT + CHECK)
    tr, ck = x.filter(pl.col("season").is_in(list(FIT))), x.filter(pl.col("season").is_in(list(CHECK)))
    r, c = fit(tr), fit(ck)
    print(f"slot player-games 2019-22 {tr.height} (active {tr['active'].sum()}), 2023-24 {ck.height} (active {ck['active'].sum()})")
    for g in GROUPS:
        se = np.sqrt(r[g]["hazard"] / (EXIT_WINDOW * float(tr.filter(pl.col('grp') == g)['n_team'].mean())) / r[g]["player_games"])
        print(f"{g}: exits 2019-22 {r[g]['exits']} / {r[g]['player_games']}, hazard {r[g]['hazard']:.6f} (SE {se:.6f}) per play, "
              f"P(exit) per game {r[g]['p_exit_game']:.3f}; 2023-24 hazard {c[g]['hazard']:.6f} ({c[g]['exits']} exits); "
              f"P(inactive | none) {r[g]['p_inactive_none']:.4f} (n {r[g]['n_none']}) vs 2023-24 {c[g]['p_inactive_none']:.4f} (n {c[g]['n_none']})")
    e = tr.filter(pl.col("exit"))
    h = np.histogram((e["exit_play"] / e["n_team"]).to_numpy(), bins=np.linspace(0, EXIT_WINDOW, 7))[0]
    print("2019-22 exit timing by tenth of team plays (0-60%):", h.tolist())
    print(f"exits by cause: listed next week {int(e['listed'].sum())}, missed the next game {int((~e['played_next']).sum())}, "
          f"both {int((e['listed'] & ~e['played_next']).sum())}; early stops (before {EXIT_WINDOW:.0%}) without injury evidence "
          f"{tr.filter(pl.col('active') & ~pl.col('evid') & ((pl.col('last') + 1) < EXIT_WINDOW * pl.col('n_team'))).height}")
    print("by season (exit hazard x 1e4 / P(inactive | none)):")
    for yr in FIT + CHECK:
        f_ = fit(x.filter(pl.col("season") == yr))
        print(f"  {yr}: " + ", ".join(f"{g} {f_[g]['hazard'] * 1e4:.2f} / {f_[g]['p_inactive_none']:.3f}" for g in GROUPS))
    if a.write:
        write(r, c)
        print(f"wrote [availability] to {S3_CFG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# --------------------------------------------------------------------------- screen report
REPORT = D.ROOT / "diagnostics" / "pbp_stage3_availability_screen.md"
R_STATS = ["RB1_rush_att", "RB1_rush_yds", "RB1_targets", "RB2_rush_att", "RB2_rush_yds", "WR1_targets", "WR1_rec_yds",
           "WR2_targets", "WR2_rec_yds", "WR3_targets", "WR3_rec_yds", "TE1_targets", "TE1_rec_yds",
           "RB1_carry_share", "RB2_carry_share", "WR1_target_share", "TE1_target_share"]
T_STATS = ["team_points", "team_plays", "team_dropbacks", "team_designed_runs", "team_pass_yds", "QB1_pass_yds"]


def _both(dfs, v):
    from . import remeasure as RM
    return pl.concat([RM._grp(dfs, g, v) for g in ("ctl", "chg")], how="diagonal_relaxed")


def report(runtime: str) -> list[str]:
    from . import props_check as PC
    from . import remeasure as RM
    dfs = RM.load(["plain", "plain_av"])
    rng = np.random.default_rng(7)
    per = {lab: ss for lab, ss in (("2019-22", FIT), ("2023-24", CHECK))}
    av = config()
    md = [f"# Stage 3 next item 1: non-QB availability, screen re-measure ({dt.date.today().isoformat()})", "",
          f"plain = the current Stage 3 model; plain_av = plain + availability. Control + QB-change team-games (QB-change "
          f"group: the changed side only), 200 sims per game, common seeds, cached screen anchors. Runtime {runtime}.", "",
          "## Fit (2019-22; 2023-24 check)", "",
          "| group | exit hazard per team play | P(exit) per game | P(inactive / no status) |", "|---|---:|---:|---:|"]
    for g in GROUPS:
        md.append(f"| {g} | {av[g]['hazard']:.6f} | {1 - (1 - av[g]['hazard']) ** 63:.3f} | {av[g]['p_inactive_none']:.4f} |")
    md += ["", "Questionable players: [q_active]. In-game exits about evenly spread over the first 60% of team plays; "
           "2023-24 rates are lower (exits about 20-35%, surprise inactives about half; 2021 had the COVID list). "
           "See the config comments.", "",
           "## Props and shares (plain -> plain_av)", "",
           "CRPS diff = mean per team-game of plain_av minus plain (negative = better), with its SE.", "",
           "| stat | seasons | n | bias | VR | calib. slope | CRPS diff (SE) |", "|---|---|---:|---|---|---|---|"]
    flags = []
    for st in R_STATS + T_STATS:
        for lab, ss in per.items():
            a, b = (RM._sc(_both(dfs, v), st, ss, rng) for v in ("plain", "plain_av"))
            if not a or not b:
                continue
            ca, cb = (RM._crps_tg(_both(dfs, v), st, ss) for v in ("plain", "plain_av"))
            j = ca.join(cb, on=["game_id", "team"], suffix="_av")
            dd = (j["crps_av"] - j["crps"]).to_numpy()
            md.append(f"| {st} | {lab} | {b['n']} | {a['bias']:+.3g} -> {b['bias']:+.3g} | {a['vr']:.2f} -> {b['vr']:.2f} | "
                      f"{a['slope']:.2f} -> {b['slope']:.2f} | {dd.mean():+.4f} ({dd.std(ddof=1) / np.sqrt(len(dd)):.4f}) |")
            if b["slope"] < 0.85 and not st.startswith("team"):
                flags.append(f"{st} {lab} {b['slope']:.2f}")
    md += ["", "Calibration slopes below 0.85 (plain_av): " + (", ".join(flags) if flags else "none"), ""]
    md += RM.availability(dfs, ["plain", "plain_av"])
    md += ["## Teammates when RB1 did not play (actual RB1 inactive)", "",
           "| seasons | n | RB2 carry share actual | sim plain | sim plain_av |", "|---|---:|---:|---:|---:|"]
    for lab, ss in per.items():
        r = []
        for v in ("plain", "plain_av"):
            d = _both(dfs, v).filter(pl.col("season").is_in(list(ss)))
            out = d.filter((pl.col("stat") == "RB1_rush_att") & (pl.col("played") == "none")).select("game_id", "team")
            x = d.filter(pl.col("stat") == "RB2_carry_share").join(out, on=["game_id", "team"], how="inner").filter(
                pl.col("actual").is_not_null())
            r.append(x)
        md.append(f"| {lab} | {r[0].height} | {r[0]['actual'].mean():.3f} | {r[0]['mean'].mean():.3f} | {r[1]['mean'].mean():.3f} |")
    md += ["", "## Anytime TD (predicted vs actual by bin; z = (actual - pred) / SE, * beyond 1 SE)", ""]
    for sl in ("RB1", "RB2", "WR1", "TE1"):
        for lab, ss in per.items():
            cells = []
            for v in ("plain", "plain_av"):
                _, p, y = RM.td_table(_both(dfs, v), f"{sl}_anytd", ss)
                bs = float(np.mean((p - y) ** 2))
                bins = []
                for lo, hi in zip(RM.TD_BINS[:-1], RM.TD_BINS[1:]):
                    m = (p >= lo) & (p < hi)
                    if m.sum() >= 10:
                        se = np.sqrt((p[m] * (1 - p[m])).sum()) / m.sum()
                        z = (y[m].mean() - p[m].mean()) / se
                        bins.append(f"{lo:.1f}: {p[m].mean():.2f}/{y[m].mean():.2f}{'*' if abs(z) > 1 else ''}")
                cells.append(f"Brier {bs:.4f}, mean {p.mean():.3f} vs {y.mean():.3f}; " + ", ".join(bins))
            md.append(f"- {sl} {lab}: plain {cells[0]}")
            md.append(f"  - plain_av {cells[1]}")
    return md


def write_report(runtime: str) -> None:
    REPORT.write_text(chr(10).join(report(runtime)) + chr(10))
    print(f"wrote {REPORT}")
