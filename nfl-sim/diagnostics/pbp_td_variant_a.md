# TD fix variant A (player goal-line lift): report only

## Summary
- **Variant A passes props rule v2.4, but the anytime-TD gain is tiny.** Pooled 2024-25, log loss changes by -0.00066 per
  player-game (SE 0.00028). That's about 0.1% of the log loss, and the mean P doesn't move (0.253 both). In the 2026
  final look, -0.00057 (SE 0.00071). **Dropped (user 2026-12-09).**
- **Why so little:** the multiplier's exponent, fit walk-forward on each split's own fit seasons, is small: +0.05
  (2024), +0.17 (2025), +0.27 (2026), each with SE about 0.11. So goal-line shares barely move. The diagnosis's +0.25
  was measured on the 2024-25 test seasons themselves.
- **Baseline reproducibility (explained and confirmed by a run).**
  - The Dec 7 rule runs on the 2025 split used the status-corrected slot table (`NFLSIM_S3_ROLES =
    data/processed/wf/stage3_roles_status_ho_2025.parquet`, 2025-26 rows without ghost players).
  - My first re-runs on Dec 9 didn't set that variable, so the 2025 split fell back to the plain table
    (`stage3_roles_2025.parquet`). RB1 rush attempts were 12.16 there vs 13.63 on Dec 7.
  - With the variable set, today's re-run is **bit-identical** to the Dec 7 file (68,670 rows, max difference 0).
  - 2024 and 2026 are unaffected: the two tables differ only in 2025-26 rows, and the 2026 split uses the corrected
    table by default.
  - The cause is not the active-games fix (that commit isn't on `stage3-qb`) and not a code change since Dec 7.
  - J1 / J2 were run on the same table as their baseline, so their verdicts stand.
  - The first version of this report showed a false FAIL from comparing a plain-table candidate with the stored
    corrected-table baseline.
  - All tables below: 2025 baseline and candidate both on the corrected table. 2024 / 2026 baselines re-run
    alongside the candidate.

Plan: `docs/td_variant_a_plan.md` (written before the runs). Baseline `plain_av_dir_pm_gs4_cu12_tf`, candidate `plain_av_dir_pm_gs4_cu12_tf_gla`.

## beta per split (fit seasons only)

| split | fit seasons | beta (SE) | player-games |
|---|---|---|---:|
| 2024 | 2021-2023 | +0.045 (0.113) | 8508 |
| 2025 | 2022-2024 | +0.171 (0.111) | 8544 |
| 2026 | 2023-2025 | +0.268 (0.106) | 8592 |

## Props rule v2.4

# Props rule v2.4 (walk-forward, frozen 2026-12-06): A: pass

Baseline `plain_av_dir_pm_gs4_cu12_tf`, candidate `plain_av_dir_pm_gs4_cu12_tf_gla`. Seasons [2024, 2025], each fit on its 3 prior seasons (manifests checked). Rows: every screen hit, plus catch rates, receptions, receiving yards and QB1 passing yards.

**Caveat (rule v2.4, user 2026-12-06):** pass_mix, the run-yards shrink, the shared game factor and the TD calibration are shared fixed constants (the live v2.2 values), identical in the baseline and the candidate in every split and never refit. They are not walk-forward-clean: pass_mix was fit on 2019-24 plays with the live engine, the shared factor's live value on 2019-25, and the 2019-22 constants' simulations used an engine fit on 2022-24. This is accepted because the rule judges baseline-vs-candidate differences, both sides use the same values, and the change judged must not alter these sections (docs/era_decision.md).

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | +10.0420 | +10.0030 | 0.99 | 0.99 | -0.0389, -0.002 | 0.0264, 0.004 | no hit |
| WR1_rec_yds | +4.9427 | +4.8581 | 0.81 | 0.82 | -0.0846, -0.002 | 0.0162, 0.003 | no hit |
| WR1_rec | +0.3758 | +0.3687 | 0.88 | 0.88 | -0.0071, -0.003 | 0.0010, 0.002 | no hit |
| WR2_rec_yds | +2.2560 | +2.2195 | 1.00 | 1.00 | -0.0364, +0.002 | 0.0161, 0.002 | no hit |
| WR2_rec | +0.1209 | +0.1165 | 1.02 | 1.02 | -0.0044, -0.000 | 0.0021, 0.002 | no hit |
| WR3_rec_yds | +2.3316 | +2.3451 | 0.96 | 0.96 | +0.0135, -0.002 | 0.0096, 0.003 | no hit |
| WR3_rec | +0.2005 | +0.2011 | 1.01 | 1.01 | +0.0006, +0.002 | 0.0007, 0.003 | no hit |
| TE1_rec_yds | +2.2083 | +2.2164 | 0.82 | 0.82 | +0.0081, +0.000 | 0.0113, 0.002 | no hit |
| TE1_rec | +0.1661 | +0.1683 | 0.81 | 0.81 | +0.0022, +0.001 | 0.0010, 0.001 | no hit |
| WR1_catch_rate | +0.0392 | +0.0393 | 0.77 | 0.77 | +0.0001, +0.003 | 0.0001, 0.028 | no hit |
| WR2_catch_rate | +0.0193 | +0.0194 | 0.97 | 0.97 | +0.0002, +0.005 | 0.0001, 0.031 | no hit |
| WR3_catch_rate | +0.0212 | +0.0213 | 0.65 | 0.60 | +0.0001, +0.048 | 0.0001, 0.048 | screen hit, not significant |
| TE1_catch_rate | -0.0000 | -0.0001 | 0.40 | 0.41 | +0.0001, -0.009 | 0.0002, 0.031 | no hit |

## Game level (report only; decides nothing)

Sim (baseline / candidate) vs real. One-score = final margin 8 or less; blowout = final margin 21 or more.

| seasons | games | team points base / cand / real | margin SD base / cand / real | one-score base / cand / real | blowout base / cand / real |
|---|---:|---|---|---|---|
| 2024 | 285 | 22.56 / 22.56 / 23.01 | 14.02 / 14.02 / 14.47 | 0.493 / 0.493 / 0.547 | 0.149 / 0.148 / 0.182 |
| 2025 | 285 | 22.76 / 22.76 / 22.98 | 14.35 / 14.32 / 14.16 | 0.499 / 0.500 / 0.537 | 0.160 / 0.159 / 0.179 |
| pooled 2024-25 | 570 | 22.66 / 22.66 / 22.99 | 14.18 / 14.17 / 14.30 | 0.496 / 0.496 / 0.542 | 0.154 / 0.154 / 0.181 |

## 2026 final look (reported only; not used to accept or reject)

| prop | bias before | after | slope before | after |
|---|---:|---:|---:|---:|
| QB1_pass_yds | +6.9226 | +6.7955 | 1.06 | 1.06 |
| WR1_rec_yds | -0.9896 | -1.1219 | 0.89 | 0.89 |
| WR1_rec | +0.0739 | +0.0597 | 0.98 | 0.98 |
| WR2_rec_yds | +3.0948 | +3.0184 | 0.96 | 0.96 |
| WR2_rec | +0.1367 | +0.1285 | 1.04 | 1.05 |
| WR3_rec_yds | +2.4113 | +2.3970 | 1.00 | 1.00 |
| WR3_rec | +0.1358 | +0.1320 | 1.05 | 1.05 |
| TE1_rec_yds | +5.5493 | +5.5472 | 0.85 | 0.85 |
| TE1_rec | +0.6310 | +0.6338 | 0.77 | 0.77 |
| RB1_rush_yds | -2.5112 | -2.5103 | 1.32 | 1.31 |
| RB2_rush_yds | -1.1522 | -1.2162 | 0.86 | 0.85 |
| WR1_catch_rate | +0.0172 | +0.0174 | 0.83 | 0.84 |
| WR2_catch_rate | +0.0345 | +0.0349 | 1.12 | 1.14 |
| WR3_catch_rate | +0.0650 | +0.0646 | 0.32 | 0.38 |
| TE1_catch_rate | +0.0434 | +0.0429 | 0.28 | 0.17 |

## Anytime TD by slot (model P vs actual; game-day slot players)

| seasons | slot | n | actual | P base | P cand | log loss cand - base (SE) |
|---|---|---:|---:|---:|---:|---|
| 2024-25 | RB1 | 1140 | 0.433 | 0.427 | 0.428 | -0.00080 (0.00053) |
| 2024-25 | RB2 | 1140 | 0.192 | 0.206 | 0.206 | -0.00067 (0.00068) |
| 2024-25 | WR1 | 1140 | 0.312 | 0.311 | 0.310 | -0.00142 (0.00061) |
| 2024-25 | WR2 | 1140 | 0.252 | 0.228 | 0.227 | -0.00031 (0.00069) |
| 2024-25 | WR3 | 1140 | 0.144 | 0.146 | 0.146 | +0.00029 (0.00082) |
| 2024-25 | TE1 | 1140 | 0.214 | 0.201 | 0.201 | -0.00102 (0.00072) |
| 2024-25 | all | 6840 | 0.258 | 0.253 | 0.253 | -0.00066 (0.00028) |
| 2026 wk 1-13 (final look) | RB1 | 360 | 0.458 | 0.445 | 0.447 | +0.00003 (0.00154) |
| 2026 wk 1-13 (final look) | RB2 | 360 | 0.200 | 0.205 | 0.205 | -0.00073 (0.00208) |
| 2026 wk 1-13 (final look) | WR1 | 360 | 0.286 | 0.307 | 0.303 | -0.00179 (0.00187) |
| 2026 wk 1-13 (final look) | WR2 | 360 | 0.219 | 0.240 | 0.237 | -0.00074 (0.00171) |
| 2026 wk 1-13 (final look) | WR3 | 360 | 0.131 | 0.146 | 0.145 | -0.00049 (0.00149) |
| 2026 wk 1-13 (final look) | TE1 | 360 | 0.211 | 0.217 | 0.219 | +0.00027 (0.00167) |
| 2026 wk 1-13 (final look) | all | 2160 | 0.251 | 0.260 | 0.259 | -0.00057 (0.00071) |

Runtime: candidate 300 s (3 splits) + 2025 candidate rerun on the standard slot table 112 s; paired baselines 262 s + 229 s.
