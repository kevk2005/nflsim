"""Pregame availability from the weekly roster status (input-bug fix, user 2026-12-06).

    python -m nflsim.pbp_stage3.roster_status            # report: projected players who should have been ruled out
    python -m nflsim.pbp_stage3.roster_status --build    # write the corrected roles tables (2026)

The bug: from 2025 on, processed/roles.parquet is built from the new-format depth-chart snapshots (players.build_roles),
which keep players on Reserve lists (IR, PUP, NFI, suspended ...). Those players never appear on the weekly injury
report, so the Out / Doubtful filter (the only status filter) does not remove them. The 2019-24 roles come from the old
weekly charts, which drop them (about 60 reserve-list rows a season against 1,091 in 2026 weeks 1-13). Game-day
inactives (announced ~90 minutes before kickoff) were not used in any season. Second, dates: roles.parquet was last
built 2026-12-04 03:21 UTC, before the week-13 final injury reports (injuries file refreshed 2026-12-05), so week-13
Out / Doubtful players were still in it.

The fix (data join only, no model parameter changed): a team-game's pregame player set loses every player whose nflverse
weekly roster status for that team and week is not ACT -- RES (reserve lists: IR, PUP, NFI, suspension ...), INA
(announced game-day inactive), DEV (practice squad, not elevated), CUT, RET, EXE, TRD -- and every player Out / Doubtful on the current
final injury report. All are known before kickoff (INA at the inactive announcement). Players without a roster row that week are kept (as before). Applied to 2026 only; the
fitted tables and the 2019-24 backtests keep the old roles (2025 has no weekly roster file on disk; see backlog).
Writes data/processed/roles_status.parquet and the snap-slot table stage3_roles_status.parquet (stage3/slots.build on it).
"""
from __future__ import annotations

import sys

import polars as pl

from nflsim.pbp_engine import data as D

SEASON = 2026
ROLES_IN = D.PROCESSED / "roles.parquet"
ROLES_FIX = D.PROCESSED / "roles_status.parquet"
SLOTS_FIX = D.PROCESSED / "stage3_roles_status.parquet"
MD = D.ROOT / "diagnostics" / "pbp_blind_2026_availability.md"


def roster_status(season: int = SEASON) -> pl.DataFrame:
    """(player_id, team, week, status, abbr) from the nflverse weekly rosters (regular season)."""
    rw = pl.read_parquet(D.RAW / "rosters_weekly" / f"{season}.parquet")
    return rw.filter(pl.col("game_type") == "REG").select(
        pl.col("gsis_id").alias("player_id"), "team", pl.col("week").cast(pl.Int32), "status",
        pl.col("status_description_abbr").alias("abbr")).drop_nulls("player_id").unique(["player_id", "team", "week"])


def out_dbt(season: int = SEASON) -> pl.DataFrame:
    inj = pl.read_parquet(D.RAW / "injuries" / f"{season}.parquet")
    return inj.filter(pl.col("report_status").is_in(["Out", "Doubtful"])).select(
        pl.col("gsis_id").alias("player_id"), "team", pl.col("week").cast(pl.Int32), "report_status").unique(["player_id", "team", "week"])


def with_week(df: pl.DataFrame) -> pl.DataFrame:
    return df.with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32), week=pl.col("game_id").str.slice(5, 2).cast(pl.Int32))


def build(log=print) -> None:
    from . import slots as SL
    roles = with_week(pl.read_parquet(ROLES_IN))
    st = roster_status()
    j = roles.join(st, on=["player_id", "team", "week"], how="left").join(out_dbt(), on=["player_id", "team", "week"], how="left")
    drop = (pl.col("season") == SEASON) & ((pl.col("status").is_not_null() & (pl.col("status") != "ACT"))
                                           | pl.col("report_status").is_not_null())
    log(f"roles: {roles.height} rows; dropping {j.filter(drop).height} {SEASON} rows with roster status != ACT or Out / "
        f"Doubtful ({j.filter(drop).group_by('status', 'report_status').len().sort('len', descending=True).rows()})")
    j.filter(~drop).select(pl.read_parquet(ROLES_IN).columns).write_parquet(ROLES_FIX)
    SL.build(roles_path=ROLES_FIX, out=SLOTS_FIX, log=log)


HO_SEASONS = (2025, 2026)
ROLES_FIX_HO = D.PROCESSED / "roles_status_ho.parquet"
SLOTS_FIX_HO = D.PROCESSED / "stage3_roles_status_ho.parquet"
from . import walkforward as _WF
if _WF.SEASON:   # walk-forward split: snap slots built with the split's [snap_slots]; shared files left alone
    ROLES_FIX_HO = D.PROCESSED / "wf" / f"roles_status_ho_{_WF.SEASON}.parquet"
    SLOTS_FIX_HO = D.PROCESSED / "wf" / f"stage3_roles_status_ho_{_WF.SEASON}.parquet"


def build_holdout(log=print) -> None:
    """Same fix for the 2025-26 holdout re-run (all game types; playoff weeks 19-22 as in the weekly rosters).
    Separate files: the locked blind v2 inputs (2026 only) stay as they are."""
    from . import slots as SL
    roles = with_week(pl.read_parquet(ROLES_IN))
    st = pl.concat([pl.read_parquet(D.RAW / "rosters_weekly" / f"{s}.parquet").select(
        pl.col("gsis_id").alias("player_id"), "team", pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "status")
        for s in HO_SEASONS]).drop_nulls("player_id").unique(["player_id", "team", "season", "week"])
    od = pl.concat([pl.read_parquet(D.RAW / "injuries" / f"{s}.parquet").filter(pl.col("report_status").is_in(["Out", "Doubtful"])).select(
        pl.col("gsis_id").alias("player_id"), "team", pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32), "report_status")
        for s in HO_SEASONS]).unique(["player_id", "team", "season", "week"])
    j = roles.join(st, on=["player_id", "team", "season", "week"], how="left").join(od, on=["player_id", "team", "season", "week"], how="left")
    drop = pl.col("season").is_in(list(HO_SEASONS)) & ((pl.col("status").is_not_null() & (pl.col("status") != "ACT"))
                                                       | pl.col("report_status").is_not_null())
    for s in HO_SEASONS:
        x = j.filter(drop & (pl.col("season") == s))
        log(f"{s}: dropping {x.height} role rows ({x.group_by('status', 'report_status').len().sort('len', descending=True).rows()[:6]})")
    j.filter(~drop).select(pl.read_parquet(ROLES_IN).columns).write_parquet(ROLES_FIX_HO)
    SL.build(roles_path=ROLES_FIX_HO, out=SLOTS_FIX_HO, log=log)


def report(pred_path=None) -> list[str]:
    """Per week: projected players (locked blind predictions, v1) whose pregame status rules them out."""
    from . import blind_eval as BE
    p = pl.read_parquet(pred_path or BE.LOCK / "predictions_anchored.parquet")
    p = with_week(p.filter(pl.col("player_id").is_not_null()).select("game_id", "team", "player_id", "slot", "p_active")
                  .unique(["game_id", "player_id"]))
    pt = BE.played_table().with_columns(played=pl.lit(True))
    x = p.join(roster_status(), on=["player_id", "team", "week"], how="left").join(
        out_dbt(), on=["player_id", "team", "week"], how="left").join(pt, on=["game_id", "player_id"], how="left").with_columns(
        pl.col("played").fill_null(False))
    ruled = (pl.col("status").is_not_null() & (pl.col("status") != "ACT")) | pl.col("report_status").is_not_null()
    x = x.with_columns(ruled=ruled, why=pl.when(pl.col("report_status").is_not_null()).then(pl.col("report_status"))
                       .when(pl.col("status") == "RES").then(pl.concat_str(pl.lit("RES/"), pl.col("abbr").fill_null("?")))
                       .otherwise(pl.col("status")))
    sch = pl.read_parquet(D.RAW / "schedules" / f"{SEASON}.parquet")
    played_g = set(sch.filter(pl.col("home_score").is_not_null())["game_id"])
    md = ["# Blind 2026: projected players who should have been ruled out before kickoff (v1 locked predictions)", "",
          __doc__.split("\n\n")[1].replace("\n", " "), "",
          "Projected = an identified player in the locked anchored predictions (any slot). Ruled out = weekly roster status "
          "not ACT that week (RES = reserve list incl. IR / PUP / suspension; INA = announced game-day inactive; DEV = "
          "practice squad) or Out / Doubtful on the final injury report. RES codes: R01 injured reserve, R04 PUP, "
          "R48 injured reserve (designated for return list), others as nflverse. 'Played anyway' should be 0.", "",
          "| week | games | projected | ruled out | of them P(active) >= 0.5 | in RB1-2 / WR1-3 / TE1 | RES | INA | DEV / CUT / other | Out / Doubtful | played anyway |",
          "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    main = ["RB1", "RB2", "WR1", "WR2", "WR3", "TE1"]
    for w in range(1, 14):
        y = x.filter(pl.col("week") == w)
        r = y.filter(pl.col("ruled"))
        oth = r.filter(~pl.col("status").is_in(["RES", "INA"]) & pl.col("report_status").is_null()).height
        md.append(f"| {w} | {y['game_id'].n_unique()} | {y.height} | {r.height} | {r.filter(pl.col('p_active') >= 0.5).height} | "
                  f"{r.filter(pl.col('slot').is_in(main)).height} | {r.filter(pl.col('status') == 'RES').height} | "
                  f"{r.filter(pl.col('status') == 'INA').height} | {oth} | {r.filter(pl.col('report_status').is_not_null()).height} | "
                  f"{r.filter(pl.col('played') & pl.col('game_id').is_in(played_g)).height} |")
    r = x.filter(pl.col("ruled"))
    md += ["", f"Total ruled out: {r.height} projected player-games ({r.filter(pl.col('p_active') >= 0.5).height} with P(active) >= 0.5). "
           "By reason: " + ", ".join(f"{k} {v}" for k, v in r.group_by("why").len().sort("len", descending=True).rows()) + ".", "",
           "Week 13 games not yet played on 2026-12-06 have no game-day inactive list yet (only reserve lists apply)."]
    return md


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    if "--build" in a:
        build()
        return 0
    if "--build-holdout" in a:
        build_holdout()
        return 0
    md = report()
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
