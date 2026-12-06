# v2.2 holdout check: 2025 and 2026 to date (report only, no tuning; 2026-12-05)

    NFLSIM_S3_HOLDOUT=2025 / 2026 python -m nflsim.pbp_stage3.remeasure --mode screen --workers 4         --variants plain_av_dir_pm_gs4_cu12_cr2_rs plain_av_dir_pm_rs     python -m nflsim.pbp_stage3.holdout_eval [--runtime "..."]

**Not fully out of sample:** the live long-run TD targets (longplay_fit, RUN_BLEND_W = 0.5) use 2025-26 at half weight; no adopted v2.2 parameter reads them, but read the long-play and yardage results with that in mind. The 2026 game-level config (Stage 2 holdout) was fit on 2023-25, so 2026 games are out of sample for it, 2025 games were in its fit. 2026 has no participation data (snap-count exit piece off, as in live v2.1).

Runtime: 4.1 + 5.1 min sims (2025 v2.2 from the first attempt, 3.7 min).

## Team scoring and margins

Tolerances as in Stage 2: margin / total SD 6%, blowout (|margin| >= 21) 15%, one-score 8%, OT 35%.

| period | games | variant | points / team | rush TDs | pass TDs | FG made | margin SD | total SD | blowout | one-score | OT |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025 | 285 | real | 22.98 | 0.923 | 1.498 | 1.712 | 14.13 | 13.82 | 17.9% | 53.7% | 5.6% |
| 2025 | | v2.1 | 22.53 | 0.951 | 1.418 | 1.721 | 14.90 (+5%) | 13.29 (-4%) | 17.4% (-3%) | 47.1% (-12%) | 4.2% (-25%) |
| 2025 | | v2.2 | 22.54 | 0.944 | 1.443 | 1.688 | 14.45 (+2%) | 13.73 (-1%) | 16.3% (-9%) | 48.7% (-9%) | 4.4% (-22%) |
| 2026 to date | 180 | real | 23.05 | 0.975 | 1.481 | 1.778 | 13.49 | 14.35 | 17.8% | 54.4% | 7.2% |
| 2026 to date | | v2.1 | 22.57 | 0.928 | 1.438 | 1.737 | 14.83 (+10%) | 13.46 (-6%) | 17.2% (-3%) | 47.7% (-12%) | 4.2% (-42%) |
| 2026 to date | | v2.2 | 22.53 | 0.906 | 1.461 | 1.721 | 14.15 (+5%) | 13.72 (-4%) | 15.7% (-12%) | 49.4% (-9%) | 4.3% (-40%) |
| 2025-26 | 465 | real | 23.01 | 0.943 | 1.491 | 1.738 | 13.91 | 14.03 | 17.8% | 54.0% | 6.2% |
| 2025-26 | | v2.1 | 22.55 | 0.942 | 1.426 | 1.727 | 14.88 (+7%) | 13.36 (-5%) | 17.3% (-3%) | 47.3% (-12%) | 4.2% (-32%) |
| 2025-26 | | v2.2 | 22.53 | 0.929 | 1.450 | 1.701 | 14.34 (+3%) | 13.73 (-2%) | 16.1% (-10%) | 49.0% (-9%) | 4.4% (-30%) |

## Margin key numbers (share of games with |final margin| = k)

| period | k | real | v2.1 | v2.2 |
|---|---:|---:|---:|---:|
| 2025 | 3 | 0.161 | 0.102 | 0.104 |
| 2025 | 6 | 0.039 | 0.065 | 0.069 |
| 2025 | 7 | 0.091 | 0.081 | 0.083 |
| 2025 | 10 | 0.035 | 0.052 | 0.052 |
| 2026 to date | 3 | 0.172 | 0.102 | 0.110 |
| 2026 to date | 6 | 0.072 | 0.069 | 0.069 |
| 2026 to date | 7 | 0.078 | 0.077 | 0.079 |
| 2026 to date | 10 | 0.044 | 0.051 | 0.053 |
| 2025-26 | 3 | 0.166 | 0.102 | 0.106 |
| 2025-26 | 6 | 0.052 | 0.066 | 0.069 |
| 2025-26 | 7 | 0.086 | 0.080 | 0.081 |
| 2025-26 | 10 | 0.039 | 0.051 | 0.052 |

## Props vs actual: bias / spread ratio / calibration slope

Bias = sim mean - actual; spread ratio = mean squared error / sim variance (1 = right width); slope of actual on sim mean (1 = right). Pre-holdout references (2019-24) in docs/backlog.md and diagnostics/pbp_stage3_cr2_eval.md. **Flag (user):** RB2 receptions bias was +0.10 on 2023-24, at the 0.1 limit.

### 2025

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 570 | +8.31 | +9.86 | 1.10 | 1.07 | 1.04 | 1.10 |
| WR1_rec_yds | 569 | -2.03 | -2.09 | 0.98 | 0.98 | 0.84 | 0.89 |
| WR1_rec | 569 | -0.209 | -0.192 | 1.06 | 1.06 | 0.89 | 0.91 |
| WR2_rec_yds | 569 | +1.25 | +1.38 | 1.05 | 1.05 | 1.29 | 1.28 |
| WR2_rec | 569 | -0.027 | -0.006 | 1.16 | 1.15 | 1.35 | 1.34 |
| WR3_rec_yds | 569 | +3.62 | +3.77 | 0.93 | 0.93 | 0.81 | 0.79 |
| WR3_rec | 569 | +0.291 | +0.310 | 0.97 | 0.97 | 0.91 | 0.87 |
| TE1_rec_yds | 570 | -2.67 | -2.62 | 1.08 | 1.08 | 1.03 | 1.00 |
| TE1_rec | 570 | -0.147 | -0.136 | 1.08 | 1.08 | 0.91 | 0.87 |
| RB1_rush_yds | 570 | -10.50 | -11.27 | 1.32 | 1.37 | 1.00 | 1.00 |
| RB2_rush_yds | 570 | +2.04 | +1.64 | 1.14 | 1.15 | 0.83 | 0.86 |
| RB1_rec | 570 | -0.245 | -0.161 | 1.03 | 0.98 | 1.27 | 1.21 |
| RB2_rec | 570 | +0.203 | +0.252 | 1.03 | 0.99 | 0.71 | 0.71 |
| RB1_rec_yds | 570 | -2.30 | -1.67 | 1.23 | 1.17 | 1.36 | 1.31 |
| RB2_rec_yds | 570 | +2.00 | +2.32 | 0.90 | 0.86 | 0.60 | 0.64 |
| WR1_catch_rate | 548 | +0.021 | +0.027 | nan | nan | 0.83 | 0.80 |
| WR2_catch_rate | 484 | -0.003 | +0.004 | nan | nan | 1.31 | 1.22 |
| WR3_catch_rate | 456 | +0.000 | +0.007 | nan | nan | 0.82 | 1.22 |
| TE1_catch_rate | 513 | -0.027 | -0.022 | nan | nan | 0.57 | 0.89 |
| RB1_catch_rate | 501 | -0.039 | -0.006 | nan | nan | 0.77 | 0.27 |
| RB2_catch_rate | 318 | -0.068 | -0.033 | nan | nan | -0.50 | -0.72 |

### 2026 to date

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 360 | +1.54 | +3.14 | 1.08 | 1.07 | 0.99 | 1.04 |
| WR1_rec_yds | 360 | -8.56 | -8.58 | 1.21 | 1.22 | 1.10 | 1.10 |
| WR1_rec | 360 | -0.565 | -0.541 | 1.20 | 1.20 | 1.16 | 1.16 |
| WR2_rec_yds | 360 | -0.76 | -0.60 | 1.01 | 1.00 | 1.36 | 1.34 |
| WR2_rec | 360 | -0.196 | -0.173 | 1.21 | 1.18 | 1.62 | 1.64 |
| WR3_rec_yds | 360 | +1.64 | +1.50 | 1.12 | 1.15 | 1.54 | 1.46 |
| WR3_rec | 360 | +0.228 | +0.235 | 1.08 | 1.09 | 1.52 | 1.44 |
| TE1_rec_yds | 360 | -1.33 | -1.26 | 1.09 | 1.08 | 1.28 | 1.30 |
| TE1_rec | 360 | -0.085 | -0.080 | 1.03 | 1.02 | 1.16 | 1.19 |
| RB1_rush_yds | 360 | -11.92 | -12.85 | 1.18 | 1.25 | 1.32 | 1.33 |
| RB2_rush_yds | 360 | +2.47 | +2.11 | 1.15 | 1.17 | 0.65 | 0.67 |
| RB1_rec | 360 | -0.325 | -0.235 | 1.06 | 0.99 | 1.12 | 1.07 |
| RB2_rec | 360 | +0.076 | +0.122 | 1.12 | 1.07 | 1.05 | 1.00 |
| RB1_rec_yds | 360 | -1.57 | -0.86 | 1.17 | 1.13 | 1.31 | 1.24 |
| RB2_rec_yds | 360 | +0.36 | +0.78 | 1.16 | 1.09 | 1.26 | 1.26 |
| WR1_catch_rate | 347 | -0.016 | -0.009 | nan | nan | 0.51 | 0.73 |
| WR2_catch_rate | 332 | +0.002 | +0.011 | nan | nan | 0.79 | 1.24 |
| WR3_catch_rate | 286 | +0.028 | +0.036 | nan | nan | 1.27 | 0.63 |
| TE1_catch_rate | 345 | +0.007 | +0.012 | nan | nan | 0.64 | 0.47 |
| RB1_catch_rate | 323 | -0.043 | -0.009 | nan | nan | 0.40 | 0.74 |
| RB2_catch_rate | 214 | -0.049 | -0.018 | nan | nan | 0.90 | 0.12 |

### 2025-26

| prop | n | bias v2.1 | v2.2 | spread ratio v2.1 | v2.2 | slope v2.1 | v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QB1_pass_yds | 930 | +5.69 | +7.26 | 1.09 | 1.07 | 1.02 | 1.08 |
| WR1_rec_yds | 929 | -4.56 | -4.60 | 1.07 | 1.07 | 0.93 | 0.96 |
| WR1_rec | 929 | -0.347 | -0.328 | 1.12 | 1.11 | 0.99 | 0.99 |
| WR2_rec_yds | 929 | +0.47 | +0.62 | 1.03 | 1.03 | 1.31 | 1.30 |
| WR2_rec | 929 | -0.093 | -0.071 | 1.18 | 1.16 | 1.43 | 1.43 |
| WR3_rec_yds | 929 | +2.85 | +2.89 | 1.01 | 1.01 | 1.07 | 1.03 |
| WR3_rec | 929 | +0.266 | +0.281 | 1.02 | 1.02 | 1.12 | 1.07 |
| TE1_rec_yds | 930 | -2.15 | -2.09 | 1.08 | 1.08 | 1.11 | 1.10 |
| TE1_rec | 930 | -0.123 | -0.115 | 1.06 | 1.06 | 0.99 | 0.97 |
| RB1_rush_yds | 930 | -11.05 | -11.88 | 1.27 | 1.32 | 1.13 | 1.13 |
| RB2_rush_yds | 930 | +2.20 | +1.82 | 1.14 | 1.16 | 0.76 | 0.79 |
| RB1_rec | 930 | -0.276 | -0.190 | 1.04 | 0.98 | 1.21 | 1.16 |
| RB2_rec | 930 | +0.154 | +0.202 | 1.06 | 1.02 | 0.83 | 0.81 |
| RB1_rec_yds | 930 | -2.02 | -1.36 | 1.21 | 1.15 | 1.34 | 1.28 |
| RB2_rec_yds | 930 | +1.36 | +1.72 | 1.01 | 0.95 | 0.84 | 0.87 |
| WR1_catch_rate | 895 | +0.007 | +0.014 | nan | nan | 0.63 | 0.69 |
| WR2_catch_rate | 816 | -0.001 | +0.007 | nan | nan | 1.13 | 1.24 |
| WR3_catch_rate | 742 | +0.012 | +0.018 | nan | nan | 1.00 | 0.97 |
| TE1_catch_rate | 858 | -0.014 | -0.009 | nan | nan | 0.48 | 0.61 |
| RB1_catch_rate | 824 | -0.041 | -0.007 | nan | nan | 0.62 | 0.44 |
| RB2_catch_rate | 532 | -0.060 | -0.027 | nan | nan | 0.02 | -0.44 |

## Props rule (final) applied to v2.1 -> v2.2 on the holdout (for the record; not a decision input)

| period | prop | bias v2.1 -> v2.2 | slope v2.1 -> v2.2 | SE (bias, slope) | screen |
|---|---|---|---|---|---|
| 2025 | QB1_pass_yds | +8.31 -> +9.86 | 1.04 -> 1.10 | 0.35, 0.06 | fail |
| 2025 | WR3_rec | +0.29 -> +0.31 | 0.91 -> 0.87 | 0.01, 0.04 | minor |
| 2025 | TE1_rec | -0.15 -> -0.14 | 0.91 -> 0.87 | 0.01, 0.03 | minor |
| 2025 | WR1_catch_rate | +0.02 -> +0.03 | 0.83 -> 0.80 | 0.00, 0.18 | minor |
| 2025 | WR3_catch_rate | +0.00 -> +0.01 | 0.82 -> 1.22 | 0.01, 0.33 | minor |
| 2026 to date | QB1_pass_yds | +1.54 -> +3.14 | 0.99 -> 1.04 | 1.30, 0.06 | minor |
| 2026 to date | TE1_rec | -0.09 -> -0.08 | 1.16 -> 1.19 | 0.01, 0.03 | minor |
| 2026 to date | WR2_catch_rate | +0.00 -> +0.01 | 0.79 -> 1.24 | 0.01, 0.43 | minor |
| 2026 to date | WR3_catch_rate | +0.03 -> +0.04 | 1.27 -> 0.63 | 0.00, 0.55 | minor |
| 2026 to date | TE1_catch_rate | +0.01 -> +0.01 | 0.64 -> 0.47 | 0.00, 0.33 | minor |
| 2025-26 | QB1_pass_yds | +5.69 -> +7.26 | 1.02 -> 1.08 | 0.26, 0.05 | fail |
| 2025-26 | WR2_catch_rate | -0.00 -> +0.01 | 1.13 -> 1.24 | 0.01, 0.19 | minor |

## TD calibration by position (sim / actual TDs)

| period | slot | v2.1 | v2.2 |
|---|---|---:|---:|
| 2025 | RB1 rush TD | 0.91 | 0.90 |
| 2025 | RB2 rush TD | 0.98 | 0.97 |
| 2025 | RB rec TD | 0.96 | 1.02 |
| 2025 | WR1 rec TD | 0.95 | 0.95 |
| 2025 | WR2 rec TD | 0.92 | 0.93 |
| 2025 | TE1 rec TD | 0.76 | 0.76 |
| 2026 to date | RB1 rush TD | 0.74 | 0.72 |
| 2026 to date | RB2 rush TD | 1.07 | 1.04 |
| 2026 to date | RB rec TD | 1.09 | 1.15 |
| 2026 to date | WR1 rec TD | 0.95 | 0.95 |
| 2026 to date | WR2 rec TD | 0.99 | 1.00 |
| 2026 to date | TE1 rec TD | 0.86 | 0.88 |
| 2025-26 | RB1 rush TD | 0.83 | 0.82 |
| 2025-26 | RB2 rush TD | 1.01 | 1.00 |
| 2025-26 | RB rec TD | 1.01 | 1.07 |
| 2025-26 | WR1 rec TD | 0.95 | 0.95 |
| 2025-26 | WR2 rec TD | 0.94 | 0.96 |
| 2025-26 | TE1 rec TD | 0.79 | 0.81 |

## Same-game: QB1 passing yards vs each slot (sim: within-game across sims; real: residuals vs v2.2 means)

Real side still measured against the sim's own means (v2.3 item 1 fixes the measurement).

| period | slot | stat | real | v2.1 | v2.2 |
|---|---|---|---:|---:|---:|
| 2025-26 | WR1 | rec | 0.316 | 0.273 | 0.272 |
| 2025-26 | WR1 | rec_yds | 0.432 | 0.363 | 0.362 |
| 2025-26 | WR2 | rec | 0.306 | 0.234 | 0.233 |
| 2025-26 | WR2 | rec_yds | 0.360 | 0.305 | 0.307 |
| 2025-26 | WR3 | rec | 0.171 | 0.172 | 0.165 |
| 2025-26 | WR3 | rec_yds | 0.214 | 0.234 | 0.232 |
| 2025-26 | TE1 | rec | 0.263 | 0.179 | 0.178 |
| 2025-26 | TE1 | rec_yds | 0.353 | 0.237 | 0.240 |
| 2025-26 | RB1 | rec | 0.207 | 0.094 | 0.095 |
| 2025-26 | RB1 | rec_yds | 0.267 | 0.158 | 0.159 |
| 2025-26 | RB2 | rec | 0.057 | 0.069 | 0.070 |
| 2025-26 | RB2 | rec_yds | 0.106 | 0.117 | 0.119 |
