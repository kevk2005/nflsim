# Play-by-play engine, Stage 1 checks

20,000 simulated games of two league-average teams (seed 2026) vs 816 real regular-season games (2023-2025). Config fit 2026-12-03 on seasons [2023, 2024, 2025].

Run time: 28.2 s for 20,000 games (14.1 s per 10,000).

*Real game-level spread includes real team-strength differences; Stage 1 teams are identical, so smaller SDs are expected.


### Scoring

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Points per team | 22.6 | 22.8 | +0.9% | yes |
| SD of game total* | 13.6 | 12.7 | -6.4% | n/a |
| SD of margin* | 14.3 | 13.6 | -5.4% | n/a |
| Overtime rate | 5.3% | 4.7% | -11.6% | yes |
| Tie rate | 0.1% | 0.6% | +393.7% | n/a |

### Volume and pace

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Offensive plays per team | 62.2 | 62.5 | +0.5% | yes |
| Dropbacks per team | 37.1 | 37.5 | +1.0% | yes |
| Pass attempts per team | 32.8 | 33.1 | +0.8% | yes |
| Rush attempts per team | 26.1 | 26.2 | +0.2% | yes |
| Dropback share of plays | 60.6% | 60.8% | +0.5% | yes |
| Drives per team | 10.8 | 11 | +1.8% | yes |
| First downs per team | 19.4 | 19.9 | +2.2% | yes |

### Passing

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Completion % | 64.7% | 65.9% | +1.8% | yes |
| Yards per attempt | 7.06 | 7.16 | +1.4% | yes |
| Average depth of target | 7.79 | 7.82 | +0.4% | yes |
| Passing yards per team | 232 | 237 | +2.2% | yes |
| Sack rate (per dropback) | 6.6% | 6.6% | -0.1% | yes |
| Scramble rate (per dropback) | 5.3% | 5.5% | +4.0% | yes |
| INT rate (per attempt) | 2.2% | 2.3% | +3.1% | yes |
| Completions of 20+ (per attempt) | 8.9% | 9.2% | +3.3% | yes |
| Completions of 40+ (per attempt) | 1.4% | 1.3% | -7.7% | yes |
| Pressure rate | 30.0% | 31.2% | +3.8% | yes |
| Blitz rate (FTN, 1+ blitzer) | 28.4% | 29.7% | +4.3% | yes |
| Screen share of dropbacks | 8.9% | 9.5% | +6.2% | yes |
| Play-action share (not screen/RPO) | 19.0% | 19.3% | +1.8% | yes |

### Rushing

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Yards per carry | 4.49 | 4.51 | +0.5% | yes |
| Rushing yards per team | 117 | 118 | +0.7% | yes |
| Runs of 10+ | 11.5% | 11.7% | +1.5% | yes |
| Runs of 20+ | 2.4% | 2.5% | +1.1% | yes |

### Turnovers

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| INTs per team | 0.733 | 0.762 | +3.9% | yes |
| Fumbles per play | 0.0154 | 0.0153 | -0.5% | yes |
| Fumbles lost per team | 0.444 | 0.429 | -3.4% | yes |

### Downs and decisions

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| 3rd-down conversion | 39.6% | 38.0% | -4.0% | yes |
| 4th-down go rate | 21.1% | 21.0% | -0.6% | yes |
| 4th-down decisions per team | 7.45 | 7.19 | -3.5% | yes |
| Punts per team | 3.82 | 3.79 | -0.9% | yes |
| FG attempts per team | 2 | 2.05 | +2.6% | yes |
| FG % | 85.2% | 85.6% | +0.6% | yes |
| XP % | 95.5% | 95.5% | +0.0% | yes |
| Two-point tries per game | 0.478 | 0.428 | -10.4% | yes |
| Two-point success | 47.2% | 47.8% | +1.3% | yes |

### Drive outcomes (share of drives)

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| TD | 22.0% | 21.7% | -1.6% | yes |
| FG | 15.7% | 15.9% | +1.3% | yes |
| Punt | 35.1% | 34.4% | -2.1% | yes |
| Turnover | 10.0% | 10.0% | +0.0% | yes |
| Downs | 5.8% | 5.9% | +1.2% | yes |
| End of half | 7.4% | 8.4% | +14.1% | yes |
| Missed FG | 2.7% | 2.7% | -1.0% | yes |
| Safety | 0.2% | 0.3% | +25.2% | yes |
| Opp TD | 1.1% | 0.8% | -25.8% | yes |
| Average drive start (own yard line) | 29.9 | 30.8 | +3.2% | yes |

### Penalties

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Accepted scrimmage penalties per team | 5.25 | 5.1 | -2.9% | yes |
| Penalty yards per team | 43 | 39.6 | -7.9% | yes |
| Pre-snap penalties per team | 2.18 | 2.19 | +0.4% | yes |
| DPI per team | 0.524 | 0.493 | -6.0% | yes |
| DPI yards per team | 8.03 | 6.82 | -15.0% | yes |

### Clock and game management

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Timeouts per team (all; info) | 3.69 | 3.22 | -12.6% | n/a |
| Timeouts per team that precede another snap | 3.43 | 3.22 | -6.0% | yes |
| Kneels per team | 0.776 | 0.755 | -2.7% | yes |
| Spikes per team | 0.133 | 0.0619 | -53.4% | **no** |
| Snaps in last 2 min of Q2/Q4 per team | 8.08 | 8.65 | +7.1% | yes |
| Snaps in last 2 min of Q2 per team | 4.7 | 4.87 | +3.6% | yes |

### Rare flows

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Strip sacks (fumbles per sack) | 11.9% | 12.2% | +2.4% | yes |
| Pick-six per INT | 0.0852 | 0.0796 | -6.5% | yes |
| Pick-sixes per game | 0.125 | 0.121 | -2.9% | yes |
| Safeties per game | 0.0539 | 0.0693 | +28.6% | yes |
| Fumble-return TDs per game | 0.0625 | 0.0582 | -6.9% | yes |
| Punt-return TDs per game | 0.0368 | 0.0326 | -11.3% | yes |
| Punt block rate | 0.4% | 0.4% | -1.9% | yes |
| FG block rate | 1.8% | 1.8% | -1.1% | yes |
| Kickoff touchback rate (2025+ rules) | 19.2% | 18.0% | -6.0% | yes |
| Kickoff-return TDs per game (2025+) | 0.0222 | 0.0226 | +1.7% | yes |
| Onside kicks per game | 0.188 | 0.19 | +0.6% | yes |

### Pass rate by down and distance (real / simulated)

| Down | 1 to go | 2-3 to go | 4-6 to go | 7-10 to go | 11-15 to go | 16+ to go |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 23% / 21% | 35% / 32% | 39% / 33% | 51% / 51% | 64% / 63% | 77% / 73% |
| 2 | 33% / 31% | 40% / 39% | 53% / 53% | 70% / 70% | 81% / 76% | 85% / 84% |
| 3 | 26% / 25% | 70% / 69% | 91% / 92% | 95% / 94% | 93% / 92% | 84% / 85% |
| 4 | 27% / 28% | 88% / 87% | 95% / 94% | 96% / 98% | 95% / 98% | 99% / 100% |

Largest gap in cells with 400+ real and simulated plays: 5.9% points.

### Situational play: score margin x game clock (real / sim, real snap count)

Cells with 300+ real snaps are checked: ⚠ marks a dropback-rate gap over 8% points or a pace gap over 4 s. '–' = fewer than 60 snaps.

#### Dropback rate, all downs

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 66% / 65% <sub>3195</sub> | 87% / 86% <sub>502</sub> | 81% / 81% <sub>2548</sub> | 79% / 80% <sub>982</sub> | 68% / 69% <sub>607</sub> |
| down 9-16 | 61% / 61% <sub>7373</sub> | 85% / 84% <sub>1119</sub> | 78% / 78% <sub>2900</sub> | 93% / 94% <sub>1226</sub> | 96% / 95% <sub>713</sub> |
| down 1-8 | 59% / 60% <sub>19012</sub> | 81% / 80% <sub>2227</sub> | 62% / 62% <sub>3669</sub> | 74% / 74% <sub>1581</sub> | 87% / 87% <sub>2125</sub> |
| tied | 58% / 59% <sub>17014</sub> | 79% / 79% <sub>630</sub> | 60% / 61% <sub>1155</sub> | 62% / 60% <sub>386</sub> | 69% / 68% <sub>395</sub> |
| up 1-8 | 58% / 58% <sub>14108</sub> | 80% / 80% <sub>1978</sub> | 55% / 55% <sub>3421</sub> | 38% / 35% <sub>1308</sub> | 21% / 19% <sub>479</sub> |
| up 9-16 | 55% / 56% <sub>4916</sub> | 78% / 78% <sub>932</sub> | 46% / 46% <sub>2055</sub> | 24% / 23% <sub>693</sub> | 11% / 11% <sub>148</sub> |
| up 17+ | 52% / 53% <sub>2086</sub> | 72% / 72% <sub>265</sub> | 36% / 36% <sub>1605</sub> | 18% / 18% <sub>526</sub> | 14% / 11% <sub>148</sub> |

#### Dropback rate on 1st & 10

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 56% / 54% <sub>1268</sub> | 88% / 85% <sub>186</sub> | 77% / 77% <sub>977</sub> | 75% / 76% <sub>378</sub> | 59% / 62% <sub>210</sub> |
| down 9-16 | 50% / 49% <sub>2962</sub> | 85% / 83% <sub>439</sub> | 76% / 75% <sub>1117</sub> | 95% / 94% <sub>445</sub> | 97% / 96% <sub>245</sub> |
| down 1-8 | 47% / 49% <sub>7605</sub> | 82% / 79% <sub>839</sub> | 50% / 51% <sub>1427</sub> | 65% / 66% <sub>601</sub> | 90% / 87% <sub>758</sub> |
| tied | 48% / 47% <sub>6654</sub> | 83% / 81% <sub>233</sub> | 46% / 46% <sub>465</sub> | 46% / 44% <sub>132</sub> | 66% / 64% <sub>163</sub> |
| up 1-8 | 45% / 47% <sub>5627</sub> | 80% / 78% <sub>777</sub> | 38% / 39% <sub>1286</sub> | 13% / 13% <sub>463</sub> | 2% / 3% <sub>119</sub> |
| up 9-16 | 43% / 43% <sub>1995</sub> | 77% / 75% <sub>360</sub> | 27% / 28% <sub>784</sub> | 5% / 6% <sub>226</sub> | – |
| up 17+ | 38% / 40% <sub>864</sub> | 70% / 70% <sub>106</sub> | 18% / 21% <sub>582</sub> | 6% / 6% <sub>196</sub> | – |

#### Pace: game-clock seconds from a snap to the same offense's next snap (same drive)

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 30s / 29s <sub>2643</sub> | 11s / 10s <sub>382</sub> | 25s / 25s <sub>2176</sub> | 20s / 18s <sub>847</sub> | 20s / 17s <sub>443</sub> |
| down 9-16 | 32s / 31s <sub>6152</sub> | 12s / 11s <sub>846</sub> | 27s / 27s <sub>2474</sub> | 16s / 15s <sub>1059</sub> | 12s / 11s <sub>562</sub> |
| down 1-8 | 33s / 31s <sub>15780</sub> | 12s / 11s <sub>1718</sub> | 32s / 31s <sub>3106</sub> | 21s / 21s <sub>1378</sub> | 12s / 11s <sub>1677</sub> |
| tied | 33s / 32s <sub>14159</sub> | 12s / 12s <sub>484</sub> | 33s / 32s <sub>978</sub> | 25s / 23s <sub>309</sub> | 12s / 12s <sub>285</sub> |
| up 1-8 | 33s / 32s <sub>11585</sub> | 12s / 11s <sub>1528</sub> | 34s / 33s <sub>2845</sub> | 22s / 21s <sub>1068</sub> | 12s / 15s <sub>284</sub> |
| up 9-16 | 33s / 32s <sub>4058</sub> | 12s / 11s <sub>724</sub> | 35s / 34s <sub>1719</sub> | 21s / 18s <sub>545</sub> | 22s / 21s <sub>72</sub> |
| up 17+ | 34s / 33s <sub>1719</sub> | 14s / 12s <sub>193</sub> | 37s / 36s <sub>1311</sub> | 33s / 29s <sub>414</sub> | 36s / 31s <sub>60</sub> |

#### Team pass attempts by final margin (real / sim)

| Final margin | Share of team-games | Mean pass att | SD pass att | 40+ attempts | Mean dropbacks |
|---|---:|---:|---:|---:|---:|
| lost by 17+ | 14.0% / 12.2% | 33.7 / 33.8 | 7.7 / 6.3 | 22% / 19% | 38.9 / 39.1 |
| lost by 9-16 | 8.8% / 12.2% | 36.1 / 35.8 | 8.2 / 6.5 | 31% / 28% | 41.3 / 41.0 |
| lost by 1-8 | 27.1% / 25.2% | 35.2 / 35.3 | 7.8 / 6.4 | 28% / 24% | 39.8 / 40.0 |
| tied | 0.1% / 0.6% | – | – | – | – |
| won by 1-8 | 27.1% / 25.2% | 31.9 / 32.1 | 7.4 / 6.2 | 15% / 12% | 35.8 / 36.2 |
| won by 9-16 | 8.8% / 12.2% | 30.0 / 30.3 | 6.2 / 5.3 | 6% / 5% | 33.5 / 34.0 |
| won by 17+ | 14.0% / 12.2% | 28.8 / 29.6 | 6.2 / 5.1 | 5% / 3% | 32.0 / 32.9 |
| all | 100.0% / 100.0% | 32.8 / 33.1 | 7.8 / 6.5 | 19% / 16% | 37.1 / 37.5 |

Correlation of team pass attempts with final margin: real -0.24, sim -0.27. Sim margins are narrower than real (identical teams), so the band shares differ by design; compare the per-band means.

### Not in the real-data table
- Onside recovery rate (sim): 7.3%
- Starting-QB exits per team-game (sim): 0.085

### Checks outside tolerance

- Spikes per team: real 0.133, sim 0.0619 (-53.4%, tolerance 35%)
