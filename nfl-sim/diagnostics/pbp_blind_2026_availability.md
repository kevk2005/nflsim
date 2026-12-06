# Blind 2026: projected players who should have been ruled out before kickoff (v1 locked predictions)

    python -m nflsim.pbp_stage3.roster_status            # report: projected players who should have been ruled out     python -m nflsim.pbp_stage3.roster_status --build    # write the corrected roles tables (2026)

Projected = an identified player in the locked anchored predictions (any slot). Ruled out = weekly roster status not ACT that week (RES = reserve list incl. IR / PUP / suspension; INA = announced game-day inactive; DEV = practice squad) or Out / Doubtful on the final injury report. RES codes: R01 injured reserve, R04 PUP, R48 injured reserve (designated for return list), others as nflverse. 'Played anyway' should be 0.

| week | games | projected | ruled out | of them P(active) >= 0.5 | in RB1-2 / WR1-3 / TE1 | RES | INA | DEV / CUT / other | Out / Doubtful | played anyway |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 16 | 321 | 22 | 22 | 6 | 11 | 9 | 2 | 0 | 0 |
| 2 | 16 | 316 | 22 | 21 | 8 | 16 | 6 | 0 | 0 | 0 |
| 3 | 16 | 315 | 28 | 28 | 11 | 20 | 8 | 0 | 0 | 0 |
| 4 | 16 | 317 | 32 | 30 | 15 | 20 | 10 | 2 | 0 | 0 |
| 5 | 15 | 292 | 33 | 33 | 18 | 25 | 6 | 2 | 0 | 0 |
| 6 | 14 | 276 | 32 | 32 | 13 | 26 | 5 | 1 | 0 | 0 |
| 7 | 14 | 277 | 30 | 30 | 14 | 24 | 5 | 1 | 0 | 0 |
| 8 | 14 | 277 | 34 | 33 | 13 | 25 | 9 | 0 | 0 | 0 |
| 9 | 15 | 296 | 36 | 36 | 19 | 28 | 8 | 0 | 0 | 0 |
| 10 | 14 | 275 | 28 | 27 | 17 | 18 | 9 | 1 | 0 | 0 |
| 11 | 13 | 259 | 24 | 24 | 12 | 18 | 4 | 2 | 0 | 0 |
| 12 | 16 | 316 | 35 | 33 | 14 | 27 | 7 | 1 | 0 | 0 |
| 13 | 14 | 271 | 39 | 39 | 24 | 24 | 0 | 1 | 15 | 0 |

Total ruled out: 395 projected player-games (388 with P(active) >= 0.5). By reason: RES/R01 241, INA 86, RES/R04 20, Out 14, RES/R48 13, DEV 5, CUT 5, RES/R49 4, EXE 3, RES/R40 3, Doubtful 1.

Week 13 games not yet played on 2026-12-06 have no game-day inactive list yet (only reserve lists apply).
