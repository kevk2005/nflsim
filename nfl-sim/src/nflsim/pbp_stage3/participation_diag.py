"""Stage 3 item 1, report item 5 (diagnostic only): how much of each slot's target variance is on-field variation
vs targets per on-field dropback.  python -m nflsim.pbp_stage3.participation_diag

Regular-season 2019-24; slots by walk-forward snap rank (item 0), team-games where the slot player was active
(snap-count row). Dropbacks = qb_dropback plays without a no-play penalty that have a participation row.
Per team-game: f = share of the team's dropbacks the player was on the field for, r = targets per on-field
dropback, so targets / dropbacks = f x r. Within-player variance (deviations from the player's season means)
is split by a within-player regression of targets / dropbacks on f: R^2 = the share explained by on-field
variation, the rest is targets per on-field dropback (the two are negatively related, so a delta-method split
gives a covariance term of -0.2 to -0.4 and is not used).
"""
from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

from nflsim.pbp_engine import data as D
from nflsim.pbp_engine.data import ROOT

from . import usage as U

SEASONS = list(range(2019, 2025))
SLOTS_ = ["RB1", "WR1", "WR2", "WR3", "TE1"]
MD = ROOT / "diagnostics" / "pbp_stage3_participation.md"


def table() -> pl.DataFrame:
    fr = []
    for s in SEASONS:
        d = D.load_pbp(dt.date(s + 1, 3, 1), seasons=[s]).filter(
            (pl.col("season_type") == "REG") & (pl.col("qb_dropback") == 1) & (pl.col("play_type") != "no_play"))
        d = d.select("game_id", "play_id", pl.col("posteam").alias("team"), "receiver_player_id")
        p = D.load_participation([s]).select("game_id", "play_id", "offense_players")
        fr.append(d.join(p, on=["game_id", "play_id"], how="inner"))
    x = pl.concat(fr)
    team_db = x.group_by("game_id", "team").len("db")
    on = x.with_columns(pl.col("offense_players").str.split(";")).explode("offense_players").rename(
        {"offense_players": "player_id"}).group_by("game_id", "team", "player_id").len("on_db")
    tg = x.drop_nulls("receiver_player_id").group_by("game_id", "receiver_player_id").len("tgt").rename(
        {"receiver_player_id": "player_id"})
    games = team_db["game_id"].unique().to_list()
    sl = U.snap_slot_table(games).filter(pl.col("slot").is_in(SLOTS_))
    act = U.SL.snap_rows().select("game_id", "player_id").unique()
    t = sl.join(act, on=["game_id", "player_id"], how="inner").join(team_db, on=["game_id", "team"]).join(
        on, on=["game_id", "team", "player_id"], how="left").join(tg, on=["game_id", "player_id"], how="left").fill_null(0)
    return t.with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32), f=pl.col("on_db") / pl.col("db"),
                          r=pl.when(pl.col("on_db") > 0).then(pl.col("tgt") / pl.col("on_db")).otherwise(None),
                          y=pl.col("tgt") / pl.col("db"))


def main(argv=None):
    t = table()
    md = [f"# Stage 3 report item 5: on-field rate on dropbacks by slot ({dt.date.today().isoformat()})", "",
          __doc__.split("\n\n", 1)[1].strip(), "",
          "| slot | team-games | on-field rate mean | p10 | p50 | p90 | within-player SD | targets/dropback within-player var x1e3 | "
          "explained by on-field (R2) | rest: targets per on-field dropback |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in SLOTS_:
        x = t.filter((pl.col("slot") == s) & (pl.col("db") >= 10))
        x = x.with_columns(fm=pl.col("f").mean().over("player_id", "season"), rm=pl.col("r").mean().over("player_id", "season"),
                           ym=pl.col("y").mean().over("player_id", "season"),
                           n=pl.len().over("player_id", "season")).filter(pl.col("n") >= 4)
        f, fm = x["f"].to_numpy(), x["fm"].to_numpy()
        r, rm = x["r"].fill_null(np.nan).to_numpy(), x["rm"].to_numpy()
        y, ym = x["y"].to_numpy(), x["ym"].to_numpy()
        vy = np.mean((y - ym) ** 2)
        vf = np.mean((f - fm) ** 2)
        ok = np.isfinite(r)
        vr = np.mean((r[ok] - rm[ok]) ** 2)
        b = np.sum((f - fm) * (y - ym)) / np.sum((f - fm) ** 2)
        p_on = b ** 2 * vf / vy
        q = np.percentile(f, [10, 50, 90])
        md.append(f"| {s} | {x.height} | {f.mean():.3f} | {q[0]:.3f} | {q[1]:.3f} | {q[2]:.3f} | {np.sqrt(vf):.3f} | "
                  f"{vy * 1e3:.2f} | {p_on:.2f} | {1 - p_on:.2f} |")
    md += ["", "Player-seasons with at least 4 active team-games and team-games with 10+ dropbacks."]
    MD.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
