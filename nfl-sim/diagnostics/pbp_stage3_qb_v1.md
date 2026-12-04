# Stage 3, item 1: QB-change games (2026-12-04)

Settings fit on 2019-22 (config/pbp_stage3.toml); 2023-24 is out-of-sample. Engine and Stage 2 settings: config/holdout/pbp_engine_2025.toml (tuned on 2019-24, so in-sample on both periods for Stage 2 and Stage 3 alike). 500 sims per game; the anchor solves with 300.

## Win probability, QB-change games

Brier score (lower is better). Market: no-vig closing moneyline. Paired difference Stage 3 - Stage 2 with SE.

| predictor | 2019-22 (in-sample) | 2023-24 (out-of-sample) |
|---|---:|---:|
| Stage 2, anchor off | 0.2153 | 0.2282 |
| Stage 3, anchor off | 0.2069 | 0.2208 |
| Stage 2, anchor on | 0.1914 | 0.2129 |
| Stage 3, anchor on (equal split) | 0.1899 | 0.2104 |
| Market | 0.1881 | 0.2128 |
| Stage 3 - Stage 2, anchor off | -0.0084 (SE 0.0030) | -0.0074 (SE 0.0039) |
| Stage 3 - Stage 2, anchor on | -0.0015 (SE 0.0015) | -0.0025 (SE 0.0021) |
| games | 381 | 208 |

## Anchor shift split, QB-change sides (anchor on, Stage 3 QB term on)

Score: mean over pass attempts, pass yards, RB carries and pass rate of CRPS relative to the equal split (1.000 = equal split; lower is better). Selection on 2019-22 only.

| split rule | score 2019-22 | diff vs best (SE) | score 2023-24 | diff vs equal 2023-24 (SE) |
|---|---:|---:|---:|---:|
| equal split | 1.0000 | +0.0145 (0.0073) | 0.9791 | +0.0000 (0.0000) |
| binary (all on pass) | 0.9860 | +0.0006 (0.0029) | 0.9895 | +0.0104 (0.0111) |
| g0 = 0.20 | 0.9930 | +0.0075 (0.0041) | 0.9753 | -0.0038 (0.0078) |
| g0 = 0.10 | 0.9891 | +0.0036 (0.0023) | 0.9798 | +0.0007 (0.0091) |
| g0 = 0.05 | 0.9855 | +0.0000 (0.0000) | 0.9829 | +0.0038 (0.0098) |

Best on 2019-22: g0 = 0.05. Chosen (simplest within one SE): **binary (all on pass)**.

Sim mean vs actual on QB-change sides (anchor on):

| run | seasons | anchor shift d | pass weight w | pass rate sim / real | QB pass yds sim / real | RB carries sim / real |
|---|---|---:|---:|---:|---:|---:|
| Stage 2 | 2019-22 | -0.0322 | 0.500 | 0.615 / 0.606 | 214.2 / 213.1 | 21.2 / 21.7 |
| Stage 2 | 2023-24 | -0.0564 | 0.500 | 0.621 / 0.613 | 209.6 / 208.6 | 20.8 / 21.4 |
| Stage 3, equal split | 2019-22 | -0.0020 | 0.500 | 0.600 / 0.606 | 206.3 / 213.1 | 22.1 / 21.7 |
| Stage 3, equal split | 2023-24 | -0.0250 | 0.500 | 0.606 / 0.613 | 202.2 / 208.6 | 21.7 / 21.4 |
| Stage 3, binary (all on pass) | 2019-22 | -0.0045 | 0.799 | 0.596 / 0.606 | 205.0 / 213.1 | 22.3 / 21.7 |
| Stage 3, binary (all on pass) | 2023-24 | -0.0278 | 0.823 | 0.595 / 0.613 | 197.1 / 208.6 | 22.3 / 21.4 |

## Starting QB and RB props (anchor on)

Bias = sim mean - actual; cover = share inside the sim's 10-90% range (0.80 if calibrated; counts with ties sit lower); CRPS lower is better. QB-change rows: the side with the new starter.

### 2019-22 (in-sample)

| stat | Stage 2 bias / cover / CRPS | Stage 3, binary (all on pass) bias / cover / CRPS | Control: regular starters bias / cover / CRPS |
|---|---:|---:|---:|
| pass_att | -0.20 / 0.67 / 5.729 | -1.50 / 0.67 / 5.613 | -1.85 / 0.72 / 5.128 |
| pass_cmp | +0.14 / 0.70 / 3.945 | -0.97 / 0.71 / 3.856 | -0.87 / 0.73 / 3.594 |
| pass_yds | +1.05 / 0.71 / 43.793 | -8.10 / 0.72 / 42.997 | -12.00 / 0.74 / 44.077 |
| pass_td | +0.00 / 0.95 / 0.510 | -0.04 / 0.95 / 0.511 | -0.14 / 0.91 / 0.638 |
| pass_int | -0.05 / 0.94 / 0.484 | -0.05 / 0.94 / 0.481 | +0.02 / 0.95 / 0.452 |
| rb_carries | -0.49 / 0.76 / 3.738 | +0.56 / 0.77 / 3.638 | +0.08 / 0.79 / 3.730 |
| pass_rate | +0.009 / 0.71 / 0.062 | -0.010 / 0.74 / 0.058 | -0.005 / 0.75 / 0.058 |
| team-games | 435 | 435 | 1448 |

### 2023-24 (out-of-sample)

| stat | Stage 2 bias / cover / CRPS | Stage 3, binary (all on pass) bias / cover / CRPS | Control: regular starters bias / cover / CRPS |
|---|---:|---:|---:|
| pass_att | +0.61 / 0.71 / 5.402 | -1.20 / 0.71 / 5.329 | +0.52 / 0.76 / 4.707 |
| pass_cmp | +0.52 / 0.75 / 3.552 | -0.99 / 0.75 / 3.557 | +0.27 / 0.76 / 3.386 |
| pass_yds | +0.98 / 0.72 / 43.134 | -11.50 / 0.70 / 43.195 | -2.35 / 0.74 / 41.392 |
| pass_td | -0.02 / 0.94 / 0.507 | -0.08 / 0.94 / 0.507 | -0.12 / 0.93 / 0.601 |
| pass_int | +0.02 / 0.95 / 0.486 | +0.01 / 0.95 / 0.485 | +0.13 / 0.97 / 0.423 |
| rb_carries | -0.54 / 0.78 / 3.784 | +0.92 / 0.75 / 3.872 | -0.39 / 0.81 / 3.479 |
| pass_rate | +0.008 / 0.72 / 0.057 | -0.018 / 0.73 / 0.058 | +0.011 / 0.77 / 0.054 |
| team-games | 240 | 240 | 724 |

