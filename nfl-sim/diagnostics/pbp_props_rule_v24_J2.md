# Props rule v2.4 (walk-forward, frozen 2026-12-06): J2: pass

Baseline `plain_av_dir_pm_gs4_cu12_tf`, candidate `plain_av_dir_pm_gs4_cu12_tf_cr7_yj2`. Seasons [2024, 2025], each fit on its 3 prior seasons (manifests checked). Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

**Caveat (rule v2.4, user 2026-12-06):** pass_mix, the run-yards shrink, the shared game factor and the TD calibration are shared fixed constants (the live v2.2 values), identical in the baseline and the candidate in every split and never refit. They are not walk-forward-clean: pass_mix was fit on 2019-24 plays with the live engine, the shared factor's live value on 2019-25, and the 2019-22 constants' simulations used an engine fit on 2022-24. This is accepted because the rule judges baseline-vs-candidate differences, both sides use the same values, and the change judged must not alter these sections (docs/era_decision.md).

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | +9.9701 | +7.2925 | 0.99 | 0.98 | -2.6776, +0.007 | 0.1848, 0.021 | no hit |
| WR1_rec_yds | +5.0922 | +3.4592 | 0.83 | 0.84 | -1.6330, -0.003 | 0.0896, 0.014 | no hit |
| WR1_rec | +0.3942 | +0.2739 | 0.89 | 0.90 | -0.1203, -0.002 | 0.0050, 0.010 | no hit |
| WR2_rec_yds | +1.8343 | +1.8818 | 1.00 | 0.99 | +0.0475, +0.011 | 0.1037, 0.017 | no hit |
| WR2_rec | +0.1086 | +0.0188 | 1.03 | 1.05 | -0.0897, +0.027 | 0.0624, 0.023 | no hit |
| WR3_rec_yds | +2.5409 | +2.6274 | 0.93 | 0.94 | +0.0866, -0.010 | 0.0668, 0.015 | no hit |
| WR3_rec | +0.1981 | +0.1350 | 1.01 | 1.03 | -0.0631, +0.022 | 0.0070, 0.022 | no hit |
| TE1_rec_yds | +2.2268 | +0.5536 | 0.83 | 0.88 | -1.6732, -0.055 | 0.5115, 0.010 | no hit |
| TE1_rec | +0.1664 | +0.1430 | 0.81 | 0.81 | -0.0234, +0.007 | 0.0050, 0.006 | no hit |
| WR1_catch_rate | +0.0387 | +0.0188 | 0.89 | 0.70 | -0.0199, +0.184 | 0.0005, 0.186 | screen hit, not significant |
| WR2_catch_rate | +0.0211 | +0.0020 | 0.97 | 1.04 | -0.0192, +0.005 | 0.0056, 0.173 | no hit |
| WR3_catch_rate | +0.0191 | -0.0012 | 0.54 | 0.21 | -0.0179, +0.329 | 0.0099, 0.196 | screen hit, not significant |
| TE1_catch_rate | -0.0007 | -0.0081 | 0.37 | 0.19 | +0.0074, +0.183 | 0.0055, 0.155 | screen hit, not significant |

## Game level (report only; decides nothing)

Sim (baseline / candidate) vs real. One-score = final margin 8 or less; blowout = final margin 21 or more.

| seasons | games | team points base / cand / real | margin SD base / cand / real | one-score base / cand / real | blowout base / cand / real |
|---|---:|---|---|---|---|
| 2024 | 285 | 22.57 / 22.34 / 23.01 | 14.01 / 14.11 / 14.47 | 0.494 / 0.488 / 0.547 | 0.147 / 0.151 / 0.182 |
| 2025 | 285 | 22.76 / 22.47 / 22.98 | 14.35 / 14.32 / 14.16 | 0.499 / 0.495 / 0.537 | 0.160 / 0.158 / 0.179 |
| pooled 2024-25 | 570 | 22.67 / 22.40 / 22.99 | 14.18 / 14.22 / 14.30 | 0.497 / 0.492 / 0.542 | 0.154 / 0.154 / 0.181 |
