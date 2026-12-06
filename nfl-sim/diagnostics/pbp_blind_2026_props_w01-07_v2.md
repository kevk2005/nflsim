# Blind props test, weeks 1-7: model vs closing prop lines (report only; locked predictions v2 = pbp-blind-2026-w01-13-v2, anchored)

Lines: the backfill's closing snapshots (4-9 min before kickoff, 10 books). Per player x market: the most common line across books; market probability = median over books of the no-vig over probability at that line. Model probability = P(over) from the locked distribution, pushes excluded (P(over) / (P(over) + P(under))). Players who played only (books void inactive players). Blend = 50/50 average of model and market probabilities (fixed, not fit). Hypothetical flat-bet ROI: 1 unit on the side the model favours, paid at the median over books of each book's closing payout (decimal odds - 1) for that side; results only, not a recommendation.

Matched 6804 player-markets; skipped: {'no_player_id': 553, 'no_prediction': 618, 'did_not_play': 45}.

## weeks 1-7: accuracy by market

| market | n | log loss model | market | blend | Brier model | market | blend | over rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1310 | 0.7213 | 0.6930 | 0.6991 | 0.2627 | 0.2499 | 0.2529 | 0.474 |
| receptions | 1303 | 0.7273 | 0.6844 | 0.6951 | 0.2642 | 0.2456 | 0.2508 | 0.474 |
| rushing_yards | 632 | 0.7159 | 0.6917 | 0.6919 | 0.2594 | 0.2493 | 0.2494 | 0.438 |
| rush_attempts | 407 | 0.7421 | 0.6944 | 0.7038 | 0.2710 | 0.2506 | 0.2551 | 0.464 |
| passing_yards (QB: low sample) | 211 | 0.7036 | 0.6937 | 0.6949 | 0.2551 | 0.2503 | 0.2509 | 0.564 |
| pass_attempts (QB: low sample) | 211 | 0.7142 | 0.6936 | 0.6980 | 0.2596 | 0.2502 | 0.2523 | 0.479 |
| completions (QB: low sample) | 211 | 0.6993 | 0.6878 | 0.6865 | 0.2524 | 0.2473 | 0.2467 | 0.540 |
| passing_tds (QB: low sample) | 211 | 0.6673 | 0.6622 | 0.6633 | 0.2375 | 0.2348 | 0.2354 | 0.498 |
| anytime_td (approx. de-vig, yes side only) | 2308 | 0.4115 | 0.4061 | 0.4065 | 0.1286 | 0.1272 | 0.1273 | 0.179 |

## Disagreements: when the model differs from the market by X points, how often is the model's side right?

d = model P(over) - market P(over). The model's side = over if d > 0, else under. 'Market says' = the market's probability for that same side. Two-sided markets only (anytime TD separately below).

| market | abs(d) | n | model's side won | market said | hypothetical ROI |
|---|---|---:|---:|---:|---:|
| receiving_yards | 0%-5% | 467 | 48.0% | 50.0% | -9.9% |
| receiving_yards | 5%-10% | 357 | 50.1% | 49.9% | -6.0% |
| receiving_yards | 10%-15% | 223 | 43.5% | 50.0% | -18.4% |
| receiving_yards | 15%-20% | 155 | 53.5% | 50.0% | +0.4% |
| receiving_yards | 20%-100% | 108 | 54.6% | 49.8% | +2.9% |
| receptions | 0%-5% | 418 | 49.8% | 50.0% | -6.5% |
| receptions | 5%-10% | 325 | 51.4% | 50.1% | -3.9% |
| receptions | 10%-15% | 239 | 51.5% | 49.5% | -2.0% |
| receptions | 15%-20% | 164 | 43.3% | 49.9% | -19.3% |
| receptions | 20%-100% | 157 | 47.1% | 48.4% | -7.6% |
| rushing_yards | 0%-5% | 161 | 55.3% | 50.2% | +3.3% |
| rushing_yards | 5%-10% | 164 | 52.4% | 50.0% | -1.6% |
| rushing_yards | 10%-15% | 116 | 51.7% | 49.9% | -2.8% |
| rushing_yards | 15%-20% | 93 | 50.5% | 49.9% | -5.2% |
| rushing_yards | 20%-100% | 98 | 58.2% | 49.3% | +11.0% |
| rush_attempts | 0%-5% | 84 | 58.3% | 49.4% | +12.1% |
| rush_attempts | 5%-10% | 93 | 49.5% | 49.5% | -6.3% |
| rush_attempts | 10%-15% | 88 | 47.7% | 50.9% | -12.1% |
| rush_attempts | 15%-20% | 71 | 39.4% | 49.5% | -25.1% |
| rush_attempts | 20%-100% | 71 | 60.6% | 50.2% | +13.3% |
| passing_yards (QB: low sample) | 0%-5% | 88 | 48.9% | 50.0% | -8.3% |
| passing_yards (QB: low sample) | 5%-10% | 75 | 53.3% | 50.0% | -0.1% |
| passing_yards (QB: low sample) | 10%-15% | 33 | 54.5% | 50.0% | +2.2% |
| passing_yards (QB: low sample) | 15%-20% | 13 | 30.8% | 50.0% | -42.4% |
| passing_yards (QB: low sample) | 20%-100% | 2 | 100.0% | 49.5% | +89.4% |
| pass_attempts (QB: low sample) | 0%-5% | 75 | 52.0% | 49.9% | -2.2% |
| pass_attempts (QB: low sample) | 5%-10% | 62 | 59.7% | 49.9% | +12.1% |
| pass_attempts (QB: low sample) | 10%-15% | 40 | 50.0% | 50.5% | -7.0% |
| pass_attempts (QB: low sample) | 15%-20% | 27 | 44.4% | 49.9% | -15.8% |
| pass_attempts (QB: low sample) | 20%-100% | 7 | 28.6% | 49.6% | -46.4% |
| completions (QB: low sample) | 0%-5% | 59 | 54.2% | 50.0% | +1.3% |
| completions (QB: low sample) | 5%-10% | 59 | 52.5% | 50.3% | -3.0% |
| completions (QB: low sample) | 10%-15% | 53 | 62.3% | 50.1% | +16.6% |
| completions (QB: low sample) | 15%-20% | 26 | 42.3% | 49.8% | -20.9% |
| completions (QB: low sample) | 20%-100% | 14 | 57.1% | 49.4% | +9.1% |
| passing_tds (QB: low sample) | 0%-5% | 139 | 48.2% | 50.1% | -10.5% |
| passing_tds (QB: low sample) | 5%-10% | 60 | 60.0% | 52.5% | +9.0% |
| passing_tds (QB: low sample) | 10%-15% | 11 | 54.5% | 55.9% | -15.6% |
| passing_tds (QB: low sample) | 15%-20% | 1 | 0.0% | 48.2% | -100.0% |
| all two-sided | 0%-5% | 1491 | 50.4% | 50.0% | -5.4% |
| all two-sided | 5%-10% | 1195 | 52.1% | 50.1% | -2.6% |
| all two-sided | 10%-15% | 803 | 49.7% | 50.1% | -6.8% |
| all two-sided | 15%-20% | 550 | 46.5% | 49.9% | -12.7% |
| all two-sided | 20%-100% | 457 | 53.6% | 49.2% | +2.5% |

### Anytime TD (yes side only, approximate de-vig: implied probability / the book's median two-sided overround): model vs market on 'yes'

| d = model - market | n | scored | market said | model said | ROI betting yes when d > 0 |
|---|---:|---:|---:|---:|---:|
| -100% to -10% | 96 | 39.6% | 40.9% | 28.0% |  |
| -10% to -5% | 326 | 27.6% | 29.5% | 22.7% |  |
| -5% to +0% | 1041 | 15.2% | 16.9% | 14.7% |  |
| +0% to +5% | 686 | 14.0% | 16.4% | 18.4% | -17.9% |
| +5% to +10% | 133 | 19.5% | 17.8% | 24.6% | -7.8% |
| +10% to +100% | 26 | 15.4% | 15.9% | 28.1% | +7.5% |

## Coverage: unique player-markets compared per week

| week | receiving_yards | receptions | rushing_yards | rush_attempts | passing_yards | pass_attempts | completions | passing_tds | anytime_td | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 197 | 197 | 93 | 69 | 31 | 31 | 31 | 31 | 346 | 1026 |
| 2 | 187 | 187 | 94 | 61 | 32 | 32 | 32 | 32 | 347 | 1004 |
| 3 | 194 | 190 | 94 | 59 | 32 | 32 | 32 | 32 | 347 | 1012 |
| 4 | 202 | 202 | 97 | 63 | 32 | 32 | 32 | 32 | 358 | 1050 |
| 5 | 180 | 177 | 90 | 56 | 30 | 30 | 30 | 30 | 329 | 952 |
| 6 | 184 | 184 | 86 | 55 | 28 | 28 | 28 | 28 | 297 | 918 |
| 7 | 166 | 166 | 78 | 44 | 26 | 26 | 26 | 26 | 284 | 842 |

## Before vs after the availability fix (v1 = pbp-blind-2026-w01-13, v2 = ...-v2), same closing lines

Each version on its own matched set (v2 prices players v1 had no prediction for, and the other way round). Market log loss shown for each set.

| market | n v1 | LL model v1 | LL market (v1 set) | n v2 | LL model v2 | LL market (v2 set) | blend v2 | model - market v1 | v2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1247 | 0.7230 | 0.6933 | 1310 | 0.7213 | 0.6930 | 0.6991 | +0.0296 | +0.0283 |
| receptions | 1241 | 0.7333 | 0.6833 | 1303 | 0.7273 | 0.6844 | 0.6951 | +0.0500 | +0.0429 |
| rushing_yards | 590 | 0.7286 | 0.6918 | 632 | 0.7159 | 0.6917 | 0.6919 | +0.0368 | +0.0242 |
| rush_attempts | 395 | 0.7850 | 0.6957 | 407 | 0.7421 | 0.6944 | 0.7038 | +0.0893 | +0.0476 |
| passing_yards (QB: low sample) | 211 | 0.7016 | 0.6937 | 211 | 0.7036 | 0.6937 | 0.6949 | +0.0079 | +0.0099 |
| pass_attempts (QB: low sample) | 211 | 0.7133 | 0.6936 | 211 | 0.7142 | 0.6936 | 0.6980 | +0.0197 | +0.0206 |
| completions (QB: low sample) | 211 | 0.6915 | 0.6878 | 211 | 0.6993 | 0.6878 | 0.6865 | +0.0037 | +0.0115 |
| passing_tds (QB: low sample) | 211 | 0.6709 | 0.6622 | 211 | 0.6673 | 0.6622 | 0.6633 | +0.0087 | +0.0051 |
| anytime_td | 1873 | 0.4592 | 0.4474 | 2308 | 0.4115 | 0.4061 | 0.4065 | +0.0118 | +0.0054 |

Disagreement buckets, all two-sided markets, v1 vs v2:

| abs(d) | n v1 | model side won v1 | ROI v1 | n v2 | model side won v2 | market said v2 | ROI v2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0%-5% | 1241 | 50.5% | -5.6% | 1491 | 50.4% | 50.0% | -5.4% |
| 5%-10% | 1064 | 53.8% | +0.4% | 1195 | 52.1% | 50.1% | -2.6% |
| 10%-15% | 763 | 53.6% | +0.2% | 803 | 49.7% | 50.1% | -6.8% |
| 15%-20% | 581 | 43.4% | -18.3% | 550 | 46.5% | 49.9% | -12.7% |
| 20%-100% | 668 | 54.2% | +2.4% | 457 | 53.6% | 49.2% | +2.5% |

## Skipped player-markets (v2)

no_player_id: the line's player name did not match a player id; no_prediction: matched, but the locked v2 predictions have no row for him (not in the pregame player set, or in an overflow slot shared by several players, which is priced as a sum and cannot be used for one player); did_not_play: void at the book.

| reason | market | n | of them played |
|---|---|---:|---:|
| did_not_play | anytime_td | 42 | 0 |
| did_not_play | receiving_yards | 2 | 0 |
| did_not_play | receptions | 1 | 0 |
| no_player_id | anytime_td | 512 | 33 |
| no_player_id | completions | 1 | 0 |
| no_player_id | pass_attempts | 1 | 0 |
| no_player_id | passing_tds | 1 | 0 |
| no_player_id | passing_yards | 1 | 0 |
| no_player_id | receiving_yards | 18 | 2 |
| no_player_id | receptions | 18 | 2 |
| no_player_id | rushing_yards | 1 | 0 |
| no_prediction: QB not the starter (QB2+) | anytime_td | 4 | 4 |
| no_prediction: QB not the starter (QB2+) | completions | 1 | 1 |
| no_prediction: QB not the starter (QB2+) | pass_attempts | 1 | 1 |
| no_prediction: QB not the starter (QB2+) | passing_tds | 1 | 1 |
| no_prediction: QB not the starter (QB2+) | passing_yards | 1 | 1 |
| no_prediction: QB not the starter (QB2+) | rush_attempts | 1 | 1 |
| no_prediction: QB not the starter (QB2+) | rushing_yards | 2 | 2 |
| no_prediction: in an overflow slot (RB3+/WR4+/TE2+ shared) | anytime_td | 309 | 286 |
| no_prediction: in an overflow slot (RB3+/WR4+/TE2+ shared) | receiving_yards | 18 | 18 |
| no_prediction: in an overflow slot (RB3+/WR4+/TE2+ shared) | receptions | 19 | 19 |
| no_prediction: in an overflow slot (RB3+/WR4+/TE2+ shared) | rushing_yards | 2 | 2 |
| no_prediction: not in pregame player set | anytime_td | 237 | 49 |
| no_prediction: not in pregame player set | receiving_yards | 6 | 1 |
| no_prediction: not in pregame player set | receptions | 6 | 1 |
| no_prediction: not in pregame player set | rushing_yards | 10 | 3 |

Most frequent unmatched names: No Scorer (62), Elijah Dotson (14), Joshua Palmer (11), Drew Ogletree (9), Arizona Cardinals D/ST (7), Arizona Cardinals Defense (7), Atlanta Falcons D/ST (7), Pittsburgh Steelers D/ST (7), Pittsburgh Steelers Defense (7), Atlanta Falcons Defense (7), Baltimore Ravens D/ST (7), Indianapolis Colts D/ST (7)

## The 15-20% disagreement bucket (v2), broken down

Is the low hit rate concentrated somewhere? Model side won, by market / side / week / slot.

| split | value | n | model side won |
|---|---|---:|---:|
| market | completions | 26 | 42.3% |
| market | pass_attempts | 27 | 44.4% |
| market | passing_tds | 1 | 0.0% |
| market | passing_yards | 13 | 30.8% |
| market | receiving_yards | 155 | 53.5% |
| market | receptions | 164 | 43.3% |
| market | rush_attempts | 71 | 39.4% |
| market | rushing_yards | 93 | 50.5% |
| side | model over | 206 | 42.7% |
| side | model under | 344 | 48.8% |
| week | 1 | 97 | 44.3% |
| week | 2 | 68 | 51.5% |
| week | 3 | 67 | 28.4% |
| week | 4 | 92 | 53.3% |
| week | 5 | 79 | 48.1% |
| week | 6 | 83 | 45.8% |
| week | 7 | 64 | 53.1% |
| slot | FB | 4 | 50.0% |
| slot | QB1 | 130 | 44.6% |
| slot | RB1 | 109 | 43.1% |
| slot | RB2 | 45 | 51.1% |
| slot | RB3 | 5 | 40.0% |
| slot | TE1 | 46 | 47.8% |
| slot | TE2 | 23 | 56.5% |
| slot | TE3 | 1 | 100.0% |
| slot | WR1 | 54 | 46.3% |
| slot | WR2 | 58 | 48.3% |
| slot | WR3 | 43 | 39.5% |
| slot | WR4 | 30 | 60.0% |
| slot | WR5 | 2 | 0.0% |

All: n 550, won 46.5% (binomial SE about 2.1% around 50%). Neighbouring buckets 10-15% and 20%+ are in the table above.

## Receiving markets by side (v2): when the model favours over vs under

| market | model side | abs(d) | n | model side won | market said | ROI |
|---|---|---|---:|---:|---:|---:|
| receiving_yards | over | 0%-5% | 242 | 44.6% | 50.0% | -16.3% |
| receiving_yards | over | 5%-10% | 173 | 46.2% | 49.9% | -13.3% |
| receiving_yards | over | 10%-15% | 108 | 44.4% | 50.1% | -16.7% |
| receiving_yards | over | 15%-20% | 52 | 53.8% | 50.1% | +0.7% |
| receiving_yards | over | 20%-100% | 30 | 50.0% | 49.8% | -6.6% |
| receiving_yards | under | 0%-5% | 225 | 51.6% | 49.9% | -3.0% |
| receiving_yards | under | 5%-10% | 184 | 53.8% | 50.0% | +1.0% |
| receiving_yards | under | 10%-15% | 115 | 42.6% | 49.9% | -20.0% |
| receiving_yards | under | 15%-20% | 103 | 53.4% | 50.0% | +0.3% |
| receiving_yards | under | 20%-100% | 78 | 56.4% | 49.8% | +6.6% |
| receptions | over | 0%-5% | 210 | 44.8% | 49.3% | -13.9% |
| receptions | over | 5%-10% | 159 | 49.7% | 49.1% | -4.7% |
| receptions | over | 10%-15% | 108 | 52.8% | 48.1% | +3.1% |
| receptions | over | 15%-20% | 64 | 35.9% | 48.5% | -31.2% |
| receptions | over | 20%-100% | 39 | 41.0% | 42.9% | -9.8% |
| receptions | under | 0%-5% | 208 | 54.8% | 50.7% | +0.9% |
| receptions | under | 5%-10% | 166 | 53.0% | 51.0% | -3.1% |
| receptions | under | 10%-15% | 131 | 50.4% | 50.7% | -6.1% |
| receptions | under | 15%-20% | 100 | 48.0% | 50.7% | -11.7% |
| receptions | under | 20%-100% | 118 | 49.2% | 50.2% | -6.8% |

## Timing rule and earlier lines (CLV)

When each availability source is public (relative to kickoff): reserve lists (IR / PUP / NFI / suspension) from the transaction, normally days before and at the latest the day before (roster moves by 4 pm ET the day before the game; the weekly roster file records the status for that week); Out / Doubtful from the final injury report (Friday for Sunday games, the day before for Thursday / Monday / Saturday games); game-day inactives about 90 minutes before kickoff. The v2 predictions use all three, so they may only be compared with lines taken after the inactive announcement (>= kickoff - 90 min). Rows kept: 104889; rows dropped as earlier: 0; snapshot range 4.4 to 9.4 min before kickoff.

Earliest-line / CLV: weeks 1-7 have only these closing snapshots (plus early live lines for one game), so closing-line value cannot be measured here. Any test against earlier lines (Tuesday / 60-90 min pulls, weeks 8+) must use predictions built only from what was public at that line's time: the Tuesday table (stage3/tuesday.py, no injury report) for Tuesday lines; reserve lists + the final report but no inactives for lines before kickoff - 90 min.
