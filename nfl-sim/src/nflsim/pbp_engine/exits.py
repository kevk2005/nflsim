"""Players leaving a game early, by cause: rest in blowouts, in-game injury, benching.

nflverse doesn't say why a player stopped playing, so the cause is inferred from the moment he left
(see ``classify``). Each cause gets its own hazard with its own drivers:

  rest     per snap, only in lopsided games late (margin band x time band). Mostly the leading team.
  injury   per play the player was involved in, by what he did on it (sacked, ran, pressured, clean).
           Any score, any time: this is the only cause in close games, so close-game exits stay rare.
  benching per snap, only when trailing in the 2nd half after the player's own turnovers.

Stage 1 fits it for the starting QB. The same structure (exposure snaps, involvement types, cause
rules, three hazards) is meant to be reused for RB/WR/TE in Stage 3 with their own involvement types.
"""
from __future__ import annotations

import numpy as np
import polars as pl

CAUSES = ["rest", "injury", "bench"]
MARGIN_BIN_NAMES = ["close (0-3)", "one score (4-8)", "two scores (9-16)", "17+"]

# rest: offense margin band x time band
REST_MARGIN = ["down 24+", "down 17-23", "up 17-23", "up 24+"]
REST_TIME = ["Q3 last 5:00", "Q4 15:00-8:01", "Q4 8:00-0:00"]
# involvement types for the QB's last play (injury hazard)
QB_PLAY_TYPES = ["sacked", "ran (scramble or designed run)", "pressured dropback", "clean dropback"]
# benching: trailing margin band x the QB's turnovers so far
BENCH_MARGIN = ["down 9-16", "down 17+"]
BENCH_TOV = ["1 turnover", "2+ turnovers"]


def margin_bin(sd) -> np.ndarray:
    return np.digitize(np.abs(np.asarray(sd, float)), [4, 9, 17])


def rest_cell(sd, qtr, clock) -> np.ndarray:
    """-1 outside the rest window, else margin band * 3 + time band."""
    sd, qtr, clock = (np.asarray(x, float) for x in (sd, qtr, clock))
    mb = np.where(sd <= -24, 0, np.where(sd <= -17, 1, np.where(sd >= 24, 3, np.where(sd >= 17, 2, -1))))
    tb = np.where((qtr == 3) & (clock <= 300), 0, np.where((qtr == 4) & (clock > 480), 1,
                                                           np.where(qtr == 4, 2, -1)))
    return np.where((mb >= 0) & (tb >= 0), mb * 3 + tb, -1)


def bench_cell(sd, qtr, tov) -> np.ndarray:
    sd, qtr, tov = (np.asarray(x, float) for x in (sd, qtr, tov))
    mb = np.where(sd <= -17, 1, np.where(sd <= -9, 0, -1))
    tb = np.where(tov >= 2, 1, np.where(tov >= 1, 0, -1))
    return np.where((mb >= 0) & (tb >= 0) & (qtr >= 3), mb * 2 + tb, -1)


def classify(sd, qtr, clock, injured_text, tov) -> np.ndarray:
    """Cause of an exit (0 rest, 1 injury, 2 bench) from the state when the player left.

    - the play-by-play text says he was injured on one of his last plays -> injury
    - lopsided (17+) in Q4 or the last 5:00 of Q3: leading -> rest; trailing -> benching if he had a
      turnover, else rest
    - trailing by 9+ in the 2nd half after his own turnover -> benching
    - anything else (close or competitive games, early exits) -> injury
    """
    sd, qtr, clock, tov = (np.asarray(x, float) for x in (sd, qtr, clock, tov))
    inj = np.asarray(injured_text, bool)
    late_blow = (np.abs(sd) >= 17) & ((qtr >= 4) | ((qtr == 3) & (clock <= 300)))
    out = np.ones(len(sd), int)
    out[late_blow & (sd > 0)] = 0
    out[late_blow & (sd < 0) & (tov == 0)] = 0
    out[late_blow & (sd < 0) & (tov >= 1)] = 2
    out[~late_blow & (sd <= -9) & (qtr >= 3) & (tov >= 1)] = 2
    out[inj] = 1
    return out


def _rate(k, n, prior, a):
    return (k + a * prior) / (n + a) if n + a > 0 else prior


def fit_qb_exits(d: pl.DataFrame, roles: pl.DataFrame) -> dict:
    """Fit the three QB exit hazards on real games (backup starts excluded).

    ``d``: labelled play-by-play (with participation's ``was_pressure`` if available).
    ``roles``: pregame depth charts (game_id, team, player_id, position, rank).
    """
    d = d.sort(["game_id", "play_id"])
    qb1 = (roles.filter((pl.col("position") == "QB") & (pl.col("rank") == 1))
           .select("game_id", pl.col("team").alias("posteam"), pl.col("player_id").alias("depth_qb1"))
           .unique(["game_id", "posteam"]))
    sn = d.filter(pl.col("kind").is_in(["pass", "run"]) & pl.col("posteam").is_not_null() & ~pl.col("two_pt"))
    db = sn.filter((pl.col("qb_dropback") == 1) & pl.col("passer_player_id").is_not_null())
    first = (db.group_by(["game_id", "posteam"]).agg(starter=pl.col("passer_player_id").first(),
                                                     sname=pl.col("passer_player_name").first())
             .join(qb1, on=["game_id", "posteam"], how="left")
             .with_columns(backup_start=(pl.col("starter") != pl.col("depth_qb1")).fill_null(False)))
    n_backup_starts = int(first["backup_start"].sum())
    first = first.filter(~pl.col("backup_start"))
    sn = sn.join(first.select("game_id", "posteam", "starter", "sname"), on=["game_id", "posteam"])
    pres = pl.col("was_pressure").fill_null(False) if "was_pressure" in sn.columns else pl.lit(False)
    sn = sn.with_columns(
        by_starter=((pl.col("passer_player_id") == pl.col("starter")).fill_null(False)
                    | (pl.col("rusher_player_id") == pl.col("starter")).fill_null(False)),
        other_db=((pl.col("qb_dropback") == 1) & pl.col("passer_player_id").is_not_null()
                  & (pl.col("passer_player_id") != pl.col("starter"))),
        ptype=pl.when(pl.col("sack") == 1).then(0)
        .when((pl.col("qb_scramble") == 1) | (pl.col("rusher_player_id") == pl.col("starter"))).then(1)
        .when(pres).then(2).otherwise(3),
        tov=(pl.col("interception").fill_null(0) + ((pl.col("fumble_lost").fill_null(0) == 1)
                                                    & (pl.col("fumbled_1_player_id") == pl.col("starter")).fill_null(False)).cast(int)),
    )
    last = sn.filter(pl.col("by_starter")).group_by(["game_id", "posteam"]).agg(last_play=pl.col("play_id").max())
    sn = sn.join(last, on=["game_id", "posteam"], how="left")
    n_after = (sn.filter((pl.col("play_id") > pl.col("last_play")) & pl.col("other_db"))
               .group_by(["game_id", "posteam"]).agg(n_after=pl.len()))
    sn = sn.join(n_after, on=["game_id", "posteam"], how="left").with_columns(
        exited=pl.col("n_after").fill_null(0) >= 3)
    # starter turnovers so far (inclusive of the current play) for the bench state
    sn = sn.with_columns(tov_sofar=(pl.col("tov") * pl.col("by_starter").cast(int)).cum_sum().over(["game_id", "posteam"]))
    # exposure: snaps with the starter still in (through his last play for exited starters)
    inn = sn.filter(~pl.col("exited") | (pl.col("play_id") <= pl.col("last_play")))
    # exit moments: first snap after his last play
    ex_state = (sn.filter(pl.col("exited") & (pl.col("play_id") > pl.col("last_play")))
                .group_by(["game_id", "posteam"]).agg(pl.col("sd").first(), pl.col("qtr").first(),
                                                      pl.col("clock").first(), pl.col("tov_sofar").first()))
    lp = (sn.filter(pl.col("exited") & pl.col("by_starter")).group_by(["game_id", "posteam"])
          .agg(ld=pl.col("desc").tail(3), sname=pl.col("sname").first(), ptype=pl.col("ptype").last()))
    ex = ex_state.join(lp, on=["game_id", "posteam"])
    inj_text = np.array([any((nm or "~") in (x or "") and "injured" in (x or "") for x in ld)
                         for nm, ld in zip(ex["sname"], ex["ld"])])
    cause = classify(ex["sd"], ex["qtr"], ex["clock"], inj_text, ex["tov_sofar"])
    tg = first.height
    out: dict = {"n_team_games": tg, "n_backup_starts_excluded": n_backup_starts, "n_exits": int(len(cause)),
                 "n_by_cause": {c: int((cause == k).sum()) for k, c in enumerate(CAUSES)},
                 "n_injury_from_text": int(inj_text.sum())}
    # ---- rest: exits / exposure snaps per cell (smoothed toward the margin band's rate)
    rc_in = rest_cell(inn["sd"], inn["qtr"], inn["clock"])
    rc_ex = rest_cell(ex["sd"], ex["qtr"], ex["clock"])
    k = np.bincount(rc_ex[(cause == 0) & (rc_ex >= 0)], minlength=12).astype(float)
    n = np.bincount(rc_in[rc_in >= 0], minlength=12).astype(float)
    rest = np.zeros(12)
    for mb in range(4):
        sl = slice(mb * 3, mb * 3 + 3)
        prior = k[sl].sum() / max(n[sl].sum(), 1)
        rest[sl] = [_rate(k[j], n[j], prior, 200) for j in range(mb * 3, mb * 3 + 3)]
    out["rest"] = {"hazard_per_snap": np.round(rest.reshape(4, 3), 6).tolist(), "margin": REST_MARGIN,
                   "time": REST_TIME, "exits": k.reshape(4, 3).astype(int).tolist(),
                   "snaps": n.reshape(4, 3).astype(int).tolist(),
                   "note": "per offensive snap with the starter in; 0 outside lopsided late-game states"}
    # ---- injury: per starter play, by what he did on his last play before leaving
    st_plays = inn.filter(pl.col("by_starter"))
    n_t = np.bincount(st_plays["ptype"].to_numpy(), minlength=4).astype(float)
    k_t = np.bincount(ex["ptype"].to_numpy()[cause == 1], minlength=4).astype(float)
    prior = k_t.sum() / n_t.sum()
    inj = [_rate(k_t[j], n_t[j], prior, 2000) for j in range(4)]
    out["injury"] = {"hazard_per_play": np.round(inj, 7).tolist(), "types": QB_PLAY_TYPES,
                     "exits": k_t.astype(int).tolist(), "plays": n_t.astype(int).tolist(),
                     "note": "applied once after each play the starter is involved in; any score, any time"}
    # ---- benching: trailing in the 2nd half after his own turnovers
    bc_in = bench_cell(inn["sd"], inn["qtr"], inn["tov_sofar"])
    bc_ex = bench_cell(ex["sd"], ex["qtr"], ex["tov_sofar"])
    kb = np.bincount(bc_ex[(cause == 2) & (bc_ex >= 0)], minlength=4).astype(float)
    nb = np.bincount(bc_in[bc_in >= 0], minlength=4).astype(float)
    pb = kb.sum() / max(nb.sum(), 1)
    out["bench"] = {"hazard_per_snap": np.round([_rate(kb[j], nb[j], pb, 300) for j in range(4)], 6).tolist(),
                    "margin": BENCH_MARGIN, "turnovers": BENCH_TOV, "exits": kb.astype(int).tolist(),
                    "snaps": nb.astype(int).tolist(), "note": "per offensive snap; 2nd half only"}
    # ---- real summary for the report (per team-game)
    mb = margin_bin(ex["sd"])
    tab = np.zeros((3, 4, 5))
    np.add.at(tab, (cause, mb, np.clip(ex["qtr"].to_numpy().astype(int), 1, 5) - 1), 1)
    out["real_exits_by_cause_margin_qtr"] = tab.astype(int).tolist()
    # backup share of pass attempts (backup starts excluded): permanent exits only, and any relief
    att = sn.filter((pl.col("kind") == "pass") & (pl.col("sack") == 0) & pl.col("passer_player_id").is_not_null())
    other = att["passer_player_id"] != att["starter"]
    perm = other & att["exited"] & (att["play_id"] > att["last_play"])
    out["real_backup_att_share"] = round(float(other.mean()), 5)
    out["real_backup_att_share_permanent"] = round(float(perm.mean()), 5)
    return out


class ExitModel:
    """Engine side of the exit hazards (fitted tables from config)."""

    def __init__(self, c: dict):
        self.rest = np.asarray(c["rest"]["hazard_per_snap"]).ravel()
        self.injury = np.asarray(c["injury"]["hazard_per_play"])
        self.bench = np.asarray(c["bench"]["hazard_per_snap"])

    def snap_hazards(self, sd, qtr, clock, tov) -> tuple[np.ndarray, np.ndarray]:
        rc = rest_cell(sd, qtr, clock)
        bc = bench_cell(sd, qtr, tov)
        return np.where(rc >= 0, self.rest[np.maximum(rc, 0)], 0.0), np.where(bc >= 0, self.bench[np.maximum(bc, 0)], 0.0)

    def play_hazard(self, ptype) -> np.ndarray:
        return self.injury[np.asarray(ptype, int)]


def exits_report(c: dict, r) -> tuple[list[str], list[str]]:
    """Real (from the fit) vs sim starting-QB exits. ``c`` = config["qb_exit"], ``r`` = SimResult."""
    from .engine import PS, QB2
    tg_r, tg_s = c["n_team_games"], 2 * len(r.score)
    R = np.asarray(c["real_exits_by_cause_margin_qtr"], float) / tg_r
    S = r.diag.get("qb_exit", np.zeros((3, 4, 5))) / tg_s
    att = r.player[..., PS["pass_att"]]
    bk = float(att[..., QB2].sum() / max(att.sum(), 1))
    flags = []
    out = ["\n### Starting-QB exits by cause (real / sim, per team-game)\n",
           f"Real: {tg_r} team-games, 2023-25; the {c['n_backup_starts_excluded']} games a backup started from "
           f"kickoff are left out. {c['n_exits']} exits (starter's last snap, then the other QB threw 3+ passes). "
           "Margin and quarter are at the time he left.\n",
           "| Cause | " + " | ".join(MARGIN_BIN_NAMES) + " | All |", "|---|" + "---:|" * 5]
    for k, nm in enumerate(CAUSES + ["all"]):
        a = R.sum(2) if k == 3 else R[k].sum(1)[None]
        b = S.sum(2) if k == 3 else S[k].sum(1)[None]
        a, b = a.sum(0), b.sum(0)
        out.append(f"| {nm} | " + " | ".join(f"{x:.4f} / {y:.4f}" for x, y in zip(a, b)) + f" | {a.sum():.4f} / {b.sum():.4f} |")
    q = ["Q1", "Q2", "Q3", "Q4", "OT"]
    out += ["\n| Quarter | " + " | ".join(q) + " |", "|---|" + "---:|" * 5,
            "| exits | " + " | ".join(f"{x:.4f} / {y:.4f}" for x, y in zip(R.sum((0, 1)), S.sum((0, 1)))) + " |"]
    cr, cs = R.sum((0, 2)), S.sum((0, 2))
    out += [f"\nShare of exits in close games (0-3): real {cr[0] / cr.sum():.0%}, sim {cs[0] / cs.sum():.0%}. "
            f"Close-game exits are all injuries in both.",
            f"\nBackup QB share of team pass attempts: real {c['real_backup_att_share_permanent']:.2%} (after a "
            f"permanent exit; {c['real_backup_att_share']:.2%} counting brief relief appearances too), sim {bk:.2%}."]
    if abs(cs.sum() / cr.sum() - 1) > 0.25:
        flags.append(f"QB exits per team-game: real {cr.sum():.3f}, sim {cs.sum():.3f}")
    if abs(bk / c["real_backup_att_share_permanent"] - 1) > 0.25:
        flags.append(f"backup QB pass share: real {c['real_backup_att_share_permanent']:.2%}, sim {bk:.2%}")
    return out, flags
