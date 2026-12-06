# v2.3 step 1: untargeted pass attempts, V1 (target counting fix) vs v2.2 — report only

Plan: `docs/v23_untargeted_plan.md` (written before the runs). V1 reverses the target on a throw whose down is nullified by an accepted replay penalty (and on a DPI-wiped interception), as nflverse counts targets. No fit, no random draw, no game-state change. Walk-forward: 2025 with the 2022-24 fit, 2026 weeks 1-13 with the 2023-25 fit (holdout `_avfix` prep, corrected availability); props rule on the pre-holdout 2019-24 screen runs (frozen rule).

## Check 0: nothing but targets moves

- holdout 2025-26: max |difference| over 91386 non-target game-stat means = 0.0; target-derived means changed: 20612.
- 2019-24: max |difference| over 193946 non-target game-stat means = 0.0; target-derived means changed: 43836.

## Team passing per team-game (model / real)

| season | version | pass attempts | targets (bias) | untargeted attempts | targets per attempt | pass rate |
|---|---|---|---|---|---|---|
| 2025 | v2.2 | 33.05 / 32.23 | 32.60 / 30.68 (+1.91) | 0.46 / 1.54 | 0.986 / 0.952 | 0.6109 / 0.6018 |
| 2026 | v2.2 | 33.23 / 32.70 | 32.78 / 31.21 (+1.57) | 0.46 / 1.49 | 0.986 / 0.954 | 0.6135 / 0.5994 |
| 2025 | V1 | 33.05 / 32.23 | 31.15 / 30.68 (+0.46) | 1.90 / 1.54 | 0.942 / 0.952 | 0.6109 / 0.6018 |
| 2026 | V1 | 33.23 / 32.70 | 31.29 / 31.21 (+0.08) | 1.95 / 1.49 | 0.941 / 0.954 | 0.6135 / 0.5994 |
| 2019 | v2.2 | 33.51 / 34.40 | 33.06 / 33.02 (+0.04) | 0.45 / 1.38 | 0.987 / 0.960 | 0.6094 / 0.6170 |
| 2022 | v2.2 | 32.81 / 32.97 | 32.30 / 31.63 (+0.67) | 0.51 / 1.33 | 0.984 / 0.960 | 0.6013 / 0.5956 |
| 2024 | v2.2 | 33.03 / 32.24 | 32.55 / 30.79 (+1.76) | 0.48 / 1.45 | 0.985 / 0.955 | 0.6077 / 0.5980 |
| 2019 | V1 | 33.51 / 34.40 | 31.59 / 33.02 (-1.43) | 1.92 / 1.38 | 0.943 / 0.960 | 0.6094 / 0.6170 |
| 2022 | V1 | 32.81 / 32.97 | 30.86 / 31.63 (-0.78) | 1.95 / 1.33 | 0.941 / 0.960 | 0.6013 / 0.5956 |
| 2024 | V1 | 33.03 / 32.24 | 31.10 / 30.79 (+0.31) | 1.93 / 1.45 | 0.942 / 0.955 | 0.6077 / 0.5980 |

## Slot biases (model - real, player-games played), holdout 2025-26

| stat | v2.2 | V1 | n |
|---|---:|---:|---:|
| WR1_targets | +0.096 | -0.225 | 564 |
| WR2_targets | -0.004 | -0.249 | 564 |
| WR3_targets | +0.525 | +0.355 | 566 |
| TE1_targets | +0.333 | +0.115 | 570 |
| RB1_targets | +0.065 | -0.078 | 569 |
| RB2_targets | +0.162 | +0.089 | 564 |
| WR1_rec_yds | +3.317 | +3.317 | 564 |
| WR2_rec_yds | +1.484 | +1.484 | 564 |
| WR3_rec_yds | +3.198 | +3.198 | 566 |
| TE1_rec_yds | -0.164 | -0.164 | 570 |
| RB1_rec_yds | -1.168 | -1.168 | 569 |
| RB2_rec_yds | +0.784 | +0.784 | 564 |
| WR1_rec | +0.214 | +0.214 | 564 |
| WR2_rec | -0.027 | -0.027 | 564 |
| WR3_rec | +0.315 | +0.315 | 566 |
| TE1_rec | +0.106 | +0.106 | 570 |
| RB1_rec | -0.095 | -0.095 | 569 |
| RB2_rec | +0.026 | +0.026 | 564 |
| QB1_pass_yds | +8.717 | +8.717 | 567 |

Catch rate (receptions / targets, as the props rule computes it), holdout 2025-26 pooled, model vs real:

| prop | v2.2 bias | V1 bias | v2.2 slope | V1 slope |
|---|---:|---:|---:|---:|
| QB1_pass_yds | +6.3911 | +6.3911 | 1.05 | 1.05 |
| WR1_catch_rate | +0.0078 | +0.0380 | 0.70 | 0.66 |
| WR2_catch_rate | -0.0021 | +0.0278 | 1.29 | 1.29 |
| WR3_catch_rate | +0.0131 | +0.0430 | 0.65 | 0.67 |
| TE1_catch_rate | -0.0133 | +0.0182 | 0.24 | 0.18 |

## Frozen props rule (2019-24, v2.2 -> V1): FAIL

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| WR1_catch_rate | -0.0120 | +0.0179 | 1.04 | 1.03 | +0.0059, -0.016 | 0.0088, 0.027 | no hit |
| WR2_catch_rate | -0.0023 | +0.0274 | 0.70 | 0.70 | +0.0251, +0.003 | 0.0070, 0.026 | **fail**: bias pooled +0.025 > 2 SE (0.007); bias > 1 SE in each era |
| WR3_catch_rate | -0.0123 | +0.0175 | 0.61 | 0.64 | +0.0052, -0.031 | 0.0110, 0.036 | no hit |
| TE1_catch_rate | -0.0071 | +0.0237 | 0.26 | 0.26 | +0.0165, +0.003 | 0.0095, 0.032 | screen hit, not significant |

Runtime: holdout 2025 + 2026 3.9 + 2.4 min (anchors re-solved), 2019-24 3.1 min; estimate 6 + 10 min.
