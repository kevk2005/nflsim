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
from . import walkforward as _WF
FIT, CHECK = _WF.fit_availability((2019, 2020, 2021, 2022)), _WF.check((2023, 2024))   # split: s-3..s-1 minus 2021 (rule v2.1)
LIVE = (2019, 2020, 2022, 2023, 2024)       # live config (forward track): 2019-24 without 2021 (user 2026-12-05)
COVID_ABBR = "R59"                          # nflverse weekly rosters: Reserve/COVID-19 (2020-21 only)


def covid_weeks(seasons) -> pl.DataFrame:
    """(player_id, season, week) on Reserve/COVID-19 in the nflverse weekly rosters."""
    fr = [pl.read_parquet(D.RAW / "rosters_weekly" / f"{s}.parquet", columns=["gsis_id", "season", "week", "status_description_abbr"])
          for s in seasons if (D.RAW / "rosters_weekly" / f"{s}.parquet").exists()]
    if not fr:
        return pl.DataFrame(schema={"player_id": pl.Utf8, "season": pl.Int32, "week": pl.Int32})
    d = pl.concat(fr, how="diagonal_relaxed").filter(pl.col("status_description_abbr") == COVID_ABBR)
    return d.select(pl.col("gsis_id").alias("player_id"), pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32)).unique()


def _injuries(seasons) -> pl.DataFrame:
    fr = []
    for s in seasons:
        f = D.RAW / "injuries" / f"{s}.parquet"
        if f.exists():
            fr.append(pl.read_parquet(f).select(
                pl.col("gsis_id").alias("player_id"), pl.col("season").cast(pl.Int32), pl.col("week").cast(pl.Int32),
                "report_status", "practice_status", "report_primary_injury", "practice_primary_injury"))
    return pl.concat(fr, how="diagonal_relaxed")


def slot_games(seasons, roles_path=None, all_players: bool = False) -> pl.DataFrame:
    """One row per slot player-game: game_id, team, player_id, slot, grp, season, week, status (final report:
    Questionable or none), prac, active, n_team (team offensive plays), last (index of his last on-field play),
    evid (injury next week or missed the next game), exit, exit_play."""
    seasons = list(seasons)
    roles = pl.read_parquet(roles_path or SL.OUT).with_columns(season=pl.col("game_id").str.slice(0, 4).cast(pl.Int32)).filter(
        pl.col("season").is_in(seasons) & pl.col("position").is_in(["RB", "FB", "WR", "TE"]))
    rk = slot_ranks(roles.select("game_id", "team", "player_id", "position", "rank"))
    roles = roles.with_columns(slot=pl.Series([SLOTS[rk[(g, p)]] if rk.get((g, p), -1) >= 0 else None
                                               for g, p in zip(roles["game_id"], roles["player_id"])], dtype=pl.Utf8))
    if all_players:          # every RB / FB / WR / TE on the pregame list (item 1c: exits for the snap history)
        roles = roles.with_columns(slot=pl.when(pl.col("position") == "FB").then(pl.lit("RB1")).otherwise(
            pl.col("position") + "1")).select("game_id", "team", "player_id", "slot", "season")
    else:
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
    cv = covid_weeks(seasons)            # on the COVID list this week or the next (absence or exit evidence)
    x = x.join(cv.with_columns(c0=pl.lit(True)), on=["player_id", "season", "week"], how="left").join(
        cv.rename({"week": "next_week"}).with_columns(c1=pl.lit(True)), on=["player_id", "season", "next_week"], how="left")
    x = x.with_columns(covid=pl.col("c0").fill_null(False) | pl.col("c1").fill_null(False)).drop("c0", "c1")
    return x.with_columns(listed=pl.col("listed").fill_null(False), played_next=pl.col("played_next").fill_null(False))


def exit_games(seasons, roles_path=None) -> pl.DataFrame:
    """(player_id, game_id) of injury exits (any RB / FB / WR / TE on the pregame list; same rule as the slot
    exits). The evidence (listed for an injury the next week, or missed the next game) is known before the
    next game, so leaving these games out of a walk-forward history uses no later information."""
    x = slot_games(seasons, roles_path=roles_path, all_players=True)
    return x.filter(pl.col("exit")).select("player_id", "game_id").unique()


def unavailable(seasons) -> set:
    """(game_id, team) where a modelled slot player (RB1-2, WR1-3, TE1) was inactive or had an injury exit."""
    x = slot_games(seasons)
    x = x.filter(~pl.col("active") | pl.col("exit")).select("game_id", "team").unique()
    return set(zip(x["game_id"], x["team"]))


def fit(x: pl.DataFrame, drop_covid: bool = True) -> dict:
    """Per group: hazard per team offensive play (first EXIT_WINDOW of plays) and P(inactive | no game status).
    drop_covid: player-games with the player on the COVID list that week or the next are left out (user
    2026-12-05: that absence pattern isn't normal)."""
    if drop_covid:
        x = x.filter(~pl.col("covid"))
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


DEPTH = {"RB": "RB3", "WR": "WR4", "TE": "TE2"}
REPLACE_USED = False      # known-out test 2026-12-05: proportional with QB shares fixed (see the config)     # next man up: gets the replace share of an out player


def _absence_rows(x: pl.DataFrame) -> pl.DataFrame:
    """Per team-game where a modelled slot player was inactive at kickoff (one player only; COVID absences kept,
    the redistribution itself is normal), per kind: engine shares with him removed (proportional), his share, the
    depth share of non-QB touches (all slots outside QBs and RB1-2 / WR1-3 / TE1), and the actual depth share."""
    from nflsim.pbp_engine.engine import SLOTS as SL_
    from . import usage as U
    out = x.filter(~pl.col("active"))
    one = out.group_by("game_id", "team").len().filter(pl.col("len") == 1).select("game_id", "team")
    out = out.join(one, on=["game_id", "team"], how="inner")
    gids = out["game_id"].unique().to_list()
    us = U.game_usage(gids, "plain", calibrate=True, cal_section="usage_calibration_av")
    t = U.touches(sorted({int(g[:4]) for g in gids})).filter(pl.col("game_id").is_in(gids))
    t = t.with_columns(b=pl.Series(U.bucket_of(t, U.cutoffs())))
    bt = {(g, tm, k, b): n for g, tm, k, b, n in t.group_by("game_id", "team", "kind", "b").len().iter_rows()}
    sl = U.snap_slot_table(gids)
    pp = t.group_by("game_id", "team", "player_id", "kind").agg(c=pl.len()).join(sl, on=["game_id", "team", "player_id"], how="left")
    act, qb = {}, {}
    for g, tm, pid, k, c, slot in pp.select("game_id", "team", "player_id", "kind", "c", "slot").iter_rows():
        if slot in ("QB1", "QB2"):
            qb[(g, tm, k)] = qb.get((g, tm, k), 0) + c
        elif slot not in AV_SLOTS:
            act[(g, tm, k)] = act.get((g, tm, k), 0) + c
    depth = np.array([s_ not in AV_SLOTS and s_ not in ("QB1", "QB2") for s_ in SL_])
    rows = []
    for g, tm, so, season in out.select("game_id", "team", "slot", "season").iter_rows():
        u = us.get((g, tm))
        if u is None:
            continue
        k_out = SL_.index(so)
        for kind, key in ((0, "car"), (1, "tgt")):
            nb = np.array([bt.get((g, tm, kind, b), 0) for b in range(4)], float)
            if nb.sum() == 0:
                continue
            w = (nb / nb.sum()) @ u[key]
            w[:2] = 0                # QB touches left out: replacement is about the out player's position, and
            if w.sum() <= 0:         # QB carries in RB-absence games ran below the shares (not a next-man-up effect)
                continue
            w = w / w.sum()
            n_ = nb.sum() - qb.get((g, tm, kind), 0)
            if n_ <= 0:
                continue
            rows.append((g, tm, int(season), so, GROUP[so], kind, n_, w[k_out], w[depth].sum(), act.get((g, tm, kind), 0) / n_))
    d = pl.DataFrame(rows, schema=["game_id", "team", "season", "slot", "grp", "kind", "n", "his", "depth", "act_depth"], orient="row")
    return d.with_columns(key=pl.when(pl.col("grp") == "RB").then(pl.col("slot")).otherwise(pl.col("grp")))


R_KEYS = ("RB1", "RB2", "WR", "TE")     # RB1 and RB2 apart: RB1 out -> RB2 takes about his proportional part,
                                        # RB2 out -> RB3 takes more (2019-22 data; group-level r also reported)


def _pred_depth(d: pl.DataFrame, r: float) -> np.ndarray:
    his, dep = d["his"].to_numpy(), d["depth"].to_numpy()
    return (dep + r * his) / (1 - (1 - r) * his)


def redistribution(x: pl.DataFrame, log=print, keys=R_KEYS) -> dict:
    """Per key (RB1, RB2, WR, TE; or groups): replace share r fit on 2019-22 so that the depth share of non-QB
    touches (carries + targets, touch weighted) in games with an inactive slot player matches; 2023-24 checked.
    r in [0, 1]. The engine holds the QB share fixed when a slot player is out (QB carries don't scale up)."""
    rows = _absence_rows(x)
    res = {}
    for g in keys:
        d = rows.filter(pl.col("grp" if tuple(keys) == GROUPS else "key") == g)
        tr, ck = d.filter(pl.col("season").is_in(list(FIT))), d.filter(pl.col("season").is_in(list(CHECK)))
        _WF.record("availability", tr["season"].to_numpy())   # data coverage (split only)
        gap = lambda dd, r: float((dd["n"].to_numpy() * (_pred_depth(dd, r) - dd["act_depth"].to_numpy())).sum())
        lo, hi = 0.0, 1.0
        if gap(tr, 1.0) < 0:
            r = 1.0
        elif gap(tr, 0.0) > 0:
            r = 0.0
        else:
            for _ in range(50):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if gap(tr, mid) < 0 else (lo, mid)
            r = (lo + hi) / 2
        # empty sets (a walk-forward split's one check season can have none for a group): nan, diagnostics only
        m = lambda dd, r_: float(np.average(_pred_depth(dd, r_), weights=dd["n"].to_numpy())) if dd["n"].sum() > 0 else float("nan")
        a = lambda dd: float(np.average(dd["act_depth"].to_numpy(), weights=dd["n"].to_numpy())) if dd["n"].sum() > 0 else float("nan")
        res[g] = {"r": r, "n_fit": tr.height // 1, "n_check": ck.height,
                  "fit": (m(tr, 0.0), m(tr, r), a(tr)), "check": (m(ck, 0.0), m(ck, r), a(ck)),
                  "by_kind": {k: (m(dd, 0.0), m(dd, r), a(dd)) for k in (0, 1)
                              for dd in [d.filter(pl.col("kind") == k)] if dd.height}}
        log(f"{g}: r = {r:.3f} (team-game x kind rows 2019-22 {tr.height}, 2023-24 {ck.height}); depth share proportional / "
            f"with r / actual: 2019-22 {res[g]['fit'][0]:.3f} / {res[g]['fit'][1]:.3f} / {res[g]['fit'][2]:.3f}; "
            f"2023-24 {res[g]['check'][0]:.3f} / {res[g]['check'][1]:.3f} / {res[g]['check'][2]:.3f}")
    return res


def config(section: str = "availability") -> dict | None:
    return tomllib.loads(S3_CFG.read_text()).get(section)


def game_inputs(games: pl.DataFrame, roles_path=None, section: str = "availability") -> dict:
    """(game_id, team) -> (p_active (14,), hazard (14,)) from the final injury report of the game's week; slots
    not modelled (QBs, RB3+, WR4+, TE2+) are always active with hazard 0. section: "availability" (backtests,
    fit 2019-22) or "availability_live" (forward v2.1, 2019-24 without 2021)."""
    av, qa = config(section), tomllib.loads(S3_CFG.read_text())["q_active"]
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


def repl_matrix(section: str = "availability") -> np.ndarray:
    """(14, 14) engine3 usage["repl"]: row k (an availability slot) has its replace share at its depth slot
    (replace_<slot> if given, else the group's replace)."""
    av = config(section)
    M = np.zeros((len(SLOTS), len(SLOTS)))
    if not av.get("replace_used", True):        # proportional (QB shares fixed): r recorded but not used
        return M
    for sl in AV_SLOTS:
        a = av[GROUP[sl]]
        M[SLOTS.index(sl), SLOTS.index(DEPTH[GROUP[sl]])] = a.get(f"replace_{sl}", a.get("replace", 0.0))
    return M


def draw_exit(p_active: np.ndarray, hazard: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """(n, 14) team plays after which each slot player is out: 0 = inactive, inf = whole game."""
    u0, u1 = rng.random((n, len(p_active))), rng.random((n, len(p_active)))
    with np.errstate(divide="ignore"):
        k = np.where(hazard > 0, np.floor(np.log(u1) / np.log1p(-np.minimum(hazard, 0.999))), np.inf)
    return np.where(u0 >= p_active, 0.0, k)


def _section(raw: str, name: str, lines: list[str]) -> str:
    """Replace [name] in the config text (or append it), keeping every other section."""
    NL = chr(10)
    head = NL + f"[{name}]" + NL
    if head in raw:
        pre, post = raw.split(head, 1)
        nxt = post.find(NL + "[")
        rest = post[nxt:] if nxt >= 0 else ""
        return pre.rstrip(NL) + NL + NL + NL.join(lines[1:]) + NL + rest
    return raw.rstrip(NL) + NL + NL.join(lines) + NL


def _rp(redist, g) -> str:
    if not redist:
        return ""
    if g in redist:
        return f", replace = {redist[g]['r']:.3f}"
    return "".join(f", replace_{k} = {redist[k]['r']:.3f}" for k in redist if k.startswith(g))


def write(res: dict, check: dict, live: dict, redist: dict | None = None) -> None:
    raw = S3_CFG.read_text()
    today = dt.date.today().isoformat()
    lines = ["", "[availability]",
             "# Non-QB availability (stage3/availability.py): per group, in-game exit hazard per team offensive play",
             f"# (injury-evidenced early stops before {EXIT_WINDOW:.0%} of the team's plays, constant hazard) and P(inactive |",
             "# no game status on the final report). Questionable players use [q_active]. Fit 2019-22, checked 2023-24;",
             "# player-games on the COVID list (weekly rosters R59) that week or the next are left out (user 2026-12-05).",
             "# replace = share of an out player's touches given to the next man up at his position (RB3 / WR4 / TE2);",
             "# the rest goes to the other non-QB players in proportion (QB shares held fixed). RB1 and RB2 have their",
             "# own replace (fit 2019-22 on games with one slot player inactive). Used by the backtests (walk-forward).",
             f'fit_date = "{today}"', f"fit_seasons = {list(FIT)}", f"exit_window = {EXIT_WINDOW}",
             "# replace_used = false: on known-out games (stage3/known_out.py, 2026-12-05) replacement did not beat",
             "# proportional by 1 SE for RB1 / RB2 and lost for WR / TE, so the engine uses proportional (user rule).",
             f"replace_used = {str(REPLACE_USED).lower()}"]
    for g in GROUPS:
        r, c = res[g], check[g]
        rp = _rp(redist, g)
        lines.append(f"{g} = {{ hazard = {r['hazard']:.6f}, p_inactive_none = {r['p_inactive_none']:.4f}{rp} }}   "
                     f"# 2019-22 exits {r['exits']} / {r['player_games']}, P(exit) per game {r['p_exit_game']:.3f}; "
                     f"2023-24 hazard {c['hazard']:.6f}, P(inactive | none) {c['p_inactive_none']:.4f}")
    raw = _section(raw, "availability", lines)
    lines = ["", "[availability_live]",
             "# Same model for the forward track (a future v2.1 tag only): refit on 2019-24 without 2021 (user 2026-12-05),",
             "# COVID-list player-games left out; replace as fit on 2019-22.",
             f'fit_date = "{today}"', f"fit_seasons = {list(LIVE)}", f"exit_window = {EXIT_WINDOW}",
             f"replace_used = {str(REPLACE_USED).lower()}"]
    for g in GROUPS:
        r = live[g]
        rp = _rp(redist, g)
        lines.append(f"{g} = {{ hazard = {r['hazard']:.6f}, p_inactive_none = {r['p_inactive_none']:.4f}{rp} }}   "
                     f"# exits {r['exits']} / {r['player_games']}, P(exit) per game {r['p_exit_game']:.3f}")
    S3_CFG.write_text(_section(raw, "availability_live", lines))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    x = slot_games(FIT + CHECK)
    tr, ck = x.filter(pl.col("season").is_in(list(FIT))), x.filter(pl.col("season").is_in(list(CHECK)))
    _WF.record("availability", tr["season"].to_numpy())   # data coverage (split only)
    r, c = fit(tr), fit(ck)
    r0 = fit(tr, drop_covid=False)
    lv = fit(x.filter(pl.col("season").is_in(list(LIVE))))
    print(f"COVID-list player-games left out: 2019-22 {int(tr['covid'].sum())} (inactive {int((tr['covid'] & ~tr['active']).sum())}, "
          f"exits {int((tr['covid'] & tr['exit']).sum())}); 2023-24 {int(ck['covid'].sum())}")
    print("rates (hazard x 1e4 / P(exit) per game / P(inactive | none)): 2019-22 all -> COVID out | 2023-24 | live 2019-24 w/o 2021")
    for g in GROUPS:
        f_ = lambda d: f"{d[g]['hazard'] * 1e4:.2f} / {d[g]['p_exit_game']:.3f} / {d[g]['p_inactive_none']:.4f}"
        print(f"  {g}: {f_(r0)} -> {f_(r)} | {f_(c)} | {f_(lv)}")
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
        f_ = fit(x.filter(pl.col("season") == yr))   # COVID list out
        print(f"  {yr}: " + ", ".join(f"{g} {f_[g]['hazard'] * 1e4:.2f} / {f_[g]['p_inactive_none']:.3f}" for g in GROUPS))
    if a.write:
        write(r, c, lv, redistribution(x))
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


def _rates_table() -> list[str]:
    x = slot_games(FIT + CHECK)
    tr, ck = x.filter(pl.col("season").is_in(list(FIT))), x.filter(pl.col("season").is_in(list(CHECK)))
    _WF.record("availability", tr["season"].to_numpy())   # data coverage (split only)
    r0, r1, c = fit(tr, drop_covid=False), fit(tr), fit(ck)
    lv = fit(x.filter(pl.col("season").is_in(list(LIVE))))
    md = [f"COVID-list player-games (weekly rosters {COVID_ABBR}, that week or the next) left out of the fits: "
          f"{int(tr['covid'].sum())} in 2019-22 ({int((tr['covid'] & ~tr['active']).sum())} inactive, "
          f"{int((tr['covid'] & tr['exit']).sum())} exits), none in 2023-24. P(exit) per game at 63 team plays.", "",
          "| group | exit hazard x 1e4: 2019-22 all -> COVID out | 2023-24 | live (2019-24 w/o 2021) | P(exit) per game | "
          "P(inactive / no status): 2019-22 all -> COVID out | 2023-24 | live |",
          "|---|---|---:|---:|---|---|---:|---:|"]
    pe = lambda h: 1 - (1 - h) ** 63
    for g in GROUPS:
        md.append(f"| {g} | {r0[g]['hazard'] * 1e4:.2f} -> {r1[g]['hazard'] * 1e4:.2f} | {c[g]['hazard'] * 1e4:.2f} | "
                  f"{lv[g]['hazard'] * 1e4:.2f} | {pe(r0[g]['hazard']):.3f} -> {pe(r1[g]['hazard']):.3f} (live {pe(lv[g]['hazard']):.3f}) | "
                  f"{r0[g]['p_inactive_none']:.4f} -> {r1[g]['p_inactive_none']:.4f} | {c[g]['p_inactive_none']:.4f} | "
                  f"{lv[g]['p_inactive_none']:.4f} |")
    red = redistribution(x, log=lambda *a: None)
    md += ["", "## Replacement redistribution (fit 2019-22, check 2023-24)", "",
           f"An out player's share x r goes to the next man up ({', '.join(f'{g} -> {d}' for g, d in DEPTH.items())}), the "
           "rest to everyone in proportion (his on-field weight the same way). r per group fit so the depth share of "
           "non-QB touches (all slots outside the QBs and RB1-2 / WR1-3 / TE1; carries + targets, touch weighted) in team-games "
           "with one slot player inactive at kickoff matches; r capped at 1.", "",
           "| out | r | rows fit / check | depth share 2019-22: proportional / with r / actual | 2023-24: proportional / with r / actual |",
           "|---|---:|---|---|---|"]
    rg = redistribution(x, log=lambda *a: None, keys=GROUPS)
    red = {**red, "RB (one r, not used)": rg["RB"]}
    for g, q in red.items():
        md.append(f"| {g} | {q['r']:.3f} | {q['n_fit']} / {q['n_check']} | {q['fit'][0]:.3f} / {q['fit'][1]:.3f} / {q['fit'][2]:.3f} | "
                  f"{q['check'][0]:.3f} / {q['check'][1]:.3f} / {q['check'][2]:.3f} |")
    return md


TEAMMATES = [("RB1", ["RB2_rush_att", "RB2_carry_share", "RB1_targets"]), ("RB2", ["RB1_rush_att", "RB1_carry_share"]),
             ("WR1", ["WR2_targets", "WR3_targets", "TE1_targets"]), ("WR2", ["WR1_targets", "WR3_targets"]),
             ("WR3", ["WR1_targets", "WR2_targets"]), ("TE1", ["WR1_targets", "WR2_targets", "WR3_targets"])]
OUT_STAT = {"RB1": "RB1_rush_att", "RB2": "RB2_rush_att", "WR1": "WR1_targets", "WR2": "WR2_targets", "WR3": "WR3_targets",
            "TE1": "TE1_targets"}


def report(runtime: str, variants=("plain", "plain_av_prop", "plain_av")) -> list[str]:
    from . import remeasure as RM
    dfs = RM.load(list(variants))
    rng = np.random.default_rng(7)
    per = {lab: ss for lab, ss in (("2019-22", FIT), ("2023-24", CHECK))}
    av = config()
    a0, a1, a2 = variants
    md = [f"# Stage 3 next item 1: non-QB availability, screen re-measure ({dt.date.today().isoformat()})", "",
          f"{a0} = the current Stage 3 model; {a1} = {a0} + availability with proportional redistribution; {a2} = "
          f"availability with replacement redistribution (the candidate). Both availability variants use the "
          f"COVID-out rates and [usage_calibration_av]. Control + QB-change team-games (QB-change group: the changed "
          f"side only), 200 sims per game, common seeds, cached screen anchors. Runtime {runtime}.", "",
          "## Fit (2019-22; 2023-24 check)", ""]
    md += _rates_table()
    md += ["", "Questionable players: [q_active]. In-game exits about evenly spread over the first 60% of team plays. "
           "The backtests use [availability] (2019-22); [availability_live] is for a future forward tag only.", "",
           f"## Props and shares ({a0} -> {a1} -> {a2})", "",
           f"CRPS diff = mean per team-game of {a2} minus the other (negative = {a2} better), with its SE.", "",
           f"| stat | seasons | n | bias | VR | calib. slope | CRPS {a2} - {a0} (SE) | CRPS {a2} - {a1} (SE) |",
           "|---|---|---:|---|---|---|---|---|"]
    flags = []
    for st in R_STATS + T_STATS:
        for lab, ss in per.items():
            m = [RM._sc(_both(dfs, v), st, ss, rng) for v in variants]
            if not all(m):
                continue
            c = [RM._crps_tg(_both(dfs, v), st, ss) for v in variants]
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
    md += RM.availability(dfs, list(variants))
    md += ["## Teammates when a slot player was inactive (2019-24, team-games in the samples)", "",
           f"Mean of the teammate's stat: actual vs sim means. {a1} = proportional, {a2} = replacement.", "",
           f"| out | teammate stat | n | actual | {a0} | {a1} | {a2} |", "|---|---|---:|---:|---:|---:|---:|"]
    for so, stats in TEAMMATES:
        for st in stats:
            vals = []
            for v in variants:
                d = _both(dfs, v)
                out = d.filter((pl.col("stat") == OUT_STAT[so]) & (pl.col("played") == "none")).select("game_id", "team")
                x = d.filter(pl.col("stat") == st).join(out, on=["game_id", "team"], how="inner").filter(
                    pl.col("actual").is_not_null() & pl.col("mean").is_not_nan())
                vals.append(x)
            if vals[0].height < 5:
                continue
            md.append(f"| {so} | {st} | {vals[0].height} | {vals[0]['actual'].mean():.3f} | "
                      + " | ".join(f"{q['mean'].mean():.3f}" for q in vals) + " |")
    md += ["", "## Anytime TD (predicted vs actual by bin; * = beyond 1 SE)", ""]
    for sl in ("RB1", "RB2", "WR1", "TE1"):
        for lab, ss in per.items():
            for v in (a0, a2):
                _, p, y = RM.td_table(_both(dfs, v), f"{sl}_anytd", ss)
                bs = float(np.mean((p - y) ** 2))
                bins = []
                for lo, hi in zip(RM.TD_BINS[:-1], RM.TD_BINS[1:]):
                    m_ = (p >= lo) & (p < hi)
                    if m_.sum() >= 10:
                        se = np.sqrt((p[m_] * (1 - p[m_])).sum()) / m_.sum()
                        z = (y[m_].mean() - p[m_].mean()) / se
                        bins.append(f"{lo:.1f}: {p[m_].mean():.2f}/{y[m_].mean():.2f}{'*' if abs(z) > 1 else ''}")
                md.append(f"{'- ' if v == a0 else '  - '}{sl} {lab} {v}: Brier {bs:.4f}, mean {p.mean():.3f} vs {y.mean():.3f}; "
                          + ", ".join(bins))
    return md


def write_report(runtime: str) -> None:
    REPORT.write_text(chr(10).join(report(runtime)) + chr(10))
    print(f"wrote {REPORT}")
