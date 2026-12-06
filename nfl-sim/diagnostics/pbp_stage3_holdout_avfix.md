# v2.2 holdout check: 2025 and 2026 to date (report only, no tuning; 2026-12-05); v2.2 = plain_av_dir_pm_gs4_cu12_cr2_rs -- re-run with corrected availability (stage3/roster_status.py, 2026-12-06)

    NFLSIM_S3_HOLDOUT=2025 / 2026 python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4         --variants plain_av_dir_pm_gs4_cu12_cr2_rs plain_av_dir_pm_rs     python -m nflsim.pbp_stage3.holdout_eval [--runtime "..."]

**Not fully out of sample:** the live long-run TD targets (longplay_fit, RUN_BLEND_W = 0.5) use 2025-26 at half weight; no adopted v2.2 parameter reads them, but read the long-play and yardage results with that in mind. The 2026 game-level config (Stage 2 holdout) was fit on 2023-25, so 2026 games are out of sample for it, 2025 games were in its fit. 2026 has no participation data (snap-count exit piece off, as in live v2.1).

Runtime: 10.3 + 6.6 min (2025, 2026; 3 variants, anchors re-solved).

## Team scoring and margins

Tolerances as in Stage 2: margin / total SD 6%, blowout (|margin| >= 21) 15%, one-score 8%, OT 35%.

| period | games | variant | points / team | rush TDs | pass TDs | FG made | margin SD | total SD | blowout | one-score | OT |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025 | 285 | real | 22.98 | 0.923 | 1.498 | 1.712 | 14.13 | 13.82 | 17.9% | 53.7% | 5.6% |
| 2025 | | v2.1 | 22.47 | 0.950 | 1.407 | 1.727 | 14.97 (+6%) | 13.24 (-4%) | 17.6% (-2%) | 46.8% (-13%) | 4.1% (-27%) |
| 2025 | | v2.2 | 22.43 | 0.937 | 1.431 | 1.694 | 14.38 (+2%) | 13.62 (-1%) | 16.0% (-11%) | 48.7% (-9%) | 4.1% (-26%) |
| 2026 to date | 180 | real | 23.05 | 0.975 | 1.481 | 1.778 | 13.49 | 14.35 | 17.8% | 54.4% | 7.2% |
| 2026 to date | | v2.1 | 22.54 | 0.924 | 1.431 | 1.742 | 14.75 (+9%) | 13.40 (-7%) | 17.4% (-2%) | 47.7% (-12%) | 4.4% (-39%) |
| 2026 to date | | v2.2 | 22.63 | 0.914 | 1.469 | 1.710 | 14.21 (+5%) | 13.90 (-3%) | 15.8% (-11%) | 49.4% (-9%) | 4.4% (-39%) |
| 2025-26 | 465 | real | 23.01 | 0.943 | 1.491 | 1.738 | 13.91 | 14.03 | 17.8% | 54.0% | 6.2% |
| 2025-26 | | v2.1 | 22.50 | 0.940 | 1.417 | 1.733 | 14.89 (+7%) | 13.30 (-5%) | 17.5% (-2%) | 47.1% (-13%) | 4.2% (-32%) |
| 2025-26 | | v2.2 | 22.50 | 0.928 | 1.445 | 1.700 | 14.32 (+3%) | 13.73 (-2%) | 15.9% (-11%) | 49.0% (-9%) | 4.2% (-32%) |

## Margin key numbers (share of games with |final margin| = k)

| period | k | real | v2.1 | v2.2 |
|---|---:|---:|---:|---:|
| 2025 | 3 | 0.161 | 0.101 | 0.106 |
| 2025 | 6 | 0.039 | 0.063 | 0.068 |
| 2025 | 7 | 0.091 | 0.082 | 0.081 |
| 2025 | 10 | 0.035 | 0.053 | 0.052 |
| 2026 to date | 3 | 0.172 | 0.105 | 0.106 |
| 2026 to date | 6 | 0.072 | 0.066 | 0.068 |
| 2026 to date | 7 | 0.078 | 0.077 | 0.081 |
| 2026 to date | 10 | 0.044 | 0.049 | 0.052 |
| 2025-26 | 3 | 0.166 | 0.103 | 0.106 |
| 2025-26 | 6 | 0.052 | 0.064 | 0.068 |
| 2025-26 | 7 | 0.086 | 0.080 | 0.081 |
| 2025-26 | 10 | 0.039 | 0.051 | 0.052 |

## Props vs actual: bias / spread ratio / calibration slope

Bias = sim mean - actual; spread ratio = mean squared error / sim variance (1 = right width); slope of actual on sim mean (1 = right). Pre-holdout references (2019-24) in docs/backlog.md and diagnostics/pbp_stage3_cr2_eval.md. **Flag (user):** RB2 receptions bias was +0.10 on 2023-24, at the 0.1 limit.

### 2025

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 570 | +8.51 | +9.50 | 1.10 | 1.09 | 1.04 | 1.10 |
| WR1_rec_yds | 569 | +3.36 | +3.45 | 0.83 | 0.84 | 0.96 | 0.94 |
| WR1_rec | 569 | +0.222 | +0.245 | 0.84 | 0.84 | 1.05 | 1.01 |
| WR2_rec_yds | 569 | +1.77 | +1.68 | 0.89 | 0.91 | 1.19 | 1.19 |
| WR2_rec | 569 | -0.007 | +0.010 | 0.91 | 0.92 | 1.20 | 1.20 |
| WR3_rec_yds | 567 | +3.00 | +3.09 | 0.90 | 0.89 | 0.88 | 0.92 |
| WR3_rec | 567 | +0.302 | +0.319 | 0.89 | 0.87 | 0.96 | 0.97 |
| TE1_rec_yds | 570 | -0.28 | -0.37 | 0.89 | 0.91 | 1.02 | 1.01 |
| TE1_rec | 570 | +0.102 | +0.110 | 0.84 | 0.84 | 0.90 | 0.88 |
| RB1_rush_yds | 570 | -7.25 | -8.28 | 1.07 | 1.12 | 0.89 | 0.88 |
| RB2_rush_yds | 568 | -0.79 | -1.23 | 0.82 | 0.85 | 1.03 | 1.04 |
| RB1_rec | 570 | -0.096 | +0.009 | 0.83 | 0.77 | 1.04 | 1.00 |
| RB2_rec | 568 | +0.026 | +0.080 | 0.92 | 0.88 | 0.90 | 0.88 |
| RB1_rec_yds | 570 | -1.25 | -0.51 | 1.06 | 1.01 | 1.14 | 1.10 |
| RB2_rec_yds | 568 | +0.74 | +1.11 | 0.87 | 0.85 | 0.85 | 0.82 |
| WR1_catch_rate | 563 | +0.021 | +0.027 | nan | nan | 0.61 | 0.76 |
| WR2_catch_rate | 546 | -0.006 | +0.001 | nan | nan | 1.41 | 1.35 |
| WR3_catch_rate | 497 | -0.005 | +0.002 | nan | nan | 0.42 | 0.62 |
| TE1_catch_rate | 541 | -0.026 | -0.022 | nan | nan | 0.37 | 0.32 |
| RB1_catch_rate | 532 | -0.044 | -0.010 | nan | nan | -0.17 | 0.73 |
| RB2_catch_rate | 383 | -0.064 | -0.027 | nan | nan | -0.21 | -0.31 |

### 2026 to date

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 360 | +2.29 | +3.86 | 1.08 | 1.07 | 1.03 | 1.01 |
| WR1_rec_yds | 360 | -4.40 | -4.47 | 1.03 | 1.02 | 1.04 | 1.08 |
| WR1_rec | 360 | -0.217 | -0.200 | 0.95 | 0.93 | 1.16 | 1.19 |
| WR2_rec_yds | 360 | +1.75 | +1.80 | 0.84 | 0.85 | 1.19 | 1.16 |
| WR2_rec | 360 | -0.002 | +0.017 | 1.02 | 1.01 | 1.38 | 1.37 |
| WR3_rec_yds | 360 | +1.82 | +2.13 | 1.00 | 0.99 | 1.34 | 1.30 |
| WR3_rec | 360 | +0.265 | +0.287 | 0.95 | 0.94 | 1.21 | 1.24 |
| TE1_rec_yds | 360 | +2.72 | +2.64 | 0.97 | 0.96 | 1.05 | 1.06 |
| TE1_rec | 360 | +0.331 | +0.332 | 0.89 | 0.89 | 0.98 | 0.98 |
| RB1_rush_yds | 360 | -6.71 | -7.45 | 0.97 | 1.01 | 1.33 | 1.32 |
| RB2_rush_yds | 355 | -0.79 | -1.10 | 1.01 | 1.00 | 0.88 | 0.92 |
| RB1_rec | 360 | -0.097 | -0.006 | 0.94 | 0.88 | 0.79 | 0.80 |
| RB2_rec | 355 | -0.034 | +0.005 | 1.00 | 0.96 | 0.97 | 0.94 |
| RB1_rec_yds | 360 | -0.03 | +0.74 | 1.08 | 1.03 | 0.96 | 0.92 |
| RB2_rec_yds | 355 | -0.43 | -0.08 | 1.10 | 1.05 | 1.10 | 1.12 |
| WR1_catch_rate | 358 | -0.016 | -0.008 | nan | nan | 1.06 | 1.36 |
| WR2_catch_rate | 349 | +0.001 | +0.009 | nan | nan | 0.86 | 0.59 |
| WR3_catch_rate | 315 | +0.035 | +0.044 | nan | nan | 0.47 | 0.73 |
| TE1_catch_rate | 348 | +0.004 | +0.010 | nan | nan | 0.91 | 0.82 |
| RB1_catch_rate | 330 | -0.040 | -0.009 | nan | nan | 0.39 | 0.63 |
| RB2_catch_rate | 257 | -0.048 | -0.017 | nan | nan | 0.45 | -0.14 |

### 2025-26

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 930 | +6.10 | +7.32 | 1.09 | 1.08 | 1.04 | 1.06 |
| WR1_rec_yds | 929 | +0.36 | +0.38 | 0.91 | 0.91 | 0.97 | 0.98 |
| WR1_rec | 929 | +0.052 | +0.072 | 0.88 | 0.87 | 1.07 | 1.06 |
| WR2_rec_yds | 929 | +1.76 | +1.73 | 0.87 | 0.88 | 1.19 | 1.18 |
| WR2_rec | 929 | -0.005 | +0.013 | 0.95 | 0.95 | 1.26 | 1.26 |
| WR3_rec_yds | 927 | +2.54 | +2.72 | 0.94 | 0.93 | 1.07 | 1.07 |
| WR3_rec | 927 | +0.287 | +0.307 | 0.91 | 0.90 | 1.06 | 1.08 |
| TE1_rec_yds | 930 | +0.88 | +0.80 | 0.92 | 0.93 | 1.02 | 1.02 |
| TE1_rec | 930 | +0.190 | +0.196 | 0.86 | 0.86 | 0.92 | 0.91 |
| RB1_rush_yds | 930 | -7.04 | -7.96 | 1.03 | 1.08 | 1.08 | 1.07 |
| RB2_rush_yds | 923 | -0.79 | -1.18 | 0.89 | 0.91 | 0.98 | 1.00 |
| RB1_rec | 930 | -0.096 | +0.003 | 0.87 | 0.81 | 0.94 | 0.92 |
| RB2_rec | 923 | +0.003 | +0.051 | 0.95 | 0.91 | 0.93 | 0.91 |
| RB1_rec_yds | 930 | -0.78 | -0.02 | 1.07 | 1.02 | 1.07 | 1.02 |
| RB2_rec_yds | 923 | +0.29 | +0.65 | 0.97 | 0.93 | 0.96 | 0.95 |
| WR1_catch_rate | 921 | +0.007 | +0.013 | nan | nan | 0.70 | 0.93 |
| WR2_catch_rate | 895 | -0.003 | +0.004 | nan | nan | 1.21 | 1.08 |
| WR3_catch_rate | 812 | +0.012 | +0.020 | nan | nan | 0.40 | 0.61 |
| TE1_catch_rate | 889 | -0.015 | -0.010 | nan | nan | 0.49 | 0.41 |
| RB1_catch_rate | 862 | -0.042 | -0.010 | nan | nan | 0.04 | 0.69 |
| RB2_catch_rate | 640 | -0.057 | -0.023 | nan | nan | 0.06 | -0.25 |

## Props rule (final) applied to v2.1 -> v2.2 on the holdout (for the record; not a decision input)

| period | prop | bias v2.1 -> v2.2 | slope v2.1 -> v2.2 | SE (bias, slope) | screen |
|---|---|---|---|---|---|
| 2025 | QB1_pass_yds | +8.51 -> +9.50 | 1.04 -> 1.10 | 0.30, 0.05 | minor |
| 2025 | RB1_rush_yds | -7.25 -> -8.28 | 0.89 -> 0.88 | 0.10, 0.03 | fail |
| 2025 | TE1_catch_rate | -0.03 -> -0.02 | 0.37 -> 0.32 | 0.00, 0.25 | minor |
| 2026 to date | QB1_pass_yds | +2.29 -> +3.86 | 1.03 -> 1.01 | 1.11, 0.04 | minor |
| 2026 to date | WR1_rec_yds | -4.40 -> -4.47 | 1.04 -> 1.08 | 0.17, 0.05 | minor |
| 2026 to date | WR1_catch_rate | -0.02 -> -0.01 | 1.06 -> 1.36 | 0.00, 0.32 | minor |
| 2026 to date | WR2_catch_rate | +0.00 -> +0.01 | 0.86 -> 0.59 | 0.01, 0.33 | minor |
| 2026 to date | TE1_catch_rate | +0.00 -> +0.01 | 0.91 -> 0.82 | 0.00, 0.28 | minor |
| 2025-26 | QB1_pass_yds | +6.10 -> +7.32 | 1.04 -> 1.06 | 0.22, 0.03 | fail |
| 2025-26 | TE1_catch_rate | -0.01 -> -0.01 | 0.49 -> 0.41 | 0.00, 0.19 | minor |

## TD calibration by position (sim / actual TDs)

| period | slot | v2.1 | v2.2 |
|---|---|---:|---:|
| 2025 | RB1 rush TD | 0.97 | 0.96 |
| 2025 | RB2 rush TD | 0.96 | 0.93 |
| 2025 | RB rec TD | 0.96 | 1.03 |
| 2025 | WR1 rec TD | 1.03 | 1.03 |
| 2025 | WR2 rec TD | 0.90 | 0.91 |
| 2025 | TE1 rec TD | 0.81 | 0.82 |
| 2026 to date | RB1 rush TD | 0.82 | 0.81 |
| 2026 to date | RB2 rush TD | 1.04 | 1.03 |
| 2026 to date | RB rec TD | 1.15 | 1.23 |
| 2026 to date | WR1 rec TD | 1.01 | 1.03 |
| 2026 to date | WR2 rec TD | 1.04 | 1.06 |
| 2026 to date | TE1 rec TD | 0.96 | 0.97 |
| 2025-26 | RB1 rush TD | 0.91 | 0.89 |
| 2025-26 | RB2 rush TD | 0.98 | 0.97 |
| 2025-26 | RB rec TD | 1.03 | 1.10 |
| 2025-26 | WR1 rec TD | 1.02 | 1.03 |
| 2025-26 | WR2 rec TD | 0.95 | 0.97 |
| 2025-26 | TE1 rec TD | 0.86 | 0.87 |

## Same-game: QB1 passing yards vs each slot (sim: within-game across sims; real: residuals vs v2.2 means)

Real side still measured against the sim's own means (v2.3 item 1 fixes the measurement).

| period | slot | stat | real | v2.1 | v2.2 |
|---|---|---|---:|---:|---:|
| 2025-26 | WR1 | rec | 0.323 | 0.291 | 0.286 |
| 2025-26 | WR1 | rec_yds | 0.438 | 0.382 | 0.382 |
| 2025-26 | WR2 | rec | 0.328 | 0.248 | 0.243 |
| 2025-26 | WR2 | rec_yds | 0.378 | 0.322 | 0.319 |
| 2025-26 | WR3 | rec | 0.197 | 0.172 | 0.171 |
| 2025-26 | WR3 | rec_yds | 0.250 | 0.239 | 0.240 |
| 2025-26 | TE1 | rec | 0.276 | 0.188 | 0.188 |
| 2025-26 | TE1 | rec_yds | 0.364 | 0.248 | 0.249 |
| 2025-26 | RB1 | rec | 0.231 | 0.095 | 0.095 |
| 2025-26 | RB1 | rec_yds | 0.291 | 0.158 | 0.162 |
| 2025-26 | RB2 | rec | 0.058 | 0.070 | 0.074 |
| 2025-26 | RB2 | rec_yds | 0.108 | 0.116 | 0.123 |
