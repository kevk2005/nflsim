# v2.2 holdout check: 2025 and 2026 to date (report only, no tuning; 2026-12-05); v2.2 = plain_av_dir_pm_gs4_cu12_rs

    NFLSIM_S3_HOLDOUT=2025 / 2026 python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4         --variants plain_av_dir_pm_gs4_cu12_cr2_rs plain_av_dir_pm_rs     python -m nflsim.pbp_stage3.holdout_eval [--runtime "..."]

**Not fully out of sample:** the live long-run TD targets (longplay_fit, RUN_BLEND_W = 0.5) use 2025-26 at half weight; no adopted v2.2 parameter reads them, but read the long-play and yardage results with that in mind. The 2026 game-level config (Stage 2 holdout) was fit on 2023-25, so 2026 games are out of sample for it, 2025 games were in its fit. 2026 has no participation data (snap-count exit piece off, as in live v2.1).

Runtime: 6.1 min (v2.1 reference reused).

## Team scoring and margins

Tolerances as in Stage 2: margin / total SD 6%, blowout (|margin| >= 21) 15%, one-score 8%, OT 35%.

| period | games | variant | points / team | rush TDs | pass TDs | FG made | margin SD | total SD | blowout | one-score | OT |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025 | 285 | real | 22.98 | 0.923 | 1.498 | 1.712 | 14.13 | 13.82 | 17.9% | 53.7% | 5.6% |
| 2025 | | v2.1 | 22.53 | 0.951 | 1.418 | 1.721 | 14.90 (+5%) | 13.29 (-4%) | 17.4% (-3%) | 47.1% (-12%) | 4.2% (-25%) |
| 2025 | | v2.2 | 22.54 | 0.949 | 1.429 | 1.701 | 14.46 (+2%) | 13.76 (-0%) | 16.2% (-9%) | 48.2% (-10%) | 4.3% (-23%) |
| 2026 to date | 180 | real | 23.05 | 0.975 | 1.481 | 1.778 | 13.49 | 14.35 | 17.8% | 54.4% | 7.2% |
| 2026 to date | | v2.1 | 22.57 | 0.928 | 1.438 | 1.737 | 14.83 (+10%) | 13.46 (-6%) | 17.2% (-3%) | 47.7% (-12%) | 4.2% (-42%) |
| 2026 to date | | v2.2 | 22.56 | 0.913 | 1.453 | 1.731 | 14.13 (+5%) | 13.85 (-3%) | 15.5% (-13%) | 49.5% (-9%) | 4.4% (-40%) |
| 2025-26 | 465 | real | 23.01 | 0.943 | 1.491 | 1.738 | 13.91 | 14.03 | 17.8% | 54.0% | 6.2% |
| 2025-26 | | v2.1 | 22.55 | 0.942 | 1.426 | 1.727 | 14.88 (+7%) | 13.36 (-5%) | 17.3% (-3%) | 47.3% (-12%) | 4.2% (-32%) |
| 2025-26 | | v2.2 | 22.54 | 0.935 | 1.438 | 1.713 | 14.33 (+3%) | 13.79 (-2%) | 15.9% (-11%) | 48.7% (-10%) | 4.3% (-31%) |

## Margin key numbers (share of games with |final margin| = k)

| period | k | real | v2.1 | v2.2 |
|---|---:|---:|---:|---:|
| 2025 | 3 | 0.161 | 0.102 | 0.104 |
| 2025 | 6 | 0.039 | 0.065 | 0.067 |
| 2025 | 7 | 0.091 | 0.081 | 0.085 |
| 2025 | 10 | 0.035 | 0.052 | 0.052 |
| 2026 to date | 3 | 0.172 | 0.102 | 0.107 |
| 2026 to date | 6 | 0.072 | 0.069 | 0.068 |
| 2026 to date | 7 | 0.078 | 0.077 | 0.081 |
| 2026 to date | 10 | 0.044 | 0.051 | 0.052 |
| 2025-26 | 3 | 0.166 | 0.102 | 0.105 |
| 2025-26 | 6 | 0.052 | 0.066 | 0.067 |
| 2025-26 | 7 | 0.086 | 0.080 | 0.083 |
| 2025-26 | 10 | 0.039 | 0.051 | 0.052 |

## Props vs actual: bias / spread ratio / calibration slope

Bias = sim mean - actual; spread ratio = mean squared error / sim variance (1 = right width); slope of actual on sim mean (1 = right). Pre-holdout references (2019-24) in docs/backlog.md and diagnostics/pbp_stage3_cr2_eval.md. **Flag (user):** RB2 receptions bias was +0.10 on 2023-24, at the 0.1 limit.

### 2025

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 570 | +8.31 | +8.58 | 1.10 | 1.08 | 1.04 | 1.05 |
| WR1_rec_yds | 569 | -2.03 | -2.02 | 0.98 | 0.97 | 0.84 | 0.88 |
| WR1_rec | 569 | -0.209 | -0.208 | 1.06 | 1.07 | 0.89 | 0.91 |
| WR2_rec_yds | 569 | +1.25 | +1.18 | 1.05 | 1.04 | 1.29 | 1.32 |
| WR2_rec | 569 | -0.027 | -0.036 | 1.16 | 1.16 | 1.35 | 1.36 |
| WR3_rec_yds | 569 | +3.62 | +3.70 | 0.93 | 0.91 | 0.81 | 0.82 |
| WR3_rec | 569 | +0.291 | +0.292 | 0.97 | 0.97 | 0.91 | 0.90 |
| TE1_rec_yds | 570 | -2.67 | -2.64 | 1.08 | 1.07 | 1.03 | 1.02 |
| TE1_rec | 570 | -0.147 | -0.145 | 1.08 | 1.07 | 0.91 | 0.90 |
| RB1_rush_yds | 570 | -10.50 | -10.70 | 1.32 | 1.33 | 1.00 | 1.00 |
| RB2_rush_yds | 570 | +2.04 | +1.83 | 1.14 | 1.14 | 0.83 | 0.85 |
| RB1_rec | 570 | -0.245 | -0.229 | 1.03 | 1.02 | 1.27 | 1.26 |
| RB2_rec | 570 | +0.203 | +0.207 | 1.03 | 1.02 | 0.71 | 0.72 |
| RB1_rec_yds | 570 | -2.30 | -2.13 | 1.23 | 1.21 | 1.36 | 1.33 |
| RB2_rec_yds | 570 | +2.00 | +2.02 | 0.90 | 0.88 | 0.60 | 0.61 |
| WR1_catch_rate | 548 | +0.021 | +0.022 | nan | nan | 0.83 | 0.54 |
| WR2_catch_rate | 484 | -0.003 | -0.003 | nan | nan | 1.31 | 1.15 |
| WR3_catch_rate | 456 | +0.000 | -0.001 | nan | nan | 0.82 | 0.94 |
| TE1_catch_rate | 513 | -0.027 | -0.024 | nan | nan | 0.57 | 1.11 |
| RB1_catch_rate | 501 | -0.039 | -0.037 | nan | nan | 0.77 | 0.50 |
| RB2_catch_rate | 318 | -0.068 | -0.068 | nan | nan | -0.50 | -0.51 |

### 2026 to date

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 360 | +1.54 | +2.55 | 1.08 | 1.07 | 0.99 | 1.03 |
| WR1_rec_yds | 360 | -8.56 | -8.43 | 1.21 | 1.20 | 1.10 | 1.12 |
| WR1_rec | 360 | -0.565 | -0.552 | 1.20 | 1.21 | 1.16 | 1.19 |
| WR2_rec_yds | 360 | -0.76 | -0.51 | 1.01 | 0.98 | 1.36 | 1.35 |
| WR2_rec | 360 | -0.196 | -0.179 | 1.21 | 1.18 | 1.62 | 1.63 |
| WR3_rec_yds | 360 | +1.64 | +1.62 | 1.12 | 1.13 | 1.54 | 1.48 |
| WR3_rec | 360 | +0.228 | +0.223 | 1.08 | 1.09 | 1.52 | 1.40 |
| TE1_rec_yds | 360 | -1.33 | -1.25 | 1.09 | 1.07 | 1.28 | 1.32 |
| TE1_rec | 360 | -0.085 | -0.086 | 1.03 | 1.03 | 1.16 | 1.18 |
| RB1_rush_yds | 360 | -11.92 | -12.35 | 1.18 | 1.23 | 1.32 | 1.30 |
| RB2_rush_yds | 360 | +2.47 | +2.33 | 1.15 | 1.16 | 0.65 | 0.66 |
| RB1_rec | 360 | -0.325 | -0.313 | 1.06 | 1.04 | 1.12 | 1.15 |
| RB2_rec | 360 | +0.076 | +0.079 | 1.12 | 1.11 | 1.05 | 1.01 |
| RB1_rec_yds | 360 | -1.57 | -1.46 | 1.17 | 1.16 | 1.31 | 1.30 |
| RB2_rec_yds | 360 | +0.36 | +0.42 | 1.16 | 1.15 | 1.26 | 1.20 |
| WR1_catch_rate | 347 | -0.016 | -0.014 | nan | nan | 0.51 | 0.72 |
| WR2_catch_rate | 332 | +0.002 | +0.005 | nan | nan | 0.79 | 0.97 |
| WR3_catch_rate | 286 | +0.028 | +0.028 | nan | nan | 1.27 | 1.21 |
| TE1_catch_rate | 345 | +0.007 | +0.009 | nan | nan | 0.64 | 0.78 |
| RB1_catch_rate | 323 | -0.043 | -0.039 | nan | nan | 0.40 | 0.76 |
| RB2_catch_rate | 214 | -0.049 | -0.050 | nan | nan | 0.90 | -0.04 |

### 2025-26

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 930 | +5.69 | +6.24 | 1.09 | 1.08 | 1.02 | 1.04 |
| WR1_rec_yds | 929 | -4.56 | -4.50 | 1.07 | 1.06 | 0.93 | 0.96 |
| WR1_rec | 929 | -0.347 | -0.342 | 1.12 | 1.12 | 0.99 | 1.01 |
| WR2_rec_yds | 929 | +0.47 | +0.52 | 1.03 | 1.02 | 1.31 | 1.33 |
| WR2_rec | 929 | -0.093 | -0.091 | 1.18 | 1.17 | 1.43 | 1.45 |
| WR3_rec_yds | 929 | +2.85 | +2.90 | 1.01 | 1.00 | 1.07 | 1.06 |
| WR3_rec | 929 | +0.266 | +0.265 | 1.02 | 1.02 | 1.12 | 1.08 |
| TE1_rec_yds | 930 | -2.15 | -2.10 | 1.08 | 1.07 | 1.11 | 1.12 |
| TE1_rec | 930 | -0.123 | -0.122 | 1.06 | 1.05 | 0.99 | 0.99 |
| RB1_rush_yds | 930 | -11.05 | -11.34 | 1.27 | 1.29 | 1.13 | 1.12 |
| RB2_rush_yds | 930 | +2.20 | +2.02 | 1.14 | 1.15 | 0.76 | 0.78 |
| RB1_rec | 930 | -0.276 | -0.261 | 1.04 | 1.03 | 1.21 | 1.22 |
| RB2_rec | 930 | +0.154 | +0.157 | 1.06 | 1.06 | 0.83 | 0.82 |
| RB1_rec_yds | 930 | -2.02 | -1.87 | 1.21 | 1.19 | 1.34 | 1.32 |
| RB2_rec_yds | 930 | +1.36 | +1.40 | 1.01 | 0.99 | 0.84 | 0.82 |
| WR1_catch_rate | 895 | +0.007 | +0.008 | nan | nan | 0.63 | 0.52 |
| WR2_catch_rate | 816 | -0.001 | -0.000 | nan | nan | 1.13 | 1.10 |
| WR3_catch_rate | 742 | +0.012 | +0.011 | nan | nan | 1.00 | 1.03 |
| TE1_catch_rate | 858 | -0.014 | -0.011 | nan | nan | 0.48 | 0.86 |
| RB1_catch_rate | 824 | -0.041 | -0.038 | nan | nan | 0.62 | 0.60 |
| RB2_catch_rate | 532 | -0.060 | -0.061 | nan | nan | 0.02 | -0.36 |

## Props rule (final) applied to v2.1 -> v2.2 on the holdout (for the record; not a decision input)

| period | prop | bias v2.1 -> v2.2 | slope v2.1 -> v2.2 | SE (bias, slope) | screen |
|---|---|---|---|---|---|
| 2025 | WR2_rec_yds | +1.25 -> +1.18 | 1.29 -> 1.32 | 0.11, 0.03 | minor |
| 2025 | WR1_catch_rate | +0.02 -> +0.02 | 0.83 -> 0.54 | 0.00, 0.25 | minor |
| 2026 to date | QB1_pass_yds | +1.54 -> +2.55 | 0.99 -> 1.03 | 0.90, 0.05 | minor |
| 2026 to date | TE1_rec_yds | -1.33 -> -1.25 | 1.28 -> 1.32 | 0.14, 0.04 | minor |
| 2025-26 | WR1_catch_rate | +0.01 -> +0.01 | 0.63 -> 0.52 | 0.00, 0.17 | minor |

## TD calibration by position (sim / actual TDs)

| period | slot | v2.1 | v2.2 |
|---|---|---:|---:|
| 2025 | RB1 rush TD | 0.91 | 0.91 |
| 2025 | RB2 rush TD | 0.98 | 0.98 |
| 2025 | RB rec TD | 0.96 | 0.97 |
| 2025 | WR1 rec TD | 0.95 | 0.95 |
| 2025 | WR2 rec TD | 0.92 | 0.92 |
| 2025 | TE1 rec TD | 0.76 | 0.76 |
| 2026 to date | RB1 rush TD | 0.74 | 0.73 |
| 2026 to date | RB2 rush TD | 1.07 | 1.04 |
| 2026 to date | RB rec TD | 1.09 | 1.10 |
| 2026 to date | WR1 rec TD | 0.95 | 0.95 |
| 2026 to date | WR2 rec TD | 0.99 | 1.01 |
| 2026 to date | TE1 rec TD | 0.86 | 0.87 |
| 2025-26 | RB1 rush TD | 0.83 | 0.83 |
| 2025-26 | RB2 rush TD | 1.01 | 1.00 |
| 2025-26 | RB rec TD | 1.01 | 1.02 |
| 2025-26 | WR1 rec TD | 0.95 | 0.95 |
| 2025-26 | WR2 rec TD | 0.94 | 0.95 |
| 2025-26 | TE1 rec TD | 0.79 | 0.80 |

## Same-game: QB1 passing yards vs each slot (sim: within-game across sims; real: residuals vs v2.2 means)

Real side still measured against the sim's own means (v2.3 item 1 fixes the measurement).

| period | slot | stat | real | v2.1 | v2.2 |
|---|---|---|---:|---:|---:|
| 2025-26 | WR1 | rec | 0.322 | 0.273 | 0.274 |
| 2025-26 | WR1 | rec_yds | 0.438 | 0.363 | 0.364 |
| 2025-26 | WR2 | rec | 0.307 | 0.234 | 0.236 |
| 2025-26 | WR2 | rec_yds | 0.358 | 0.305 | 0.306 |
| 2025-26 | WR3 | rec | 0.171 | 0.172 | 0.162 |
| 2025-26 | WR3 | rec_yds | 0.215 | 0.234 | 0.232 |
| 2025-26 | TE1 | rec | 0.263 | 0.179 | 0.179 |
| 2025-26 | TE1 | rec_yds | 0.356 | 0.237 | 0.239 |
| 2025-26 | RB1 | rec | 0.204 | 0.094 | 0.094 |
| 2025-26 | RB1 | rec_yds | 0.265 | 0.158 | 0.158 |
| 2025-26 | RB2 | rec | 0.060 | 0.069 | 0.070 |
| 2025-26 | RB2 | rec_yds | 0.110 | 0.117 | 0.118 |
