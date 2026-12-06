# 2026 BACKTEST, v1 vs v2.1 vs v2.2 refit (report only; run after the games, NOT a blind test; nothing tuned on 2026)

v1 = the frozen forward-v1 engine (pbp-forward-v1; Stage 2 engine, no Stage 3 usage / availability model; remeasure model v1 = usage None; engine code differs from the tag only by the off-by-default v2.3 target fix) on v2.1's game config config/holdout/pbp_engine_2026.toml (2023-25 fit, data before 2026-09-01). v2.1 = plain_av_dir_pm_rs on the same config; v2.2 refit = pbp-v2.2-method on config/holdout/pbp_engine_2026_v22.toml. All three: team ratings / tendencies walk-forward per game, anchored to the schedule lines (weeks 1-13) and unanchored (weeks 7-11), 1000 sims per game, and the same corrected 2026 player-to-slot mapping (roster status != ACT or Out / Doubtful removed). Live v1 maps players from the raw depth chart (reserve-list 'ghosts' possible); here it gets the corrected mapping, so this compares the models on equal inputs, not v1 as it would have run live.


**Correction (2026-12-06, after the QB-yards ladder, `diagnostics/pbp_qb_yards_ladder.md`):** the holdout / backtest job `ho_all` turns on the Stage 3 QB term, so "v1" in this report is the v1 engine **plus v2's Stage 3 QB term**, not exactly forward v1 (Stage 2 QB handling). With forward v1's QB handling, unanchored weeks 7-11 QB1 passing yards bias is +3.5 instead of +1.5 (200-sim ladder run; job `ho_all_s2`).

## Weeks 7-11 game report

### Averages, players who played (unanchored): bias = model - real

| stat | slot | n | real | bias v1 | bias v2.1 | bias v2.2 refit |
|---|---|---:|---:|---:|---:|---:|
| pass_att | QB1 | 140 | 31.01 | +0.82 | +1.11 | +1.09 |
| pass_cmp | QB1 | 140 | 19.85 | +0.98 | +1.32 | +1.35 |
| pass_yds | QB1 | 140 | 226.45 | +1.51 | +8.11 | +9.24 |
| pass_td | QB1 | 140 | 1.47 | -0.10 | -0.03 | -0.00 |
| pass_int | QB1 | 140 | 0.72 | +0.02 | +0.01 | -0.00 |
| rush_att | QB1 | 140 | 3.28 | -0.02 | +0.85 | +0.99 |
| rush_att | RB1 | 140 | 14.59 | -1.92 | -0.54 | -0.59 |
| rush_att | RB2 | 134 | 6.46 | -0.54 | -0.43 | -0.43 |
| rush_att | WR1 | 140 | 0.20 | +0.01 | +0.01 | +0.01 |
| rush_att | WR2 | 139 | 0.18 | +0.01 | +0.03 | +0.03 |
| rush_att | WR3 | 139 | 0.16 | -0.01 | +0.02 | +0.02 |
| rush_att | TE1 | 140 | 0.12 | -0.09 | -0.05 | -0.05 |
| rush_yds | QB1 | 140 | 13.32 | +5.05 | +3.89 | +3.84 |
| rush_yds | RB1 | 140 | 61.45 | -7.45 | -1.42 | -1.77 |
| rush_yds | RB2 | 134 | 27.97 | -2.89 | -2.31 | -2.31 |
| rush_yds | WR1 | 140 | 1.01 | +0.10 | +0.11 | +0.12 |
| rush_yds | WR2 | 139 | 1.77 | -0.73 | -0.66 | -0.67 |
| rush_yds | WR3 | 139 | 0.75 | +0.05 | +0.19 | +0.20 |
| rush_yds | TE1 | 140 | 0.23 | -0.06 | +0.13 | +0.13 |
| rush_td | QB1 | 140 | 0.16 | +0.05 | +0.01 | +0.01 |
| rush_td | RB1 | 140 | 0.49 | -0.10 | -0.01 | -0.01 |
| rush_td | RB2 | 134 | 0.22 | -0.03 | -0.03 | -0.03 |
| rush_td | WR1 | 140 | 0.00 | +0.01 | +0.01 | +0.01 |
| rush_td | WR2 | 139 | 0.01 | -0.01 | -0.00 | -0.00 |
| rush_td | WR3 | 139 | 0.00 | +0.01 | +0.01 | +0.01 |
| rush_td | TE1 | 140 | 0.01 | -0.01 | -0.01 | -0.01 |
| targets | RB1 | 140 | 3.20 | +0.05 | +0.41 | +0.39 |
| targets | RB2 | 134 | 1.93 | -0.21 | -0.01 | -0.01 |
| targets | WR1 | 140 | 6.96 | -0.48 | +0.17 | +0.15 |
| targets | WR2 | 139 | 5.01 | +0.54 | +0.68 | +0.67 |
| targets | WR3 | 139 | 3.50 | +0.26 | +0.34 | +0.33 |
| targets | TE1 | 140 | 4.54 | -0.02 | +0.93 | +0.92 |
| rec | RB1 | 140 | 2.51 | -0.03 | +0.18 | +0.18 |
| rec | RB2 | 134 | 1.53 | -0.23 | -0.11 | -0.11 |
| rec | WR1 | 140 | 4.40 | -0.36 | +0.08 | +0.08 |
| rec | WR2 | 139 | 3.01 | +0.38 | +0.53 | +0.53 |
| rec | WR3 | 139 | 2.06 | +0.27 | +0.35 | +0.35 |
| rec | TE1 | 140 | 3.11 | +0.07 | +0.76 | +0.77 |
| rec_yds | RB1 | 140 | 18.91 | -0.18 | +1.81 | +1.93 |
| rec_yds | RB2 | 134 | 13.54 | -3.67 | -2.69 | -2.58 |
| rec_yds | WR1 | 140 | 58.94 | -6.98 | +1.24 | +1.32 |
| rec_yds | WR2 | 139 | 38.61 | +4.58 | +8.93 | +8.98 |
| rec_yds | WR3 | 139 | 25.53 | +2.63 | +3.47 | +3.72 |
| rec_yds | TE1 | 140 | 33.94 | -1.17 | +5.43 | +5.55 |
| rec_td | RB1 | 140 | 0.14 | -0.03 | -0.01 | -0.01 |
| rec_td | RB2 | 134 | 0.04 | +0.02 | +0.03 | +0.03 |
| rec_td | WR1 | 140 | 0.36 | -0.05 | +0.02 | +0.03 |
| rec_td | WR2 | 139 | 0.22 | +0.04 | +0.06 | +0.07 |
| rec_td | WR3 | 139 | 0.17 | -0.01 | -0.00 | -0.00 |
| rec_td | TE1 | 140 | 0.21 | -0.01 | +0.04 | +0.05 |
| td | QB1 | 140 | 0.16 | +0.05 | +0.01 | +0.01 |
| td | RB1 | 140 | 0.64 | -0.12 | -0.02 | -0.02 |
| td | RB2 | 134 | 0.26 | -0.01 | +0.00 | +0.01 |
| td | WR1 | 140 | 0.36 | -0.04 | +0.03 | +0.04 |
| td | WR2 | 139 | 0.24 | +0.03 | +0.06 | +0.07 |
| td | WR3 | 139 | 0.17 | +0.00 | +0.01 | +0.01 |
| td | TE1 | 140 | 0.23 | -0.02 | +0.03 | +0.04 |

| team stat | n | real | bias v1 | bias v2.1 | bias v2.2 refit |
|---|---:|---:|---:|---:|---:|
| dropbacks | 140 | 36.1 | +1.2 | +1.2 | +1.2 |
| rush_att | 140 | 26.5 | -0.9 | -1.2 | -1.3 |
| total_yds | 140 | 333.1 | +0.9 | +7.2 | +7.8 |
| sacks | 140 | 2.5 | -0.0 | +0.0 | +0.0 |
| turnovers | 140 | 1.2 | +0.0 | -0.0 | -0.0 |

### Range coverage: share of real values inside the model's 25-75 / 10-90 range (target 50% / 80%)

| stat | n | v1 25-75 / 10-90 | v2.1 25-75 / 10-90 | v2.2 refit 25-75 / 10-90 |
|---|---:|---|---|---|
| pass_att | 140 | 43% / 79% | 45% / 81% | 48% / 81% |
| pass_yds | 140 | 42% / 79% | 44% / 77% | 46% / 78% |
| rush_att | 414 | 33% / 59% | 51% / 79% | 50% / 80% |
| rush_yds | 414 | 36% / 63% | 45% / 79% | 45% / 79% |
| targets | 832 | 39% / 66% | 53% / 81% | 52% / 81% |
| rec | 832 | 39% / 69% | 51% / 82% | 51% / 82% |
| rec_yds | 832 | 41% / 71% | 50% / 79% | 49% / 80% |
| team dropbacks | 140 | 54% / 74% | 54% / 78% | 55% / 81% |
| team rush_att | 140 | 56% / 81% | 57% / 84% | 54% / 83% |
| team total_yds | 140 | 48% / 77% | 51% / 78% | 53% / 78% |
| team sacks | 140 | 66% / 89% | 66% / 86% | 67% / 88% |
| team turnovers | 140 | 90% / 96% | 89% / 96% | 90% / 96% |

### Win chance (home side; ties = half)

| version | games | Brier unanchored | Brier anchored | Brier sportsbook |
|---|---:|---:|---:|---:|
| v1 | 70 | 0.2008 | 0.1847 | 0.1790 |
| v2.1 | 70 | 0.1996 | 0.1920 | 0.1790 |
| v2.2 refit | 70 | 0.1980 | 0.1841 | 0.1790 |

## Weeks 1-7 props vs closing lines (anchored predictions)

Each version on its own matched set; market log loss shown per set. Lower is better; model - market > 0 = the market is better.

| market | n v1 | model - market v1 | blend - market v1 | n v2.1 | model - market v2.1 | blend - market v2.1 | n v2.2 refit | model - market v2.2 refit | blend - market v2.2 refit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1315 | +0.0886 | +0.0169 | 1315 | +0.0289 | +0.0064 | 1315 | +0.0291 | +0.0066 |
| receptions | 1308 | +0.1510 | +0.0274 | 1308 | +0.0434 | +0.0111 | 1308 | +0.0422 | +0.0105 |
| rushing_yards | 632 | +0.1284 | +0.0144 | 632 | +0.0300 | +0.0028 | 632 | +0.0229 | -0.0005 |
| rush_attempts | 407 | +0.2956 | +0.0424 | 407 | +0.0458 | +0.0080 | 407 | +0.0456 | +0.0080 |
| passing_yards (QB: low sample) | 211 | +0.0155 | +0.0030 | 211 | +0.0039 | -0.0016 | 211 | +0.0075 | +0.0001 |
| pass_attempts (QB: low sample) | 211 | +0.0373 | +0.0093 | 211 | +0.0234 | +0.0054 | 211 | +0.0202 | +0.0040 |
| completions (QB: low sample) | 211 | +0.0318 | +0.0069 | 211 | +0.0138 | +0.0000 | 211 | +0.0139 | -0.0003 |
| passing_tds (QB: low sample) | 211 | +0.0056 | +0.0010 | 211 | +0.0056 | +0.0013 | 211 | +0.0043 | +0.0008 |
| anytime_td | 2321 | +0.0201 | +0.0052 | 2321 | +0.0066 | +0.0009 | 2321 | +0.0048 | +0.0001 |

### Receiving markets by the side the model favours

Model side = over if model P(over) > market P(over), else under. Won = share of player-markets where that side won (pushes excluded). Results only, no recommendation.

| market | side | n v1 | won v1 | model - market LL v1 | n v2.1 | won v2.1 | model - market LL v2.1 | n v2.2 refit | won v2.2 refit | model - market LL v2.2 refit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | over | 540 | 48.9% | +0.0795 | 616 | 47.2% | +0.0282 | 603 | 45.9% | +0.0275 |
| receiving_yards | under | 775 | 53.4% | +0.0950 | 699 | 52.2% | +0.0296 | 712 | 51.1% | +0.0305 |
| receptions | over | 527 | 48.4% | +0.1066 | 576 | 45.7% | +0.0334 | 591 | 46.7% | +0.0324 |
| receptions | under | 781 | 53.3% | +0.1809 | 732 | 51.2% | +0.0513 | 717 | 52.0% | +0.0503 |

### Addendum: side picks vs base rates (`python -m nflsim.pbp_stage3.v23_sidecheck`; results only, no recommendation)

Base rates, weeks 1-7: overs hit 47.5% (receiving yards) and 47.4% (receptions).

| version | market | all picks won | same mix of sides at random | market-implied for those picks |
|---|---|---:|---:|---:|
| v1 | receiving yards | 51.6% | 50.4% | 49.9% |
| v1 | receptions | 51.3% | 50.5% | 50.4% |
| v2.1 | receiving yards | 49.9% | 50.2% | 50.0% |
| v2.1 | receptions | 48.8% | 50.3% | 49.8% |
| v2.2 refit | receiving yards | 48.7% | 50.2% | 50.0% |
| v2.2 refit | receptions | 49.6% | 50.3% | 49.6% |

SE about 1.4 points.
- v1 is the only version above the random-same-mix rate (+1.2 / +0.8). That is under 1 SE: no evidence of
  side-picking skill.
- v1's probabilities are much worse calibrated than v2.x's: model - market log loss is +0.089 / +0.151 vs about
  +0.029 / +0.043, and its player ranges are too narrow (rec yds 41% / 71% coverage vs 50% / 80% target).
