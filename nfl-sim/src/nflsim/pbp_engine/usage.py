"""Depth-slot usage, real vs sim: on-field snaps, carries and targets by slot (RB1-3, FB, WR1-5, TE1-3),
overall and by situation (see features.usage_situ). A standing Stage 1 check run by validate.py."""
from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

from . import data as D
from .features import N_US, USAGE_SITU_NAMES, usage_situ
from .fit import SLOTS, slot_of, slot_ranks

USE_SLOTS = list(range(2, len(SLOTS)))           # RB1 .. TE3 (on-field snaps)
CARRY_SLOTS = list(range(len(SLOTS)))            # carries include QB1/QB2 (sneaks, designed runs)
TOL_SNAP = 0.06      # on-field share, absolute
TOL_SHARE = 0.06     # carry / target share, absolute
MIN_N = 400          # real events in a situation before a slot can be flagged


def slot_maps(game_ids) -> tuple[dict, dict]:
    roles = pl.read_parquet(D.PROCESSED / "roles.parquet").filter(pl.col("game_id").is_in(list(game_ids)))
    rk = slot_ranks(roles)
    pg = pl.read_parquet(D.PROCESSED / "player_games.parquet").select("player_id", "position").drop_nulls().unique("player_id")
    return rk, dict(zip(pg["player_id"], pg["position"]))


def real_usage(as_of: dt.date, n_seasons: int = 3) -> dict:
    """Counts: snaps[situ], on[situ, slot], carries[situ, slot], targets[situ, slot]."""
    d = D.load_pbp(as_of, n_seasons).sort(["game_id", "play_id"])
    part = D.load_participation(sorted(d["season"].unique().to_list()))
    d = d.join(part, on=["game_id", "play_id"], how="left")
    d = d.filter(pl.col("kind").is_in(["pass", "run"]) & pl.col("down").is_not_null() & ~pl.col("two_pt")
                 & (pl.col("aborted_play").fill_null(0) == 0))
    rk, pos_of = slot_maps(d["game_id"].unique())

    def sl(g, p):
        return rk.get((g, p), slot_of(pos_of.get(p), 9)) if p is not None else -1

    us = usage_situ(*(d[c].to_numpy() for c in ("qtr", "clock", "sd", "down", "togo", "yl")))
    out = {k: np.zeros((N_US, len(SLOTS))) for k in ("on", "carries", "targets")}
    out["snaps"] = np.zeros(N_US)
    gid = d["game_id"].to_list()
    for k, ids in enumerate(d["offense_players"].to_list()):
        if not ids:
            continue
        s = {sl(gid[k], p) for p in ids.split(";")} - {-1}
        out["snaps"][us[k]] += 1
        for x in s:
            out["on"][us[k], x] += 1
    run = (d["kind"] == "run").to_numpy() & (d["qb_scramble"].fill_null(0) == 0).to_numpy()
    rus = d["rusher_player_id"].to_list()
    for k in np.where(run & d["rusher_player_id"].is_not_null().to_numpy())[0]:
        x = sl(gid[k], rus[k])
        if x >= 0:
            out["carries"][us[k], x] += 1
    tg = d["receiver_player_id"].to_list()
    for k in np.where((d["kind"] == "pass").to_numpy() & (d["sack"] == 0).to_numpy())[0]:
        if tg[k] is not None:
            x = sl(gid[k], tg[k])
            if x >= 0:
                out["targets"][us[k], x] += 1
    return out


def sim_usage(rows: np.ndarray) -> dict:
    """rows from SimResult.usage: [kind (0 snap, 1 carry, 2 target), situ, value (on-field bitmask or slot)]."""
    out = {k: np.zeros((N_US, len(SLOTS))) for k in ("on", "carries", "targets")}
    out["snaps"] = np.zeros(N_US)
    kind, us, v = rows[:, 0].astype(int), rows[:, 1].astype(int), rows[:, 2].astype(np.int64)
    s = kind == 0
    out["snaps"] = np.bincount(us[s], minlength=N_US).astype(float)
    bits = (v[s][:, None] >> np.arange(len(SLOTS))[None, :]) & 1
    np.add.at(out["on"], us[s], bits)
    for k, nm in ((1, "carries"), (2, "targets")):
        m = kind == k
        np.add.at(out[nm], (us[m], v[m]), 1)
    return out


def report(R: dict, S: dict) -> tuple[list[str], list[str]]:
    flags = []
    out = ["\n### Depth-slot usage (real / sim)\n",
           "Slots come from each team's pregame depth chart (players not on it take the last slot of their "
           "position). Situations, first match wins: blowout (Q4 margin 17+, or 2nd half 24+) > two-minute drill "
           "(last 2:00 of Q2, or of Q4 when down 1-16 or tied) > goal line / short yardage (ball at the 2 or "
           "closer, or 3rd/4th & 1) > red zone > 3rd/4th down > early downs.\n"]

    def table(title, key, slots, denom_key=None):
        out.extend([f"\n#### {title}\n", "| Situation | " + " | ".join(SLOTS[x] for x in slots) + " | Real n |",
                    "|---|" + "---:|" * (len(slots) + 1)])
        rows = [("all", slice(None))] + [(n, k) for k, n in enumerate(USAGE_SITU_NAMES)]
        for nm, k in rows:
            a, b = R[key][k], S[key][k]
            if a.ndim == 2:
                a, b = a.sum(0), b.sum(0)
            if denom_key:
                na, nb = R[denom_key][k], S[denom_key][k]
                na, nb = np.sum(na), np.sum(nb)
            else:
                na, nb = a.sum(), b.sum()
            ra, rb = a / max(na, 1), b / max(nb, 1)
            tol = TOL_SNAP if denom_key else TOL_SHARE
            for x in slots:
                if na >= MIN_N and abs(ra[x] - rb[x]) > tol:
                    flags.append(f"{title.split(' (')[0]}, {nm}, {SLOTS[x]}: real {ra[x]:.0%}, sim {rb[x]:.0%}")
            cells = [f"{ra[x]:.0%} / {rb[x]:.0%}" + (" ⚠" if na >= MIN_N and abs(ra[x] - rb[x]) > tol else "")
                     for x in slots]
            out.append(f"| {nm} | " + " | ".join(cells) + f" | {int(na)} |")

    table("On the field (share of the offense's snaps)", "on", USE_SLOTS, "snaps")
    table("Carries (share of the team's carries, scrambles excluded)", "carries", [0, 1, 2, 3, 4, 5, 6, 7, 11, 12])
    table("Targets (share of the team's targets)", "targets", USE_SLOTS)
    out.append(f"\n⚠ = off by more than {TOL_SNAP:.0%} (snaps) or {TOL_SHARE:.0%} (carries, targets) in a situation "
               f"with {MIN_N}+ real plays.")
    return out, flags
