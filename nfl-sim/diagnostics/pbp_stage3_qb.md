# Stage 3, item 1: QB-change games (2026-12-04, final run)

QB ratings: one prior + backup drop-off c (user choice 2026-12-04 (one-SE rule picked 'draft group + experience prior + c'; near-tie, fewer settings)); rating settings fit on 2019-2022; lambda 0.399 and c -0.0370 fit on 2019-2024. Anchor split: equal (chosen using 2019-24). **2023-24 is not a clean out-of-sample check for lambda, c or the split**; it still is for the rating settings. Engine and Stage 2 settings: config/holdout/pbp_engine_2025.toml (tuned on 2019-24). 500 sims per game; the anchor solves with 300 sims, up to 8 updates. Control: 400 regular-starter games (fixed sample).

## Win probability, QB-change games

Brier score (lower is better). Market: no-vig closing moneyline. Paired difference Stage 3 - Stage 2 with SE.

| predictor | 2019-22 (in-sample) | 2023-24 (out-of-sample) |
|---|---:|---:|
| Stage 2, anchor off | 0.2153 | 0.2282 |
| Stage 3, anchor off | 0.2075 | 0.2200 |
| Stage 2, anchor on | 0.1914 | 0.2129 |
| Stage 3, anchor on (equal split) | 0.1911 | 0.2112 |
| Market | 0.1881 | 0.2128 |
| Stage 3 - Stage 2, anchor off | -0.0078 (SE 0.0026) | -0.0082 (SE 0.0037) |
| Stage 3 - Stage 2, anchor on | -0.0004 (SE 0.0014) | -0.0017 (SE 0.0019) |
| games | 381 | 208 |

## Anchor shift split

Settled on 2026-12-04 (equal split); the comparison of split rules is in diagnostics/pbp_stage3_qb_v1.md (draft-group prior, lambda and c fit on 2019-22).

## Before vs after (diagnostics/stage3/v1 vs this run), QB-change sides, anchor on

Bias = sim mean - actual. CRPS diff = after - before, paired by team-game (SE).

| stat | seasons | Stage 2 bias / CRPS | before bias / CRPS | after bias / CRPS | CRPS diff (SE) | team-games |
|---|---|---:|---:|---:|---:|---:|
| pass_yds | 2019-22 | +1.05 / 43.793 | -6.84 / 43.612 | -4.93 / 43.584 | -0.028 (0.127) | 435 |
| pass_yds | 2023-24 | +0.98 / 43.134 | -6.40 / 42.948 | -4.75 / 42.834 | -0.114 (0.165) | 240 |
| pass_att | 2019-22 | -0.20 / 5.729 | -1.22 / 5.708 | -0.98 / 5.685 | -0.022 (0.017) | 435 |
| pass_att | 2023-24 | +0.61 / 5.402 | -0.42 / 5.354 | -0.20 / 5.342 | -0.012 (0.020) | 240 |
| rb_carries | 2019-22 | -0.49 / 3.738 | +0.36 / 3.647 | +0.16 / 3.655 | +0.008 (0.013) | 435 |
| rb_carries | 2023-24 | -0.54 / 3.784 | +0.33 / 3.782 | +0.14 / 3.770 | -0.012 (0.017) | 240 |

## Starting QB and RB props (anchor on)

Bias = sim mean - actual; cover = share inside the sim's 10-90% range (0.80 if calibrated; counts with ties sit lower); CRPS lower is better. QB-change rows: the side with the new starter.

### 2019-22 (in-sample)

| stat | Stage 2 bias / cover / CRPS | Stage 3, equal split bias / cover / CRPS | Control: regular starters bias / cover / CRPS |
|---|---:|---:|---:|
| pass_att | -0.20 / 0.67 / 5.729 | -0.98 / 0.68 / 5.685 | -1.71 / 0.71 / 5.102 |
| pass_cmp | +0.14 / 0.70 / 3.945 | -0.53 / 0.71 / 3.900 | -0.87 / 0.73 / 3.573 |
| pass_yds | +1.05 / 0.71 / 43.793 | -4.93 / 0.70 / 43.584 | -12.74 / 0.72 / 44.578 |
| pass_td | +0.00 / 0.95 / 0.510 | -0.03 / 0.95 / 0.513 | -0.12 / 0.92 / 0.640 |
| pass_int | -0.05 / 0.94 / 0.484 | -0.05 / 0.94 / 0.484 | +0.04 / 0.96 / 0.431 |
| rb_carries | -0.49 / 0.76 / 3.738 | +0.16 / 0.77 / 3.655 | +0.18 / 0.77 / 3.889 |
| pass_rate | +0.009 / 0.71 / 0.062 | -0.002 / 0.72 / 0.060 | -0.006 / 0.74 / 0.061 |
| team-games | 435 | 435 | 548 |

### 2023-24 (out-of-sample)

| stat | Stage 2 bias / cover / CRPS | Stage 3, equal split bias / cover / CRPS | Control: regular starters bias / cover / CRPS |
|---|---:|---:|---:|
| pass_att | +0.61 / 0.71 / 5.402 | -0.20 / 0.69 / 5.342 | +0.59 / 0.74 / 4.904 |
| pass_cmp | +0.52 / 0.75 / 3.552 | -0.17 / 0.74 / 3.496 | +0.24 / 0.75 / 3.426 |
| pass_yds | +0.98 / 0.72 / 43.134 | -4.75 / 0.72 / 42.834 | -2.01 / 0.72 / 41.307 |
| pass_td | -0.02 / 0.94 / 0.507 | -0.05 / 0.94 / 0.506 | -0.16 / 0.92 / 0.609 |
| pass_int | +0.02 / 0.95 / 0.486 | +0.02 / 0.95 / 0.487 | +0.09 / 0.96 / 0.447 |
| rb_carries | -0.54 / 0.78 / 3.784 | +0.14 / 0.78 / 3.770 | -0.34 / 0.84 / 3.419 |
| pass_rate | +0.008 / 0.72 / 0.057 | -0.004 / 0.75 / 0.057 | +0.014 / 0.75 / 0.057 |
| team-games | 240 | 240 | 252 |

