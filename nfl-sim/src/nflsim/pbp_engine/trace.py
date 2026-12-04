"""Game trace: replay one simulated game from its seed and print every snap.

    python -m nflsim.pbp_engine.trace --seed 7              # whole game, sim 0 of master seed 7
    python -m nflsim.pbp_engine.trace --seed 7 --drive 3    # only the 3rd drive (1-based)
    python -m nflsim.pbp_engine.trace --sim-seed 1234567    # replay a stored per-sim seed exactly
    python -m nflsim.pbp_engine.trace --seed 7 --out trace.txt
    python -m nflsim.pbp_engine.trace --game-id 2026_12_SEA_SF --seed 3   # Stage 2: a real matchup with
                                                     # its walk-forward team ratings and tendencies

Each snap shows the situation, then every decision in order: the probabilities it was drawn from,
the uniform draw, and the result. Players are lineup slots (QB1, RB1, WR2 ...). In Stage 1 every
player and team is league average, so no ratings are loaded; the header says so.
"""
from __future__ import annotations

import argparse
import sys

import numpy as np

from .engine import ALL_SLOTS, PS, TS, Params, simulate
from .rng import sim_seeds


def trace_game(sim_seed: int, params: Params | None = None, ratings=None) -> tuple[list[str], object]:
    P = params or Params()
    r = simulate(seeds=np.array([sim_seed], np.uint64), params=P, trace=True, log_sample=1, ratings=ratings)
    return r.trace[0], r


def split_drives(lines: list[str]) -> list[list[str]]:
    """Drive k = a kickoff / free kick or a run of snaps by one team (with the decisions under them)."""
    drives: list[list[str]] = []
    team = None
    for ln in lines:
        if ln.startswith("[KICKOFF]") or ln.startswith("[FREE KICK]"):
            drives.append([ln])
            team = "kick"
            continue
        if ln.startswith("[SNAP]") or ln.startswith("[PAT]"):
            t = "HOME" if " HOME ball" in ln else "AWAY"
            if ln.startswith("[SNAP]") and t != team:
                drives.append([])
                team = t
            if not drives:
                drives.append([])
        if not drives:
            drives.append([])
        drives[-1].append(ln)
    return [d for d in drives if any(x.startswith("[SNAP]") for x in d)]


def header(P: Params, sim_seed: int, game=None, R=None) -> list[str]:
    m = P.c["meta"]
    if R is None:
        stage, replay = "Stage 1: realistic average football", f"--sim-seed {sim_seed}"
        rat = ["# ratings loaded: none. Every player and team is league average (all rating adjustments = 0)."]
    else:
        from .engine import RCOLS
        stage, replay = "Stage 2: team strength", f"--game-id {game['game_id']} --sim-seed {sim_seed}"
        rat = [f"# game {game['game_id']}: HOME {game['home_team']} vs AWAY {game['away_team']} ({game['gameday']}); "
               "walk-forward team ratings and tendencies (players are league average):"]
        for t, nm in ((0, "HOME"), (1, "AWAY")):
            rat.append(f"#   {nm}: " + ", ".join(f"{c} {R[t, j]:+.3f}" for j, c in enumerate(RCOLS) if c != "home")
                       + f", home {R[t, RCOLS.index('home')]:.0f}")
        rat.append("#   off/def_*: EPA per play vs average (defense: + = allows more); proe/fourth: log-odds; "
                   "pace: runoff normal score (- = faster). Each snap's team line shows the matchup used.")
    return [
        f"# Play-by-play engine trace ({stage})",
        f"# sim seed {sim_seed}  (replay: python -m nflsim.pbp_engine.trace {replay})",
        f"# config fit {m['fit_date']} on seasons {m['seasons']} (data before {m['as_of']}, {m['n_games']} games)",
        *rat,
        "# HOME = team 0, AWAY = team 1. 'opp N' / 'own N' = the opponent's / the offense's N-yard line.",
        "# Each decision line: name: probabilities  draw=u -> result   (result = first option whose",
        "#   cumulative probability exceeds the draw)",
        "",
    ]


def box(r) -> list[str]:
    T, PL = r.team[0], r.player[0]
    out = ["", f"FINAL  HOME {r.score[0, 0]} - AWAY {r.score[0, 1]}" + ("  (OT)" if r.ot[0] else "")]
    for t, nm in [(0, "HOME"), (1, "AWAY")]:
        g = lambda k: T[t, TS[k]]  # noqa: E731
        out.append(f"  {nm}: {g('plays'):.0f} plays, {g('pass_cmp'):.0f}/{g('pass_att'):.0f} "
                   f"{g('pass_yds'):.0f} pass yds, {g('rush_att'):.0f}-{g('rush_yds'):.0f} rushing, "
                   f"{g('ints'):.0f} INT, {g('fumbles_lost'):.0f} fum lost, {g('sacks'):.0f} sacks, "
                   f"{g('penalties'):.0f}-{g('penalty_yds'):.0f} pen, TO used {g('timeouts'):.0f}")
        for s, sl in enumerate(ALL_SLOTS):
            v = PL[t, s]
            if v.any():
                bits = []
                if v[PS["pass_att"]]:
                    bits.append(f"{v[PS['pass_cmp']]:.0f}/{v[PS['pass_att']]:.0f} {v[PS['pass_yds']]:.0f} yds "
                                f"{v[PS['pass_td']]:.0f} TD {v[PS['pass_int']]:.0f} INT")
                if v[PS["rush_att"]]:
                    bits.append(f"{v[PS['rush_att']]:.0f}-{v[PS['rush_yds']]:.0f} rush {v[PS['rush_td']]:.0f} TD")
                if v[PS["targets"]]:
                    bits.append(f"{v[PS['rec']]:.0f}/{v[PS['targets']]:.0f} rec {v[PS['rec_yds']]:.0f} yds "
                                f"{v[PS['rec_td']]:.0f} TD")
                if v[PS["fg_att"]] or v[PS["xp_att"]]:
                    bits.append(f"FG {v[PS['fg_made']]:.0f}/{v[PS['fg_att']]:.0f} XP {v[PS['xp_made']]:.0f}/"
                                f"{v[PS['xp_att']]:.0f}")
                if v[PS["punts"]]:
                    bits.append(f"{v[PS['punts']]:.0f} punts")
                if bits:
                    out.append(f"    {sl:4s} " + "; ".join(bits))
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=0, help="master seed of a run")
    ap.add_argument("--sim", type=int, default=0, help="which sim of that run (0-based)")
    ap.add_argument("--sim-seed", type=int, default=None, help="a stored per-sim seed (overrides --seed/--sim)")
    ap.add_argument("--drive", type=int, default=None, help="print only drive k (1-based)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--game-id", default=None, help="Stage 2: simulate this real game with its walk-forward ratings")
    ap.add_argument("--as-of", default=None, help="with --game-id: ratings use games before this date (default today)")
    a = ap.parse_args(argv)
    sim_seed = a.sim_seed if a.sim_seed is not None else int(sim_seeds(a.seed, 1, offset=a.sim)[0])
    P = Params()
    game, R = None, None
    if a.game_id:
        import datetime as dt

        import polars as pl

        from .stage2 import game_inputs, schedule
        as_of = dt.date.fromisoformat(a.as_of) if a.as_of else dt.date.today()
        g = schedule([int(a.game_id[:4])], types=("REG", "WC", "DIV", "CON", "SB"), played=False).filter(
            pl.col("game_id") == a.game_id)
        if g.height != 1:
            sys.exit(f"game {a.game_id} not found")
        Rg, _ = game_inputs(g, P.c, as_of)
        R, game = Rg[0], g.row(0, named=True)
    lines, r = trace_game(sim_seed, P, ratings=R)
    body = lines
    if a.drive is not None:
        dr = split_drives(lines)
        if not 1 <= a.drive <= len(dr):
            sys.exit(f"game has {len(dr)} drives")
        body = [f"## drive {a.drive} of {len(dr)}"] + dr[a.drive - 1]
    text = "\n".join(header(P, sim_seed, game, R) + body + box(r)) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {a.out}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
