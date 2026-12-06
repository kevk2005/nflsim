# 2026 BACKTEST, v2.3 step 2 catch-rate fix: v2.2 refit + V1 vs C1 / C2 (report only; run after the games, NOT a blind test; nothing tuned on 2026)

All three on config/holdout/pbp_engine_2026_v22.toml (2023-25 refit) and the corrected 2026 player set, 1000 sims per game, anchored weeks 1-13 / unanchored weeks 7-11. v2.2 refit + V1 = the existing v2.2 refit backtest (V1 leaves every stat but targets bit-identical; targets columns here are v2.2's). C1 / C2 = v2.2 refit + V1 + the catch-rate variants of docs/v23_catch_rate_plan.md with the holdout-split values (config [catch_rate_v23].ho, fit on the 2025 holdout run; nothing from 2026).

## Weeks 7-11 game report

### Averages, players who played (unanchored): bias = model - real

| stat | slot | n | real | bias v2.2 refit + V1 | bias C1 | bias C2 |
|---|---|---:|---:|---:|---:|---:|
| pass_att | QB1 | 140 | 31.01 | +1.09 | +1.32 | +1.10 |
| pass_cmp | QB1 | 140 | 19.85 | +1.35 | +1.02 | +1.10 |
| pass_yds | QB1 | 140 | 226.45 | +9.24 | +3.08 | +3.73 |
| pass_td | QB1 | 140 | 1.47 | -0.00 | -0.08 | -0.07 |
| pass_int | QB1 | 140 | 0.72 | -0.00 | +0.05 | +0.05 |
| rush_att | QB1 | 140 | 3.28 | +0.99 | +1.01 | +1.01 |
| rush_att | RB1 | 140 | 14.59 | -0.59 | -0.56 | -0.58 |
| rush_att | RB2 | 134 | 6.46 | -0.43 | -0.42 | -0.43 |
| rush_att | WR1 | 140 | 0.20 | +0.01 | +0.01 | +0.01 |
| rush_att | WR2 | 139 | 0.18 | +0.03 | +0.03 | +0.03 |
| rush_att | WR3 | 139 | 0.16 | +0.02 | +0.02 | +0.02 |
| rush_att | TE1 | 140 | 0.12 | -0.05 | -0.05 | -0.05 |
| rush_yds | QB1 | 140 | 13.32 | +3.84 | +3.92 | +4.03 |
| rush_yds | RB1 | 140 | 61.45 | -1.77 | -1.58 | -1.60 |
| rush_yds | RB2 | 134 | 27.97 | -2.31 | -2.24 | -2.32 |
| rush_yds | WR1 | 140 | 1.01 | +0.12 | +0.12 | +0.11 |
| rush_yds | WR2 | 139 | 1.77 | -0.67 | -0.66 | -0.67 |
| rush_yds | WR3 | 139 | 0.75 | +0.20 | +0.20 | +0.21 |
| rush_yds | TE1 | 140 | 0.23 | +0.13 | +0.13 | +0.13 |
| rush_td | QB1 | 140 | 0.16 | +0.01 | +0.01 | +0.01 |
| rush_td | RB1 | 140 | 0.49 | -0.01 | -0.02 | -0.02 |
| rush_td | RB2 | 134 | 0.22 | -0.03 | -0.03 | -0.03 |
| rush_td | WR1 | 140 | 0.00 | +0.01 | +0.01 | +0.01 |
| rush_td | WR2 | 139 | 0.01 | -0.00 | -0.00 | -0.00 |
| rush_td | WR3 | 139 | 0.00 | +0.01 | +0.01 | +0.01 |
| rush_td | TE1 | 140 | 0.01 | -0.01 | -0.01 | -0.01 |
| targets | RB1 | 140 | 3.20 | +0.39 | +0.26 | +0.28 |
| targets | RB2 | 134 | 1.93 | -0.01 | -0.08 | -0.08 |
| targets | WR1 | 140 | 6.96 | +0.15 | -0.13 | -0.12 |
| targets | WR2 | 139 | 5.01 | +0.67 | +0.44 | +0.46 |
| targets | WR3 | 139 | 3.50 | +0.33 | +0.17 | +0.18 |
| targets | TE1 | 140 | 4.54 | +0.92 | +0.72 | +0.74 |
| rec | RB1 | 140 | 2.51 | +0.18 | +0.24 | +0.25 |
| rec | RB2 | 134 | 1.53 | -0.11 | -0.07 | -0.07 |
| rec | WR1 | 140 | 4.40 | +0.08 | -0.10 | -0.09 |
| rec | WR2 | 139 | 3.01 | +0.53 | +0.39 | +0.40 |
| rec | WR3 | 139 | 2.06 | +0.35 | +0.25 | +0.26 |
| rec | TE1 | 140 | 3.11 | +0.77 | +0.77 | +0.79 |
| rec_yds | RB1 | 140 | 18.91 | +1.93 | +2.49 | +2.56 |
| rec_yds | RB2 | 134 | 13.54 | -2.58 | -2.29 | -2.24 |
| rec_yds | WR1 | 140 | 58.94 | +1.32 | -1.59 | -1.33 |
| rec_yds | WR2 | 139 | 38.61 | +8.98 | +6.59 | +6.78 |
| rec_yds | WR3 | 139 | 25.53 | +3.72 | +2.20 | +2.21 |
| rec_yds | TE1 | 140 | 33.94 | +5.55 | +5.53 | +5.76 |
| rec_td | RB1 | 140 | 0.14 | -0.01 | -0.01 | -0.00 |
| rec_td | RB2 | 134 | 0.04 | +0.03 | +0.03 | +0.03 |
| rec_td | WR1 | 140 | 0.36 | +0.03 | -0.01 | -0.00 |
| rec_td | WR2 | 139 | 0.22 | +0.07 | +0.04 | +0.05 |
| rec_td | WR3 | 139 | 0.17 | -0.00 | -0.01 | -0.01 |
| rec_td | TE1 | 140 | 0.21 | +0.05 | +0.04 | +0.04 |
| td | QB1 | 140 | 0.16 | +0.01 | +0.01 | +0.01 |
| td | RB1 | 140 | 0.64 | -0.02 | -0.03 | -0.02 |
| td | RB2 | 134 | 0.26 | +0.01 | +0.00 | +0.00 |
| td | WR1 | 140 | 0.36 | +0.04 | +0.01 | +0.01 |
| td | WR2 | 139 | 0.24 | +0.07 | +0.04 | +0.04 |
| td | WR3 | 139 | 0.17 | +0.01 | -0.00 | -0.00 |
| td | TE1 | 140 | 0.23 | +0.04 | +0.03 | +0.03 |

| team stat | n | real | bias v2.2 refit + V1 | bias C1 | bias C2 |
|---|---:|---:|---:|---:|---:|
| dropbacks | 140 | 36.1 | +1.2 | +1.4 | +1.3 |
| rush_att | 140 | 26.5 | -1.3 | -1.2 | -1.2 |
| total_yds | 140 | 333.1 | +7.8 | +1.6 | +2.1 |
| sacks | 140 | 2.5 | +0.0 | +0.0 | +0.1 |
| turnovers | 140 | 1.2 | -0.0 | +0.0 | +0.0 |

### Range coverage: share of real values inside the model's 25-75 / 10-90 range (target 50% / 80%)

| stat | n | v2.2 refit + V1 25-75 / 10-90 | C1 25-75 / 10-90 | C2 25-75 / 10-90 |
|---|---:|---|---|---|
| pass_att | 140 | 48% / 81% | 46% / 81% | 46% / 81% |
| pass_yds | 140 | 46% / 78% | 45% / 79% | 43% / 79% |
| rush_att | 414 | 50% / 80% | 51% / 80% | 51% / 80% |
| rush_yds | 414 | 45% / 79% | 45% / 80% | 45% / 80% |
| targets | 832 | 52% / 81% | 53% / 81% | 53% / 81% |
| rec | 832 | 51% / 82% | 51% / 83% | 51% / 82% |
| rec_yds | 832 | 49% / 80% | 50% / 80% | 50% / 80% |
| team dropbacks | 140 | 55% / 81% | 55% / 80% | 54% / 79% |
| team rush_att | 140 | 54% / 83% | 54% / 82% | 55% / 83% |
| team total_yds | 140 | 53% / 78% | 49% / 78% | 51% / 79% |
| team sacks | 140 | 67% / 88% | 67% / 88% | 69% / 88% |
| team turnovers | 140 | 90% / 96% | 89% / 96% | 89% / 96% |

### Win chance (home side; ties = half)

| version | games | Brier unanchored | Brier anchored | Brier sportsbook |
|---|---:|---:|---:|---:|
| v2.2 refit + V1 | 70 | 0.1980 | 0.1841 | 0.1790 |
| C1 | 70 | 0.2005 | 0.1887 | 0.1790 |
| C2 | 70 | 0.1994 | 0.1879 | 0.1790 |

## Weeks 1-7 props vs closing lines (anchored predictions)

Each version on its own matched set; market log loss shown per set. Lower is better; model - market > 0 = the market is better.

| market | n v2.2 refit + V1 | model - market v2.2 refit + V1 | blend - market v2.2 refit + V1 | n C1 | model - market C1 | blend - market C1 | n C2 | model - market C2 | blend - market C2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1315 | +0.0291 | +0.0066 | 1315 | +0.0293 | +0.0065 | 1315 | +0.0288 | +0.0062 |
| receptions | 1308 | +0.0422 | +0.0105 | 1308 | +0.0434 | +0.0107 | 1308 | +0.0422 | +0.0100 |
| rushing_yards | 632 | +0.0229 | -0.0005 | 632 | +0.0287 | +0.0028 | 632 | +0.0306 | +0.0036 |
| rush_attempts | 407 | +0.0456 | +0.0080 | 407 | +0.0498 | +0.0105 | 407 | +0.0548 | +0.0129 |
| passing_yards (QB: low sample) | 211 | +0.0075 | +0.0001 | 211 | +0.0073 | +0.0005 | 211 | +0.0063 | -0.0000 |
| pass_attempts (QB: low sample) | 211 | +0.0202 | +0.0040 | 211 | +0.0178 | +0.0031 | 211 | +0.0231 | +0.0054 |
| completions (QB: low sample) | 211 | +0.0139 | -0.0003 | 211 | +0.0075 | -0.0023 | 211 | +0.0162 | +0.0015 |
| passing_tds (QB: low sample) | 211 | +0.0043 | +0.0008 | 211 | +0.0040 | +0.0004 | 211 | +0.0051 | +0.0011 |
| anytime_td | 2321 | +0.0048 | +0.0001 | 2321 | +0.0049 | +0.0002 | 2321 | +0.0056 | +0.0005 |

### Receiving markets by the side the model favours

Model side = over if model P(over) > market P(over), else under. Won = share of player-markets where that side won (pushes excluded). Results only, no recommendation.

| market | side | n v2.2 refit + V1 | won v2.2 refit + V1 | model - market LL v2.2 refit + V1 | n C1 | won C1 | model - market LL C1 | n C2 | won C2 | model - market LL C2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | over | 603 | 45.9% | +0.0275 | 577 | 46.1% | +0.0279 | 574 | 45.8% | +0.0294 |
| receiving_yards | under | 712 | 51.1% | +0.0305 | 738 | 51.4% | +0.0303 | 741 | 51.1% | +0.0283 |
| receptions | over | 591 | 46.7% | +0.0324 | 557 | 45.2% | +0.0296 | 572 | 46.7% | +0.0281 |
| receptions | under | 717 | 52.0% | +0.0503 | 751 | 51.0% | +0.0537 | 736 | 52.0% | +0.0531 |
