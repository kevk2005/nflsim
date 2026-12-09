# Questionable usage multipliers U1 / U2: report only

## Summary: neither variant is adopted (fails the plan's adoption rule twice)
- **Rule v2.4: U1 FAIL, U2 FAIL.** Pooled 2024-25 slope worsening on WR1_rec (+0.057, SE 0.016), WR1_rec_yds
  (+0.034, SE 0.013) and RB2_rush_yds (+0.063, SE 0.030). WR3_rec_yds and RB2_rush_yds also fail as mechanisms
  entered in the plan.
- **Targeted check: the premise doesn't hold in the sims.** The baseline already *under*-predicts Questionable
  players who play: targets -0.28 (SE 0.16), carries -0.79 (0.59), 2024-25. Their teammates are over-predicted:
  targets +0.23 (0.06). U1 moves the player's bias away from 0 (targets -0.92) and the teammates' further up. The 2026
  final look agrees (targets -1.15 -> -1.62).
- **Why the raw usage drop doesn't carry over:** the drop is measured against each player's own recent average
  (0.82x targets relative to control). The model's share is already shrunk toward the slot prior and its history
  includes earlier limited games, so it doesn't predict the player's full recent average to begin with. The control
  group's ratio above 1 (1.19 targets) also reflects selection: unlisted players who play tend to have their usual
  role or more.
- Changes are confined to games with a Questionable slot player (0 of the other games' rows changed). Baselines were
  cache hits, identical to the previous files, on the same roles tables (stamped).

Plan: `docs/questionable_usage_plan.md` (written and approved before the runs). Baseline `plain_av_dir_pm_gs4_cu12_tf`.

## Multipliers per split (fit seasons only)

| split | fit seasons | U1 snap / targets / carries (n) | U2 dnp | U2 limited | U2 full |
|---|---|---|---|---|---|
| 2024 | 2021-2023 | 0.86 / 0.82 / 0.76 (815) | 0.91 / 0.84 / 0.81 (n 93) | 0.85 / 0.82 / 0.75 (n 563) | 0.86 / 0.84 / 0.76 (n 143) |
| 2025 | 2022-2024 | 0.87 / 0.80 / 0.80 (760) | 0.89 / 0.79 / 0.86 (n 91) | 0.85 / 0.78 / 0.76 (n 478) | 0.88 / 0.82 / 0.84 (n 175) |
| 2026 | 2023-2025 | 0.86 / 0.84 / 0.68 (672) | 0.87 / 0.78 / 0.77 (n 80) | 0.85 / 0.87 / 0.60 (n 393) | 0.89 / 0.83 / 0.78 (n 180) |

## Props rule v2.4: U1

# Props rule v2.4 (walk-forward, frozen 2026-12-06): U1: FAIL

Baseline `plain_av_dir_pm_gs4_cu12_tf`, candidate `plain_av_dir_pm_gs4_cu12_tf_qu1`. Seasons [2024, 2025], each fit on its 3 prior seasons (manifests checked). Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

**Caveat (rule v2.4, user 2026-12-06):** pass_mix, the run-yards shrink, the shared game factor and the TD calibration are shared fixed constants (the live v2.2 values), identical in the baseline and the candidate in every split and never refit. They are not walk-forward-clean: pass_mix was fit on 2019-24 plays with the live engine, the shared factor's live value on 2019-25, and the 2019-22 constants' simulations used an engine fit on 2022-24. This is accepted because the rule judges baseline-vs-candidate differences, both sides use the same values, and the change judged must not alter these sections (docs/era_decision.md).

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | +10.0420 | +9.9389 | 0.99 | 0.98 | -0.1031, +0.006 | 0.1169, 0.016 | no hit |
| WR1_rec_yds | +4.9427 | +4.7547 | 0.81 | 0.78 | -0.1880, +0.034 | 0.0895, 0.013 | **fail**: slope pooled +0.034 > 2 SE (0.013) |
| WR1_rec | +0.3758 | +0.3629 | 0.88 | 0.82 | -0.0129, +0.057 | 0.0060, 0.016 | **fail**: slope pooled +0.057 > 2 SE (0.016); slope > 1 SE in each of 2024, 2025 |
| WR2_rec_yds | +2.2560 | +2.2073 | 1.00 | 0.96 | -0.0487, +0.043 | 0.0828, 0.038 | screen hit, not significant |
| WR2_rec | +0.1209 | +0.1158 | 1.02 | 0.98 | -0.0051, -0.001 | 0.0061, 0.040 | no hit |
| WR3_rec_yds | +2.3316 | +2.3606 | 0.96 | 0.93 | +0.0290, +0.033 | 0.0652, 0.027 | **fail**: slope: mechanism |
| WR3_rec | +0.2005 | +0.2066 | 1.01 | 0.98 | +0.0061, +0.014 | 0.0043, 0.031 | no hit |
| TE1_rec_yds | +2.2083 | +2.2949 | 0.82 | 0.80 | +0.0866, +0.022 | 0.0637, 0.009 | no hit |
| TE1_rec | +0.1661 | +0.1693 | 0.81 | 0.78 | +0.0031, +0.027 | 0.0051, 0.008 | no hit |
| RB2_rush_yds | -0.0623 | +0.0739 | 0.94 | 0.88 | +0.0116, +0.063 | 0.1471, 0.030 | **fail**: slope pooled +0.063 > 2 SE (0.030); slope > 1 SE in each of 2024, 2025; slope: mechanism |
| WR1_catch_rate | +0.0392 | +0.0392 | 0.77 | 0.88 | +0.0000, -0.113 | 0.0003, 0.122 | no hit |
| WR2_catch_rate | +0.0193 | +0.0191 | 0.97 | 0.97 | -0.0001, +0.007 | 0.0005, 0.120 | no hit |
| WR3_catch_rate | +0.0212 | +0.0209 | 0.65 | 0.64 | -0.0003, +0.006 | 0.0005, 0.147 | no hit |
| TE1_catch_rate | -0.0000 | -0.0003 | 0.40 | 0.37 | +0.0003, +0.030 | 0.0005, 0.125 | screen hit, not significant |

## Game level (report only; decides nothing)

Sim (baseline / candidate) vs real. One-score = final margin 8 or less; blowout = final margin 21 or more.

| seasons | games | team points base / cand / real | margin SD base / cand / real | one-score base / cand / real | blowout base / cand / real |
|---|---:|---|---|---|---|
| 2024 | 285 | 22.56 / 22.55 / 23.01 | 14.02 / 13.96 / 14.47 | 0.493 / 0.495 / 0.547 | 0.149 / 0.146 / 0.182 |
| 2025 | 285 | 22.76 / 22.79 / 22.98 | 14.35 / 14.36 / 14.16 | 0.499 / 0.498 / 0.537 | 0.160 / 0.159 / 0.179 |
| pooled 2024-25 | 570 | 22.66 / 22.67 / 22.99 | 14.18 / 14.16 / 14.30 | 0.496 / 0.497 / 0.542 | 0.154 / 0.153 / 0.181 |

## 2026 final look (reported only; not used to accept or reject)

| prop | bias before | after | slope before | after |
|---|---:|---:|---:|---:|
| QB1_pass_yds | +6.9226 | +6.7951 | 1.06 | 1.10 |
| WR1_rec_yds | -0.9896 | -0.9010 | 0.89 | 0.84 |
| WR1_rec | +0.0739 | +0.0714 | 0.98 | 0.91 |
| WR2_rec_yds | +3.0948 | +2.9032 | 0.96 | 0.93 |
| WR2_rec | +0.1367 | +0.1191 | 1.04 | 1.00 |
| WR3_rec_yds | +2.4113 | +2.4309 | 1.00 | 0.97 |
| WR3_rec | +0.1358 | +0.1305 | 1.05 | 1.03 |
| TE1_rec_yds | +5.5493 | +5.6565 | 0.85 | 0.82 |
| TE1_rec | +0.6310 | +0.6463 | 0.77 | 0.75 |
| RB1_rush_yds | -2.5112 | -2.3989 | 1.32 | 1.23 |
| RB2_rush_yds | -1.1522 | -1.3449 | 0.86 | 0.75 |
| WR1_catch_rate | +0.0172 | +0.0173 | 0.83 | 0.65 |
| WR2_catch_rate | +0.0345 | +0.0348 | 1.12 | 1.05 |
| WR3_catch_rate | +0.0650 | +0.0661 | 0.32 | 0.57 |
| TE1_catch_rate | +0.0434 | +0.0430 | 0.28 | 0.45 |

## Props rule v2.4: U2

# Props rule v2.4 (walk-forward, frozen 2026-12-06): U2: FAIL

Baseline `plain_av_dir_pm_gs4_cu12_tf`, candidate `plain_av_dir_pm_gs4_cu12_tf_qu2`. Seasons [2024, 2025], each fit on its 3 prior seasons (manifests checked). Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

**Caveat (rule v2.4, user 2026-12-06):** pass_mix, the run-yards shrink, the shared game factor and the TD calibration are shared fixed constants (the live v2.2 values), identical in the baseline and the candidate in every split and never refit. They are not walk-forward-clean: pass_mix was fit on 2019-24 plays with the live engine, the shared factor's live value on 2019-25, and the 2019-22 constants' simulations used an engine fit on 2022-24. This is accepted because the rule judges baseline-vs-candidate differences, both sides use the same values, and the change judged must not alter these sections (docs/era_decision.md).

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | +10.0420 | +9.8875 | 0.99 | 1.00 | -0.1545, -0.009 | 0.1174, 0.016 | no hit |
| WR1_rec_yds | +4.9427 | +4.7352 | 0.81 | 0.79 | -0.2074, +0.030 | 0.0904, 0.014 | no hit |
| WR1_rec | +0.3758 | +0.3634 | 0.88 | 0.82 | -0.0125, +0.055 | 0.0064, 0.016 | **fail**: slope pooled +0.055 > 2 SE (0.016); slope > 1 SE in each of 2024, 2025 |
| WR2_rec_yds | +2.2560 | +2.1313 | 1.00 | 0.96 | -0.1247, +0.039 | 0.0852, 0.036 | screen hit, not significant |
| WR2_rec | +0.1209 | +0.1144 | 1.02 | 0.99 | -0.0065, -0.009 | 0.0061, 0.034 | no hit |
| WR3_rec_yds | +2.3316 | +2.3589 | 0.96 | 0.92 | +0.0272, +0.044 | 0.0613, 0.034 | **fail**: slope: mechanism |
| WR3_rec | +0.2005 | +0.2044 | 1.01 | 0.97 | +0.0039, +0.017 | 0.0044, 0.034 | no hit |
| TE1_rec_yds | +2.2083 | +2.2901 | 0.82 | 0.79 | +0.0818, +0.029 | 0.0609, 0.009 | no hit |
| TE1_rec | +0.1661 | +0.1705 | 0.81 | 0.78 | +0.0043, +0.026 | 0.0050, 0.006 | no hit |
| RB2_rush_yds | -0.0623 | +0.0884 | 0.94 | 0.89 | +0.0261, +0.056 | 0.1597, 0.030 | **fail**: slope > 1 SE in each of 2024, 2025; slope: mechanism |
| WR1_catch_rate | +0.0392 | +0.0394 | 0.77 | 1.06 | +0.0002, -0.166 | 0.0003, 0.231 | no hit |
| WR2_catch_rate | +0.0193 | +0.0193 | 0.97 | 1.00 | +0.0000, -0.025 | 0.0005, 0.116 | no hit |
| WR3_catch_rate | +0.0212 | +0.0207 | 0.65 | 0.52 | -0.0005, +0.125 | 0.0006, 0.147 | screen hit, not significant |
| TE1_catch_rate | -0.0000 | -0.0001 | 0.40 | 0.42 | +0.0001, -0.012 | 0.0005, 0.122 | no hit |

## Game level (report only; decides nothing)

Sim (baseline / candidate) vs real. One-score = final margin 8 or less; blowout = final margin 21 or more.

| seasons | games | team points base / cand / real | margin SD base / cand / real | one-score base / cand / real | blowout base / cand / real |
|---|---:|---|---|---|---|
| 2024 | 285 | 22.56 / 22.53 / 23.01 | 14.02 / 14.00 / 14.47 | 0.493 / 0.495 / 0.547 | 0.149 / 0.148 / 0.182 |
| 2025 | 285 | 22.76 / 22.79 / 22.98 | 14.35 / 14.34 / 14.16 | 0.499 / 0.500 / 0.537 | 0.160 / 0.159 / 0.179 |
| pooled 2024-25 | 570 | 22.66 / 22.66 / 22.99 | 14.18 / 14.17 / 14.30 | 0.496 / 0.497 / 0.542 | 0.154 / 0.154 / 0.181 |

## 2026 final look (reported only; not used to accept or reject)

| prop | bias before | after | slope before | after |
|---|---:|---:|---:|---:|
| QB1_pass_yds | +6.9226 | +6.9013 | 1.06 | 1.09 |
| WR1_rec_yds | -0.9896 | -0.8740 | 0.89 | 0.82 |
| WR1_rec | +0.0739 | +0.0770 | 0.98 | 0.90 |
| WR2_rec_yds | +3.0948 | +2.9639 | 0.96 | 0.92 |
| WR2_rec | +0.1367 | +0.1260 | 1.04 | 0.99 |
| WR3_rec_yds | +2.4113 | +2.5290 | 1.00 | 0.98 |
| WR3_rec | +0.1358 | +0.1382 | 1.05 | 1.03 |
| TE1_rec_yds | +5.5493 | +5.7011 | 0.85 | 0.83 |
| TE1_rec | +0.6310 | +0.6417 | 0.77 | 0.76 |
| RB1_rush_yds | -2.5112 | -2.5297 | 1.32 | 1.25 |
| RB2_rush_yds | -1.1522 | -1.2358 | 0.86 | 0.75 |
| WR1_catch_rate | +0.0172 | +0.0174 | 0.83 | 0.77 |
| WR2_catch_rate | +0.0345 | +0.0340 | 1.12 | 0.98 |
| WR3_catch_rate | +0.0650 | +0.0671 | 0.32 | 0.42 |
| TE1_catch_rate | +0.0434 | +0.0424 | 0.28 | 0.49 |

## Targeted check (report only)

Bias = model mean minus actual on the slot rows (screen games); SE by team-game. Questionable player = the listed player's own slot; teammates = the team's other slot rows in those games.

### 2024-25: 433 Questionable slot player-games, 344 team-games

| rows | stat | n | bias `base` (SE) | bias `base_qu1` (SE) | bias `base_qu2` (SE) |
|---|---|---:|---|---|---|
| Questionable player | targets | 354 | -0.281 (0.155) | -0.920 (0.158) | -0.911 (0.159) |
| Questionable player | rec | 354 | -0.107 (0.118) | -0.545 (0.119) | -0.540 (0.119) |
| Questionable player | rec_yds | 354 | -1.133 (1.590) | -5.952 (1.595) | -6.029 (1.599) |
| Questionable player | rush_att | 108 | -0.788 (0.589) | -2.169 (0.589) | -2.168 (0.591) |
| Questionable player | rush_yds | 108 | -4.143 (3.029) | -9.941 (3.027) | -10.004 (3.032) |
| teammates | targets | 1708 | +0.230 (0.064) | +0.356 (0.064) | +0.355 (0.065) |
| teammates | rec | 1708 | +0.220 (0.047) | +0.306 (0.047) | +0.306 (0.048) |
| teammates | rec_yds | 1708 | +2.593 (0.633) | +3.523 (0.634) | +3.502 (0.638) |
| teammates | rush_att | 922 | -0.090 (0.131) | +0.096 (0.134) | +0.087 (0.134) |
| teammates | rush_yds | 922 | -2.978 (0.861) | -2.183 (0.871) | -2.234 (0.880) |

### 2026 weeks 1-13 (final look): 131 Questionable slot player-games, 105 team-games

| rows | stat | n | bias `base` (SE) | bias `base_qu1` (SE) | bias `base_qu2` (SE) |
|---|---|---:|---|---|---|
| Questionable player | targets | 96 | -1.151 (0.246) | -1.624 (0.257) | -1.593 (0.257) |
| Questionable player | rec | 96 | -0.559 (0.188) | -0.886 (0.194) | -0.866 (0.194) |
| Questionable player | rec_yds | 96 | -9.137 (2.575) | -12.992 (2.681) | -12.629 (2.657) |
| Questionable player | rush_att | 34 | -1.793 (0.764) | -3.210 (0.793) | -3.213 (0.788) |
| Questionable player | rush_yds | 34 | -8.621 (5.112) | -14.116 (5.234) | -14.394 (5.276) |
| teammates | targets | 533 | +0.473 (0.125) | +0.558 (0.124) | +0.559 (0.126) |
| teammates | rec | 533 | +0.473 (0.093) | +0.531 (0.092) | +0.532 (0.093) |
| teammates | rec_yds | 533 | +5.395 (1.122) | +6.072 (1.117) | +6.123 (1.131) |
| teammates | rush_att | 280 | -0.413 (0.239) | -0.252 (0.249) | -0.242 (0.246) |
| teammates | rush_yds | 280 | -2.549 (1.549) | -1.847 (1.571) | -1.883 (1.553) |


Runtime: fits under 1 min per split; screens (baseline cache hits + U1 + U2) 410 s for 3 splits.
