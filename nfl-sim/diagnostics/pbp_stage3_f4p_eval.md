# v2.2 4th-down patch (not adopted): before / after (2026-12-05)

before = plain_av_dir_pm_gs4_cu12, after = plain_av_dir_pm_gs4_cu12_f4p; Part C screen anchors.

## Team scoring and margins

| era | variant | points / team | rushing TDs | passing TDs | FG made | margin SD | margin noise | total noise | cov | blowout | one-score | OT |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 | real | 22.51 | 0.892 | 1.498 | 1.605 | 14.15 | 12.44 | 13.17 | +4.7 | 15.7% | 52.1% | 5.6% |
| 2019-22 | before | 22.84 | 0.961 | 1.450 | 1.725 | 14.68 (+3.7%) | 13.10 | 13.15 | +0.3 | 16.9% (+7%) | 47.7% (-8%) | 4.1% |
| 2023-24 | real | 21.91 | 0.901 | 1.391 | 1.671 | 14.43 | 12.99 | 12.82 | -1.1 | 17.1% | 53.3% | 4.8% |
| 2023-24 | before | 21.63 | 0.904 | 1.313 | 1.754 | 14.23 (-1.4%) | 13.08 | 12.73 | -2.3 | 15.5% (-9%) | 48.4% (-9%) | 3.9% |
| 2019-22 | after | 22.82 | 0.959 | 1.443 | 1.735 | 14.63 (+3.4%) | 13.06 | 13.14 | +0.5 | 16.7% (+6%) | 47.7% (-8%) | 4.1% |
| 2023-24 | after | 21.60 | 0.901 | 1.306 | 1.766 | 14.19 (-1.7%) | 13.04 | 12.72 | -2.1 | 15.4% (-10%) | 48.5% (-9%) | 4.0% |

## Margin key numbers (share of games with |final margin| = k)

| era | k | real | before | after |
|---|---:|---:|---:|---:|
| 2019-22 | 3 | 0.147 | 0.103 | 0.103 |
| 2019-22 | 6 | 0.067 | 0.066 | 0.066 |
| 2019-22 | 7 | 0.067 | 0.083 | 0.083 |
| 2019-22 | 10 | 0.050 | 0.052 | 0.053 |
| 2023-24 | 3 | 0.123 | 0.104 | 0.105 |
| 2023-24 | 6 | 0.066 | 0.069 | 0.068 |
| 2023-24 | 7 | 0.081 | 0.082 | 0.083 |
| 2023-24 | 10 | 0.036 | 0.054 | 0.055 |

## Yardage props: bias / spread ratio / calibration slope

Worse = bias further from zero by more than 1 yard (receptions 0.1, catch rate 0.01), or slope further from 1 by more than 0.03 and more than 1 bootstrap SE (user rule 2026-12-05, amended).

### 2019-22

| prop | n | bias before | after | spread ratio before | after | slope before | after | SE (bias, ratio, slope) | worse > 1 SE |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| QB1_pass_yds | 1310 | -3.67 | -3.86 | 1.14 | 1.14 | 1.11 | 1.12 | 0.09, 0.00, 0.00 | no |
| WR1_rec_yds | 1310 | -0.09 | -0.11 | 0.91 | 0.91 | 0.90 | 0.91 | 0.04, 0.00, 0.01 | no |
| WR1_rec | 1310 | -0.13 | -0.13 | 1.00 | 1.00 | 0.99 | 1.00 | 0.00, 0.00, 0.01 | no |
| WR2_rec_yds | 1310 | +0.10 | +0.08 | 0.98 | 0.98 | 1.03 | 1.03 | 0.03, 0.00, 0.00 | no |
| WR2_rec | 1310 | -0.02 | -0.02 | 1.03 | 1.03 | 1.00 | 1.00 | 0.00, 0.00, 0.01 | no |
| WR3_rec_yds | 1310 | +0.34 | +0.32 | 1.08 | 1.09 | 1.06 | 1.05 | 0.02, 0.00, 0.01 | no |
| WR3_rec | 1310 | +0.04 | +0.04 | 1.10 | 1.10 | 1.08 | 1.07 | 0.00, 0.00, 0.01 | no |
| TE1_rec_yds | 1309 | +1.15 | +1.11 | 0.94 | 0.94 | 1.02 | 1.02 | 0.02, 0.00, 0.01 | no |
| TE1_rec | 1309 | +0.28 | +0.28 | 0.90 | 0.89 | 0.84 | 0.84 | 0.00, 0.00, 0.00 | no |
| RB1_rush_yds | 1310 | -0.86 | -0.83 | 0.99 | 0.99 | 1.00 | 0.99 | 0.03, 0.00, 0.00 | no |
| RB2_rush_yds | 1308 | +1.06 | +1.08 | 0.99 | 0.99 | 1.07 | 1.07 | 0.02, 0.00, 0.00 | no |
| WR1_catch_rate | 1253 | -0.01 | -0.01 | nan | nan | 0.99 | 0.99 | 0.00, nan, 0.04 | no |
| WR2_catch_rate | 1212 | -0.00 | -0.00 | nan | nan | 0.64 | 0.61 | 0.00, nan, 0.04 | minor |
| WR3_catch_rate | 1077 | -0.01 | -0.01 | nan | nan | 0.79 | 0.65 | 0.00, nan, 0.09 | minor |
| TE1_catch_rate | 1176 | +0.01 | +0.01 | nan | nan | 0.42 | 0.46 | 0.00, nan, 0.05 | no |

### 2023-24

| prop | n | bias before | after | spread ratio before | after | slope before | after | SE (bias, ratio, slope) | worse > 1 SE |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| QB1_pass_yds | 668 | +0.77 | +0.70 | 1.14 | 1.13 | 0.91 | 0.92 | 0.11, 0.00, 0.01 | no |
| WR1_rec_yds | 668 | -0.98 | -1.06 | 1.02 | 1.03 | 1.05 | 1.04 | 0.08, 0.01, 0.01 | no |
| WR1_rec | 668 | +0.01 | +0.01 | 0.94 | 0.95 | 1.14 | 1.14 | 0.01, 0.00, 0.01 | no |
| WR2_rec_yds | 668 | +2.34 | +2.36 | 0.97 | 0.96 | 1.04 | 1.05 | 0.03, 0.00, 0.01 | no |
| WR2_rec | 668 | +0.18 | +0.18 | 0.94 | 0.94 | 0.99 | 0.99 | 0.00, 0.00, 0.00 | no |
| WR3_rec_yds | 668 | +0.54 | +0.52 | 1.03 | 1.03 | 1.14 | 1.14 | 0.03, 0.00, 0.01 | no |
| WR3_rec | 668 | +0.16 | +0.16 | 0.94 | 0.95 | 1.10 | 1.10 | 0.00, 0.00, 0.00 | no |
| TE1_rec_yds | 668 | -0.05 | -0.02 | 1.00 | 0.99 | 0.91 | 0.91 | 0.03, 0.01, 0.01 | no |
| TE1_rec | 668 | +0.08 | +0.07 | 1.01 | 1.01 | 0.89 | 0.90 | 0.00, 0.00, 0.00 | no |
| RB1_rush_yds | 668 | -4.38 | -4.38 | 1.01 | 1.01 | 0.95 | 0.95 | 0.03, 0.00, 0.01 | no |
| RB2_rush_yds | 664 | +1.59 | +1.58 | 1.04 | 1.05 | 0.83 | 0.84 | 0.02, 0.01, 0.00 | no |
| WR1_catch_rate | 632 | -0.01 | -0.01 | nan | nan | 1.17 | 1.11 | 0.00, nan, 0.07 | no |
| WR2_catch_rate | 619 | -0.00 | -0.00 | nan | nan | 0.85 | 0.77 | 0.00, nan, 0.10 | minor |
| WR3_catch_rate | 568 | -0.02 | -0.02 | nan | nan | 0.31 | 0.34 | 0.00, nan, 0.07 | no |
| TE1_catch_rate | 607 | -0.04 | -0.04 | nan | nan | 0.44 | 0.43 | 0.00, nan, 0.08 | no |

Minor in both eras (fail under the amended rule): WR2_catch_rate.

## Same-game: QB1 passing yards vs each slot (sim: within-game across sims; real: residuals across games)

| era | slot | stat | real | before | after |
|---|---|---|---:|---:|---:|
| 2019-22 | WR1 | rec | 0.356 | nan | nan |
| 2019-22 | WR1 | rec_yds | 0.406 | nan | nan |
| 2019-22 | WR2 | rec | 0.296 | nan | nan |
| 2019-22 | WR2 | rec_yds | 0.398 | nan | nan |
| 2019-22 | WR3 | rec | 0.246 | nan | nan |
| 2019-22 | WR3 | rec_yds | 0.303 | nan | nan |
| 2019-22 | TE1 | rec | 0.242 | nan | nan |
| 2019-22 | TE1 | rec_yds | 0.305 | nan | nan |
| 2019-22 | RB1 | rec | 0.129 | nan | nan |
| 2019-22 | RB1 | rec_yds | 0.154 | nan | nan |
| 2019-22 | RB2 | rec | 0.148 | nan | nan |
| 2019-22 | RB2 | rec_yds | 0.196 | nan | nan |
| 2023-24 | WR1 | rec | 0.336 | nan | nan |
| 2023-24 | WR1 | rec_yds | 0.454 | nan | nan |
| 2023-24 | WR2 | rec | 0.262 | nan | nan |
| 2023-24 | WR2 | rec_yds | 0.369 | nan | nan |
| 2023-24 | WR3 | rec | 0.255 | nan | nan |
| 2023-24 | WR3 | rec_yds | 0.314 | nan | nan |
| 2023-24 | TE1 | rec | 0.215 | nan | nan |
| 2023-24 | TE1 | rec_yds | 0.274 | nan | nan |
| 2023-24 | RB1 | rec | 0.150 | nan | nan |
| 2023-24 | RB1 | rec_yds | 0.208 | nan | nan |
| 2023-24 | RB2 | rec | 0.095 | nan | nan |
| 2023-24 | RB2 | rec_yds | 0.144 | nan | nan |

## TD calibration by position (sim / actual TDs)

### 2019-22

| slot | before | after |
|---|---:|---:|
| RB1 rush TD | 1.07 | 1.07 |
| RB2 rush TD | 1.28 | 1.28 |
| RB rec TD | 1.18 | 1.17 |
| WR1 rec TD | 0.97 | 0.96 |
| WR2 rec TD | 1.02 | 1.01 |
| TE1 rec TD | 0.93 | 0.93 |

| slot | Brier before | after |
|---|---:|---:|
| RB1 | 0.2244 | 0.2239 |
| RB2 | 0.1469 | 0.1466 |
| WR1 | 0.2037 | 0.2036 |
| TE1 | 0.1541 | 0.1541 |

### 2023-24

| slot | before | after |
|---|---:|---:|
| RB1 rush TD | 0.94 | 0.93 |
| RB2 rush TD | 1.11 | 1.10 |
| RB rec TD | 1.22 | 1.22 |
| WR1 rec TD | 0.89 | 0.88 |
| WR2 rec TD | 0.99 | 0.98 |
| TE1 rec TD | 0.92 | 0.91 |

| slot | Brier before | after |
|---|---:|---:|
| RB1 | 0.2342 | 0.2342 |
| RB2 | 0.1344 | 0.1346 |
| WR1 | 0.2037 | 0.2039 |
| TE1 | 0.1513 | 0.1516 |

## RB2 anytime-TD layer, after

| era | Brier raw | with layer | change | SE |
|---|---:|---:|---:|---:|
| 2019-22 | 0.1466 | 0.1447 | -0.0019 | 0.0010 |
| 2023-24 | 0.1346 | 0.1334 | -0.0011 | 0.0013 |
