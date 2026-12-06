# 2026 BACKTEST, v2.1 vs v2.2 refit (report only; run after the games, NOT a blind test; nothing tuned on 2026)

v2.2 refit = pbp-v2.2-method (shared factor 0.047 + catch-up CU[12]) on config/holdout/pbp_engine_2026_v22.toml (2023-25 refit with corrected 2025 availability, diagnostics/pbp_v22_refit.md). v2.1 = Stage 3 v2.1 model (remeasure variant plain_av_dir_pm_rs, as in the holdout check) on its game config pbp_engine_2026.toml. Both on the corrected 2026 player set (roster status != ACT or Out / Doubtful removed), weeks 1-13, 1000 sims per game, anchored to the schedule lines (weeks 1-13) and unanchored (weeks 7-11). v2.2 old fit = the blind v2 lock (pbp-blind-2026-w01-13-v2: v2.2 on the old game config), for reference. The game config's 2023-25 fit has no 2026 game; the Stage 3 settings are 2019-24 or earlier.

## Weeks 7-11 game report

### Averages, players who played (unanchored): bias = model - real

| stat | slot | n | real | bias v2.1 | bias v2.2 refit | bias v2.2 old fit |
|---|---|---:|---:|---:|---:|---:|
| pass_att | QB1 | 140 | 31.01 | +1.11 | +1.09 | +1.09 |
| pass_cmp | QB1 | 140 | 19.85 | +1.32 | +1.35 | +1.35 |
| pass_yds | QB1 | 140 | 226.45 | +8.11 | +9.24 | +9.24 |
| pass_td | QB1 | 140 | 1.47 | -0.03 | -0.00 | -0.01 |
| pass_int | QB1 | 140 | 0.72 | +0.01 | -0.00 | +0.00 |
| rush_att | QB1 | 140 | 3.28 | +0.85 | +0.99 | +0.98 |
| rush_att | RB1 | 140 | 14.59 | -0.54 | -0.59 | -0.59 |
| rush_att | RB2 | 134 | 6.46 | -0.43 | -0.43 | -0.43 |
| rush_att | WR1 | 140 | 0.20 | +0.01 | +0.01 | +0.01 |
| rush_att | WR2 | 139 | 0.18 | +0.03 | +0.03 | +0.03 |
| rush_att | WR3 | 139 | 0.16 | +0.02 | +0.02 | +0.02 |
| rush_att | TE1 | 140 | 0.12 | -0.05 | -0.05 | -0.05 |
| rush_yds | QB1 | 140 | 13.32 | +3.89 | +3.84 | +3.83 |
| rush_yds | RB1 | 140 | 61.45 | -1.42 | -1.77 | -1.80 |
| rush_yds | RB2 | 134 | 27.97 | -2.31 | -2.31 | -2.33 |
| rush_yds | WR1 | 140 | 1.01 | +0.11 | +0.12 | +0.11 |
| rush_yds | WR2 | 139 | 1.77 | -0.66 | -0.67 | -0.66 |
| rush_yds | WR3 | 139 | 0.75 | +0.19 | +0.20 | +0.21 |
| rush_yds | TE1 | 140 | 0.23 | +0.13 | +0.13 | +0.13 |
| rush_td | QB1 | 140 | 0.16 | +0.01 | +0.01 | +0.01 |
| rush_td | RB1 | 140 | 0.49 | -0.01 | -0.01 | -0.01 |
| rush_td | RB2 | 134 | 0.22 | -0.03 | -0.03 | -0.03 |
| rush_td | WR1 | 140 | 0.00 | +0.01 | +0.01 | +0.01 |
| rush_td | WR2 | 139 | 0.01 | -0.00 | -0.00 | -0.00 |
| rush_td | WR3 | 139 | 0.00 | +0.01 | +0.01 | +0.01 |
| rush_td | TE1 | 140 | 0.01 | -0.01 | -0.01 | -0.01 |
| targets | RB1 | 140 | 3.20 | +0.41 | +0.39 | +0.40 |
| targets | RB2 | 134 | 1.93 | -0.01 | -0.01 | -0.02 |
| targets | WR1 | 140 | 6.96 | +0.17 | +0.15 | +0.15 |
| targets | WR2 | 139 | 5.01 | +0.68 | +0.67 | +0.67 |
| targets | WR3 | 139 | 3.50 | +0.34 | +0.33 | +0.33 |
| targets | TE1 | 140 | 4.54 | +0.93 | +0.92 | +0.93 |
| rec | RB1 | 140 | 2.51 | +0.18 | +0.18 | +0.18 |
| rec | RB2 | 134 | 1.53 | -0.11 | -0.11 | -0.11 |
| rec | WR1 | 140 | 4.40 | +0.08 | +0.08 | +0.08 |
| rec | WR2 | 139 | 3.01 | +0.53 | +0.53 | +0.53 |
| rec | WR3 | 139 | 2.06 | +0.35 | +0.35 | +0.35 |
| rec | TE1 | 140 | 3.11 | +0.76 | +0.77 | +0.77 |
| rec_yds | RB1 | 140 | 18.91 | +1.81 | +1.93 | +2.01 |
| rec_yds | RB2 | 134 | 13.54 | -2.69 | -2.58 | -2.60 |
| rec_yds | WR1 | 140 | 58.94 | +1.24 | +1.32 | +1.41 |
| rec_yds | WR2 | 139 | 38.61 | +8.93 | +8.98 | +9.11 |
| rec_yds | WR3 | 139 | 25.53 | +3.47 | +3.72 | +3.62 |
| rec_yds | TE1 | 140 | 33.94 | +5.43 | +5.55 | +5.61 |
| rec_td | RB1 | 140 | 0.14 | -0.01 | -0.01 | -0.01 |
| rec_td | RB2 | 134 | 0.04 | +0.03 | +0.03 | +0.03 |
| rec_td | WR1 | 140 | 0.36 | +0.02 | +0.03 | +0.03 |
| rec_td | WR2 | 139 | 0.22 | +0.06 | +0.07 | +0.07 |
| rec_td | WR3 | 139 | 0.17 | -0.00 | -0.00 | -0.00 |
| rec_td | TE1 | 140 | 0.21 | +0.04 | +0.05 | +0.04 |
| td | QB1 | 140 | 0.16 | +0.01 | +0.01 | +0.01 |
| td | RB1 | 140 | 0.64 | -0.02 | -0.02 | -0.01 |
| td | RB2 | 134 | 0.26 | +0.00 | +0.01 | +0.00 |
| td | WR1 | 140 | 0.36 | +0.03 | +0.04 | +0.04 |
| td | WR2 | 139 | 0.24 | +0.06 | +0.07 | +0.07 |
| td | WR3 | 139 | 0.17 | +0.01 | +0.01 | +0.01 |
| td | TE1 | 140 | 0.23 | +0.03 | +0.04 | +0.03 |

| team stat | n | real | bias v2.1 | bias v2.2 refit | bias v2.2 old fit |
|---|---:|---:|---:|---:|---:|
| dropbacks | 140 | 36.1 | +1.2 | +1.2 | +1.2 |
| rush_att | 140 | 26.5 | -1.2 | -1.3 | -1.3 |
| total_yds | 140 | 333.1 | +7.2 | +7.8 | +8.0 |
| sacks | 140 | 2.5 | +0.0 | +0.0 | +0.0 |
| turnovers | 140 | 1.2 | -0.0 | -0.0 | -0.0 |

### Range coverage: share of real values inside the model's 25-75 / 10-90 range (target 50% / 80%)

| stat | n | v2.1 25-75 / 10-90 | v2.2 refit 25-75 / 10-90 | v2.2 old fit 25-75 / 10-90 |
|---|---:|---|---|---|
| pass_att | 140 | 45% / 81% | 48% / 81% | 48% / 81% |
| pass_yds | 140 | 44% / 77% | 46% / 78% | 45% / 77% |
| rush_att | 414 | 51% / 79% | 50% / 80% | 50% / 80% |
| rush_yds | 414 | 45% / 79% | 45% / 79% | 44% / 80% |
| targets | 832 | 53% / 81% | 52% / 81% | 52% / 81% |
| rec | 832 | 51% / 82% | 51% / 82% | 51% / 82% |
| rec_yds | 832 | 50% / 79% | 49% / 80% | 49% / 80% |
| team dropbacks | 140 | 54% / 78% | 55% / 81% | 56% / 81% |
| team rush_att | 140 | 57% / 84% | 54% / 83% | 54% / 82% |
| team total_yds | 140 | 51% / 78% | 53% / 78% | 51% / 77% |
| team sacks | 140 | 66% / 86% | 67% / 88% | 69% / 88% |
| team turnovers | 140 | 89% / 96% | 90% / 96% | 90% / 96% |

### Win chance (home side; ties = half)

| version | games | Brier unanchored | Brier anchored | Brier sportsbook |
|---|---:|---:|---:|---:|
| v2.1 | 70 | 0.1996 | 0.1920 | 0.1790 |
| v2.2 refit | 70 | 0.1980 | 0.1841 | 0.1790 |
| v2.2 old fit | 70 | 0.1969 | 0.1839 | 0.1790 |

## Weeks 1-7 props vs closing lines (anchored predictions)

Each version on its own matched set; market log loss shown per set. Lower is better; model - market > 0 = the market is better.

| market | n v2.1 | model - market v2.1 | blend - market v2.1 | n v2.2 refit | model - market v2.2 refit | blend - market v2.2 refit | n v2.2 old fit | model - market v2.2 old fit | blend - market v2.2 old fit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1315 | +0.0289 | +0.0064 | 1315 | +0.0291 | +0.0066 | 1315 | +0.0282 | +0.0060 |
| receptions | 1308 | +0.0434 | +0.0111 | 1308 | +0.0422 | +0.0105 | 1308 | +0.0428 | +0.0107 |
| rushing_yards | 632 | +0.0300 | +0.0028 | 632 | +0.0229 | -0.0005 | 632 | +0.0242 | +0.0003 |
| rush_attempts | 407 | +0.0458 | +0.0080 | 407 | +0.0456 | +0.0080 | 407 | +0.0476 | +0.0094 |
| passing_yards (QB: low sample) | 211 | +0.0039 | -0.0016 | 211 | +0.0075 | +0.0001 | 211 | +0.0099 | +0.0013 |
| pass_attempts (QB: low sample) | 211 | +0.0234 | +0.0054 | 211 | +0.0202 | +0.0040 | 211 | +0.0206 | +0.0044 |
| completions (QB: low sample) | 211 | +0.0138 | +0.0000 | 211 | +0.0139 | -0.0003 | 211 | +0.0115 | -0.0013 |
| passing_tds (QB: low sample) | 211 | +0.0056 | +0.0013 | 211 | +0.0043 | +0.0008 | 211 | +0.0051 | +0.0011 |
| anytime_td | 2321 | +0.0066 | +0.0009 | 2321 | +0.0048 | +0.0001 | 2321 | +0.0052 | +0.0003 |

### Receiving markets by the side the model favours

Model side = over if model P(over) > market P(over), else under. Won = share of player-markets where that side won (pushes excluded). Results only, no recommendation.

| market | side | n v2.1 | won v2.1 | model - market LL v2.1 | n v2.2 refit | won v2.2 refit | model - market LL v2.2 refit | n v2.2 old fit | won v2.2 old fit | model - market LL v2.2 old fit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | over | 616 | 47.2% | +0.0282 | 603 | 45.9% | +0.0275 | 606 | 46.2% | +0.0276 |
| receiving_yards | under | 699 | 52.2% | +0.0296 | 712 | 51.1% | +0.0305 | 709 | 51.3% | +0.0287 |
| receptions | over | 576 | 45.7% | +0.0334 | 591 | 46.7% | +0.0324 | 581 | 46.3% | +0.0353 |
| receptions | under | 732 | 51.2% | +0.0513 | 717 | 52.0% | +0.0503 | 727 | 51.7% | +0.0488 |
