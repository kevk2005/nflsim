# Stage 3 report item 5: on-field rate on dropbacks by slot (2026-12-04)

Regular-season 2019-24; slots by walk-forward snap rank (item 0), team-games where the slot player was active
(snap-count row). Dropbacks = qb_dropback plays without a no-play penalty that have a participation row.
Per team-game: f = share of the team's dropbacks the player was on the field for, r = targets per on-field
dropback, so targets / dropbacks = f x r. Within-player variance (deviations from the player's season means)
is split by a within-player regression of targets / dropbacks on f: R^2 = the share explained by on-field
variation, the rest is targets per on-field dropback (the two are negatively related, so a delta-method split
gives a covariance term of -0.2 to -0.4 and is not used).

| slot | team-games | on-field rate mean | p10 | p50 | p90 | within-player SD | targets/dropback within-player var x1e3 | explained by on-field (R2) | rest: targets per on-field dropback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RB1 | 2787 | 0.590 | 0.327 | 0.600 | 0.844 | 0.148 | 2.62 | 0.15 | 0.85 |
| WR1 | 2771 | 0.883 | 0.733 | 0.929 | 1.000 | 0.128 | 4.84 | 0.11 | 0.89 |
| WR2 | 2384 | 0.817 | 0.586 | 0.867 | 0.976 | 0.140 | 3.99 | 0.15 | 0.85 |
| WR3 | 2109 | 0.636 | 0.320 | 0.673 | 0.886 | 0.163 | 2.67 | 0.20 | 0.80 |
| TE1 | 2905 | 0.734 | 0.423 | 0.786 | 0.967 | 0.141 | 3.11 | 0.12 | 0.88 |

Player-seasons with at least 4 active team-games and team-games with 10+ dropbacks.
