# Game-level spread diagnosis (2026-12-05)

All control + QB-change games 2019-24 (989), common seeds. A = final mode (500 sims); B / C = screen (200 sims). Relative difference to real in brackets; tolerances as in Stage 2 (margin / total SD 6%, blowout 15%, one-score 8%, OT 35%). Runtime: Part A 310 s (final, 4 workers); B0-B1 about 4.5 min before the first stop; B2-C 1393 s (4 workers, below-normal priority, 22:24-22:48 UTC); about 33 min of compute in total, plus about 2 min redone after the stops.

| step | model | points / team | margin SD | within-game margin SD | total SD | blowout | one-score | OT |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| real | | 22.31 | 14.26 | | 13.57 | 16.2% | 52.5% | 5.4% |
| A | Stage 2 engine + QB term, its own final anchors (v1) | 22.24 (-0.07) | 14.97 (+5.0%) | 13.48 | 13.22 (-2.6%) | 17.8% (+9.8%) | 46.7% (-10.9%) | 4.1% (-24.3%) |
| A | plain (v2 model), anchors re-solved under engine3 (plain) | 22.23 (-0.07) | 15.07 (+5.7%) | 13.60 | 13.27 (-2.2%) | 18.0% (+11.1%) | 46.5% (-11.4%) | 4.0% (-24.7%) |
| B0 | Stage 2 engine, no QB term (lad0) | 22.27 (-0.04) | 14.95 (+4.9%) | 13.47 | 13.24 (-2.5%) | 17.6% (+8.9%) | 46.8% (-10.7%) | 4.2% (-22.5%) |
| B1 | + QB term (v1) | 22.24 (-0.06) | 14.96 (+4.9%) | 13.49 | 13.23 (-2.6%) | 17.8% (+9.8%) | 46.8% (-10.7%) | 4.2% (-22.3%) |
| B2 | + usage shares (plain0) | 21.88 (-0.42) | 14.86 (+4.2%) | 13.38 | 13.14 (-3.2%) | 17.3% (+7.2%) | 47.0% (-10.3%) | 4.1% (-24.4%) |
| B3 | + share calibration, YAC shift, goal-line usage (lad3) | 22.68 (+0.38) | 14.99 (+5.1%) | 13.49 | 13.38 (-1.4%) | 17.8% (+10.3%) | 47.0% (-10.4%) | 4.1% (-23.9%) |
| B4 | + scramble model (lad4) | 22.71 (+0.41) | 15.05 (+5.6%) | 13.53 | 13.40 (-1.3%) | 18.0% (+11.4%) | 46.8% (-10.8%) | 4.0% (-25.0%) |
| B5 | + run-yards shrink (= plain) (plain) | 22.73 (+0.43) | 14.72 (+3.3%) | 13.56 | 13.27 (-2.2%) | 17.1% (+5.5%) | 47.8% (-9.0%) | 4.1% (-23.6%) |
| C | plain, anchors re-solved under engine3 (plain_rs) | 22.27 (-0.04) | 15.09 (+5.8%) | 13.57 | 13.24 (-2.5%) | 18.0% (+11.3%) | 46.4% (-11.7%) | 4.1% (-23.6%) |

Scoring mix per team-game (sim vs real):

| step | model | rushing TDs | passing TDs | field goals |
|---|---|---:|---:|---:|
| real | | 0.895 | 1.462 | 1.627 |
| A | v1 | 0.975 (+8.9%) | 1.342 (-8.2%) | 1.740 (+6.9%) |
| A | plain | n/a | n/a | n/a |
| B0 | lad0 | 0.962 (+7.4%) | 1.356 (-7.2%) | 1.745 (+7.2%) |
| B1 | v1 | 0.976 (+9.0%) | 1.342 (-8.2%) | 1.741 (+7.0%) |
| B2 | plain0 | 0.943 (+5.3%) | 1.318 (-9.8%) | 1.755 (+7.8%) |
| B3 | lad3 | 0.980 (+9.4%) | 1.404 (-4.0%) | 1.740 (+6.9%) |
| B4 | lad4 | 0.966 (+7.9%) | 1.419 (-2.9%) | 1.741 (+7.0%) |
| B5 | plain | 0.960 (+7.2%) | 1.423 (-2.6%) | 1.753 (+7.7%) |
| C | plain_rs | 0.937 (+4.6%) | 1.377 (-5.8%) | 1.753 (+7.7%) |

Within-game noise (sim: mean over games of the sim's own spread; real: residual against the closing line, which also holds the market's error, so real is an upper bound for a sim that matches the line):

| step | model | 2019-22 margin SD | 2019-22 total SD | 2019-22 cov(home, away) | 2023-24 margin SD | 2023-24 total SD | 2023-24 cov(home, away) |
|---|---|---:|---:|---:|---:|---:|---:|
| real | | 12.44 | 13.17 | +4.7 | 12.99 | 12.82 | -1.1 |
| A | v1 | 13.54 | 12.56 | -6.4 | 13.36 | 12.26 | -7.1 |
| A | plain | 13.59 | 12.60 | -6.5 | 13.63 | 12.30 | -8.6 |
| B0 | lad0 | 13.50 | 12.60 | -5.9 | 13.40 | 12.30 | -7.1 |
| B1 | v1 | 13.53 | 12.59 | -6.2 | 13.40 | 12.23 | -7.5 |
| B2 | plain0 | 13.40 | 12.43 | -6.3 | 13.33 | 12.15 | -7.5 |
| B3 | lad3 | 13.53 | 12.63 | -5.9 | 13.40 | 12.43 | -6.3 |
| B4 | lad4 | 13.58 | 12.66 | -6.0 | 13.45 | 12.38 | -6.9 |
| B5 | plain | 13.59 | 12.68 | -5.9 | 13.52 | 12.39 | -7.3 |
| C | plain_rs | 13.57 | 12.58 | -6.5 | 13.56 | 12.29 | -8.2 |

By period (relative to real; real values in the header row):

| step | model | 2019-22 points | 2019-22 margin SD | 2019-22 blowout | 2019-22 one-score | 2023-24 points | 2023-24 margin SD | 2023-24 blowout | 2023-24 one-score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| real | | 22.51 | 14.15 | 15.7% | 52.1% | 21.91 | 14.43 | 17.1% | 53.3% |
| A | v1 | +0.15 | +7.3% | +17.1% | -11.3% | -0.50 | +0.6% | -3.5% | -10.2% |
| A | plain | +0.14 | +7.5% | +17.0% | -11.2% | -0.49 | +2.4% | +0.4% | -11.8% |
| B0 | lad0 | +0.17 | +6.9% | +15.0% | -10.7% | -0.45 | +1.3% | -2.2% | -10.8% |
| B1 | v1 | +0.15 | +7.1% | +16.8% | -10.8% | -0.47 | +0.9% | -2.9% | -10.7% |
| B2 | plain0 | -0.26 | +6.2% | +13.5% | -10.3% | -0.75 | +0.6% | -4.1% | -10.5% |
| B3 | lad3 | +0.56 | +7.2% | +17.1% | -10.4% | +0.02 | +1.3% | -2.1% | -10.5% |
| B4 | lad4 | +0.60 | +7.8% | +18.3% | -10.9% | +0.02 | +1.5% | -1.1% | -10.5% |
| B5 | plain | +0.53 | +5.0% | +11.0% | -9.0% | +0.22 | +0.1% | -4.4% | -8.9% |
| C | plain_rs | +0.16 | +7.8% | +17.6% | -11.4% | -0.41 | +2.3% | -0.0% | -12.1% |
