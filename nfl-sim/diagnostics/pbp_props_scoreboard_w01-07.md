# Props scoreboard, 2026 weeks 1-7 vs closing lines (report only; results only, no recommendation)

A version = a locked predictions directory (blind / backtest lock: predictions_anchored.parquet + lock.json). Reference rows: v1, v2.1, v2.2 (refit), all on the same corrected 2026 player set and walk-forward ratings (diagnostics/stage3/backtest_*/predictions). Note: the "v1" backtest is the v1 engine plus v2's Stage 3 QB term (diagnostics/pbp_qb_yards_ladder.md); forward v1's own QB handling differs on QB-change games.

## Log loss vs the market (lower is better; > 0 = the market is better); SE of the per-row difference

| market | n v1 | model - market v1 | blend - market v1 | n v2.1 | model - market v2.1 | blend - market v2.1 | n v2.2 | model - market v2.2 | blend - market v2.2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| receiving_yards | 1315 | +0.0886 (0.0130) | +0.0169 (0.0055) | 1315 | +0.0289 (0.0070) | +0.0064 (0.0033) | 1315 | +0.0291 (0.0070) | +0.0066 (0.0033) |
| receptions | 1308 | +0.1510 (0.0177) | +0.0274 (0.0065) | 1308 | +0.0434 (0.0081) | +0.0111 (0.0037) | 1308 | +0.0422 (0.0081) | +0.0105 (0.0037) |
| rushing_yards | 632 | +0.1284 (0.0256) | +0.0144 (0.0102) | 632 | +0.0300 (0.0125) | +0.0028 (0.0057) | 632 | +0.0229 (0.0124) | -0.0005 (0.0057) |
| rush_attempts | 407 | +0.2956 (0.0482) | +0.0424 (0.0155) | 407 | +0.0458 (0.0174) | +0.0080 (0.0077) | 407 | +0.0456 (0.0172) | +0.0080 (0.0077) |
| passing_yards (QB: low sample) | 211 | +0.0155 (0.0134) | +0.0030 (0.0065) | 211 | +0.0039 (0.0117) | -0.0016 (0.0058) | 211 | +0.0075 (0.0119) | +0.0001 (0.0058) |
| pass_attempts (QB: low sample) | 211 | +0.0373 (0.0188) | +0.0093 (0.0088) | 211 | +0.0234 (0.0154) | +0.0054 (0.0073) | 211 | +0.0202 (0.0153) | +0.0040 (0.0073) |
| completions (QB: low sample) | 211 | +0.0318 (0.0185) | +0.0069 (0.0088) | 211 | +0.0138 (0.0163) | +0.0000 (0.0078) | 211 | +0.0139 (0.0166) | -0.0003 (0.0080) |
| passing_tds (QB: low sample) | 211 | +0.0056 (0.0084) | +0.0010 (0.0041) | 211 | +0.0056 (0.0075) | +0.0013 (0.0037) | 211 | +0.0043 (0.0071) | +0.0008 (0.0035) |
| anytime_td | 2321 | +0.0201 (0.0041) | +0.0052 (0.0019) | 2321 | +0.0066 (0.0029) | +0.0009 (0.0013) | 2321 | +0.0048 (0.0029) | +0.0001 (0.0013) |

## Side picking vs the base rate

Won = share of the model's picks that won; base = same mix of sides at random; skill = won - base (SE); market = the market's implied probability for the picked sides.

| market | over rate | v1: over picks / n | won | base | skill (SE) | market | v2.1: over picks / n | won | base | skill (SE) | market | v2.2: over picks / n | won | base | skill (SE) | market |
|---|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| receiving_yards | 47.5% | 540 / 1315 | 51.6% | 50.4% | +1.1% (1.4%) | 49.9% | 616 / 1315 | 49.9% | 50.2% | -0.3% (1.4%) | 50.0% | 603 / 1315 | 48.7% | 50.2% | -1.5% (1.4%) | 50.0% |
| receptions | 47.4% | 527 / 1308 | 51.3% | 50.5% | +0.8% (1.4%) | 50.4% | 576 / 1308 | 48.8% | 50.3% | -1.5% (1.4%) | 49.8% | 591 / 1308 | 49.6% | 50.3% | -0.6% (1.4%) | 49.6% |
| rushing_yards | 43.8% | 269 / 632 | 52.2% | 50.9% | +1.3% (2.0%) | 49.9% | 227 / 632 | 53.5% | 51.7% | +1.7% (2.0%) | 49.9% | 223 / 632 | 54.4% | 51.8% | +2.6% (2.0%) | 49.9% |
| rush_attempts | 46.4% | 76 / 407 | 51.6% | 52.2% | -0.6% (2.5%) | 50.2% | 120 / 407 | 51.6% | 51.5% | +0.1% (2.5%) | 49.9% | 117 / 407 | 51.8% | 51.5% | +0.3% (2.5%) | 49.9% |
