# Play-by-play engine, Stage 2 checks (team strength)

Config fit 2026-12-03 on seasons [2023, 2024, 2025]; ratings and tendencies walk-forward (data before 2026-12-03). Check sims: 20,400 (2023-25) + 11,275 (2025+); 32 s for the 2023-25 batch (15.6 s per 10,000).


## Spread of outcomes (real matchups, walk-forward ratings)

Each real regular-season game simulated 25 times with both teams' pregame ratings and tendencies. 2023-25: 816 games; 2025+: 451 games (tolerances 1.5x wider).

| Check | 2023-25 real | sim | diff | 2025+ real | sim | diff | Tolerance | OK |
|---|---:|---:|---:|---:|---:|---:|---:|:--:|
| Points per team | 22.6 | 23.1 | +2.3% | 23.0 | 23.2 | +0.5% | ±4% / ±6% | yes |
| SD of margin | 14.3 | 14.4 | +0.6% | 13.9 | 14.3 | +2.9% | ±6% / ±9% | yes |
| SD of total | 13.6 | 13.1 | -3.2% | 14.0 | 13.3 | -5.2% | ±6% / ±9% | yes |
| Average winning margin | 11.2 | 11.5 | +2.9% | 11.0 | 11.5 | +3.8% | ±6% / ±9% | yes |
| Blowouts (final margin 21+) | 17.6% | 16.1% | -8.6% | 18.0% | 16.3% | -9.0% | ±15% / ±22% | yes |
| One-score games (8 or less) | 54.4% | 47.5% | -12.7% | 53.7% | 48.1% | -10.3% | ±8% / ±12% | **no** |
| Two-score games (9-16) | 17.6% | 24.9% | +41.2% | 17.5% | 24.2% | +38.3% | ±12% / ±18% | **no** |
| Overtime rate | 5.3% | 4.2% | -20.7% | 6.0% | 4.5% | -25.6% | ±35% / ±52% | yes |
| Tie rate | 0.12% | 0.43% | +252.0% | 0.44% | 0.35% | -20.0% | info | n/a |
| SD of team pass attempts | 7.8 | 6.8 | -12.8% | 8.0 | 6.7 | -16.0% | ±8% / ±12% | **no** |

## Current-rule and volume checks vs 2025+ (2025 and 2026 to date)

Points, drives and drive start depend on the 2025 kickoff rules; volume drives props. Tolerances are the Stage 1 ones x1.5 for the smaller sample.

| Check | Real (2025+) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Points per team | 23 | 23.2 | +0.5% | ±6% | yes |
| Drives per team | 10.7 | 11 | +2.5% | ±4% | yes |
| Average drive start (own yard line) | 30.7 | 30.9 | +0.7% | ±6% | yes |
| Kickoff touchback rate | 19.2% | 18.0% | -6.1% | ±15% | yes |
| Kickoff-return TDs per game | 0.0222 | 0.019 | -14.4% | ±75% | yes |
| Offensive plays per team | 61.6 | 62.2 | +1.0% | ±4% | yes |
| Dropbacks per team | 36.5 | 37.3 | +2.3% | ±6% | yes |
| Pass attempts per team | 32.3 | 33 | +2.1% | ±6% | yes |
| Rush attempts per team | 26.1 | 25.9 | -0.7% | ±6% | yes |
| First downs per team | 19.4 | 19.8 | +1.9% | ±6% | yes |

## How much team strength the engine carries (2023-25)

Each team-game stat regressed on the team's pregame pass matchup (its offense + the opposing defense, EPA per dropback), run matchup and home. Real games vs the same games simulated (sim = mean of its sims). Equal coefficients mean the engine turns ratings into results the way real games do.

| Team-game stat | Pass matchup: real | sim | Run matchup: real | sim | Home: real | sim |
|---|---:|---:|---:|---:|---:|---:|
| Points | 32.3 | 29.4 | 36.9 | 23.8 | 2.2 | 1.69 |
| Yards per pass attempt | 6.17 | 4.93 | 4.39 | 3.24 | 0.295 | 0.22 |
| Completion % | 0.273 | 0.232 | 0.0223 | 0.0148 | 0.0173 | 0.0154 |
| Sack rate | -0.0991 | -0.101 | -0.103 | -0.0625 | -0.00365 | -0.00224 |
| INT rate | -0.0173 | -0.0226 | -0.0419 | -0.000746 | -0.00108 | -0.00167 |
| Yards per carry | 1.49 | 1.39 | 5.73 | 5.51 | 0.0708 | 0.0312 |
| Dropbacks | 4.15 | 9.37 | -38.5 | -36.1 | 0.412 | 0.0336 |

## Pace in the Q4 last 2:00 (2023-25)

Seconds of game clock to the same offense's next snap.

| Offense | Real: within 8 s | Sim | Real mean gap | Sim | Real snaps |
|---|---:|---:|---:|---:|---:|
| up 1-8 | 82% | 65% | 11.6 s | 14.6 s | 284 |
| up 9-16 | 54% | 54% | 22.2 s | 19.7 s | 72 |
| down 1-8 | 62% | 61% | 11.8 s | 11.0 s | 1677 |
| tied | 69% | 63% | 11.9 s | 12.2 s | 285 |

## Stage 1 checks on the real 2023-25 matchups (vs 2023-25)


### Scoring

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Points per team | 22.6 | 23.1 | +2.3% | ±4% | yes |
| SD of game total* | 13.6 | 13.1 | -3.2% | info | n/a |
| SD of margin* | 14.3 | 14.4 | +0.6% | info | n/a |
| Overtime rate | 5.3% | 4.2% | -20.7% | ±35% | yes |
| Tie rate | 0.1% | 0.4% | +252.0% | info | n/a |

*Why these tolerances:* Points feed totals and spreads directly, and the real 3-season mean is known to about 1%, so 4%. Overtime happens in ~40 of 816 real games (standard error ~15%), so 35%. SDs and ties are info only: both Stage 1 teams are identical, so they can't match real games that include strength gaps.

### Volume and pace

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Offensive plays per team | 62.2 | 62.3 | +0.3% | ±3% | yes |
| Dropbacks per team | 37.1 | 37.4 | +0.9% | ±4% | yes |
| Pass attempts per team | 32.8 | 33.1 | +0.8% | ±4% | yes |
| Rush attempts per team | 26.1 | 25.9 | -0.7% | ±4% | yes |
| Dropback share of plays | 60.6% | 61.0% | +0.7% | ±3% | yes |
| Drives per team | 10.8 | 11 | +1.8% | ±3% | yes |
| First downs per team | 19.4 | 19.8 | +1.7% | ±4% | yes |

*Why these tolerances:* Averages over ~100k real plays (standard error under 1%) that drive volume props, so 3-4%.

### Passing

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Completion % | 64.7% | 65.7% | +1.6% | ±2% | yes |
| Yards per attempt | 7.06 | 7.2 | +2.0% | ±3% | yes |
| Average depth of target | 7.79 | 7.83 | +0.6% | ±5% | yes |
| Passing yards per team | 232 | 238 | +2.9% | ±4% | yes |
| Sack rate (per dropback) | 6.6% | 6.6% | -0.5% | ±6% | yes |
| Scramble rate (per dropback) | 5.3% | 5.4% | +2.0% | ±8% | yes |
| INT rate (per attempt) | 2.2% | 2.3% | +3.8% | ±8% | yes |
| Completions of 20+ (per attempt) | 8.9% | 9.4% | +5.3% | ±6% | yes |
| Completions of 40+ (per attempt) | 1.4% | 1.4% | +0.9% | ±12% | yes |
| Pressure rate | 30.0% | 31.1% | +3.6% | ±5% | yes |
| Blitz rate (FTN, 1+ blitzer) | 28.4% | 29.5% | +3.7% | ±5% | yes |
| Screen share of dropbacks | 8.9% | 9.5% | +6.0% | ±10% | yes |
| Play-action share (not screen/RPO) | 19.0% | 19.2% | +1.0% | ±8% | yes |

*Why these tolerances:* Completion %, yards per attempt and passing yards: huge samples and core props, 2-4%. Sacks, pressure, blitz: 5-6%. INTs (~1,200 real) and scrambles: 8%. 20+ completions 6%; 40+ (~750 real) 12%. Screens and play action are charted by FTN with their own definitions, so 8-10%.

### Rushing

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Yards per carry | 4.49 | 4.52 | +0.8% | ±3% | yes |
| Rushing yards per team | 117 | 117 | +0.1% | ±4% | yes |
| Runs of 10+ | 11.5% | 11.6% | +1.3% | ±6% | yes |
| Runs of 20+ | 2.4% | 2.5% | +2.0% | ±12% | yes |

*Why these tolerances:* Per-carry averages over ~40k carries: 3-4%. 10+ runs 6%; 20+ runs (~1,000 real) 12%.

### Turnovers

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| INTs per team | 0.733 | 0.768 | +4.7% | ±8% | yes |
| Fumbles per play | 0.0154 | 0.0154 | +0.1% | ±10% | yes |
| Fumbles lost per team | 0.444 | 0.436 | -1.9% | ±10% | yes |

*Why these tolerances:* ~1,200 INTs and ~700 lost fumbles in the real data (standard error 3-4%), so 8-10%.

### Downs and decisions

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| 3rd-down conversion | 39.6% | 39.7% | +0.3% | ±4% | yes |
| 4th-down go rate | 21.1% | 21.6% | +2.3% | ±8% | yes |
| 4th-down decisions per team | 7.45 | 7.1 | -4.7% | ±6% | yes |
| Punts per team | 3.82 | 3.74 | -2.1% | ±6% | yes |
| FG attempts per team | 2 | 2.04 | +2.1% | ±6% | yes |
| FG % | 85.2% | 85.8% | +0.7% | ±2% | yes |
| XP % | 95.5% | 95.6% | +0.1% | ±2% | yes |
| Two-point tries per game | 0.478 | 0.429 | -10.2% | ±15% | yes |
| Two-point success | 47.2% | 46.8% | -0.9% | ±10% | yes |

*Why these tolerances:* 3rd-down conversion (~20k attempts) drives drive length, so 4%. FG% and XP% 2% (big samples, every kicker average here). 4th-down go rate 8%, decisions and punts 6%. Two-point tries (~390 real) 10-15%.

### Drive outcomes (share of drives)

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| TD | 22.0% | 22.1% | +0.4% | ±5% | yes |
| FG | 15.7% | 15.9% | +1.0% | ±7% | yes |
| Punt | 35.1% | 34.0% | -3.2% | ±5% | yes |
| Turnover | 10.0% | 10.1% | +1.1% | ±10% | yes |
| Downs | 5.8% | 6.3% | +8.2% | ±15% | yes |
| End of half | 7.4% | 8.0% | +8.2% | ±20% | yes |
| Missed FG | 2.7% | 2.6% | -2.5% | ±20% | yes |
| Safety | 0.2% | 0.3% | +19.8% | ±50% | yes |
| Opp TD | 1.1% | 0.8% | -25.4% | ±40% | yes |
| Average drive start (own yard line) | 29.9 | 30.9 | +3.5% | ±4% | yes |

*Why these tolerances:* Tolerance widens as the outcome gets rarer: TD and punt 5%, FG 7%, turnover 10%, downs 15%, end of half and missed FG 20%, opponent TD 40%, safety 50% (~45 real safeties).

### Penalties

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Accepted scrimmage penalties per team | 5.25 | 5.06 | -3.7% | ±10% | yes |
| Penalty yards per team | 43 | 39.2 | -8.9% | ±12% | yes |
| Pre-snap penalties per team | 2.18 | 2.18 | -0.0% | ±10% | yes |
| DPI per team | 0.524 | 0.483 | -7.9% | ±15% | yes |
| DPI yards per team | 8.03 | 6.66 | -17.0% | ±20% | yes |

*Why these tolerances:* Penalty counts depend on how nflverse records declined, offsetting and multiple flags (Stage 1 allows one per play), so 10-20%.

### Clock and game management

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Timeouts per team (all; info) | 3.69 | 3.23 | -12.3% | info | n/a |
| Timeouts per team that precede another snap | 3.43 | 3.23 | -5.6% | ±15% | yes |
| Kneels per team | 0.776 | 0.818 | +5.5% | ±25% | yes |
| Spikes per team | 0.133 | 0.0826 | -37.9% | ±35% | **no** |
| Snaps in last 2 min of Q2/Q4 per team | 8.08 | 8.82 | +9.1% | ±10% | yes |
| Snaps in last 2 min of Q2 per team | 4.7 | 5 | +6.4% | ±12% | yes |

*Why these tolerances:* Timeouts, kneels and spikes are small counts with clock-log noise in nflverse: 15% / 25% / 35%. Late-half snap counts 10-12%.

### Rare flows

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Strip sacks (fumbles per sack) | 11.9% | 12.2% | +3.0% | ±15% | yes |
| Pick-six per INT | 0.0852 | 0.0806 | -5.4% | ±30% | yes |
| Pick-sixes per game | 0.125 | 0.124 | -1.0% | ±30% | yes |
| Safeties per game | 0.0539 | 0.0664 | +23.1% | ±35% | yes |
| Fumble-return TDs per game | 0.0625 | 0.0568 | -9.1% | ±40% | yes |
| Punt-return TDs per game | 0.0368 | 0.0338 | -8.1% | ±40% | yes |
| Punt block rate | 0.4% | 0.4% | -5.6% | ±40% | yes |
| FG block rate | 1.8% | 1.8% | -0.8% | ±30% | yes |
| Kickoff touchback rate (2025+ rules) | 19.2% | 18.0% | -6.2% | ±10% | yes |
| Kickoff-return TDs per game (2025+) | 0.0222 | 0.0201 | -9.1% | ±50% | yes |
| Onside kicks per game | 0.188 | 0.187 | -0.7% | ±40% | yes |

*Why these tolerances:* 30-100 real events each (standard error 10-18%), so 15-50%. Kickoff checks use 2025 games only (new kickoff rules).

### Pass rate by down and distance (real / simulated)

| Down | 1 to go | 2-3 to go | 4-6 to go | 7-10 to go | 11-15 to go | 16+ to go |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 23% / 20% | 35% / 32% | 39% / 33% | 51% / 51% | 64% / 63% | 77% / 73% |
| 2 | 33% / 32% | 40% / 40% | 53% / 52% | 70% / 70% | 81% / 76% | 85% / 84% |
| 3 | 26% / 25% | 70% / 69% | 91% / 92% | 95% / 94% | 93% / 92% | 84% / 85% |
| 4 | 27% / 29% | 88% / 87% | 95% / 95% | 96% / 98% | 95% / 99% | 99% / 100% |

Largest gap in cells with 400+ real and simulated plays: 5.6% points.

### Situational play: score margin x game clock (real / sim, real snap count)

Cells with 300+ real snaps are checked: ⚠ marks a dropback-rate gap over 8% points or a pace gap over 4 s. '–' = fewer than 60 snaps.

#### Dropback rate, all downs

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 66% / 65% <sub>3195</sub> | 87% / 87% <sub>502</sub> | 81% / 81% <sub>2548</sub> | 79% / 80% <sub>982</sub> | 68% / 69% <sub>607</sub> |
| down 9-16 | 61% / 61% <sub>7373</sub> | 85% / 84% <sub>1119</sub> | 78% / 78% <sub>2900</sub> | 93% / 93% <sub>1226</sub> | 96% / 95% <sub>713</sub> |
| down 1-8 | 59% / 60% <sub>19012</sub> | 81% / 80% <sub>2227</sub> | 62% / 63% <sub>3669</sub> | 74% / 74% <sub>1581</sub> | 87% / 86% <sub>2125</sub> |
| tied | 58% / 59% <sub>17014</sub> | 79% / 78% <sub>630</sub> | 60% / 61% <sub>1155</sub> | 62% / 60% <sub>386</sub> | 69% / 68% <sub>395</sub> |
| up 1-8 | 58% / 59% <sub>14108</sub> | 80% / 80% <sub>1978</sub> | 55% / 55% <sub>3421</sub> | 38% / 35% <sub>1308</sub> | 21% / 20% <sub>479</sub> |
| up 9-16 | 55% / 56% <sub>4916</sub> | 78% / 78% <sub>932</sub> | 46% / 46% <sub>2055</sub> | 24% / 23% <sub>693</sub> | 11% / 12% <sub>148</sub> |
| up 17+ | 52% / 53% <sub>2086</sub> | 72% / 73% <sub>265</sub> | 36% / 37% <sub>1605</sub> | 18% / 18% <sub>526</sub> | 14% / 11% <sub>148</sub> |

#### Dropback rate on 1st & 10

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 56% / 54% <sub>1268</sub> | 88% / 86% <sub>186</sub> | 77% / 77% <sub>977</sub> | 75% / 75% <sub>378</sub> | 59% / 60% <sub>210</sub> |
| down 9-16 | 50% / 49% <sub>2962</sub> | 85% / 83% <sub>439</sub> | 76% / 76% <sub>1117</sub> | 95% / 94% <sub>445</sub> | 97% / 96% <sub>245</sub> |
| down 1-8 | 47% / 49% <sub>7605</sub> | 82% / 79% <sub>839</sub> | 50% / 51% <sub>1427</sub> | 65% / 66% <sub>601</sub> | 90% / 87% <sub>758</sub> |
| tied | 48% / 47% <sub>6654</sub> | 83% / 80% <sub>233</sub> | 46% / 45% <sub>465</sub> | 46% / 46% <sub>132</sub> | 66% / 63% <sub>163</sub> |
| up 1-8 | 45% / 47% <sub>5627</sub> | 80% / 78% <sub>777</sub> | 38% / 39% <sub>1286</sub> | 13% / 13% <sub>463</sub> | 2% / 4% <sub>119</sub> |
| up 9-16 | 43% / 44% <sub>1995</sub> | 77% / 76% <sub>360</sub> | 27% / 29% <sub>784</sub> | 5% / 5% <sub>226</sub> | – |
| up 17+ | 38% / 41% <sub>864</sub> | 70% / 71% <sub>106</sub> | 18% / 21% <sub>582</sub> | 6% / 7% <sub>196</sub> | – |

#### Pace: game-clock seconds from a snap to the same offense's next snap (same drive)

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 30s / 29s <sub>2643</sub> | 11s / 10s <sub>382</sub> | 25s / 25s <sub>2176</sub> | 20s / 19s <sub>847</sub> | 20s / 17s <sub>443</sub> |
| down 9-16 | 32s / 31s <sub>6152</sub> | 12s / 11s <sub>846</sub> | 27s / 27s <sub>2474</sub> | 16s / 15s <sub>1059</sub> | 12s / 11s <sub>562</sub> |
| down 1-8 | 33s / 32s <sub>15780</sub> | 12s / 12s <sub>1718</sub> | 32s / 31s <sub>3106</sub> | 21s / 21s <sub>1378</sub> | 12s / 11s <sub>1677</sub> |
| tied | 33s / 32s <sub>14159</sub> | 12s / 12s <sub>484</sub> | 33s / 32s <sub>978</sub> | 25s / 23s <sub>309</sub> | 12s / 12s <sub>285</sub> |
| up 1-8 | 33s / 32s <sub>11585</sub> | 12s / 11s <sub>1528</sub> | 34s / 34s <sub>2845</sub> | 22s / 21s <sub>1068</sub> | 12s / 15s <sub>284</sub> |
| up 9-16 | 33s / 32s <sub>4058</sub> | 12s / 11s <sub>724</sub> | 35s / 34s <sub>1719</sub> | 21s / 18s <sub>545</sub> | 22s / 20s <sub>72</sub> |
| up 17+ | 34s / 33s <sub>1719</sub> | 14s / 12s <sub>193</sub> | 37s / 37s <sub>1311</sub> | 33s / 30s <sub>414</sub> | 36s / 32s <sub>60</sub> |

#### Team pass attempts by final margin (real / sim)

| Final margin | Share of team-games | Mean pass att | SD pass att | 40+ attempts | Mean dropbacks |
|---|---:|---:|---:|---:|---:|
| lost by 17+ | 14.0% / 13.8% | 33.7 / 33.6 | 7.7 / 6.6 | 22% / 18% | 38.9 / 38.9 |
| lost by 9-16 | 8.8% / 12.5% | 36.1 / 36.1 | 8.2 / 6.6 | 31% / 29% | 41.3 / 41.3 |
| lost by 1-8 | 27.1% / 23.5% | 35.2 / 35.3 | 7.8 / 6.7 | 28% / 26% | 39.8 / 39.9 |
| tied | 0.1% / 0.4% | – | – | – | – |
| won by 1-8 | 27.1% / 23.5% | 31.9 / 32.3 | 7.4 / 6.6 | 15% / 14% | 35.8 / 36.3 |
| won by 9-16 | 8.8% / 12.5% | 30.0 / 30.4 | 6.2 / 5.7 | 6% / 6% | 33.5 / 34.0 |
| won by 17+ | 14.0% / 13.8% | 28.8 / 29.9 | 6.2 / 5.5 | 5% / 5% | 32.0 / 33.1 |
| all | 100.0% / 100.0% | 32.8 / 33.1 | 7.8 / 6.8 | 19% / 17% | 37.1 / 37.4 |

Correlation of team pass attempts with final margin: real -0.24, sim -0.25. Sim margins are narrower than real (identical teams), so the band shares differ by design; compare the per-band means.

### End of half / game (real / sim)

Field-goal range = ball inside the opponent 40. 'A kick helps' = Q2 at any score, or Q4/OT down 3 or less or tied.

#### Kick, spike or play on 1st-3rd down in field-goal range when a kick helps (share of snaps)

| Clock at the snap | Timeout left | Kick | Spike | Play | Real snaps |
|---|---|---:|---:|---:|---:|
| 1-3 s | no | 80% / 80% | 15% / 16% | 4% / 4% | 112 |
| 1-3 s | yes | 97% / 94% | 0% / 3% | 3% / 3% | 35 |
| 4-7 s | no | 53% / 53% | 28% / 28% | 19% / 19% | 111 |
| 4-7 s | yes | 60% / 58% | 2% / 5% | 38% / 37% | 45 |
| 8-12 s | no | 10% / 8% | 13% / 13% | 77% / 78% | 99 |
| 8-12 s | yes | 1% / 2% | 5% / 5% | 94% / 93% | 83 |
| 13-20 s | no | 0% / 0% | 10% / 10% | 90% / 90% | 155 |
| 13-20 s | yes | 0% / 0% | 3% / 3% | 97% / 97% | 184 |

Time ran out with the offense in field-goal range (no kick) per game: real 0.047, sim 0.042; with a timeout still left: real 0.012, sim 0.023 (with a timeout left, it's the play itself that used up the last seconds).

#### After an in-bounds completion, offense needs the clock and has a timeout

| Clock at the completion's snap | Timeout | Next snap, no timeout | Period ended | Real plays |
|---|---:|---:|---:|---:|
| 1-10 s | 30% / 42% | 55% / 27% | 16% / 30% | 44 |
| 11-20 s | 28% / 33% | 67% / 57% | 5% / 11% | 137 |
| 21-30 s | 23% / 22% | 74% / 71% | 3% / 6% | 198 |
| 31-45 s | 20% / 19% | 80% / 77% | 1% / 4% | 352 |

#### Shot plays (offense needs the clock: one play left at 6 s or less, or no timeout with 7-20 s)

| Situation | Ball | Throws per game | Air yards | Thrown into end zone | Completion | Out of bounds (completions) |
|---|---|---:|---:|---:|---:|---:|
| one play left | in range | 0.053 / 0.076 | 13.6 / 18.4 | 65% / 67% | 28% / 29% | 25% / 31% |
| one play left | outside range | 0.156 / 0.046 | 22.5 / 23.0 | 13% / 6% | 42% / 41% | 26% / 27% |
| no timeout, 7-20 s | in range | 0.326 / 0.122 | 10.8 / 11.2 | 48% / 22% | 35% / 35% | 51% / 47% |
| no timeout, 7-20 s | outside range | 0.252 / 0.179 | 14.5 / 14.2 | 1% / 1% | 52% / 53% | 29% / 29% |

One play left outside range: real throws include Hail Marys; the sim's Hail Marys are a separate play (not in this row).

### Starting-QB exits by cause (real / sim, per team-game)

Real: 1515 team-games, 2023-25; the 117 games a backup started from kickoff are left out. 145 exits (starter's last snap, then the other QB threw 3+ passes). Margin and quarter are at the time he left.

| Cause | close (0-3) | one score (4-8) | two scores (9-16) | 17+ | All |
|---|---:|---:|---:|---:|---:|
| rest | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0119 / 0.0114 | 0.0119 / 0.0114 |
| injury | 0.0145 / 0.0194 | 0.0185 / 0.0181 | 0.0099 / 0.0125 | 0.0139 / 0.0056 | 0.0568 / 0.0555 |
| bench | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0040 / 0.0058 | 0.0231 / 0.0225 | 0.0271 / 0.0283 |
| all | 0.0145 / 0.0194 | 0.0185 / 0.0181 | 0.0139 / 0.0183 | 0.0488 / 0.0395 | 0.0957 / 0.0952 |

| Quarter | Q1 | Q2 | Q3 | Q4 | OT |
|---|---:|---:|---:|---:|---:|
| exits | 0.0079 / 0.0114 | 0.0165 / 0.0163 | 0.0271 / 0.0240 | 0.0442 / 0.0431 | 0.0000 / 0.0004 |

Share of exits in close games (0-3): real 15%, sim 20%. Close-game exits are all injuries in both.

Backup QB share of team pass attempts: real 3.66% (after a permanent exit; 4.16% counting brief relief appearances too), sim 3.85%.

### Depth-slot usage (real / sim)

Slots come from each team's pregame depth chart (players not on it take the last slot of their position). Situations, first match wins: blowout (Q4 margin 17+, or 2nd half 24+) > two-minute drill (last 2:00 of Q2, or of Q4 when down 1-16 or tied) > goal line / short yardage (ball at the 2 or closer, or 3rd/4th & 1) > red zone > 3rd/4th down > early downs.


#### On the field (share of the offense's snaps)

| Situation | RB1 | RB2 | RB3 | FB | WR1 | WR2 | WR3 | WR4 | WR5 | TE1 | TE2 | TE3 | Real n |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 57% / 58% | 29% / 30% | 15% / 13% | 8% / 9% | 73% / 75% | 70% / 71% | 53% / 54% | 29% / 29% | 29% / 27% | 65% / 68% | 41% / 42% | 25% / 25% | 99692 |
| early downs | 63% / 64% | 27% / 27% | 13% / 11% | 9% / 10% | 72% / 74% | 68% / 69% | 50% / 51% | 27% / 28% | 27% / 25% | 65% / 68% | 45% / 46% | 27% / 27% | 54296 |
| 3rd/4th down | 42% / 43% | 36% / 36% | 18% / 17% | 4% / 6% | 83% / 83% | 80% / 79% | 62% / 63% | 31% / 31% | 29% / 26% | 69% / 72% | 28% / 30% | 14% / 14% | 13290 |
| goal line / short yardage | 61% / 63% | 30% / 30% | 13% / 11% | 13% / 13% | 57% / 65% ⚠ | 55% / 63% ⚠ | 40% / 46% | 22% / 24% | 23% / 23% | 67% / 70% | 57% / 56% | 37% / 37% | 3939 |
| red zone | 61% / 61% | 27% / 28% | 13% / 12% | 9% / 9% | 73% / 75% | 70% / 71% | 52% / 53% | 27% / 28% | 27% / 25% | 67% / 70% | 43% / 44% | 24% / 25% | 10348 |
| two-minute drill | 50% / 50% | 33% / 33% | 16% / 15% | 3% / 3% | 80% / 82% | 78% / 80% | 62% / 63% | 32% / 33% | 29% / 27% | 70% / 71% | 29% / 29% | 14% / 13% | 10362 |
| blowout | 39% / 41% | 33% / 35% | 28% / 25% | 7% / 9% | 59% / 60% | 62% / 63% | 55% / 56% | 36% / 37% | 43% / 44% | 53% / 57% | 39% / 41% | 32% / 33% | 7457 |

#### Carries (share of the team's carries, scrambles excluded)

| Situation | QB1 | QB2 | RB1 | RB2 | RB3 | FB | WR1 | WR2 | TE1 | TE2 | Real n |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 5% / 5% | 1% / 0% | 55% / 54% | 23% / 25% | 12% / 11% | 0% / 1% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 39126 |
| early downs | 2% / 3% | 1% / 0% | 60% / 59% | 23% / 25% | 11% / 10% | 0% / 0% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 25303 |
| 3rd/4th down | 10% / 10% | 2% / 0% | 44% / 39% | 29% / 31% | 13% / 15% | 1% / 3% | 0% / 0% | 1% / 1% | 0% / 0% | 0% / 0% | 1396 |
| goal line / short yardage | 23% / 26% | 3% / 1% | 42% / 42% | 18% / 20% | 8% / 7% | 2% / 2% | 1% / 1% | 1% / 1% | 1% / 0% | 0% / 0% | 2906 |
| red zone | 6% / 6% | 1% / 0% | 57% / 54% | 22% / 24% | 9% / 10% | 0% / 1% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 4741 |
| two-minute drill | 9% / 8% | 1% / 0% | 51% / 46% | 25% / 30% | 11% / 13% | 1% / 1% | 1% / 1% | 0% / 1% | 0% / 0% | 0% / 0% | 1847 |
| blowout | 2% / 4% | 2% / 1% | 35% / 37% | 29% / 32% | 30% / 23% ⚠ | 0% / 1% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 2933 |

#### Targets (share of the team's targets)

| Situation | RB1 | RB2 | RB3 | FB | WR1 | WR2 | WR3 | WR4 | WR5 | TE1 | TE2 | TE3 | Real n |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 10% / 10% | 5% / 5% | 3% / 2% | 1% / 1% | 20% / 20% | 17% / 17% | 11% / 12% | 5% / 5% | 6% / 5% | 14% / 14% | 6% / 6% | 3% / 3% | 51068 |
| early downs | 12% / 12% | 5% / 5% | 2% / 2% | 1% / 1% | 20% / 20% | 16% / 16% | 10% / 11% | 5% / 5% | 5% / 5% | 14% / 14% | 6% / 6% | 3% / 3% | 25057 |
| 3rd/4th down | 6% / 7% | 6% / 6% | 2% / 2% | 0% / 0% | 22% / 22% | 20% / 19% | 13% / 13% | 6% / 6% | 6% / 5% | 13% / 14% | 4% / 5% | 2% / 2% | 9651 |
| goal line / short yardage | 5% / 7% | 4% / 3% | 2% / 2% | 2% / 1% | 19% / 18% | 18% / 19% | 10% / 11% | 3% / 3% | 6% / 6% | 17% / 15% | 9% / 8% | 6% / 5% | 851 |
| red zone | 11% / 11% | 5% / 5% | 2% / 2% | 1% / 1% | 19% / 19% | 17% / 17% | 11% / 11% | 5% / 5% | 5% / 5% | 16% / 15% | 6% / 6% | 4% / 4% | 4609 |
| two-minute drill | 8% / 8% | 6% / 6% | 3% / 2% | 0% / 0% | 20% / 20% | 18% / 17% | 12% / 12% | 6% / 6% | 6% / 5% | 14% / 15% | 5% / 5% | 2% / 2% | 7069 |
| blowout | 8% / 8% | 6% / 6% | 5% / 5% | 1% / 1% | 17% / 16% | 16% / 15% | 12% / 12% | 7% / 7% | 8% / 9% | 12% / 11% | 5% / 6% | 4% / 5% | 3831 |

⚠ = off by more than 6% (snaps) or 6% (carries, targets) in a situation with 400+ real plays.

## Backtest: 2025 and 2026 to date (holdout)

Holdout configs: 2025 fit on 2022-24, 2026 fit on 2023-25 (kickoff tables use 2025 games: the rules didn't exist before). Ratings and tendencies are walk-forward per game. 1000 sims per game.

Coverage: 464 games; nflverse closing lines: moneyline 464, spread 464, total 464; old-engine walk-forward predictions 464; games with a QB change 176.

Margin slope: regression of the real margin on the predicted one (1 = right scale; below 1 = predictions too spread out). Win metrics leave out ties.

#### 2025 and 2026 to date, all games: 464 games with market lines and an old-engine prediction (of 464)

| Predictor | Brier (win) | Log loss | Margin MAE | Margin RMSE | Margin slope | Total MAE | Total RMSE | Total slope |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| New engine | 0.2264 | 0.6439 | 10.12 | 12.88 | 1.26 | 10.90 | 13.52 | 1.11 |
| New engine, market anchor on | 0.2114 | 0.6101 | 9.55 | 12.12 | 1.15 | 10.40 | 13.20 | 1.10 |
| Old engine | 0.2163 | 0.6214 | 9.85 | 12.47 | 1.09 | 10.79 | 13.54 | 1.01 |
| Market (no-vig ML, spread, total) | 0.2107 | 0.6079 | 9.53 | 12.10 | 1.17 | 10.44 | 13.22 | 1.11 |

| vs market (same games) | WP mean abs gap | WP corr | Margin mean abs gap (vs spread) | Margin corr | Total mean abs gap | Total corr | Mean total minus line |
|---|---:|---:|---:|---:|---:|---:|---:|
| New engine | 8.8% | 0.842 | 2.60 | 0.835 | 2.75 | 0.744 | +1.94 |
| New engine, market anchor on | 3.2% | 0.985 | 0.61 | 0.992 | 0.57 | 0.987 | +0.04 |
| Old engine | 6.3% | 0.911 | 2.02 | 0.904 | 2.30 | 0.789 | +1.10 |

#### 2025: 285 games with market lines and an old-engine prediction (of 285)

| Predictor | Brier (win) | Log loss | Margin MAE | Margin RMSE | Margin slope | Total MAE | Total RMSE | Total slope |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| New engine | 0.2283 | 0.6482 | 10.30 | 13.15 | 1.21 | 10.70 | 13.37 | 1.16 |
| New engine, market anchor on | 0.2117 | 0.6102 | 9.63 | 12.25 | 1.16 | 10.42 | 13.25 | 0.99 |
| Old engine | 0.2206 | 0.6310 | 10.03 | 12.75 | 1.06 | 10.57 | 13.41 | 0.98 |
| Market (no-vig ML, spread, total) | 0.2109 | 0.6070 | 9.67 | 12.24 | 1.16 | 10.42 | 13.24 | 1.00 |

| vs market (same games) | WP mean abs gap | WP corr | Margin mean abs gap (vs spread) | Margin corr | Total mean abs gap | Total corr | Mean total minus line |
|---|---:|---:|---:|---:|---:|---:|---:|
| New engine | 8.7% | 0.851 | 2.58 | 0.843 | 2.95 | 0.746 | +2.43 |
| New engine, market anchor on | 3.4% | 0.985 | 0.59 | 0.993 | 0.56 | 0.985 | +0.03 |
| Old engine | 6.4% | 0.912 | 2.09 | 0.903 | 2.29 | 0.772 | +1.19 |

#### 2026 to date: 179 games with market lines and an old-engine prediction (of 179)

| Predictor | Brier (win) | Log loss | Margin MAE | Margin RMSE | Margin slope | Total MAE | Total RMSE | Total slope |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| New engine | 0.2234 | 0.6371 | 9.83 | 12.44 | 1.39 | 11.22 | 13.74 | 1.11 |
| New engine, market anchor on | 0.2109 | 0.6099 | 9.43 | 11.92 | 1.15 | 10.37 | 13.14 | 1.24 |
| Old engine | 0.2096 | 0.6061 | 9.56 | 12.02 | 1.15 | 11.14 | 13.75 | 1.04 |
| Market (no-vig ML, spread, total) | 0.2104 | 0.6094 | 9.31 | 11.87 | 1.19 | 10.46 | 13.18 | 1.25 |

| vs market (same games) | WP mean abs gap | WP corr | Margin mean abs gap (vs spread) | Margin corr | Total mean abs gap | Total corr | Mean total minus line |
|---|---:|---:|---:|---:|---:|---:|---:|
| New engine | 8.8% | 0.825 | 2.63 | 0.822 | 2.44 | 0.769 | +1.18 |
| New engine, market anchor on | 3.0% | 0.985 | 0.64 | 0.990 | 0.58 | 0.989 | +0.05 |
| Old engine | 6.0% | 0.911 | 1.92 | 0.908 | 2.32 | 0.811 | +0.96 |

#### Games where a starting QB differs from the team's recent starter: 176 games with market lines and an old-engine prediction (of 176)

| Predictor | Brier (win) | Log loss | Margin MAE | Margin RMSE | Margin slope | Total MAE | Total RMSE | Total slope |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| New engine | 0.2334 | 0.6581 | 11.66 | 14.59 | 1.19 | 11.01 | 13.46 | 0.90 |
| New engine, market anchor on | 0.2095 | 0.6037 | 10.62 | 13.35 | 1.21 | 10.33 | 13.08 | 0.92 |
| Old engine | 0.2207 | 0.6314 | 11.16 | 14.01 | 1.16 | 10.73 | 13.40 | 0.76 |
| Market (no-vig ML, spread, total) | 0.2090 | 0.6021 | 10.64 | 13.37 | 1.21 | 10.34 | 13.07 | 0.92 |

| vs market (same games) | WP mean abs gap | WP corr | Margin mean abs gap (vs spread) | Margin corr | Total mean abs gap | Total corr | Mean total minus line |
|---|---:|---:|---:|---:|---:|---:|---:|
| New engine | 11.1% | 0.760 | 3.42 | 0.751 | 3.58 | 0.601 | +3.03 |
| New engine, market anchor on | 3.2% | 0.987 | 0.55 | 0.994 | 0.56 | 0.985 | +0.02 |
| Old engine | 7.2% | 0.894 | 2.25 | 0.889 | 2.65 | 0.682 | +1.54 |

#### Games with the regular starting QBs: 288 games with market lines and an old-engine prediction (of 288)

| Predictor | Brier (win) | Log loss | Margin MAE | Margin RMSE | Margin slope | Total MAE | Total RMSE | Total slope |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| New engine | 0.2222 | 0.6352 | 9.18 | 11.71 | 1.32 | 10.84 | 13.55 | 1.13 |
| New engine, market anchor on | 0.2125 | 0.6140 | 8.89 | 11.31 | 1.11 | 10.44 | 13.28 | 1.18 |
| Old engine | 0.2137 | 0.6153 | 9.05 | 11.44 | 1.06 | 10.82 | 13.63 | 1.03 |
| Market (no-vig ML, spread, total) | 0.2118 | 0.6114 | 8.86 | 11.25 | 1.14 | 10.49 | 13.30 | 1.20 |

| vs market (same games) | WP mean abs gap | WP corr | Margin mean abs gap (vs spread) | Margin corr | Total mean abs gap | Total corr | Mean total minus line |
|---|---:|---:|---:|---:|---:|---:|---:|
| New engine | 7.4% | 0.902 | 2.09 | 0.898 | 2.25 | 0.815 | +1.28 |
| New engine, market anchor on | 3.2% | 0.983 | 0.64 | 0.990 | 0.58 | 0.986 | +0.05 |
| Old engine | 5.7% | 0.925 | 1.88 | 0.919 | 2.09 | 0.811 | +0.83 |

## Checks outside tolerance

- One-score games (8 or less) (2023-25): real 54.4%, sim 47.5% (-12.7%, tolerance 8%)
- Two-score games (9-16) (2023-25): real 17.6%, sim 24.9% (+41.2%, tolerance 12%)
- Two-score games (9-16) (2025+): real 17.5%, sim 24.2% (+38.3%, tolerance 18%)
- SD of team pass attempts (2023-25): real 7.8, sim 6.8 (-12.8%, tolerance 8%)
- SD of team pass attempts (2025+): real 8.0, sim 6.7 (-16.0%, tolerance 12%)
- [2023-25 table] Spikes per team: real 0.133, sim 0.0826 (-37.9%, tolerance 35%)
- Depth slots: On the field, goal line / short yardage, WR1: real 57%, sim 65%
- Depth slots: On the field, goal line / short yardage, WR2: real 55%, sim 63%
- Depth slots: Carries, blowout, RB3: real 30%, sim 23%
