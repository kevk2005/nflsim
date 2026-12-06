# Blind props test, weeks 1-7: model vs closing prop lines (report only; locked predictions, anchored)

Lines: the backfill's closing snapshots (4-9 min before kickoff, 10 books). Per player x market: the most common line across books; market probability = median over books of the no-vig over probability at that line. Model probability = P(over) from the locked distribution, pushes excluded (P(over) / (P(over) + P(under))). Players who played only (books void inactive players). Blend = 50/50 average of model and market probabilities (fixed, not fit). Hypothetical flat-bet ROI: 1 unit on the side the model favours, paid at the median over books of each book's closing payout (decimal odds - 1) for that side; results only, not a recommendation.

Matched 6190 player-markets; skipped: {'no_player_id': 553, 'no_prediction': 1218, 'did_not_play': 59}.

## weeks 1-7: accuracy by market

| market | n | log loss model | market | blend | Brier model | market | blend | over rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1247 | 0.7230 | 0.6933 | 0.6976 | 0.2630 | 0.2501 | 0.2521 | 0.470 |
| receptions | 1241 | 0.7333 | 0.6833 | 0.6933 | 0.2658 | 0.2451 | 0.2498 | 0.471 |
| rushing_yards | 590 | 0.7286 | 0.6918 | 0.6956 | 0.2652 | 0.2494 | 0.2512 | 0.442 |
| rush_attempts | 395 | 0.7850 | 0.6957 | 0.7165 | 0.2890 | 0.2513 | 0.2613 | 0.471 |
| passing_yards (QB: low sample) | 211 | 0.7016 | 0.6937 | 0.6940 | 0.2541 | 0.2503 | 0.2504 | 0.564 |
| pass_attempts (QB: low sample) | 211 | 0.7133 | 0.6936 | 0.6975 | 0.2591 | 0.2502 | 0.2521 | 0.479 |
| completions (QB: low sample) | 211 | 0.6915 | 0.6878 | 0.6833 | 0.2490 | 0.2473 | 0.2451 | 0.540 |
| passing_tds (QB: low sample) | 211 | 0.6709 | 0.6622 | 0.6652 | 0.2392 | 0.2348 | 0.2363 | 0.498 |
| anytime_td (approx. de-vig, yes side only) | 1873 | 0.4592 | 0.4474 | 0.4501 | 0.1472 | 0.1437 | 0.1445 | 0.207 |

## Disagreements: when the model differs from the market by X points, how often is the model's side right?

d = model P(over) - market P(over). The model's side = over if d > 0, else under. 'Market says' = the market's probability for that same side. Two-sided markets only (anytime TD separately below).

| market | abs(d) | n | model's side won | market said | hypothetical ROI |
|---|---|---:|---:|---:|---:|
| receiving_yards | 0%-5% | 372 | 48.1% | 49.9% | -9.5% |
| receiving_yards | 5%-10% | 336 | 52.7% | 49.9% | -1.0% |
| receiving_yards | 10%-15% | 217 | 56.2% | 50.0% | +5.5% |
| receiving_yards | 15%-20% | 156 | 38.5% | 49.9% | -27.8% |
| receiving_yards | 20%-100% | 166 | 59.6% | 49.9% | +12.3% |
| receptions | 0%-5% | 312 | 50.6% | 50.3% | -6.0% |
| receptions | 5%-10% | 280 | 56.1% | 50.1% | +5.0% |
| receptions | 10%-15% | 226 | 53.1% | 50.3% | -0.6% |
| receptions | 15%-20% | 183 | 48.1% | 49.2% | -9.7% |
| receptions | 20%-100% | 240 | 49.2% | 49.8% | -6.5% |
| rushing_yards | 0%-5% | 129 | 54.3% | 50.1% | +1.5% |
| rushing_yards | 5%-10% | 128 | 53.9% | 50.1% | +1.0% |
| rushing_yards | 10%-15% | 111 | 55.9% | 50.0% | +4.8% |
| rushing_yards | 15%-20% | 100 | 43.0% | 49.6% | -18.0% |
| rushing_yards | 20%-100% | 122 | 57.4% | 49.5% | +8.3% |
| rush_attempts | 0%-5% | 58 | 53.4% | 50.5% | +2.0% |
| rush_attempts | 5%-10% | 68 | 44.1% | 50.2% | -17.9% |
| rush_attempts | 10%-15% | 72 | 48.6% | 50.2% | -9.6% |
| rush_attempts | 15%-20% | 77 | 37.7% | 49.9% | -28.8% |
| rush_attempts | 20%-100% | 120 | 53.3% | 50.0% | +0.3% |
| passing_yards (QB: low sample) | 0%-5% | 90 | 53.3% | 50.0% | +0.1% |
| passing_yards (QB: low sample) | 5%-10% | 66 | 48.5% | 50.0% | -9.1% |
| passing_yards (QB: low sample) | 10%-15% | 43 | 55.8% | 50.0% | +4.7% |
| passing_yards (QB: low sample) | 15%-20% | 11 | 45.5% | 50.0% | -14.9% |
| passing_yards (QB: low sample) | 20%-100% | 1 | 100.0% | 49.0% | +91.5% |
| pass_attempts (QB: low sample) | 0%-5% | 75 | 53.3% | 49.8% | +0.7% |
| pass_attempts (QB: low sample) | 5%-10% | 65 | 60.0% | 50.0% | +12.3% |
| pass_attempts (QB: low sample) | 10%-15% | 38 | 47.4% | 50.4% | -11.7% |
| pass_attempts (QB: low sample) | 15%-20% | 24 | 50.0% | 50.0% | -5.6% |
| pass_attempts (QB: low sample) | 20%-100% | 9 | 33.3% | 49.6% | -36.6% |
| completions (QB: low sample) | 0%-5% | 59 | 42.4% | 50.0% | -21.2% |
| completions (QB: low sample) | 5%-10% | 66 | 62.1% | 50.2% | +15.6% |
| completions (QB: low sample) | 10%-15% | 47 | 48.9% | 49.8% | -8.1% |
| completions (QB: low sample) | 15%-20% | 29 | 51.7% | 50.1% | -2.7% |
| completions (QB: low sample) | 20%-100% | 10 | 70.0% | 49.1% | +31.9% |
| passing_tds (QB: low sample) | 0%-5% | 146 | 52.1% | 50.6% | -4.3% |
| passing_tds (QB: low sample) | 5%-10% | 55 | 49.1% | 53.3% | -13.9% |
| passing_tds (QB: low sample) | 10%-15% | 9 | 55.6% | 56.0% | -15.3% |
| passing_tds (QB: low sample) | 15%-20% | 1 | 0.0% | 48.2% | -100.0% |
| all two-sided | 0%-5% | 1241 | 50.5% | 50.1% | -5.6% |
| all two-sided | 5%-10% | 1064 | 53.8% | 50.2% | +0.4% |
| all two-sided | 10%-15% | 763 | 53.6% | 50.2% | +0.2% |
| all two-sided | 15%-20% | 581 | 43.4% | 49.7% | -18.3% |
| all two-sided | 20%-100% | 668 | 54.2% | 49.8% | +2.4% |

### Anytime TD (yes side only, approximate de-vig: implied probability / the book's median two-sided overround): model vs market on 'yes'

| d = model - market | n | scored | market said | model said | ROI betting yes when d > 0 |
|---|---:|---:|---:|---:|---:|
| -100% to -10% | 189 | 38.6% | 40.5% | 27.2% |  |
| -10% to -5% | 405 | 31.4% | 29.6% | 22.5% |  |
| -5% to +0% | 776 | 15.2% | 17.9% | 15.5% |  |
| +0% to +5% | 419 | 13.8% | 16.3% | 18.2% | -22.3% |
| +5% to +10% | 77 | 13.0% | 15.5% | 22.1% | -32.4% |
| +10% to +100% | 7 | 14.3% | 19.9% | 32.5% | -57.9% |

## Coverage: unique player-markets compared per week

| week | receiving_yards | receptions | rushing_yards | rush_attempts | passing_yards | pass_attempts | completions | passing_tds | anytime_td | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 189 | 188 | 92 | 69 | 31 | 31 | 31 | 31 | 293 | 955 |
| 2 | 182 | 182 | 91 | 61 | 32 | 32 | 32 | 32 | 288 | 932 |
| 3 | 187 | 183 | 90 | 57 | 32 | 32 | 32 | 32 | 285 | 930 |
| 4 | 189 | 190 | 87 | 59 | 32 | 32 | 32 | 32 | 283 | 936 |
| 5 | 173 | 171 | 82 | 53 | 30 | 30 | 30 | 30 | 257 | 856 |
| 6 | 170 | 170 | 78 | 54 | 28 | 28 | 28 | 28 | 239 | 823 |
| 7 | 157 | 157 | 70 | 42 | 26 | 26 | 26 | 26 | 228 | 758 |
