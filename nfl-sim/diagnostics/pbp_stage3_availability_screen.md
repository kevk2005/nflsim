# Stage 3 next item 1: non-QB availability, screen re-measure (2026-12-05)

plain = the current Stage 3 model; plain_av = plain + availability. Control + QB-change team-games (QB-change group: the changed side only), 200 sims per game, common seeds, cached screen anchors. Runtime plain 5 min 3 s (with the first plain_av); plain_av with the conditional calibration 2 min 41 s.

## Fit (2019-22; 2023-24 check)

| group | exit hazard per team play | P(exit) per game | P(inactive / no status) |
|---|---:|---:|---:|
| RB | 0.000549 | 0.034 | 0.0449 |
| WR | 0.000452 | 0.028 | 0.0370 |
| TE | 0.000405 | 0.025 | 0.0241 |

Questionable players: [q_active]. In-game exits about evenly spread over the first 60% of team plays; 2023-24 rates are lower (exits about 20-35%, surprise inactives about half; 2021 had the COVID list). See the config comments.

## Props and shares (plain -> plain_av)

CRPS diff = mean per team-game of plain_av minus plain (negative = better), with its SE.

| stat | seasons | n | bias | VR | calib. slope | CRPS diff (SE) |
|---|---|---:|---|---|---|---|
| RB1_rush_att | 2019-22 | 983 | +0.172 -> -0.0603 | 2.05 -> 1.12 | 0.91 -> 0.95 | -0.1133 (0.0423) |
| RB1_rush_att | 2023-24 | 492 | -0.435 -> -0.612 | 1.99 -> 1.12 | 0.94 -> 0.92 | -0.0368 (0.0543) |
| RB1_rush_yds | 2019-22 | 983 | +0.0345 -> -0.939 | 1.57 -> 1.18 | 0.97 -> 1.04 | -0.3951 (0.1673) |
| RB1_rush_yds | 2023-24 | 492 | -2.62 -> -3.3 | 1.58 -> 1.21 | 0.98 -> 0.99 | -0.1379 (0.2135) |
| RB1_targets | 2019-22 | 983 | -0.0107 -> +0.0132 | 1.75 -> 1.30 | 1.01 -> 0.96 | -0.0141 (0.0104) |
| RB1_targets | 2023-24 | 492 | +0.128 -> +0.17 | 1.55 -> 1.12 | 0.91 -> 0.92 | -0.0262 (0.0150) |
| RB2_rush_att | 2019-22 | 981 | +0.138 -> +0.359 | 3.15 -> 1.48 | 1.06 -> 1.10 | -0.1091 (0.0273) |
| RB2_rush_att | 2023-24 | 488 | +0.252 -> +0.456 | 2.92 -> 1.30 | 0.86 -> 0.93 | -0.1710 (0.0482) |
| RB2_rush_yds | 2019-22 | 981 | +0.132 -> +0.999 | 2.00 -> 1.41 | 1.13 -> 1.15 | -0.2366 (0.1114) |
| RB2_rush_yds | 2023-24 | 488 | +1.54 -> +2.36 | 1.84 -> 1.28 | 0.87 -> 0.89 | -0.3607 (0.1798) |
| WR1_targets | 2019-22 | 983 | -0.113 -> -0.107 | 1.65 -> 1.09 | 0.80 -> 0.77 | -0.0118 (0.0163) |
| WR1_targets | 2023-24 | 492 | +0.0558 -> +0.0746 | 1.60 -> 1.04 | 0.98 -> 0.97 | -0.0435 (0.0245) |
| WR1_rec_yds | 2019-22 | 983 | +0.37 -> +0.365 | 1.22 -> 1.02 | 0.96 -> 0.93 | -0.0556 (0.1202) |
| WR1_rec_yds | 2023-24 | 492 | +0.918 -> +1.02 | 1.28 -> 1.04 | 0.95 -> 1.00 | -0.2863 (0.1834) |
| WR2_targets | 2019-22 | 983 | -0.0474 -> +0.0531 | 1.71 -> 1.17 | 0.97 -> 0.93 | -0.0195 (0.0139) |
| WR2_targets | 2023-24 | 492 | +0.336 -> +0.46 | 1.64 -> 1.09 | 1.00 -> 1.00 | -0.0402 (0.0235) |
| WR2_rec_yds | 2019-22 | 983 | +0.114 -> +0.916 | 1.28 -> 1.07 | 1.01 -> 1.00 | -0.1545 (0.1061) |
| WR2_rec_yds | 2023-24 | 492 | +2.54 -> +3.39 | 1.32 -> 1.08 | 1.05 -> 1.08 | -0.3350 (0.1787) |
| WR3_targets | 2019-22 | 983 | -0.0647 -> +0.116 | 2.27 -> 1.59 | 0.94 -> 0.94 | -0.0455 (0.0122) |
| WR3_targets | 2023-24 | 492 | +0.151 -> +0.379 | 1.83 -> 1.28 | 1.05 -> 1.03 | -0.0369 (0.0162) |
| WR3_rec_yds | 2019-22 | 983 | -0.509 -> +0.832 | 1.55 -> 1.30 | 0.98 -> 0.99 | -0.2698 (0.0812) |
| WR3_rec_yds | 2023-24 | 492 | -0.51 -> +1.19 | 1.55 -> 1.30 | 1.25 -> 1.16 | -0.0774 (0.1077) |
| TE1_targets | 2019-22 | 982 | +0.195 -> +0.338 | 1.56 -> 1.15 | 0.91 -> 0.90 | -0.0287 (0.0112) |
| TE1_targets | 2023-24 | 492 | +0.201 -> +0.364 | 1.79 -> 1.33 | 0.90 -> 0.87 | -0.0123 (0.0186) |
| TE1_rec_yds | 2019-22 | 982 | -0.102 -> +0.947 | 1.32 -> 1.12 | 1.11 -> 1.09 | -0.1963 (0.0787) |
| TE1_rec_yds | 2023-24 | 492 | -1.9 -> -0.823 | 1.43 -> 1.21 | 0.96 -> 0.93 | -0.0825 (0.1227) |
| RB1_carry_share | 2019-22 | 983 | -0.00175 -> -0.011 | 4.44 -> 1.33 | 0.95 -> 0.99 | -0.0077 (0.0019) |
| RB1_carry_share | 2023-24 | 492 | -0.0222 -> -0.0289 | 3.74 -> 1.12 | 0.91 -> 0.93 | -0.0062 (0.0023) |
| RB2_carry_share | 2019-22 | 981 | +0.00843 -> +0.0176 | 3.99 -> 1.56 | 1.03 -> 1.07 | -0.0051 (0.0012) |
| RB2_carry_share | 2023-24 | 488 | +0.0102 -> +0.0184 | 3.93 -> 1.41 | 0.84 -> 0.93 | -0.0081 (0.0020) |
| WR1_target_share | 2019-22 | 983 | -0.00313 -> -0.00264 | 1.77 -> 1.10 | 0.89 -> 0.83 | -0.0006 (0.0005) |
| WR1_target_share | 2023-24 | 492 | -0.00772 -> -0.00711 | 1.83 -> 1.08 | 0.98 -> 1.02 | -0.0023 (0.0007) |
| TE1_target_share | 2019-22 | 982 | +0.00566 -> +0.0101 | 1.62 -> 1.16 | 0.97 -> 0.97 | -0.0009 (0.0003) |
| TE1_target_share | 2023-24 | 492 | +0.00142 -> +0.00646 | 1.81 -> 1.31 | 0.89 -> 0.85 | -0.0004 (0.0006) |
| team_points | 2019-22 | 983 | +0.557 -> +0.587 | 0.96 -> 0.96 | 1.03 -> 1.02 | -0.0059 (0.0132) |
| team_points | 2023-24 | 492 | +0.803 -> +0.855 | 0.93 -> 0.92 | 0.92 -> 0.94 | -0.0134 (0.0187) |
| team_plays | 2019-22 | 983 | -0.774 -> -0.793 | 1.15 -> 1.15 | 0.89 -> 0.89 | +0.0154 (0.0114) |
| team_plays | 2023-24 | 492 | +0.101 -> +0.108 | 1.20 -> 1.20 | 0.49 -> 0.59 | -0.0403 (0.0165) |
| team_dropbacks | 2019-22 | 983 | -0.948 -> -0.979 | 1.58 -> 1.59 | 0.95 -> 0.93 | +0.0118 (0.0111) |
| team_dropbacks | 2023-24 | 492 | +0.0987 -> +0.0854 | 1.48 -> 1.46 | 0.57 -> 0.58 | -0.0045 (0.0162) |
| team_designed_runs | 2019-22 | 983 | +0.174 -> +0.185 | 1.15 -> 1.14 | 0.94 -> 0.97 | -0.0246 (0.0090) |
| team_designed_runs | 2023-24 | 492 | +0.00274 -> +0.0223 | 1.11 -> 1.11 | 0.89 -> 0.90 | -0.0122 (0.0136) |
| team_pass_yds | 2019-22 | 983 | -2.16 -> -2.27 | 1.37 -> 1.36 | 1.06 -> 1.08 | -0.1181 (0.0925) |
| team_pass_yds | 2023-24 | 492 | +4.5 -> +4.33 | 1.27 -> 1.26 | 0.80 -> 0.80 | -0.0507 (0.1184) |
| QB1_pass_yds | 2019-22 | 983 | -1.14 -> -1.26 | 1.29 -> 1.28 | 1.09 -> 1.11 | -0.0998 (0.0962) |
| QB1_pass_yds | 2023-24 | 492 | +3.52 -> +3.35 | 1.20 -> 1.20 | 0.89 -> 0.88 | +0.0365 (0.1284) |

Calibration slopes below 0.85 (plain_av): WR1_targets 2019-22 0.77, WR1_target_share 2019-22 0.83

## Report item 3: availability and the RB carry-share gap (2019-24)

Affected = RB1 (walk-forward snap slot) was inactive or played under 35% of the snaps (most a teammate played: left early or lost the role), or RB2 was inactive (a normal RB2 often plays under 35%). Share of excess = the affected games' part of the total squared error beyond the sim variance.

| group | variant | stat | affected share of team-games | VR affected | VR normal | VR all | share of excess from affected |
|---|---|---|---:|---:|---:|---:|---:|
| control | plain | RB1_carry_share | 0.18 | 9.01 | 2.88 | 4.00 | 0.49 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.42 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.07 |
| control | plain | RB2_carry_share | 0.18 | 9.32 | 2.56 | 3.90 | 0.57 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.39 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.17 |
| control | plain | RB1_rush_att | 0.18 | 3.67 | 1.65 | 1.96 | 0.43 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.37 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.06 |
| control | plain | RB1_rush_yds | 0.18 | 2.09 | 1.53 | 1.62 | 0.28 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.18 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.10 |
| control | plain_av | RB1_carry_share | 0.18 | 2.22 | 0.96 | 1.19 | 1.16 |
| | | of which RB1 out / < 35% | 0.12 | | | | 1.07 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.08 |
| control | plain_av | RB2_carry_share | 0.18 | 2.90 | 1.13 | 1.51 | 0.80 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.60 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.21 |
| control | plain_av | RB1_rush_att | 0.18 | 1.56 | 0.99 | 1.09 | 1.10 |
| | | of which RB1 out / < 35% | 0.12 | | | | 1.17 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | -0.07 |
| control | plain_av | RB1_rush_yds | 0.18 | 1.33 | 1.20 | 1.22 | 0.24 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.14 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.10 |
| QB-change | plain | RB1_carry_share | 0.24 | 10.34 | 2.54 | 4.45 | 0.66 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.55 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.11 |
| QB-change | plain | RB2_carry_share | 0.24 | 7.84 | 2.77 | 4.06 | 0.57 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.37 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.19 |
| QB-change | plain | RB1_rush_att | 0.24 | 4.23 | 1.54 | 2.10 | 0.61 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.51 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.10 |
| QB-change | plain | RB1_rush_yds | 0.24 | 2.16 | 1.33 | 1.51 | 0.48 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.30 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.18 |
| QB-change | plain_av | RB1_carry_share | 0.24 | 2.89 | 0.85 | 1.35 | 1.32 |
| | | of which RB1 out / < 35% | 0.17 | | | | 1.17 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.16 |
| QB-change | plain_av | RB2_carry_share | 0.24 | 2.53 | 1.13 | 1.50 | 0.81 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.53 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.27 |
| QB-change | plain_av | RB1_rush_att | 0.24 | 2.03 | 0.91 | 1.16 | 1.42 |
| | | of which RB1 out / < 35% | 0.17 | | | | 1.27 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.14 |
| QB-change | plain_av | RB1_rush_yds | 0.24 | 1.51 | 1.06 | 1.16 | 0.70 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.40 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.31 |

## Teammates when RB1 did not play (actual RB1 inactive)

| seasons | n | RB2 carry share actual | sim plain | sim plain_av |
|---|---:|---:|---:|---:|
| 2019-22 | 42 | 0.408 | 0.227 | 0.276 |
| 2023-24 | 10 | 0.483 | 0.257 | 0.327 |

## Anytime TD (predicted vs actual by bin; z = (actual - pred) / SE, * beyond 1 SE)

- RB1 2019-22: plain Brier 0.2250, mean 0.419 vs 0.377; 0.1: 0.17/0.15, 0.2: 0.26/0.15*, 0.3: 0.35/0.32*, 0.4: 0.44/0.42, 0.5: 0.54/0.52, 0.6: 0.63/0.42*
  - plain_av Brier 0.2244, mean 0.406 vs 0.377; 0.1: 0.17/0.19, 0.2: 0.26/0.20*, 0.3: 0.35/0.32*, 0.4: 0.44/0.41*, 0.5: 0.53/0.55, 0.6: 0.63/0.40*
- RB1 2023-24: plain Brier 0.2327, mean 0.407 vs 0.404; 0.2: 0.26/0.25, 0.3: 0.35/0.34, 0.4: 0.45/0.46, 0.5: 0.53/0.54
  - plain_av Brier 0.2315, mean 0.394 vs 0.404; 0.1: 0.16/0.13, 0.2: 0.26/0.29, 0.3: 0.35/0.37, 0.4: 0.44/0.42, 0.5: 0.53/0.64*
- RB2 2019-22: plain Brier 0.1429, mean 0.219 vs 0.180; 0.0: 0.07/0.07, 0.1: 0.15/0.12*, 0.2: 0.24/0.21*, 0.3: 0.34/0.25*, 0.4: 0.43/0.44
  - plain_av Brier 0.1432, mean 0.223 vs 0.180; 0.0: 0.07/0.06, 0.1: 0.15/0.13*, 0.2: 0.25/0.18*, 0.3: 0.34/0.28*, 0.4: 0.43/0.47
- RB2 2023-24: plain Brier 0.1204, mean 0.201 vs 0.145; 0.0: 0.07/0.05, 0.1: 0.15/0.07*, 0.2: 0.24/0.22, 0.3: 0.34/0.20*
  - plain_av Brier 0.1227, mean 0.207 vs 0.145; 0.0: 0.07/0.06, 0.1: 0.15/0.08*, 0.2: 0.24/0.18*, 0.3: 0.33/0.25*
- WR1 2019-22: plain Brier 0.2014, mean 0.301 vs 0.300; 0.1: 0.17/0.15, 0.2: 0.25/0.25, 0.3: 0.34/0.35, 0.4: 0.44/0.45, 0.5: 0.54/0.48
  - plain_av Brier 0.2011, mean 0.297 vs 0.300; 0.1: 0.17/0.16, 0.2: 0.25/0.26, 0.3: 0.34/0.33, 0.4: 0.44/0.48, 0.5: 0.54/0.55
- WR1 2023-24: plain Brier 0.1981, mean 0.285 vs 0.289; 0.1: 0.17/0.21, 0.2: 0.25/0.24, 0.3: 0.34/0.35, 0.4: 0.43/0.37
  - plain_av Brier 0.1975, mean 0.281 vs 0.289; 0.1: 0.16/0.17, 0.2: 0.25/0.26, 0.3: 0.34/0.34, 0.4: 0.43/0.48
- TE1 2019-22: plain Brier 0.1515, mean 0.183 vs 0.198; 0.0: 0.07/0.09, 0.1: 0.15/0.16, 0.2: 0.24/0.26, 0.3: 0.34/0.31, 0.4: 0.44/0.50
  - plain_av Brier 0.1518, mean 0.189 vs 0.198; 0.0: 0.07/0.11*, 0.1: 0.15/0.13, 0.2: 0.24/0.28*, 0.3: 0.34/0.32, 0.4: 0.44/0.33
- TE1 2023-24: plain Brier 0.1473, mean 0.179 vs 0.183; 0.0: 0.08/0.12*, 0.1: 0.15/0.17, 0.2: 0.24/0.22, 0.3: 0.33/0.19*
  - plain_av Brier 0.1460, mean 0.180 vs 0.183; 0.0: 0.08/0.14*, 0.1: 0.15/0.14, 0.2: 0.24/0.26, 0.3: 0.33/0.26*

## Redistribution check (data level, 2019-24, slot player inactive at kickoff)

Shares with the out player removed and the rest scaled up in proportion (the approved rule, as the engine does
it) vs what happened. Teammates = the other five modelled slots (RB1-2, WR1-3, TE1); depth = RB3 / FB, WR4+,
TE2+ and players outside the candidate set (QBs left out). Situation buckets weighted 80 / 10 / 3 / 7%.

| out | kind | team-games | his share | teammates sim | teammates actual | depth sim | depth actual |
|---|---|---:|---:|---:|---:|---:|---:|
| RB | carries | 370 | 0.353 | 0.684 | 0.579 | 0.231 | 0.358 |
| WR | targets | 447 | 0.150 | 0.775 | 0.661 | 0.225 | 0.337 |
| TE | targets | 94 | 0.139 | 0.792 | 0.638 | 0.208 | 0.361 |

The man who takes the out player's snaps (the next one up at his position) gets far more than a proportional
part: for WRs and TEs about all of it, for RBs about half. Proportional spreading over-credits the modelled
teammates, which is the small over-prediction left in WR2 / WR3 / TE1 yards and RB2 carries above.
