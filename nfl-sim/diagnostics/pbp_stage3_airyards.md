# Stage 3 report item 5b: yards per target by player vs the sim (2026-12-04)

The engine has no player-specific efficiency: yards per target depend on the slot, the situation and the team's
pass rating. Per player-season (re-measure games, control + QB-change, both sides): residual = actual receiving
yards minus the sim mean of yards per target x actual targets, over actual targets. A per-player aDOT adjustment
is worth planning only if the residual (a) persists from one season to the next, and (b) lines up with the
player's air yards (walk-forward: previous season's aDOT minus his slot's average aDOT).

Sim variant: plain (screen re-measure games).

| check | player-seasons | value | SE |
|---|---:|---:|---:|
| residual SD, player-seasons with 20+ targets (yards / target) | 704 | 1.67 | |
| year-to-year correlation of the residual | 383 | +0.10 | 0.05 |
| correlation of residual with previous-season aDOT minus slot average | 575 | +0.20 | 0.04 |
| slope: yards per target per yard of aDOT above the slot average | 575 | +0.118 | |

By slot (20+ targets):

| slot | player-seasons | mean residual | residual SD |
|---|---:|---:|---:|
| WR1 | 229 | +0.49 | 1.50 |
| WR2 | 189 | +0.25 | 1.78 |
| WR3 | 123 | -0.05 | 2.02 |
| TE1 | 163 | +0.33 | 1.44 |
