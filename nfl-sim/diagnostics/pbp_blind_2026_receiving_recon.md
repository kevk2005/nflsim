# Receiving reconciliation, weeks 7-11, unanchored, v2 lock (report only)

140 team-games. Model = mean over all sims (player means x P(active), summed over every slot incl. overflow slots RB3 / WR4+ / TE2+ / FB). Real: pbp (attempts, completions, passing yards) and player_stats (targets, receptions, receiving yards, summed over all players).

## Team totals per team-game

| stat | model | real | bias |
|---|---:|---:|---:|
| pass attempts (team) | 33.37 | 31.90 | +1.47 |
| pass attempts (QB1 + QB2) | 33.37 | 31.90 | +1.47 |
| targets (all receivers) | 32.94 | 30.71 | +2.23 |
| completions (QB1 + QB2) | 22.02 | 20.47 | +1.55 |
| receptions (all receivers) | 22.02 | 20.47 | +1.55 |
| passing yards (QB1 + QB2, gross) | 244.75 | 233.02 | +11.73 |
| receiving yards (all receivers) | 244.72 | 233.02 | +11.70 |

## By slot: receiving yards and targets per team-game

Conditional = as in the game report: model mean over sims where the player is active, players who played, averaged per player-game. Unconditional = per team-game sums: model mean x P(active) vs his real value (0 if he did not play). Overflow slots (several players in one slot) count as one row with no player id; their real side is in 'unprojected'.

| slot | rec yds: conditional bias (n) | rec yds model / real per team-game (unconditional) | bias | targets model / real | bias |
|---|---|---|---:|---|---:|
| RB1 | +2.0 (140) | 19.9 / 18.9 | +1.0 | 3.42 / 3.20 | +0.22 |
| RB2 | -2.6 (134) | 9.8 / 13.0 | -3.1 | 1.72 / 1.84 | -0.13 |
| RB3 | +0.5 (82) | 3.1 / 1.8 | +1.3 | 0.55 / 0.36 | +0.18 |
| FB | +1.8 (49) | 1.2 / 0.6 | +0.6 | 0.21 / 0.11 | +0.10 |
| WR1 | +1.4 (140) | 57.4 / 58.9 | -1.5 | 6.78 / 6.96 | -0.19 |
| WR2 | +9.1 (139) | 45.5 / 38.3 | +7.1 | 5.42 / 4.97 | +0.44 |
| WR3 | +3.6 (139) | 27.7 / 25.3 | +2.4 | 3.65 / 3.48 | +0.17 |
| WR4 | -4.8 (134) | 10.1 / 14.6 | -4.5 | 1.34 / 1.66 | -0.33 |
| WR5 | +3.0 (88) | 7.9 / 3.0 | +4.9 | 1.04 / 0.44 | +0.59 |
| TE1 | +5.6 (140) | 38.6 / 33.9 | +4.7 | 5.34 / 4.54 | +0.79 |
| TE2 | -1.5 (139) | 13.5 / 14.9 | -1.4 | 2.01 / 1.84 | +0.17 |
| TE3 | +3.2 (71) | 9.9 / 2.1 | +7.8 | 1.48 / 0.30 | +1.18 |
| unprojected players (real only; incl. overflow-slot players) | | 0.0 / 7.6 | -7.6 | 0.00 / 0.99 | -0.99 |
| **total** | | 244.7 / 233.0 | +11.7 | 32.94 / 30.71 | +2.23 |
