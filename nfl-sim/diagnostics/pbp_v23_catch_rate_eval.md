# v2.3 step 2: catch-rate fix, C1 / C2 vs v2.2 + V1 — report only

Plan: `docs/v23_catch_rate_plan.md` (written before any change or fit). Baseline v2.2 + V1 (target counting fix, props rule exemption E1). C1 = slot-group completion intercepts refit under correct counting; C2 = dropback throwaway logit shift + intercepts refit with the shift on. Values: config/pbp_stage3.toml [catch_rate_v23]. 2019-24: values fit on 2019-24 (in sample, as every v2.2 change). 2026 weeks 1-13: values fit on the 2025 holdout run (nothing from 2026), 2026 simulated with the 2023-25 holdout config (`_avfix` prep). Cells: sim / real, or bias = sim mean - actual over player-games played.

## 2026 weeks 1-13 (walk-forward test; no participation data: all slot rows, not only players who played)

| | v2.2 + V1 | C1 | C2 |
|---|---:|---:|---:|
| WR catch rate sim / real | 0.6524 / 0.6206 (+0.0318) | 0.6256 / 0.6206 (+0.0050) | 0.6253 / 0.6206 (+0.0047) |
| TE catch rate sim / real | 0.7357 / 0.6973 (+0.0384) | 0.7359 / 0.6973 (+0.0386) | 0.7358 / 0.6973 (+0.0385) |
| RB catch rate sim / real | 0.7727 / 0.7837 (-0.0110) | 0.7924 / 0.7837 (+0.0087) | 0.7915 / 0.7837 (+0.0079) |
| QB1 completions per attempt sim / real | 0.6542 / 0.6405 | 0.6443 / 0.6405 | 0.6501 / 0.6405 |
| untargeted throws per team-game sim / real | 1.95 / 1.49 | 1.92 / 1.49 | 1.61 / 1.49 |
| WR1_rec bias | -0.223 | -0.383 | -0.380 |
| WR2_rec bias | -0.010 | -0.130 | -0.123 |
| WR3_rec bias | +0.272 | +0.180 | +0.179 |
| TE1_rec bias | +0.343 | +0.339 | +0.357 |
| RB1_rec bias | -0.103 | -0.027 | -0.024 |
| RB2_rec bias | -0.036 | -0.001 | +0.004 |
| WR1_rec_yds bias | -4.642 | -6.452 | -6.575 |
| WR2_rec_yds bias | +1.555 | +0.108 | +0.085 |
| WR3_rec_yds bias | +1.985 | +1.049 | +1.009 |
| TE1_rec_yds bias | +2.915 | +3.287 | +3.451 |
| RB1_rec_yds bias | +0.036 | +0.911 | +0.873 |
| RB2_rec_yds bias | -0.432 | -0.036 | +0.024 |
| QB1_pass_yds bias | +2.351 | -0.126 | -0.366 |
| QB1_pass_yds slope (actual on sim mean) | 0.981 | 1.058 | 1.054 |
| points per team-game sim / real | 22.547 / 23.053 | 22.527 / 23.053 | 22.563 / 23.053 |
| pass rate sim / real | 0.614 / 0.599 | 0.612 / 0.599 | 0.612 / 0.599 |

## 2019-24 (in sample)

| | v2.2 + V1 | C1 | C2 |
|---|---:|---:|---:|
| WR catch rate sim / real | 0.6548 / 0.6344 (+0.0203) | 0.6377 / 0.6344 (+0.0033) | 0.6375 / 0.6344 (+0.0030) |
| TE catch rate sim / real | 0.7225 / 0.6988 (+0.0237) | 0.7012 / 0.6988 (+0.0024) | 0.7012 / 0.6988 (+0.0024) |
| RB catch rate sim / real | 0.7662 / 0.7736 (-0.0074) | 0.7732 / 0.7736 (-0.0005) | 0.7732 / 0.7736 (-0.0005) |
| QB1 completions per attempt sim / real | 0.6510 / 0.6472 | 0.6385 / 0.6472 | 0.6480 / 0.6472 |
| untargeted throws per team-game sim / real | 1.94 / 1.37 | 1.94 / 1.37 | 1.45 / 1.37 |
| WR1_rec bias | -0.205 | -0.293 | -0.278 |
| WR2_rec bias | -0.095 | -0.165 | -0.152 |
| WR3_rec bias | -0.084 | -0.135 | -0.121 |
| TE1_rec bias | +0.117 | +0.039 | +0.054 |
| RB1_rec bias | -0.137 | -0.100 | -0.085 |
| RB2_rec bias | -0.117 | -0.097 | -0.087 |
| WR1_rec_yds bias | -1.958 | -3.389 | -3.234 |
| WR2_rec_yds bias | -0.917 | -2.031 | -1.869 |
| WR3_rec_yds bias | -1.580 | -2.308 | -2.186 |
| TE1_rec_yds bias | -0.232 | -1.157 | -1.001 |
| RB1_rec_yds bias | -0.633 | -0.335 | -0.250 |
| RB2_rec_yds bias | -0.717 | -0.534 | -0.450 |
| QB1_pass_yds bias | -2.235 | -6.916 | -6.055 |
| QB1_pass_yds slope (actual on sim mean) | 1.063 | 1.052 | 1.051 |
| points per team-game sim / real | 22.433 / 22.306 | 21.984 / 22.306 | 22.128 / 22.306 |
| pass rate sim / real | 0.607 / 0.607 | 0.608 / 0.607 | 0.607 / 0.607 |

## 2025 (fit season of the 2026 values: in sample)

| | v2.2 + V1 | C2 shift only |
|---|---:|---:|
| WR catch rate sim / real | 0.6575 / 0.6203 (+0.0372) | 0.6565 / 0.6203 (+0.0361) |
| TE catch rate sim / real | 0.7218 / 0.7169 (+0.0049) | 0.7208 / 0.7169 (+0.0039) |
| RB catch rate sim / real | 0.7678 / 0.7837 (-0.0160) | 0.7671 / 0.7837 (-0.0166) |
| QB1 completions per attempt sim / real | 0.6536 / 0.6423 | 0.6587 / 0.6423 |
| untargeted throws per team-game sim / real | 1.90 / 1.54 | 1.60 / 1.54 |
| WR1_rec bias | +0.214 | +0.220 |
| WR2_rec bias | -0.027 | -0.025 |
| WR3_rec bias | +0.315 | +0.323 |
| TE1_rec bias | +0.106 | +0.113 |
| RB1_rec bias | -0.095 | -0.084 |
| RB2_rec bias | +0.026 | +0.025 |
| WR1_rec_yds bias | +3.317 | +3.358 |
| WR2_rec_yds bias | +1.484 | +1.359 |
| WR3_rec_yds bias | +3.198 | +3.123 |
| TE1_rec_yds bias | -0.164 | -0.235 |
| RB1_rec_yds bias | -1.168 | -1.104 |
| RB2_rec_yds bias | +0.784 | +0.721 |
| QB1_pass_yds bias | +8.717 | +8.644 |
| QB1_pass_yds slope (actual on sim mean) | 1.094 | 1.056 |
| points per team-game sim / real | 22.501 / 22.979 | 22.513 / 22.979 |
| pass rate sim / real | 0.611 / 0.602 | 0.610 / 0.602 |

## Frozen props rule (2019-24, v2.2 + V1 -> C1): FAIL

Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | -2.1690 | -6.8714 | 1.06 | 1.05 | +4.7024, -0.012 | 0.6739, 0.013 | **fail**: bias pooled +4.702 > 2 SE (0.674) |
| WR1_rec_yds | -0.3866 | -1.8022 | 0.95 | 0.96 | +1.4156, -0.013 | 0.7645, 0.015 | **fail**: bias > 1 SE in each era |
| WR1_rec | -0.0817 | -0.1690 | 1.04 | 1.05 | +0.0873, +0.002 | 0.0157, 0.008 | no hit |
| WR2_rec_yds | +0.8559 | -0.2503 | 1.03 | 1.04 | -0.6056, +0.009 | 0.8670, 0.012 | no hit |
| WR2_rec | +0.0463 | -0.0241 | 0.99 | 1.00 | -0.0222, -0.006 | 0.0520, 0.009 | no hit |
| WR3_rec_yds | +0.4081 | -0.3161 | 1.09 | 1.13 | -0.0920, +0.040 | 0.5958, 0.020 | **fail**: slope > 1 SE in each era |
| WR3_rec | +0.0804 | +0.0296 | 1.09 | 1.11 | -0.0508, +0.026 | 0.0261, 0.013 | no hit |
| TE1_rec_yds | +0.7437 | -0.1702 | 0.98 | 1.00 | -0.5734, -0.011 | 0.6934, 0.020 | no hit |
| TE1_rec | +0.2118 | +0.1340 | 0.86 | 0.88 | -0.0779, -0.018 | 0.0039, 0.005 | no hit |
| WR1_catch_rate | +0.0179 | +0.0004 | 1.03 | 0.98 | -0.0175, -0.006 | 0.0048, 0.068 | no hit |
| WR2_catch_rate | +0.0274 | +0.0105 | 0.70 | 0.58 | -0.0169, +0.122 | 0.0004, 0.085 | screen hit, not significant |
| WR3_catch_rate | +0.0175 | +0.0003 | 0.64 | 0.70 | -0.0172, -0.063 | 0.0061, 0.103 | no hit |
| TE1_catch_rate | +0.0237 | +0.0022 | 0.26 | 0.25 | -0.0215, +0.007 | 0.0046, 0.082 | no hit |

## Frozen props rule (2019-24, v2.2 + V1 -> C2): FAIL

Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | -2.1690 | -6.0130 | 1.06 | 1.05 | +3.8440, -0.011 | 0.6827, 0.014 | **fail**: bias pooled +3.844 > 2 SE (0.683) |
| WR1_rec_yds | -0.3866 | -1.6478 | 0.95 | 0.98 | +1.2611, -0.031 | 0.7442, 0.029 | **fail**: bias > 1 SE in each era |
| WR1_rec | -0.0817 | -0.1535 | 1.04 | 1.05 | +0.0718, +0.010 | 0.0148, 0.012 | no hit |
| WR2_rec_yds | +0.8559 | -0.0997 | 1.03 | 1.05 | -0.7561, +0.013 | 0.7527, 0.018 | no hit |
| WR2_rec | +0.0463 | -0.0113 | 0.99 | 1.00 | -0.0349, -0.003 | 0.0431, 0.010 | no hit |
| WR3_rec_yds | +0.4081 | -0.2050 | 1.09 | 1.13 | -0.2031, +0.044 | 0.5187, 0.022 | screen hit, not significant |
| WR3_rec | +0.0804 | +0.0428 | 1.09 | 1.11 | -0.0376, +0.028 | 0.0176, 0.016 | no hit |
| TE1_rec_yds | +0.7437 | -0.0177 | 0.98 | 1.00 | -0.7260, -0.014 | 0.5799, 0.019 | no hit |
| TE1_rec | +0.2118 | +0.1489 | 0.86 | 0.88 | -0.0629, -0.017 | 0.0033, 0.005 | no hit |
| WR1_catch_rate | +0.0179 | +0.0004 | 1.03 | 1.09 | -0.0175, +0.067 | 0.0049, 0.097 | screen hit, not significant |
| WR2_catch_rate | +0.0274 | +0.0102 | 0.70 | 0.64 | -0.0172, +0.054 | 0.0005, 0.101 | screen hit, not significant |
| WR3_catch_rate | +0.0175 | +0.0006 | 0.64 | 0.48 | -0.0170, +0.157 | 0.0059, 0.144 | screen hit, not significant |
| TE1_catch_rate | +0.0237 | +0.0023 | 0.26 | 0.14 | -0.0214, +0.116 | 0.0045, 0.103 | screen hit, not significant |

Runtime: phase 1 12.1 min (2019-24 shift-only + C1 5.9, holdout 2025 shift-only 3.8, holdout 2026 C1 2.4), phase 2 17.6 min (2019-24 C2 3.1, holdout 2026 C2 2.4, backtests C1 / C2 2 x 5.9); estimate 12.5 + 17 min
