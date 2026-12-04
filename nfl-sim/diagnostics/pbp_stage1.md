# Play-by-play engine, Stage 1 checks

20,000 simulated games of two league-average teams (seed 2026) vs 816 real regular-season games (2023-2025). Config fit 2026-12-03 on seasons [2023, 2024, 2025].

Run time: 28.3 s for 20,000 games (14.2 s per 10,000).

*Real game-level spread includes real team-strength differences; Stage 1 teams are identical, so smaller SDs are expected.


### Scoring

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Points per team | 22.6 | 23 | +1.8% | yes |
| SD of game total* | 13.6 | 12.6 | -6.8% | n/a |
| SD of margin* | 14.3 | 13.7 | -4.4% | n/a |
| Overtime rate | 5.3% | 4.4% | -15.6% | yes |
| Tie rate | 0.1% | 0.4% | +259.0% | n/a |

### Volume and pace

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Offensive plays per team | 62.2 | 62.7 | +0.9% | yes |
| Dropbacks per team | 37.1 | 37.6 | +1.3% | yes |
| Pass attempts per team | 32.8 | 33.2 | +1.2% | yes |
| Rush attempts per team | 26.1 | 26.2 | +0.3% | yes |
| Dropback share of plays | 60.6% | 60.9% | +0.6% | yes |
| Drives per team | 10.8 | 11.1 | +2.3% | yes |
| First downs per team | 19.4 | 19.9 | +2.2% | yes |

### Passing

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Completion % | 64.7% | 65.6% | +1.4% | yes |
| Yards per attempt | 7.06 | 7.15 | +1.4% | yes |
| Average depth of target | 7.79 | 7.86 | +0.9% | yes |
| Passing yards per team | 232 | 238 | +2.6% | yes |
| Sack rate (per dropback) | 6.6% | 6.6% | -0.3% | yes |
| Scramble rate (per dropback) | 5.3% | 5.5% | +3.8% | yes |
| INT rate (per attempt) | 2.2% | 2.3% | +5.1% | yes |
| Completions of 20+ (per attempt) | 8.9% | 9.3% | +3.7% | yes |
| Completions of 40+ (per attempt) | 1.4% | 1.3% | -6.3% | yes |
| Pressure rate | 30.0% | 31.2% | +3.7% | yes |
| Blitz rate (FTN, 1+ blitzer) | 28.4% | 29.6% | +4.2% | yes |
| Screen share of dropbacks | 8.9% | 9.4% | +5.8% | yes |
| Play-action share (not screen/RPO) | 19.0% | 19.3% | +1.5% | yes |

### Rushing

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Yards per carry | 4.49 | 4.52 | +0.6% | yes |
| Rushing yards per team | 117 | 118 | +1.0% | yes |
| Runs of 10+ | 11.5% | 11.7% | +1.6% | yes |
| Runs of 20+ | 2.4% | 2.5% | +1.6% | yes |

### Turnovers

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| INTs per team | 0.733 | 0.779 | +6.3% | yes |
| Fumbles per play | 0.0154 | 0.0154 | +0.0% | yes |
| Fumbles lost per team | 0.444 | 0.434 | -2.3% | yes |

### Downs and decisions

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| 3rd-down conversion | 39.6% | 38.0% | -3.9% | yes |
| 4th-down go rate | 21.1% | 21.1% | -0.3% | yes |
| 4th-down decisions per team | 7.45 | 7.17 | -3.8% | yes |
| Punts per team | 3.82 | 3.79 | -0.9% | yes |
| FG attempts per team | 2 | 2.09 | +4.4% | yes |
| FG % | 85.2% | 85.7% | +0.6% | yes |
| XP % | 95.5% | 95.4% | -0.1% | yes |
| Two-point tries per game | 0.478 | 0.438 | -8.4% | yes |
| Two-point success | 47.2% | 47.5% | +0.7% | yes |

### Drive outcomes (share of drives)

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| TD | 22.0% | 21.7% | -1.4% | yes |
| FG | 15.7% | 16.1% | +2.7% | yes |
| Punt | 35.1% | 34.2% | -2.5% | yes |
| Turnover | 10.0% | 10.1% | +1.4% | yes |
| Downs | 5.8% | 6.0% | +4.3% | yes |
| End of half | 7.4% | 7.9% | +7.8% | yes |
| Missed FG | 2.7% | 2.7% | +0.2% | yes |
| Safety | 0.2% | 0.3% | +21.3% | yes |
| Opp TD | 1.1% | 0.8% | -24.8% | yes |
| Average drive start (own yard line) | 29.9 | 30.9 | +3.4% | yes |

### Penalties

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Accepted scrimmage penalties per team | 5.25 | 5.09 | -3.2% | yes |
| Penalty yards per team | 43 | 39.6 | -8.0% | yes |
| Pre-snap penalties per team | 2.18 | 2.18 | +0.0% | yes |
| DPI per team | 0.524 | 0.493 | -5.9% | yes |
| DPI yards per team | 8.03 | 6.87 | -14.4% | yes |

### Clock and game management

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Timeouts per team (all; info) | 3.69 | 3.27 | -11.3% | n/a |
| Timeouts per team that precede another snap | 3.43 | 3.27 | -4.5% | yes |
| Kneels per team | 0.776 | 0.825 | +6.4% | yes |
| Spikes per team | 0.133 | 0.0815 | -38.7% | **no** |
| Snaps in last 2 min of Q2/Q4 per team | 8.08 | 8.89 | +10.0% | **no** |
| Snaps in last 2 min of Q2 per team | 4.7 | 5.03 | +7.1% | yes |

### Rare flows

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Strip sacks (fumbles per sack) | 11.9% | 12.2% | +2.9% | yes |
| Pick-six per INT | 0.0852 | 0.0806 | -5.5% | yes |
| Pick-sixes per game | 0.125 | 0.126 | +0.5% | yes |
| Safeties per game | 0.0539 | 0.0673 | +24.9% | yes |
| Fumble-return TDs per game | 0.0625 | 0.0573 | -8.2% | yes |
| Punt-return TDs per game | 0.0368 | 0.033 | -10.4% | yes |
| Punt block rate | 0.4% | 0.4% | -3.5% | yes |
| FG block rate | 1.8% | 1.8% | +2.7% | yes |
| Kickoff touchback rate (2025+ rules) | 19.2% | 18.1% | -5.4% | yes |
| Kickoff-return TDs per game (2025+) | 0.0222 | 0.0201 | -9.3% | yes |
| Onside kicks per game | 0.188 | 0.189 | +0.2% | yes |

### Pass rate by down and distance (real / simulated)

| Down | 1 to go | 2-3 to go | 4-6 to go | 7-10 to go | 11-15 to go | 16+ to go |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 23% / 22% | 35% / 33% | 39% / 33% | 51% / 51% | 64% / 63% | 77% / 73% |
| 2 | 33% / 31% | 40% / 39% | 53% / 53% | 70% / 70% | 81% / 76% | 85% / 84% |
| 3 | 26% / 25% | 70% / 69% | 91% / 92% | 95% / 94% | 93% / 92% | 84% / 85% |
| 4 | 27% / 28% | 88% / 87% | 95% / 94% | 96% / 98% | 95% / 99% | 99% / 100% |

Largest gap in cells with 400+ real and simulated plays: 5.6% points.

### Situational play: score margin x game clock (real / sim, real snap count)

Cells with 300+ real snaps are checked: ⚠ marks a dropback-rate gap over 8% points or a pace gap over 4 s. '–' = fewer than 60 snaps.

#### Dropback rate, all downs

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 66% / 66% <sub>3195</sub> | 87% / 86% <sub>502</sub> | 81% / 80% <sub>2548</sub> | 79% / 79% <sub>982</sub> | 68% / 70% <sub>607</sub> |
| down 9-16 | 61% / 60% <sub>7373</sub> | 85% / 84% <sub>1119</sub> | 78% / 78% <sub>2900</sub> | 93% / 93% <sub>1226</sub> | 96% / 96% <sub>713</sub> |
| down 1-8 | 59% / 60% <sub>19012</sub> | 81% / 80% <sub>2227</sub> | 62% / 63% <sub>3669</sub> | 74% / 74% <sub>1581</sub> | 87% / 86% <sub>2125</sub> |
| tied | 58% / 59% <sub>17014</sub> | 79% / 78% <sub>630</sub> | 60% / 61% <sub>1155</sub> | 62% / 60% <sub>386</sub> | 69% / 68% <sub>395</sub> |
| up 1-8 | 58% / 58% <sub>14108</sub> | 80% / 80% <sub>1978</sub> | 55% / 55% <sub>3421</sub> | 38% / 35% <sub>1308</sub> | 21% / 20% <sub>479</sub> |
| up 9-16 | 55% / 56% <sub>4916</sub> | 78% / 78% <sub>932</sub> | 46% / 46% <sub>2055</sub> | 24% / 23% <sub>693</sub> | 11% / 11% <sub>148</sub> |
| up 17+ | 52% / 53% <sub>2086</sub> | 72% / 72% <sub>265</sub> | 36% / 36% <sub>1605</sub> | 18% / 18% <sub>526</sub> | 14% / 11% <sub>148</sub> |

#### Dropback rate on 1st & 10

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 56% / 55% <sub>1268</sub> | 88% / 85% <sub>186</sub> | 77% / 77% <sub>977</sub> | 75% / 74% <sub>378</sub> | 59% / 63% <sub>210</sub> |
| down 9-16 | 50% / 49% <sub>2962</sub> | 85% / 82% <sub>439</sub> | 76% / 75% <sub>1117</sub> | 95% / 94% <sub>445</sub> | 97% / 96% <sub>245</sub> |
| down 1-8 | 47% / 48% <sub>7605</sub> | 82% / 79% <sub>839</sub> | 50% / 51% <sub>1427</sub> | 65% / 66% <sub>601</sub> | 90% / 87% <sub>758</sub> |
| tied | 48% / 47% <sub>6654</sub> | 83% / 81% <sub>233</sub> | 46% / 46% <sub>465</sub> | 46% / 44% <sub>132</sub> | 66% / 63% <sub>163</sub> |
| up 1-8 | 45% / 47% <sub>5627</sub> | 80% / 77% <sub>777</sub> | 38% / 39% <sub>1286</sub> | 13% / 13% <sub>463</sub> | 2% / 4% <sub>119</sub> |
| up 9-16 | 43% / 43% <sub>1995</sub> | 77% / 75% <sub>360</sub> | 27% / 28% <sub>784</sub> | 5% / 6% <sub>226</sub> | – |
| up 17+ | 38% / 40% <sub>864</sub> | 70% / 70% <sub>106</sub> | 18% / 20% <sub>582</sub> | 6% / 6% <sub>196</sub> | – |

#### Pace: game-clock seconds from a snap to the same offense's next snap (same drive)

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 30s / 29s <sub>2643</sub> | 11s / 10s <sub>382</sub> | 25s / 25s <sub>2176</sub> | 20s / 18s <sub>847</sub> | 20s / 18s <sub>443</sub> |
| down 9-16 | 32s / 31s <sub>6152</sub> | 12s / 11s <sub>846</sub> | 27s / 27s <sub>2474</sub> | 16s / 15s <sub>1059</sub> | 12s / 11s <sub>562</sub> |
| down 1-8 | 33s / 31s <sub>15780</sub> | 12s / 11s <sub>1718</sub> | 32s / 31s <sub>3106</sub> | 21s / 21s <sub>1378</sub> | 12s / 11s <sub>1677</sub> |
| tied | 33s / 32s <sub>14159</sub> | 12s / 12s <sub>484</sub> | 33s / 32s <sub>978</sub> | 25s / 23s <sub>309</sub> | 12s / 12s <sub>285</sub> |
| up 1-8 | 33s / 32s <sub>11585</sub> | 12s / 11s <sub>1528</sub> | 34s / 33s <sub>2845</sub> | 22s / 21s <sub>1068</sub> | 12s / 15s <sub>284</sub> |
| up 9-16 | 33s / 32s <sub>4058</sub> | 12s / 11s <sub>724</sub> | 35s / 34s <sub>1719</sub> | 21s / 18s <sub>545</sub> | 22s / 21s <sub>72</sub> |
| up 17+ | 34s / 33s <sub>1719</sub> | 14s / 12s <sub>193</sub> | 37s / 36s <sub>1311</sub> | 33s / 30s <sub>414</sub> | 36s / 32s <sub>60</sub> |

#### Team pass attempts by final margin (real / sim)

| Final margin | Share of team-games | Mean pass att | SD pass att | 40+ attempts | Mean dropbacks |
|---|---:|---:|---:|---:|---:|
| lost by 17+ | 14.0% / 12.5% | 33.7 / 33.7 | 7.7 / 6.2 | 22% / 18% | 38.9 / 39.0 |
| lost by 9-16 | 8.8% / 12.2% | 36.1 / 35.9 | 8.2 / 6.6 | 31% / 28% | 41.3 / 41.1 |
| lost by 1-8 | 27.1% / 25.0% | 35.2 / 35.4 | 7.8 / 6.4 | 28% / 25% | 39.8 / 40.2 |
| tied | 0.1% / 0.4% | – | – | – | – |
| won by 1-8 | 27.1% / 25.0% | 31.9 / 32.4 | 7.4 / 6.3 | 15% / 13% | 35.8 / 36.5 |
| won by 9-16 | 8.8% / 12.2% | 30.0 / 30.4 | 6.2 / 5.2 | 6% / 4% | 33.5 / 34.0 |
| won by 17+ | 14.0% / 12.5% | 28.8 / 29.7 | 6.2 / 5.1 | 5% / 3% | 32.0 / 33.0 |
| all | 100.0% / 100.0% | 32.8 / 33.2 | 7.8 / 6.5 | 19% / 16% | 37.1 / 37.6 |

Correlation of team pass attempts with final margin: real -0.24, sim -0.26. Sim margins are narrower than real (identical teams), so the band shares differ by design; compare the per-band means.

### End of half / game (real / sim)

Field-goal range = ball inside the opponent 40. 'A kick helps' = Q2 at any score, or Q4/OT down 3 or less or tied.

#### Kick, spike or play on 1st-3rd down in field-goal range when a kick helps (share of snaps)

| Clock at the snap | Timeout left | Kick | Spike | Play | Real snaps |
|---|---|---:|---:|---:|---:|
| 1-3 s | no | 80% / 81% | 15% / 15% | 4% / 5% | 112 |
| 1-3 s | yes | 97% / 94% | 0% / 3% | 3% / 4% | 35 |
| 4-7 s | no | 53% / 53% | 28% / 26% | 19% / 21% | 111 |
| 4-7 s | yes | 60% / 59% | 2% / 5% | 38% / 36% | 45 |
| 8-12 s | no | 10% / 10% | 13% / 12% | 77% / 78% | 99 |
| 8-12 s | yes | 1% / 2% | 5% / 5% | 94% / 93% | 83 |
| 13-20 s | no | 0% / 0% | 10% / 10% | 90% / 90% | 155 |
| 13-20 s | yes | 0% / 0% | 3% / 4% | 97% / 96% | 184 |

Time ran out with the offense in field-goal range (no kick) per game: real 0.047, sim 0.044; with a timeout still left: real 0.012, sim 0.023 (with a timeout left, it's the play itself that used up the last seconds).

#### After an in-bounds completion, offense needs the clock and has a timeout

| Clock at the completion's snap | Timeout | Next snap, no timeout | Period ended | Real plays |
|---|---:|---:|---:|---:|
| 1-10 s | 30% / 43% | 55% / 29% | 16% / 28% | 44 |
| 11-20 s | 28% / 33% | 67% / 57% | 5% / 10% | 137 |
| 21-30 s | 23% / 22% | 74% / 71% | 3% / 7% | 198 |
| 31-45 s | 20% / 20% | 80% / 76% | 1% / 4% | 352 |

#### Shot plays (offense needs the clock: one play left at 6 s or less, or no timeout with 7-20 s)

| Situation | Ball | Throws per game | Air yards | Thrown into end zone | Completion | Out of bounds (completions) |
|---|---|---:|---:|---:|---:|---:|
| one play left | in range | 0.053 / 0.079 | 13.6 / 19.1 | 65% / 68% | 28% / 27% | 25% / 24% |
| one play left | outside range | 0.156 / 0.045 | 22.5 / 23.4 | 13% / 7% | 42% / 42% | 26% / 25% |
| no timeout, 7-20 s | in range | 0.326 / 0.129 | 10.8 / 11.6 | 48% / 26% | 35% / 34% | 51% / 55% |
| no timeout, 7-20 s | outside range | 0.252 / 0.181 | 14.5 / 14.1 | 1% / 1% | 52% / 53% | 29% / 28% |

One play left outside range: real throws include Hail Marys; the sim's Hail Marys are a separate play (not in this row).

### Starting-QB exits by cause (real / sim, per team-game)

Real: 1515 team-games, 2023-25; the 117 games a backup started from kickoff are left out. 145 exits (starter's last snap, then the other QB threw 3+ passes). Margin and quarter are at the time he left.

| Cause | close (0-3) | one score (4-8) | two scores (9-16) | 17+ | All |
|---|---:|---:|---:|---:|---:|
| rest | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0119 / 0.0096 | 0.0119 / 0.0096 |
| injury | 0.0145 / 0.0197 | 0.0185 / 0.0175 | 0.0099 / 0.0123 | 0.0139 / 0.0057 | 0.0568 / 0.0551 |
| bench | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0040 / 0.0059 | 0.0231 / 0.0212 | 0.0271 / 0.0271 |
| all | 0.0145 / 0.0197 | 0.0185 / 0.0175 | 0.0139 / 0.0182 | 0.0488 / 0.0365 | 0.0957 / 0.0919 |

| Quarter | Q1 | Q2 | Q3 | Q4 | OT |
|---|---:|---:|---:|---:|---:|
| exits | 0.0079 / 0.0110 | 0.0165 / 0.0163 | 0.0271 / 0.0226 | 0.0442 / 0.0417 | 0.0000 / 0.0003 |

Share of exits in close games (0-3): real 15%, sim 21%. Close-game exits are all injuries in both.

Backup QB share of team pass attempts: real 3.66% (after a permanent exit; 4.16% counting brief relief appearances too), sim 3.72%.

### Not in the real-data table
- Onside recovery rate (sim): 7.0%
- Starting-QB exits per team-game (sim): 0.092

### Checks outside tolerance

- Spikes per team: real 0.133, sim 0.08148 (-38.7%, tolerance 35%)
- Snaps in last 2 min of Q2/Q4 per team: real 8.083, sim 8.894 (+10.0%, tolerance 10%)
