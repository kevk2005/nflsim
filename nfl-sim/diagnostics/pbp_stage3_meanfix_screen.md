# Stage 3: mean-bias fixes, screen re-measure (2026-12-04)

200 sims per game, common seeds. Anchors: cached screen solves with the constant c for both groups (final mode will re-solve with usage). Snap slots for all. Variants: v1 = no usage hook; plain0 = plain shares as chosen 2026-12-04; plain = plain + share calibration (other-player rate, slot-class factors) + slot YAC shift + per-QB scramble rate; plain_gl = plain + a goal-line carry share. Runtime: 716 s.

## RB carry means (bias per team-game: plain0 -> plain)

| group | seasons | RB1 carries | RB1 rush yds | RB2 carries | RB2 rush yds |
|---|---|---:|---:|---:|---:|
| control | 2019-22 | -0.11 -> +0.02 | -0.26 -> +0.21 | +0.33 -> +0.14 | +0.69 -> -0.30 |
| control | 2023-24 | -0.92 -> -0.90 | -6.50 -> -6.39 | +0.43 -> +0.17 | +1.37 -> +0.28 |
| QB-change | 2019-22 | +0.23 -> +0.36 | -0.59 -> -0.11 | +0.44 -> +0.25 | +1.61 -> +0.92 |
| QB-change | 2023-24 | -0.05 -> -0.07 | -2.27 -> -2.26 | +0.65 -> +0.34 | +2.51 -> +1.25 |

## Receiving yards (bias per team-game: plain0 -> plain; slot YAC shift fit 2019-22)

| group | seasons | RB1 rec yds | RB2 rec yds | WR1 rec yds | WR2 rec yds | WR3 rec yds | TE1 rec yds | team pass yds |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| control | 2019-22 | +0.3 -> +0.2 | -1.4 -> -1.0 | -6.7 -> +0.9 | -6.2 -> -1.7 | -1.2 -> -1.2 | -4.8 -> -1.2 | -15.5 -> -4.8 |
| control | 2023-24 | +0.6 -> +0.3 | +0.2 -> +0.4 | -5.8 -> +1.1 | -0.1 -> +3.9 | +2.1 -> +1.7 | -5.7 -> -2.3 | +0.1 -> +8.8 |
| QB-change | 2019-22 | -1.1 -> -1.2 | -1.4 -> -1.0 | -7.3 -> -0.2 | -1.8 -> +2.5 | +0.4 -> +0.4 | -3.0 -> +0.0 | -10.9 -> -0.8 |
| QB-change | 2023-24 | -0.5 -> -0.6 | -0.2 -> +0.2 | -5.5 -> +1.4 | -2.4 -> +1.9 | -2.3 -> -2.5 | -5.5 -> -2.3 | -9.4 -> +0.3 |

## Backup QB: c (decision 2026-12-05)

Measured before the switch (v1 engine, constant c -> walk-forward c, QB-change side):

| seasons | team-games | QB1 pass yds bias | CRPS diff (SE) |
|---|---:|---:|---:|
| 2019-22 | 435 | -4.62 -> -6.45 | +0.047 (0.173) |
| 2023-24 | 240 | -4.79 -> -4.43 | +0.188 (0.213) |

Walk-forward c did not help 2023-24 and hurt 2019-22: backtests keep the constant c ([qb_c_walk] enabled = false).
Live v2 c ([qb_c_live]) fit on 2023-25 QB-change team-games (361), lam fixed: c = -0.0293 (SE 0.0120) vs the
backtest constant -0.0370. 2023-25 are no longer a clean check for c (noted in the config).

## QB rushing (plain0 -> plain: designed-run share calibration + per-QB scramble rate)

| group | seasons | stat | bias | VR | calib. slope | CRPS diff (SE) |
|---|---|---|---:|---:|---:|---:|
| control | 2019-22 | QB1_rush_att | +0.37 -> +0.10 | 1.43 -> 1.17 | 1.39 -> 1.07 | -0.221 (0.026) |
| control | 2019-22 | QB1_rush_yds | +0.91 -> -1.38 | 1.52 -> 1.34 | 1.77 -> 1.23 | -1.706 (0.167) |
| control | 2023-24 | QB1_rush_att | -0.04 -> -0.17 | 1.21 -> 1.05 | 1.33 -> 1.01 | -0.112 (0.030) |
| control | 2023-24 | QB1_rush_yds | -0.15 -> -1.54 | 1.27 -> 1.18 | 1.57 -> 1.09 | -1.011 (0.213) |
| QB-change | 2019-22 | QB1_rush_att | +0.35 -> +0.01 | 1.59 -> 1.45 | 1.14 -> 1.06 | -0.134 (0.026) |
| QB-change | 2019-22 | QB1_rush_yds | +4.15 -> +1.28 | 1.31 -> 1.26 | 1.14 -> 1.00 | -1.164 (0.168) |
| QB-change | 2023-24 | QB1_rush_att | -0.16 -> -0.47 | 1.68 -> 1.66 | 1.27 -> 1.12 | -0.081 (0.035) |
| QB-change | 2023-24 | QB1_rush_yds | -0.11 -> -2.73 | 1.29 -> 1.32 | 1.35 -> 1.18 | -0.771 (0.229) |

## Anytime TD calibration (predicted P(TD) bin: mean predicted / actual rate (n)), both groups pooled

Brier difference plain_gl - plain per team-game (negative = goal-line share better); 2019-22 decides.

### 2019-22

| slot | variant | calibration by bin | Brier |
|---|---|---|---:|
| RB1 | v1 | 0.1-0.2: 0.18/0.20 (10); 0.2-0.3: 0.26/0.31 (139); 0.3-0.4: 0.35/0.36 (386); 0.4-0.5: 0.44/0.43 (365); 0.5-0.6: 0.53/0.37 (82); 0.6-1.0: 0.66/0.00 (1) | 0.2344 |
| RB1 | plain0 | 0.1-0.2: 0.16/0.20 (25); 0.2-0.3: 0.25/0.19 (119); 0.3-0.4: 0.35/0.31 (290); 0.4-0.5: 0.45/0.41 (309); 0.5-0.6: 0.54/0.55 (181); 0.6-1.0: 0.64/0.44 (59) | 0.2252 |
| RB1 | plain | 0.1-0.2: 0.17/0.11 (19); 0.2-0.3: 0.26/0.20 (119); 0.3-0.4: 0.35/0.33 (278); 0.4-0.5: 0.45/0.38 (303); 0.5-0.6: 0.54/0.55 (209); 0.6-1.0: 0.65/0.40 (55) | 0.2269 |
| RB1 | plain_gl | 0.1-0.2: 0.17/0.08 (26); 0.2-0.3: 0.26/0.26 (158); 0.3-0.4: 0.35/0.33 (347); 0.4-0.5: 0.44/0.46 (264); 0.5-0.6: 0.54/0.51 (152); 0.6-1.0: 0.64/0.44 (36) | 0.2255 |
| RB1 | plain_gl - plain | | -0.0015 (SE 0.0059) |
| RB2 | v1 | 0.0-0.1: 0.08/0.00 (4); 0.1-0.2: 0.17/0.13 (297); 0.2-0.3: 0.24/0.21 (553); 0.3-0.4: 0.33/0.18 (126); 0.4-0.5: 0.43/0.00 (1) | 0.1507 |
| RB2 | plain0 | 0.0-0.1: 0.07/0.05 (104); 0.1-0.2: 0.15/0.12 (295); 0.2-0.3: 0.25/0.21 (341); 0.3-0.4: 0.34/0.26 (160); 0.4-0.5: 0.44/0.30 (71); 0.5-0.6: 0.52/0.33 (9); 0.6-1.0: 0.60/0.00 (1) | 0.1454 |
| RB2 | plain | 0.0-0.1: 0.06/0.05 (98); 0.1-0.2: 0.15/0.12 (312); 0.2-0.3: 0.25/0.19 (326); 0.3-0.4: 0.34/0.26 (175); 0.4-0.5: 0.43/0.35 (60); 0.5-0.6: 0.53/0.50 (10) | 0.1436 |
| RB2 | plain_gl | 0.0-0.1: 0.07/0.03 (94); 0.1-0.2: 0.15/0.13 (357); 0.2-0.3: 0.24/0.21 (334); 0.3-0.4: 0.34/0.27 (150); 0.4-0.5: 0.44/0.36 (44); 0.5-0.6: 0.54/0.50 (2) | 0.1421 |
| RB2 | plain_gl - plain | | -0.0015 (SE 0.0089) |
| WR1 | v1 | 0.0-0.1: 0.09/0.14 (7); 0.1-0.2: 0.16/0.23 (233); 0.2-0.3: 0.25/0.30 (542); 0.3-0.4: 0.33/0.37 (188); 0.4-0.5: 0.42/0.54 (13) | 0.2093 |
| WR1 | plain0 | 0.0-0.1: 0.09/0.33 (3); 0.1-0.2: 0.17/0.18 (217); 0.2-0.3: 0.25/0.29 (450); 0.3-0.4: 0.34/0.41 (235); 0.4-0.5: 0.43/0.40 (68); 0.5-0.6: 0.52/0.40 (10) | 0.2039 |
| WR1 | plain | 0.0-0.1: 0.09/1.00 (1); 0.1-0.2: 0.17/0.19 (91); 0.2-0.3: 0.25/0.23 (377); 0.3-0.4: 0.34/0.35 (343); 0.4-0.5: 0.44/0.39 (140); 0.5-0.6: 0.53/0.63 (27); 0.6-1.0: 0.62/0.50 (4) | 0.2015 |
| WR1 | plain_gl | 0.0-0.1: 0.08/0.50 (2); 0.1-0.2: 0.17/0.19 (96); 0.2-0.3: 0.25/0.22 (378); 0.3-0.4: 0.34/0.35 (336); 0.4-0.5: 0.44/0.42 (137); 0.5-0.6: 0.53/0.57 (30); 0.6-1.0: 0.63/0.50 (4) | 0.2008 |
| WR1 | plain_gl - plain | | -0.0007 (SE 0.0081) |
| TE1 | v1 | 0.0-0.1: 0.08/0.07 (55); 0.1-0.2: 0.15/0.18 (683); 0.2-0.3: 0.23/0.28 (238); 0.3-0.4: 0.31/0.33 (6) | 0.1565 |
| TE1 | plain0 | 0.0-0.1: 0.07/0.10 (272); 0.1-0.2: 0.14/0.22 (504); 0.2-0.3: 0.23/0.24 (164); 0.3-0.4: 0.33/0.39 (36); 0.4-0.5: 0.42/0.60 (5); 0.5-0.6: 0.51/1.00 (1) | 0.1550 |
| TE1 | plain | 0.0-0.1: 0.07/0.12 (200); 0.1-0.2: 0.15/0.17 (507); 0.2-0.3: 0.24/0.27 (223); 0.3-0.4: 0.34/0.41 (39); 0.4-0.5: 0.43/0.54 (13) | 0.1530 |
| TE1 | plain_gl | 0.0-0.1: 0.07/0.12 (201); 0.1-0.2: 0.14/0.17 (508); 0.2-0.3: 0.23/0.26 (217); 0.3-0.4: 0.34/0.45 (42); 0.4-0.5: 0.43/0.43 (14) | 0.1538 |
| TE1 | plain_gl - plain | | +0.0008 (SE 0.0116) |

### 2023-24

| slot | variant | calibration by bin | Brier |
|---|---|---|---:|
| RB1 | v1 | 0.1-0.2: 0.18/0.29 (7); 0.2-0.3: 0.26/0.31 (87); 0.3-0.4: 0.35/0.36 (264); 0.4-0.5: 0.44/0.53 (116); 0.5-0.6: 0.53/0.78 (18) | 0.2340 |
| RB1 | plain0 | 0.1-0.2: 0.16/0.00 (10); 0.2-0.3: 0.26/0.28 (68); 0.3-0.4: 0.35/0.33 (176); 0.4-0.5: 0.44/0.49 (160); 0.5-0.6: 0.53/0.56 (66); 0.6-1.0: 0.65/0.58 (12) | 0.2258 |
| RB1 | plain | 0.1-0.2: 0.16/0.00 (9); 0.2-0.3: 0.26/0.23 (66); 0.3-0.4: 0.35/0.37 (173); 0.4-0.5: 0.44/0.45 (150); 0.5-0.6: 0.54/0.57 (80); 0.6-1.0: 0.64/0.50 (14) | 0.2301 |
| RB1 | plain_gl | 0.1-0.2: 0.17/0.11 (19); 0.2-0.3: 0.26/0.27 (99); 0.3-0.4: 0.35/0.40 (192); 0.4-0.5: 0.44/0.50 (127); 0.5-0.6: 0.53/0.52 (46); 0.6-1.0: 0.64/0.67 (9) | 0.2302 |
| RB1 | plain_gl - plain | | +0.0002 (SE 0.0087) |
| RB2 | v1 | 0.0-0.1: 0.08/0.00 (3); 0.1-0.2: 0.17/0.13 (195); 0.2-0.3: 0.24/0.15 (270); 0.3-0.4: 0.32/0.26 (19); 0.4-0.5: 0.40/0.00 (1) | 0.1280 |
| RB2 | plain0 | 0.0-0.1: 0.06/0.04 (56); 0.1-0.2: 0.15/0.09 (181); 0.2-0.3: 0.25/0.19 (162); 0.3-0.4: 0.33/0.23 (74); 0.4-0.5: 0.44/0.23 (13); 0.5-0.6: 0.58/1.00 (2) | 0.1236 |
| RB2 | plain | 0.0-0.1: 0.07/0.05 (58); 0.1-0.2: 0.15/0.09 (182); 0.2-0.3: 0.24/0.19 (157); 0.3-0.4: 0.33/0.22 (77); 0.4-0.5: 0.43/0.30 (10); 0.5-0.6: 0.53/0.50 (4) | 0.1235 |
| RB2 | plain_gl | 0.0-0.1: 0.07/0.05 (66); 0.1-0.2: 0.15/0.10 (198); 0.2-0.3: 0.24/0.20 (156); 0.3-0.4: 0.32/0.20 (56); 0.4-0.5: 0.44/0.50 (10); 0.5-0.6: 0.52/0.50 (2) | 0.1220 |
| RB2 | plain_gl - plain | | -0.0014 (SE 0.0119) |
| WR1 | v1 | 0.0-0.1: 0.09/0.00 (3); 0.1-0.2: 0.17/0.25 (169); 0.2-0.3: 0.24/0.30 (255); 0.3-0.4: 0.33/0.35 (63); 0.4-0.5: 0.42/0.00 (2) | 0.2087 |
| WR1 | plain0 | 0.0-0.1: 0.07/0.33 (6); 0.1-0.2: 0.16/0.23 (133); 0.2-0.3: 0.24/0.25 (225); 0.3-0.4: 0.34/0.37 (105); 0.4-0.5: 0.44/0.57 (21); 0.5-0.6: 0.53/0.50 (2) | 0.2036 |
| WR1 | plain | 0.1-0.2: 0.17/0.21 (66); 0.2-0.3: 0.25/0.23 (210); 0.3-0.4: 0.34/0.34 (158); 0.4-0.5: 0.43/0.46 (52); 0.5-0.6: 0.53/0.60 (5); 0.6-1.0: 0.69/0.00 (1) | 0.1992 |
| WR1 | plain_gl | 0.0-0.1: 0.10/0.00 (1); 0.1-0.2: 0.17/0.19 (64); 0.2-0.3: 0.25/0.25 (212); 0.3-0.4: 0.34/0.31 (158); 0.4-0.5: 0.44/0.51 (51); 0.5-0.6: 0.53/0.60 (5); 0.6-1.0: 0.67/0.00 (1) | 0.1987 |
| WR1 | plain_gl - plain | | -0.0004 (SE 0.0127) |
| TE1 | v1 | 0.0-0.1: 0.08/0.16 (51); 0.1-0.2: 0.15/0.16 (354); 0.2-0.3: 0.23/0.28 (86); 0.3-0.4: 0.32/1.00 (1) | 0.1500 |
| TE1 | plain0 | 0.0-0.1: 0.07/0.14 (140); 0.1-0.2: 0.14/0.20 (259); 0.2-0.3: 0.23/0.20 (82); 0.3-0.4: 0.35/0.36 (11) | 0.1493 |
| TE1 | plain | 0.0-0.1: 0.07/0.13 (105); 0.1-0.2: 0.14/0.17 (254); 0.2-0.3: 0.24/0.25 (114); 0.3-0.4: 0.33/0.19 (16); 0.4-0.5: 0.41/0.33 (3) | 0.1489 |
| TE1 | plain_gl | 0.0-0.1: 0.07/0.12 (104); 0.1-0.2: 0.14/0.17 (254); 0.2-0.3: 0.24/0.24 (119); 0.3-0.4: 0.34/0.15 (13); 0.4-0.5: 0.41/1.00 (2) | 0.1490 |
| TE1 | plain_gl - plain | | +0.0000 (SE 0.0164) |

## Calibration slope (actual on sim mean) for the main props; < 0.85 flagged

| group | seasons | stat | v1 | plain0 | plain | plain_gl |
|---|---|---|---:|---:|---:|---:|
| control | 2019-22 | QB1_pass_yds | 1.18 | 1.13 | 1.08 | 1.08 |
| control | 2019-22 | QB1_rush_yds | 1.15 | 1.77 | 1.23 | 1.20 |
| control | 2019-22 | RB1_rush_att | **0.79** (flag) | 0.87 | 0.90 | 0.92 |
| control | 2019-22 | RB1_rush_yds | **0.50** (flag) | **0.77** (flag) | **0.77** (flag) | **0.78** (flag) |
| control | 2019-22 | RB2_rush_att | **0.84** (flag) | 1.01 | 1.04 | 1.06 |
| control | 2019-22 | RB2_rush_yds | 0.86 | 1.05 | 1.09 | 1.10 |
| control | 2019-22 | WR1_targets | 1.16 | 0.95 | 0.92 | 0.92 |
| control | 2019-22 | WR1_rec | 1.50 | 1.20 | 1.17 | 1.18 |
| control | 2019-22 | WR1_rec_yds | 1.45 | 1.17 | 1.08 | 1.08 |
| control | 2019-22 | WR2_targets | **0.34** (flag) | 0.91 | 0.90 | 0.90 |
| control | 2019-22 | WR2_rec | **0.55** (flag) | 1.01 | 1.00 | 0.99 |
| control | 2019-22 | WR2_rec_yds | **0.65** (flag) | 1.02 | 0.95 | 0.94 |
| control | 2019-22 | WR3_targets | 0.88 | 1.05 | 1.07 | 1.07 |
| control | 2019-22 | WR3_rec | 1.13 | 1.26 | 1.29 | 1.29 |
| control | 2019-22 | WR3_rec_yds | 0.87 | 1.17 | 1.22 | 1.23 |
| control | 2019-22 | TE1_targets | 1.12 | 1.06 | 0.97 | 0.97 |
| control | 2019-22 | TE1_rec | 1.04 | 1.00 | 0.92 | 0.92 |
| control | 2019-22 | TE1_rec_yds | 1.63 | 1.21 | 1.12 | 1.12 |
| control | 2023-24 | QB1_pass_yds | 0.87 | 1.00 | 0.99 | 1.02 |
| control | 2023-24 | QB1_rush_yds | 1.36 | 1.57 | 1.09 | 1.05 |
| control | 2023-24 | RB1_rush_att | **0.67** (flag) | **0.80** (flag) | **0.82** (flag) | **0.83** (flag) |
| control | 2023-24 | RB1_rush_yds | 0.90 | 0.92 | **0.84** (flag) | **0.85** (flag) |
| control | 2023-24 | RB2_rush_att | **0.52** (flag) | **0.75** (flag) | **0.77** (flag) | **0.79** (flag) |
| control | 2023-24 | RB2_rush_yds | **0.55** (flag) | **0.73** (flag) | **0.76** (flag) | **0.77** (flag) |
| control | 2023-24 | WR1_targets | **0.52** (flag) | 1.02 | 0.99 | 1.00 |
| control | 2023-24 | WR1_rec | **0.46** (flag) | 1.10 | 1.07 | 1.07 |
| control | 2023-24 | WR1_rec_yds | **0.78** (flag) | 1.02 | 0.91 | 0.91 |
| control | 2023-24 | WR2_targets | **0.69** (flag) | 1.06 | 1.05 | 1.05 |
| control | 2023-24 | WR2_rec | **0.50** (flag) | 1.12 | 1.13 | 1.12 |
| control | 2023-24 | WR2_rec_yds | **0.42** (flag) | 1.22 | 1.16 | 1.14 |
| control | 2023-24 | WR3_targets | 1.01 | 1.04 | 1.03 | 1.03 |
| control | 2023-24 | WR3_rec | **0.83** (flag) | 1.24 | 1.21 | 1.21 |
| control | 2023-24 | WR3_rec_yds | **0.68** (flag) | 1.37 | 1.35 | 1.35 |
| control | 2023-24 | TE1_targets | 1.53 | 1.15 | 1.05 | 1.05 |
| control | 2023-24 | TE1_rec | 1.72 | 1.17 | 1.05 | 1.06 |
| control | 2023-24 | TE1_rec_yds | 1.63 | 1.21 | 1.05 | 1.07 |
| QB-change | 2019-22 | QB1_pass_yds | 1.05 | 1.09 | 1.05 | 1.06 |
| QB-change | 2019-22 | QB1_rush_yds | **0.12** (flag) | 1.14 | 1.00 | 0.98 |
| QB-change | 2019-22 | RB1_rush_att | **0.61** (flag) | 0.87 | 0.89 | 0.91 |
| QB-change | 2019-22 | RB1_rush_yds | **0.63** (flag) | 0.95 | 0.97 | 0.98 |
| QB-change | 2019-22 | RB2_rush_att | 1.09 | 1.01 | 1.04 | 1.07 |
| QB-change | 2019-22 | RB2_rush_yds | 0.95 | 1.03 | 1.03 | 1.04 |
| QB-change | 2019-22 | WR1_targets | **0.56** (flag) | **0.58** (flag) | **0.58** (flag) | **0.57** (flag) |
| QB-change | 2019-22 | WR1_rec | 1.10 | **0.82** (flag) | **0.81** (flag) | **0.79** (flag) |
| QB-change | 2019-22 | WR1_rec_yds | 1.39 | 0.90 | **0.75** (flag) | **0.74** (flag) |
| QB-change | 2019-22 | WR2_targets | **0.73** (flag) | 0.95 | 0.98 | 0.97 |
| QB-change | 2019-22 | WR2_rec | 1.01 | 1.07 | 1.08 | 1.09 |
| QB-change | 2019-22 | WR2_rec_yds | **0.54** (flag) | 1.08 | 0.96 | 0.97 |
| QB-change | 2019-22 | WR3_targets | 1.31 | **0.77** (flag) | **0.78** (flag) | **0.78** (flag) |
| QB-change | 2019-22 | WR3_rec | 1.16 | **0.68** (flag) | **0.69** (flag) | **0.70** (flag) |
| QB-change | 2019-22 | WR3_rec_yds | **0.73** (flag) | **0.64** (flag) | **0.62** (flag) | **0.62** (flag) |
| QB-change | 2019-22 | TE1_targets | **0.62** (flag) | **0.83** (flag) | **0.79** (flag) | **0.79** (flag) |
| QB-change | 2019-22 | TE1_rec | 0.87 | 0.85 | **0.81** (flag) | **0.81** (flag) |
| QB-change | 2019-22 | TE1_rec_yds | 1.28 | 1.10 | 1.05 | 1.06 |
| QB-change | 2023-24 | QB1_pass_yds | **0.83** (flag) | **0.83** (flag) | **0.81** (flag) | **0.81** (flag) |
| QB-change | 2023-24 | QB1_rush_yds | **0.82** (flag) | 1.35 | 1.18 | 1.13 |
| QB-change | 2023-24 | RB1_rush_att | 1.04 | 0.95 | 1.00 | 1.04 |
| QB-change | 2023-24 | RB1_rush_yds | 0.92 | 0.95 | 0.96 | 0.98 |
| QB-change | 2023-24 | RB2_rush_att | 1.24 | 0.90 | 0.93 | 0.95 |
| QB-change | 2023-24 | RB2_rush_yds | 1.07 | 0.94 | 0.99 | 1.01 |
| QB-change | 2023-24 | WR1_targets | **-0.21** (flag) | 1.00 | 0.97 | 0.99 |
| QB-change | 2023-24 | WR1_rec | **0.25** (flag) | 1.23 | 1.20 | 1.23 |
| QB-change | 2023-24 | WR1_rec_yds | **0.83** (flag) | 1.07 | 1.01 | 1.04 |
| QB-change | 2023-24 | WR2_targets | **0.43** (flag) | 0.93 | 0.92 | 0.92 |
| QB-change | 2023-24 | WR2_rec | **0.61** (flag) | 0.89 | 0.87 | 0.87 |
| QB-change | 2023-24 | WR2_rec_yds | 0.91 | 1.03 | 0.92 | 0.91 |
| QB-change | 2023-24 | WR3_targets | **-0.56** (flag) | 1.08 | 1.09 | 1.08 |
| QB-change | 2023-24 | WR3_rec | **-0.64** (flag) | 1.24 | 1.22 | 1.21 |
| QB-change | 2023-24 | WR3_rec_yds | **-0.08** (flag) | 1.21 | 1.25 | 1.23 |
| QB-change | 2023-24 | TE1_targets | 1.27 | 0.88 | **0.81** (flag) | **0.81** (flag) |
| QB-change | 2023-24 | TE1_rec | 0.96 | 0.93 | 0.87 | 0.86 |
| QB-change | 2023-24 | TE1_rec_yds | **0.12** (flag) | 0.98 | 0.89 | 0.89 |

## Overall: scaled CRPS per team-game over the RB1/RB2, WR1-3, TE1 props (no TDs)

| group | seasons | plain - plain0 (SE) | plain_gl - plain (SE) |
|---|---|---:|---:|
| control | 2019-22 | -0.137 (0.044) | -0.005 (0.010) |
| control | 2023-24 | -0.003 (0.061) | -0.005 (0.015) |
| QB-change | 2019-22 | -0.109 (0.048) | +0.001 (0.011) |
| QB-change | 2023-24 | -0.050 (0.063) | -0.018 (0.015) |

## Team totals (bias: v1 / plain0 / plain)

| group | seasons | team_points | team_plays | team_dropbacks | team_designed_runs | team_pass_rate | team_pass_yds | QB1_pass_yds | QB1_rush_att | QB1_rush_yds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| control | 2019-22 | -0.40 / -0.82 / +0.08 | -1.27 / -1.42 / -1.19 | -1.23 / -1.30 / -1.28 | -0.04 / -0.12 / +0.09 | -0.01 / -0.01 / -0.01 | -12.28 / -15.48 / -4.80 | -12.89 / -15.98 / -5.55 | -0.37 / +0.37 / +0.10 | +1.54 / +0.91 / -1.38 |
| control | 2023-24 | +0.06 / -0.12 / +0.62 | +0.53 / +0.44 / +0.60 | +1.02 / +0.97 / +0.94 | -0.50 / -0.53 / -0.34 | +0.01 / +0.01 / +0.01 | +1.68 / +0.14 / +8.84 | -1.84 / -3.38 / +5.07 | -0.83 / -0.04 / -0.17 | +0.26 / -0.15 / -1.54 |
| QB-change | 2019-22 | +0.72 / +0.35 / +1.04 | -0.60 / -0.72 / -0.47 | -0.74 / -0.80 / -0.74 | +0.13 / +0.09 / +0.27 | -0.00 / -0.00 / -0.00 | -7.57 / -10.94 / -0.84 | -4.62 / -7.69 / +2.20 | +0.01 / +0.35 / +0.01 | +6.20 / +4.15 / +1.28 |
| QB-change | 2023-24 | +0.08 / -0.24 / +0.38 | -0.68 / -0.83 / -0.63 | -0.68 / -0.76 / -0.68 | -0.00 / -0.07 / +0.04 | -0.00 / -0.00 / -0.01 | -7.12 / -9.41 / +0.27 | -4.79 / -6.72 / +2.51 | -0.68 / -0.16 / -0.47 | +1.02 / -0.11 / -2.73 |

## Notes and proposals (2026-12-05)

**QB rushing mean fix.** Sim vs real (150 control games 2019-22, plain): scrambles per team-game 2.23 vs 1.50
(starters 1.42), yards per scramble 7.48 vs 7.31 (starters), yards per designed QB run 4.25 vs 4.44. Real QB rush
stats count kneel-downs (0.71 per starter-game, -1.1 yds each); engine3 did not. Fixes: scramble logit offset
log(1.50 / 2.23) = -0.397 on the per-QB shift, yards shifts -0.17 (scramble) / +0.19 (designed run), kneels credited
to the QB in player stats (team designed runs unchanged). Result above: rush yds bias +4.3 -> -1.4 (control 2019-22),
attempts within 0.2 except QB-change 2023-24 (-0.47); CRPS better by 0.8-1.7 everywhere.

**RB1 rushing yards slope** (control 2019-22: 0.77 after the bug fix). Decomposition, actual on sim:
- usage: RB1 carries slope 0.90; yards on (sim carries x league ypc) 0.88.
- yards per carry: actual ypc (games with 8+ carries) on sim ypc 0.13 control / 0.47 QB-change in 2019-22,
  0.67 / 0.63 in 2023-24 (SE about 0.2-0.3). The sim's game-to-game ypc spread (SD 0.40) is mostly not real.
- Cause: both, mostly yards per carry. Proposal: shrink the per-game run-efficiency term toward the league mean with
  one factor fit on 2019-22 (team-level rushing ypc slope first, to locate whether the spread comes from the team
  run ratings or game script), check 2023-24; anchors re-solved in final mode. For carries, the RB1/RB2 slopes
  0.77-0.92 point at shares slightly too spread: retest carry K1 (20) on the calibration slope, not only log-loss.

**RB1 carries 2023-24 (-0.9 control).** Data level: 2023 -0.60, 2024 -0.04 per team-game. Walk-forward slot
factors (2 previous seasons) do not fix it (2023: -0.64), so it is one season, not a trend. No change.

**Receiving yards 2023-24** (bias per team-game, plain, control / QB-change):

| season | WR1 | WR2 | WR3 | TE1 |
|---|---:|---:|---:|---:|
| 2023 | -0.6 / -1.7 | +1.1 / +1.0 | -0.2 / -1.3 | -2.0 / -0.1 |
| 2024 | +2.3 / -0.9 | +6.0 / +2.5 | +3.2 / -1.1 | -2.6 / -1.5 |

WR2 over is a 2024 effect; TE1 is short by about 2 yds in both seasons. Walk-forward share factors did not help
at the data level, and the YAC shift has 6 seasons to walk over. Proposal: keep the 2019-22 fit for backtests and
refit the YAC shift on 2019-24 pooled for the live config only (same treatment as c).

**Goal-line carry share: not adopted.** Brier plain_gl - plain on 2019-22: RB1 -0.0015 (SE 0.0059), RB2 -0.0015
(0.0089), WR1 -0.0007 (0.0081), TE1 +0.0008 (0.0116): no difference, so plain (simpler) is kept. Anytime-TD
calibration (plain): RB1 top bin over-predicted (0.65 predicted vs 0.40 actual, n 55, 2019-22), RB2 over-predicted
above 0.3 (0.34 vs 0.26); WR1 and TE1 close (TE1 slightly under).

**Slope flags for plain (< 0.85):** control 2019-22 RB1 rush yds 0.77; control 2023-24 RB1 carries 0.82, RB1 rush
yds 0.84, RB2 carries 0.77, RB2 rush yds 0.76; QB-change 2019-22 WR1 targets 0.58, receptions 0.81, rec yds 0.75,
WR3 targets 0.78, receptions 0.69, rec yds 0.62, TE1 targets 0.79, receptions 0.81; QB-change 2023-24 QB1 pass yds
0.81 (0.83 in v1 too), TE1 targets 0.81. The QB-change receiving slopes (2019-22 only; 2023-24 is 0.92-1.25) are
not diagnosed yet.
