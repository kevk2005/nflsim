# Props rule v2.4 (walk-forward, frozen 2026-12-06): J1: FAIL

Baseline `plain_av_dir_pm_gs4_cu12_tf`, candidate `plain_av_dir_pm_gs4_cu12_tf_cr6_yj1`. Seasons [2024, 2025], each fit on its 3 prior seasons (manifests checked). Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

**Caveat (rule v2.4, user 2026-12-06):** pass_mix, the run-yards shrink, the shared game factor and the TD calibration are shared fixed constants (the live v2.2 values), identical in the baseline and the candidate in every split and never refit. They are not walk-forward-clean: pass_mix was fit on 2019-24 plays with the live engine, the shared factor's live value on 2019-25, and the 2019-22 constants' simulations used an engine fit on 2022-24. This is accepted because the rule judges baseline-vs-candidate differences, both sides use the same values, and the change judged must not alter these sections (docs/era_decision.md).

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | +9.9701 | +4.1769 | 0.99 | 0.95 | -5.7932, +0.040 | 0.2685, 0.040 | screen hit, not significant |
| WR1_rec_yds | +5.0922 | +1.5803 | 0.83 | 0.81 | -3.5120, +0.021 | 0.4867, 0.019 | no hit |
| WR1_rec | +0.3942 | +0.2663 | 0.89 | 0.89 | -0.1279, +0.002 | 0.0054, 0.011 | no hit |
| WR2_rec_yds | +1.8343 | +1.8503 | 1.00 | 0.97 | +0.0161, +0.029 | 0.1070, 0.029 | no hit |
| WR2_rec | +0.1086 | +0.0143 | 1.03 | 1.04 | -0.0943, +0.017 | 0.0656, 0.017 | no hit |
| WR3_rec_yds | +2.5409 | +1.5275 | 0.93 | 0.96 | -1.0134, -0.035 | 0.1951, 0.030 | no hit |
| WR3_rec | +0.1981 | +0.1288 | 1.01 | 1.04 | -0.0693, +0.026 | 0.0081, 0.025 | no hit |
| TE1_rec_yds | +2.2268 | +1.4761 | 0.83 | 0.86 | -0.7506, -0.036 | 0.1632, 0.013 | no hit |
| TE1_rec | +0.1664 | +0.1118 | 0.81 | 0.82 | -0.0546, -0.004 | 0.0100, 0.006 | no hit |
| WR1_catch_rate | +0.0387 | +0.0167 | 0.89 | 0.63 | -0.0220, +0.259 | 0.0005, 0.196 | screen hit, not significant |
| WR2_catch_rate | +0.0211 | -0.0003 | 0.97 | 0.85 | -0.0208, +0.121 | 0.0072, 0.194 | screen hit, not significant |
| WR3_catch_rate | +0.0191 | -0.0027 | 0.54 | 0.51 | -0.0164, +0.025 | 0.0109, 0.211 | no hit |
| TE1_catch_rate | -0.0007 | -0.0157 | 0.37 | 0.14 | +0.0150, +0.233 | 0.0067, 0.172 | **fail**: bias pooled +0.015 > 2 SE (0.007) |

## Game level (report only; decides nothing)

Sim (baseline / candidate) vs real. One-score = final margin 8 or less; blowout = final margin 21 or more.

| seasons | games | team points base / cand / real | margin SD base / cand / real | one-score base / cand / real | blowout base / cand / real |
|---|---:|---|---|---|---|
| 2024 | 285 | 22.57 / 21.82 / 23.01 | 14.01 / 14.07 / 14.47 | 0.494 / 0.488 / 0.547 | 0.147 / 0.151 / 0.182 |
| 2025 | 285 | 22.76 / 22.35 / 22.98 | 14.35 / 14.39 / 14.16 | 0.499 / 0.494 / 0.537 | 0.160 / 0.159 / 0.179 |
| pooled 2024-25 | 570 | 22.67 / 22.09 / 22.99 | 14.18 / 14.23 / 14.30 | 0.497 / 0.491 / 0.542 | 0.154 / 0.155 / 0.181 |
