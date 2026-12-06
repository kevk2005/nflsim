# Game report: 2026 weeks 7-11, model before kickoff vs what happened (locked blind predictions, v2: availability input fix)

70 games. Unanchored = the model's own picture (no shift to the betting line); anchored = shifted so the mean score matches the closing spread / total (as live runs); sportsbook = nflverse closing moneylines, no-vig. Player and team lines below are the unanchored model. Ranges = the model's 25th-75th percentile.

## Summary

### Are the averages right? (unanchored, players who played)

| stat | slot | n | model mean | real mean | bias |
|---|---|---:|---:|---:|---:|
| pass_att | QB1 | 140 | 32.10 | 31.01 | +1.09 |
| pass_cmp | QB1 | 140 | 21.20 | 19.85 | +1.35 |
| pass_yds | QB1 | 140 | 235.69 | 226.45 | +9.24 |
| pass_td | QB1 | 140 | 1.47 | 1.47 | -0.01 |
| pass_int | QB1 | 140 | 0.72 | 0.72 | +0.00 |
| rush_att | QB1 | 140 | 4.26 | 3.28 | +0.98 |
| rush_att | RB1 | 140 | 13.99 | 14.59 | -0.59 |
| rush_att | RB2 | 134 | 6.03 | 6.46 | -0.43 |
| rush_att | WR1 | 140 | 0.21 | 0.20 | +0.01 |
| rush_att | WR2 | 139 | 0.21 | 0.18 | +0.03 |
| rush_att | WR3 | 139 | 0.18 | 0.16 | +0.02 |
| rush_att | TE1 | 140 | 0.07 | 0.12 | -0.05 |
| rush_yds | QB1 | 140 | 17.15 | 13.32 | +3.83 |
| rush_yds | RB1 | 140 | 59.65 | 61.45 | -1.80 |
| rush_yds | RB2 | 134 | 25.64 | 27.97 | -2.33 |
| rush_yds | WR1 | 140 | 1.12 | 1.01 | +0.11 |
| rush_yds | WR2 | 139 | 1.11 | 1.77 | -0.66 |
| rush_yds | WR3 | 139 | 0.96 | 0.75 | +0.21 |
| rush_yds | TE1 | 140 | 0.36 | 0.23 | +0.13 |
| rush_td | QB1 | 140 | 0.17 | 0.16 | +0.01 |
| rush_td | RB1 | 140 | 0.49 | 0.49 | -0.01 |
| rush_td | RB2 | 134 | 0.20 | 0.22 | -0.03 |
| rush_td | WR1 | 140 | 0.01 | 0.00 | +0.01 |
| rush_td | WR2 | 139 | 0.01 | 0.01 | -0.00 |
| rush_td | WR3 | 139 | 0.01 | 0.00 | +0.01 |
| rush_td | TE1 | 140 | 0.00 | 0.01 | -0.01 |
| targets | RB1 | 140 | 3.60 | 3.20 | +0.40 |
| targets | RB2 | 134 | 1.91 | 1.93 | -0.02 |
| targets | WR1 | 140 | 7.12 | 6.96 | +0.15 |
| targets | WR2 | 139 | 5.68 | 5.01 | +0.67 |
| targets | WR3 | 139 | 3.83 | 3.50 | +0.33 |
| targets | TE1 | 140 | 5.47 | 4.54 | +0.93 |
| rec | RB1 | 140 | 2.68 | 2.51 | +0.18 |
| rec | RB2 | 134 | 1.42 | 1.53 | -0.11 |
| rec | WR1 | 140 | 4.48 | 4.40 | +0.08 |
| rec | WR2 | 139 | 3.54 | 3.01 | +0.53 |
| rec | WR3 | 139 | 2.41 | 2.06 | +0.35 |
| rec | TE1 | 140 | 3.88 | 3.11 | +0.77 |
| rec_yds | RB1 | 140 | 20.92 | 18.91 | +2.01 |
| rec_yds | RB2 | 134 | 10.93 | 13.54 | -2.60 |
| rec_yds | WR1 | 140 | 60.35 | 58.94 | +1.41 |
| rec_yds | WR2 | 139 | 47.72 | 38.61 | +9.11 |
| rec_yds | WR3 | 139 | 29.15 | 25.53 | +3.62 |
| rec_yds | TE1 | 140 | 39.55 | 33.94 | +5.61 |
| rec_td | RB1 | 140 | 0.14 | 0.14 | -0.01 |
| rec_td | RB2 | 134 | 0.07 | 0.04 | +0.03 |
| rec_td | WR1 | 140 | 0.38 | 0.36 | +0.03 |
| rec_td | WR2 | 139 | 0.29 | 0.22 | +0.07 |
| rec_td | WR3 | 139 | 0.16 | 0.17 | -0.00 |
| rec_td | TE1 | 140 | 0.26 | 0.21 | +0.04 |
| td | QB1 | 140 | 0.17 | 0.16 | +0.01 |
| td | RB1 | 140 | 0.62 | 0.64 | -0.01 |
| td | RB2 | 134 | 0.27 | 0.26 | +0.00 |
| td | WR1 | 140 | 0.40 | 0.36 | +0.04 |
| td | WR2 | 139 | 0.30 | 0.24 | +0.07 |
| td | WR3 | 139 | 0.18 | 0.17 | +0.01 |
| td | TE1 | 140 | 0.26 | 0.23 | +0.03 |

| team stat | n | model mean | real mean | bias |
|---|---:|---:|---:|---:|
| dropbacks | 140 | 37.3 | 36.1 | +1.2 |
| rush_att | 140 | 25.2 | 26.5 | -1.3 |
| total_yds | 140 | 341.1 | 333.1 | +8.0 |
| sacks | 140 | 2.6 | 2.5 | +0.0 |
| turnovers | 140 | 1.2 | 1.2 | -0.0 |

### Are the ranges right? Share of real values inside the model's range

Should be about 50% for 25-75 and 80% for 10-90. Players: mid-PIT (discrete stats). Teams: real value within the stored quantiles, inclusive, so small-count stats (sacks, turnovers) read high. TDs (mostly 0 / 1) read high by construction; their calibration is in the props report.

| stat | n | inside 25-75 | inside 10-90 |
|---|---:|---:|---:|
| pass_att (main slots) | 140 | 48% | 81% |
| pass_cmp (main slots) | 140 | 47% | 76% |
| pass_yds (main slots) | 140 | 45% | 77% |
| pass_td (main slots) | 140 | 46% | 85% |
| pass_int (main slots) | 140 | 63% | 92% |
| rush_att (QB1/RB1/RB2) | 414 | 50% | 80% |
| rush_yds (QB1/RB1/RB2) | 414 | 44% | 80% |
| targets (RB1/RB2/WR1/WR2/WR3/TE1) | 832 | 52% | 81% |
| rec (RB1/RB2/WR1/WR2/WR3/TE1) | 832 | 51% | 82% |
| rec_yds (RB1/RB2/WR1/WR2/WR3/TE1) | 832 | 49% | 80% |
| td (main slots) | 972 | 78% | 93% |
| team dropbacks | 140 | 56% | 81% |
| team rush_att | 140 | 54% | 82% |
| team total_yds | 140 | 51% | 77% |
| team sacks | 140 | 69% | 88% |
| team turnovers | 140 | 90% | 96% |

### Are the win chances right?

Both teams of every game (each game counted twice, once per side). Ties count as half a win.

| win chance | games x sides | unanchored model: won | sportsbook: games x sides | sportsbook: won |
|---|---:|---:|---:|---:|
| 0%-20% | 2 | 0% (avg 17%) | 10 | 10% (avg 16%) |
| 20%-35% | 21 | 10% (avg 30%) | 27 | 19% (avg 29%) |
| 35%-50% | 47 | 40% (avg 43%) | 32 | 31% (avg 41%) |
| 50%-65% | 47 | 60% (avg 57%) | 34 | 68% (avg 59%) |
| 65%-80% | 21 | 90% (avg 70%) | 27 | 81% (avg 71%) |
| 80%-100% | 2 | 100% (avg 83%) | 10 | 90% (avg 84%) |

- unanchored model: Brier 0.197, log loss 0.580 (home side, 70 games)
- anchored model: Brier 0.184, log loss 0.550 (home side, 70 games)
- sportsbook: Brier 0.179, log loss 0.538 (home side, 70 games)

## Games

### Week 7: NE at CHI (2026_07_NE_CHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CHI win chance | 52% | 61% | 58% | won |
| score CHI-NE | 24.7-24.0 | 27.0-23.2 | spread +3.0, total 50.5 | 30-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CHI | 39 [33-44] / **39** | 26 [21-31] / **29** | 357 [303-410] / **406.0** | 2.6 [1-4] / **3.0** | 1.2 [0-2] / **0.0** |
| NE | 39 [34-44] / **35** | 25 [20-29] / **17** | 347 [297-397] / **380.0** | 2.5 [1-4] / **2.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CHI | Caleb Williams | QB1 | 100% | 21.9 32.8 243 1.5 0.7 [196-290 yds] / **22 33 308 2 0** | 5.1 23 0.20 [10-33 yds] / **5 18 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 14.3 62 0.51 [36-83 yds] / **22 78 1** | 3.8 2.8 21 0.16 [6-30 yds] / **4 4 12 0** |
| CHI | Roschon Johnson | RB2 | 94% |  | 6.3 28 0.20 [8-38 yds] / **2 13 0** | 2.5 1.9 15 0.09 [0-22 yds] / **0 0 0 0** |
| CHI | Rome Odunze | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.7 4.3 58 0.38 [29-82 yds] / **5 4 69 0** |
| CHI | Luther Burden III | WR2 | 96% |  | 1.2 6 0.08 [0-10 yds] / **1 7 0** | 6.3 4.0 55 0.34 [27-78 yds] / **4 4 130 1** |
| CHI | Kalif Raymond | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.1 2.6 32 0.16 [9-47 yds] / **2 0 0 0** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-8 yds] / **0 0 0 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.03 [0-6 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 4.3 43 0.31 [22-58 yds] / **12 7 69 1** |
| CHI | Cole Kmet | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.10 [0-20 yds] / **3 3 28 0** |
| CHI | Sam Roush | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |
| NE | Drake Maye | QB1 | 100% | 21.8 32.7 241 1.6 0.7 [197-287 yds] / **24 31 321 2 1** | 5.0 23 0.22 [10-32 yds] / **4 26 1** |  |
| NE | Rhamondre Stevenson | RB1 | 96% |  | 10.2 44 0.36 [20-60 yds] / **6 22 0** | 3.8 2.8 22 0.16 [6-32 yds] / **5 5 93 1** |
| NE | TreVeyon Henderson | RB2 | 96% |  | 7.2 31 0.23 [12-43 yds] / **3 9 0** | 1.7 1.3 10 0.06 [0-15 yds] / **2 2 14 0** |
| NE | Corey Kiner | RB3 | 100% |  | 3.7 16 0.13 [0-22 yds] / **4 13 0** | 0.6 0.5 3 0.02 [0-1 yds] / **0 0 0 0** |
| NE | A.J. Brown | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.9 4.9 66 0.43 [37-90 yds] / **6 3 48 0** |
| NE | Efton Chism III | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.1 2.6 34 0.21 [13-49 yds] / **1 1 16 0** |
| NE | DeMario Douglas | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.4 39 0.22 [15-58 yds] / **4 3 23 0** |
| NE | Kyle Williams | WR4 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.06 [0-17 yds] / **1 0 0 0** |
| NE | Hunter Henry | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.7 4.1 42 0.31 [19-59 yds] / **7 7 71 0** |
| NE | Eli Raridon | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.8 18 0.12 [0-27 yds] / **4 3 56 1** |
| NE | Cameron Latu | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **0 0 0 0** |

### Week 7: PIT at NO (2026_07_PIT_NO)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NO win chance | 49% | 36% | 41% | lost |
| score NO-PIT | 21.9-21.9 | 19.3-23.2 | spread -3.0, total 43.5 | 10-16 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NO | 37 [31-42] / **41** | 25 [21-30] / **17** | 330 [285-377] / **281.0** | 2.7 [1-4] / **2.0** | 1.2 [0-2] / **1.0** |
| PIT | 38 [33-43] / **34** | 24 [19-28] / **28** | 332 [280-384] / **345.0** | 2.7 [1-4] / **3.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NO | Tyler Shough | QB1 | 100% | 20.6 31.8 228 1.3 0.7 [186-273 yds] / **30 38 278 1 1** | 5.0 19 0.24 [7-27 yds] / **3 7 0** |  |
| NO | Kendre Miller | RB1 | 96% |  | 10.9 45 0.35 [23-60 yds] / **8 6 0** | 1.6 1.2 10 0.06 [0-14 yds] / **5 3 22 0** |
| NO | Alvin Kamara | RB2 | 96% |  | 7.2 31 0.23 [11-43 yds] / **6 5 0** | 3.1 2.3 17 0.08 [4-25 yds] / **7 7 57 0** |
| NO | CJ Donaldson | RB3 | 100% |  | 3.2 14 0.10 [0-19 yds] / **0 0 0** | 0.9 0.6 5 0.03 [0-7 yds] / **0 0 0 0** |
| NO | Devaughn Vele | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.1 53 0.31 [26-74 yds] / **5 5 54 1** |
| NO | Chris Olave | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.7 4.8 64 0.36 [35-88 yds] / **10 6 56 0** |
| NO | Bryce Lance | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.12 [6-39 yds] / **2 2 12 0** |
| NO | Barion Brown | WR4 | 100% |  | 0.5 3 0.03 [0-3 yds] / **0 0 0** | 0.4 0.2 3 0.01 [0-0 yds] / **3 3 57 0** |
| NO | Cedric Tillman | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-12 yds] / **0 0 0 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.4 34 0.22 [15-48 yds] / **3 1 7 0** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 13 0.08 [0-21 yds] / **2 2 11 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-15 yds] / **1 1 2 0** |
| PIT | Aaron Rodgers | QB1 | 100% | 21.6 33.4 237 1.3 0.8 [196-283 yds] / **19 30 212 1 0** | 2.8 8 0.07 [0-13 yds] / **3 6 0** |  |
| PIT | Jaylen Warren | RB1 | 97% |  | 14.6 61 0.50 [36-79 yds] / **18 101 0** | 4.7 3.4 26 0.14 [10-37 yds] / **4 3 36 0** |
| PIT | Rico Dowdle | RB2 | 65% |  | 7.0 28 0.22 [10-40 yds] / **9 41 0** | 3.1 2.3 18 0.09 [3-27 yds] / **6 6 45 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.2 0.1 1 0.00 [0-0 yds] / **0 0 0 0** |
| PIT | DK Metcalf | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.4 5.2 69 0.40 [37-94 yds] / **6 2 56 0** |
| PIT | Germie Bernard | WR2 | 97% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 7.1 4.3 58 0.30 [29-83 yds] / **5 3 27 0** |
| PIT | Brandon Smith | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.9 1.8 23 0.10 [3-34 yds] / **2 2 24 0** |
| PIT | Brandon Johnson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.2 3 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | Kaden Wetjen | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-0 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 3.1 31 0.16 [11-46 yds] / **1 1 4 1** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 3.4 2.3 22 0.14 [6-30 yds] / **4 2 20 0** |
| PIT | Robert Tonyan | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-5 yds] / **0 0 0 0** |

### Week 7: CIN at BAL (2026_07_CIN_BAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BAL win chance | 52% | 42% | 41% | lost |
| score BAL-CIN | 24.1-23.2 | 22.0-24.3 | spread -3.0, total 46.5 | 13-35 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BAL | 36 [31-41] / **40** | 28 [23-32] / **27** | 347 [298-395] / **359.0** | 2.3 [1-3] / **4.0** | 1.1 [0-2] / **1.0** |
| CIN | 39 [34-43] / **32** | 22 [17-26] / **20** | 341 [287-392] / **357.0** | 2.4 [1-3] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BAL | Tyler Huntley | QB1 | 100% | 20.1 30.3 227 1.4 0.7 [185-272 yds] / **23 34 298 1 1** | 5.7 27 0.29 [12-39 yds] / **3 12 0** |  |
| BAL | Derrick Henry | RB1 | 96% |  | 18.4 79 0.66 [51-101 yds] / **17 45 0** | 2.2 1.6 13 0.08 [0-19 yds] / **2 1 4 0** |
| BAL | Justice Hill | RB2 | 96% |  | 3.6 15 0.11 [0-19 yds] / **3 7 0** | 2.5 1.9 14 0.09 [1-21 yds] / **4 3 26 0** |
| BAL | Rasheen Ali | RB3 | 100% |  | 0.8 4 0.02 [0-0 yds] / **4 19 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| BAL | Zay Flowers | WR1 | 96% |  | 0.6 4 0.04 [0-4 yds] / **0 0 0** | 7.9 5.0 68 0.44 [38-92 yds] / **11 8 137 1** |
| BAL | Rashod Bateman | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 31 0.18 [10-44 yds] / **4 2 33 0** |
| BAL | Devontez Walker | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.6 20 0.11 [0-33 yds] / **0 0 0 0** |
| BAL | Ja'Kobi Lane | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.3 16 0.09 [0-25 yds] / **5 3 25 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.05 [0-8 yds] / **1 1 15 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.9 3.6 38 0.23 [16-52 yds] / **4 3 23 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.08 [0-17 yds] / **0 0 0 0** |
| CIN | Joe Burrow | QB1 | 100% | 22.3 33.8 251 1.6 0.8 [204-301 yds] / **22 30 292 4 0** | 3.3 12 0.13 [2-18 yds] / **2 12 0** |  |
| CIN | Chase Brown | RB1 | 96% |  | 12.6 54 0.46 [29-72 yds] / **11 39 0** | 4.6 3.4 27 0.17 [10-39 yds] / **5 4 19 0** |
| CIN | Samaje Perine | RB2 | 95% |  | 5.7 25 0.20 [7-35 yds] / **4 16 1** | 2.1 1.6 12 0.07 [0-19 yds] / **0 0 0 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.2 5 0.05 [0-5 yds] / **3 6 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Tee Higgins | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.8 65 0.41 [35-90 yds] / **7 6 148 1** |
| CIN | Ja'Marr Chase | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.3 4.6 61 0.38 [31-86 yds] / **7 5 62 1** |
| CIN | Dohnte Meyers | WR3 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.5 2.2 28 0.17 [5-41 yds] / **2 0 0 0** |
| CIN | Mitchell Tinsley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 14 0.08 [0-20 yds] / **1 1 7 0** |
| CIN | Colbie Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-11 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.5 25 0.18 [8-38 yds] / **1 1 6 1** |
| CIN | Drew Sample | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 12 0.09 [0-18 yds] / **2 2 24 1** |

Played but not expected by the model (3+ attempts / carries / targets): Erick All (CIN TE: 0 att, 0 car, 3 tgt, 26 yds), Josh Cuevas (BAL TE: 0 att, 0 car, 3 tgt, 35 yds)

### Week 7: CLE at TEN (2026_07_CLE_TEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| TEN win chance | 45% | 48% | 46% | lost |
| score TEN-CLE | 19.9-21.0 | 18.3-18.9 | spread -1.5, total 36.5 | 24-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| TEN | 36 [30-41] / **33** | 27 [22-32] / **30** | 305 [254-353] / **322.0** | 3.0 [2-4] / **1.0** | 1.3 [0-2] / **2.0** |
| CLE | 38 [32-43] / **38** | 25 [20-30] / **29** | 317 [272-363] / **491.0** | 2.7 [1-4] / **1.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| TEN | Cam Ward | QB1 | 100% | 18.6 29.8 204 1.0 0.8 [161-246 yds] / **20 31 181 0 1** | 3.8 15 0.15 [5-22 yds] / **2 5 0** |  |
| TEN | Tony Pollard | RB1 | 96% |  | 16.7 65 0.48 [39-86 yds] / **25 129 3** | 3.0 2.1 16 0.08 [4-24 yds] / **3 3 26 0** |
| TEN | Michael Carter | RB2 | 96% |  | 6.6 26 0.16 [8-37 yds] / **3 7 0** | 1.8 1.3 10 0.04 [0-15 yds] / **1 1 7 0** |
| TEN | Julius Chestnut | RB3 | 100% |  | 1.2 5 0.03 [0-4 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| TEN | Carnell Tate | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.9 4.8 61 0.31 [33-83 yds] / **7 5 69 0** |
| TEN | Wan'Dale Robinson | WR2 | 96% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 7.2 4.3 54 0.29 [29-73 yds] / **6 4 7 0** |
| TEN | Elic Ayomanor | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.2 25 0.10 [7-37 yds] / **7 3 44 0** |
| TEN | Chimere Dike | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-11 yds] / **0 0 0 0** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.5 25 0.15 [9-36 yds] / **4 3 24 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 12 0.06 [0-19 yds] / **2 1 4 0** |
| TEN | David Martin-Robinson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.02 [0-5 yds] / **0 0 0 0** |
| CLE | Deshaun Watson | QB1 | 100% | 20.3 31.6 212 1.1 0.8 [173-254 yds] / **25 36 308 0 1** | 5.6 24 0.21 [11-34 yds] / **3 19 1** |  |
| CLE | Quinshon Judkins | RB1 | 96% |  | 13.2 55 0.42 [31-74 yds] / **17 96 2** | 3.7 2.8 20 0.11 [6-29 yds] / **1 1 8 0** |
| CLE | Jaleel McLaughlin | RB2 | 96% |  | 3.8 15 0.12 [2-22 yds] / **0 0 0** | 1.9 1.4 10 0.05 [0-15 yds] / **0 0 0 0** |
| CLE | Dylan Sampson | RB3 | 100% |  | 2.5 10 0.08 [0-13 yds] / **6 45 0** | 0.9 0.7 5 0.03 [0-7 yds] / **3 3 32 0** |
| CLE | Michael Burton | FB | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 3.9 49 0.27 [23-67 yds] / **8 3 27 0** |
| CLE | KC Concepcion | WR2 | 96% |  | 0.8 4 0.05 [0-7 yds] / **3 23 0** | 5.4 3.2 40 0.19 [17-57 yds] / **10 8 129 0** |
| CLE | Jerry Jeudy | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.7 2.9 33 0.16 [11-49 yds] / **4 4 21 0** |
| CLE | Isaiah Bond | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.06 [0-15 yds] / **0 0 0 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.8 37 0.20 [17-53 yds] / **9 6 91 0** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 7 0.06 [0-11 yds] / **0 0 0 0** |
| CLE | Carsen Ryan (expected, did not play) | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.2 0.2 2 0.01 [0-0 yds] / **did not play** |

### Week 7: IND at MIN (2026_07_IND_MIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIN win chance | 61% | 69% | 73% | won |
| score MIN-IND | 22.5-18.9 | 23.1-17.1 | spread +6.5, total 41.5 | 16-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIN | 36 [31-41] / **29** | 26 [22-31] / **27** | 327 [278-376] / **277.0** | 2.4 [1-3] / **3.0** | 1.2 [0-2] / **0.0** |
| IND | 35 [30-40] / **27** | 26 [21-30] / **33** | 294 [245-344] / **218.0** | 2.9 [2-4] / **4.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIN | Kyler Murray | QB1 | 100% | 20.0 30.2 217 1.3 0.7 [175-261 yds] / **14 24 150 1 0** | 4.8 20 0.18 [8-29 yds] / **5 39 0** |  |
| MIN | Aaron Jones | RB1 | 96% |  | 15.8 66 0.48 [39-90 yds] / **8 26 0** | 4.1 3.0 23 0.15 [9-33 yds] / **1 1 0 0** |
| MIN | Jordan Mason | RB2 | 74% |  | 7.4 31 0.25 [12-44 yds] / **15 68 0** | 1.2 0.9 7 0.05 [0-10 yds] / **2 0 0 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.9 4 0.04 [0-1 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.02 [0-0 yds] / **1 0 0 0** |
| MIN | Jordan Addison | WR1 | 97% |  | 0.3 1 0.03 [0-0 yds] / **1 3 0** | 6.2 4.0 53 0.32 [26-73 yds] / **3 2 20 0** |
| MIN | Jauan Jennings | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 27 0.18 [7-42 yds] / **3 2 34 0** |
| MIN | Justin Jefferson | WR3 | 98% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 5.8 3.6 42 0.19 [17-59 yds] / **7 4 44 0** |
| MIN | Tai Felton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.07 [0-17 yds] / **1 0 0 0** |
| MIN | Myles Price | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.04 [0-14 yds] / **0 0 0 0** |
| MIN | T.J. Hockenson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.3 33 0.22 [14-47 yds] / **5 4 35 1** |
| MIN | Ben Yurosek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.06 [0-13 yds] / **0 0 0 0** |
| MIN | Gavin Bartholomew | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 13 0.09 [0-19 yds] / **1 1 17 0** |
| IND | Daniel Jones | QB1 | 100% | 18.1 29.7 196 1.0 0.8 [154-239 yds] / **13 22 108 0 1** | 4.1 17 0.15 [6-25 yds] / **4 13 0** |  |
| IND | Jonathan Taylor | RB1 | 97% |  | 16.0 65 0.45 [38-84 yds] / **18 95 1** | 3.4 2.5 18 0.08 [5-28 yds] / **3 2 15 0** |
| IND | Seth McGowan | RB2 | 95% |  | 3.4 13 0.09 [1-19 yds] / **11 46 0** | 0.9 0.7 5 0.02 [0-8 yds] / **1 1 2 0** |
| IND | DJ Giddens (expected, did not play) | RB3 | 100% |  | 2.5 10 0.07 [0-14 yds] / **did not play** | 0.6 0.4 3 0.02 [0-3 yds] / **did not play** |
| IND | Josh Downs | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.3 3.8 49 0.25 [23-68 yds] / **4 2 18 0** |
| IND | Laquon Treadwell | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.6 32 0.18 [11-49 yds] / **2 2 19 0** |
| IND | Keenan Allen | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 3.8 43 0.21 [18-61 yds] / **3 3 31 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.06 [0-16 yds] / **0 0 0 0** |
| IND | Deion Burks | WR5 | 100% |  | 0.6 3 0.03 [0-2 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-9 yds] / **1 1 11 0** |
| IND | Will Mallory | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.2 22 0.11 [6-33 yds] / **3 0 0 0** |
| IND | Mo Alie-Cox | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 7 0.05 [0-11 yds] / **2 0 0 0** |

### Week 7: MIA at NYJ (2026_07_MIA_NYJ)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYJ win chance | 55% | 64% | 66% | lost |
| score NYJ-MIA | 22.8-21.2 | 22.0-18.3 | spread +3.5, total 39.5 | 25-28 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYJ | 35 [30-40] / **33** | 25 [20-30] / **20** | 328 [276-375] / **378.0** | 2.4 [1-3] / **2.0** | 1.1 [0-2] / **1.0** |
| MIA | 33 [28-38] / **28** | 30 [25-35] / **39** | 322 [271-372] / **362.0** | 2.3 [1-3] / **2.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYJ | Geno Smith | QB1 | 100% | 20.0 30.5 225 1.4 0.7 [179-270 yds] / **23 30 287 3 1** | 3.9 14 0.13 [3-21 yds] / **2 0 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 16.8 72 0.60 [44-95 yds] / **17 104 0** | 2.6 2.0 15 0.09 [1-23 yds] / **7 6 30 0** |
| NYJ | Isaiah Davis | RB2 | 96% |  | 4.6 19 0.15 [4-27 yds] / **1 5 0** | 1.0 0.7 5 0.03 [0-8 yds] / **3 3 49 0** |
| NYJ | Garrett Wilson | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.3 58 0.36 [30-80 yds] / **3 2 26 0** |
| NYJ | Adonai Mitchell | WR2 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 5.6 3.5 49 0.28 [20-70 yds] / **3 0 0 0** |
| NYJ | Tim Patrick | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.9 22 0.11 [3-33 yds] / **0 0 0 0** |
| NYJ | Omar Cooper Jr. | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 16 0.09 [0-25 yds] / **5 5 115 1** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.7 27 0.19 [10-41 yds] / **6 5 62 2** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.1 1.4 14 0.10 [0-21 yds] / **1 1 6 0** |
| MIA | Malik Willis | QB1 | 100% | 17.2 27.1 195 1.1 0.7 [152-238 yds] / **14 21 208 2 0** | 6.0 28 0.22 [12-40 yds] / **8 37 1** |  |
| MIA | Ollie Gordon II | RB1 | 96% |  | 14.2 58 0.43 [34-76 yds] / **25 103 1** | 1.8 1.3 10 0.07 [0-14 yds] / **3 1 0 0** |
| MIA | Jaylen Wright | RB2 | 96% |  | 5.9 25 0.18 [7-36 yds] / **6 8 0** | 0.6 0.4 3 0.02 [0-2 yds] / **1 0 0 0** |
| MIA | Kaytron Allen (expected, did not play) | RB3 | 100% |  | 3.1 13 0.08 [0-17 yds] / **did not play** | 0.2 0.2 1 0.00 [0-0 yds] / **did not play** |
| MIA | DJ Herman | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 5 0.03 [0-6 yds] / **0 0 0 0** |
| MIA | Caleb Douglas | WR1 | 96% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 5.1 3.1 41 0.25 [17-60 yds] / **3 2 70 2** |
| MIA | Malik Washington | WR2 | 97% |  | 1.5 8 0.09 [0-13 yds] / **2 8 0** | 5.9 3.6 49 0.28 [22-68 yds] / **3 3 27 0** |
| MIA | Chris Bell | WR3 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.12 [6-38 yds] / **4 3 25 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.3 16 0.08 [0-24 yds] / **1 0 0 0** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.8 28 0.16 [10-40 yds] / **5 5 86 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 9 0.06 [0-15 yds] / **0 0 0 0** |

### Week 7: NYG at HOU (2026_07_NYG_HOU)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| HOU win chance | 65% | 76% | 80% | lost |
| score HOU-NYG | 24.5-19.0 | 26.3-17.2 | spread +10.0, total 42.5 | 21-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| HOU | 37 [32-41] / **30** | 24 [19-28] / **25** | 346 [294-399] / **237.0** | 2.3 [1-3] / **1.0** | 1.2 [0-2] / **0.0** |
| NYG | 37 [32-42] / **30** | 25 [20-30] / **34** | 300 [248-352] / **420.0** | 3.2 [2-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| HOU | C.J. Stroud | QB1 | 100% | 21.4 32.1 243 1.5 0.7 [196-293 yds] / **17 28 153 2 0** | 5.0 18 0.15 [6-26 yds] / **2 4 0** |  |
| HOU | Woody Marks | RB1 | 97% |  | 16.1 69 0.59 [43-92 yds] / **19 66 0** | 3.2 2.4 18 0.13 [4-28 yds] / **1 1 15 0** |
| HOU | Dare Ogunbowale | RB2 | 95% |  | 1.5 7 0.06 [0-8 yds] / **0 0 0** | 0.7 0.5 4 0.03 [0-5 yds] / **0 0 0 0** |
| HOU | Nico Collins | WR1 | 97% |  | 0.6 3 0.04 [0-3 yds] / **0 0 0** | 7.3 4.6 63 0.40 [33-83 yds] / **5 2 6 0** |
| HOU | Marvin Harrison Jr. | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.5 33 0.18 [10-48 yds] / **4 1 6 1** |
| HOU | Jaylin Noel | WR3 | 98% |  | 0.8 5 0.06 [0-6 yds] / **0 0 0** | 3.7 2.3 27 0.16 [7-41 yds] / **2 2 -3 0** |
| HOU | Xavier Hutchinson | WR4 | 100% |  | 0.4 2 0.03 [0-1 yds] / **2 12 0** | 2.7 1.8 22 0.11 [0-33 yds] / **6 3 17 1** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.8 39 0.27 [18-56 yds] / **6 5 45 0** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.4 13 0.09 [0-21 yds] / **0 0 0 0** |
| NYG | J.J. McCarthy | QB1 | 100% | 19.8 31.4 208 1.0 0.8 [166-250 yds] / **20 28 252 0 0** | 4.1 17 0.16 [5-25 yds] / **1 1 0** |  |
| NYG | Cam Skattebo | RB1 | 96% |  | 13.5 53 0.36 [31-70 yds] / **17 124 1** | 2.3 1.6 12 0.06 [0-18 yds] / **1 1 -3 0** |
| NYG | Devin Singletary | RB2 | 96% |  | 5.6 23 0.15 [5-32 yds] / **5 41 1** | 1.7 1.2 9 0.05 [0-14 yds] / **3 3 14 0** |
| NYG | Tyrone Tracy Jr. | RB3 | 100% |  | 3.2 12 0.08 [0-18 yds] / **6 15 1** | 1.1 0.8 6 0.03 [0-9 yds] / **1 1 2 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.01 [0-5 yds] / **0 0 0 0** |
| NYG | Malik Nabers | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.5 5.2 66 0.32 [37-90 yds] / **9 7 111 0** |
| NYG | Malachi Fields | WR2 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.6 2.7 35 0.20 [12-52 yds] / **5 4 83 0** |
| NYG | Darnell Mooney | WR3 | 97% |  | 0.3 1 0.01 [0-0 yds] / **1 3 0** | 3.2 1.8 21 0.09 [2-31 yds] / **3 1 4 0** |
| NYG | Charlie Jones | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-7 yds] / **0 0 0 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 5.2 50 0.26 [27-67 yds] / **4 2 12 0** |
| NYG | Chris Manhertz | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 5 0.03 [0-7 yds] / **0 0 0 0** |
| NYG | Thomas Fidone II | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.03 [0-9 yds] / **1 1 29 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jameis Winston (NYG QB: 0 att, 4 car, 0 tgt, 4 yds)

### Week 7: SF at ATL (2026_07_SF_ATL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ATL win chance | 44% | 38% | 42% | won |
| score ATL-SF | 23.2-24.8 | 23.9-27.8 | spread -2.5, total 49.5 | 29-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ATL | 36 [30-40] / **34** | 27 [22-31] / **26** | 340 [289-392] / **298.0** | 2.5 [1-4] / **0.0** | 1.2 [0-2] / **0.0** |
| SF | 38 [33-42] / **41** | 23 [19-27] / **23** | 354 [302-406] / **400.0** | 2.2 [1-3] / **2.0** | 1.0 [0-2] / **4.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ATL | Michael Penix Jr. | QB1 | 100% | 20.3 31.0 229 1.4 0.8 [186-275 yds] / **25 34 213 3 0** | 4.0 16 0.14 [5-23 yds] / **5 -1 0** |  |
| ATL | Bijan Robinson | RB1 | 96% |  | 22.7 97 0.84 [65-123 yds] / **20 63 0** | 4.9 3.6 28 0.16 [11-39 yds] / **5 5 59 0** |
| ATL | Drake London | WR1 | 96% |  | 0.9 4 0.05 [0-0 yds] / **0 0 0** | 9.6 6.0 80 0.51 [48-107 yds] / **10 7 66 1** |
| ATL | Jahan Dotson | WR2 | 95% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.3 3.2 43 0.24 [18-62 yds] / **3 1 6 0** |
| ATL | Zachariah Branch | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **1 8 0** | 2.4 1.5 18 0.10 [0-28 yds] / **2 1 9 0** |
| ATL | Chris Blair | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.04 [0-10 yds] / **1 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.9 42 0.24 [19-59 yds] / **5 5 22 1** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 3 0** | 1.7 1.2 12 0.09 [0-18 yds] / **1 1 9 0** |
| SF | Brock Purdy | QB1 | 100% | 23.2 33.2 248 1.7 0.6 [200-296 yds] / **27 40 288 1 2** | 4.7 20 0.19 [7-28 yds] / **2 5 0** |  |
| SF | Christian McCaffrey | RB1 | 96% |  | 12.2 56 0.41 [30-74 yds] / **7 39 1** | 7.2 5.5 44 0.31 [21-61 yds] / **7 6 61 0** |
| SF | Kaelon Black | RB2 | 95% |  | 5.9 27 0.19 [9-38 yds] / **12 63 1** | 1.3 1.0 8 0.06 [0-11 yds] / **3 1 -4 0** |
| SF | Jordan James | RB3 | 100% |  | 1.8 7 0.07 [0-10 yds] / **1 6 0** | 0.2 0.2 1 0.01 [0-0 yds] / **1 1 11 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 9 0.06 [0-11 yds] / **3 3 11 1** |
| SF | Jordan Watkins | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.4 34 0.25 [11-50 yds] / **6 3 56 0** |
| SF | Brandin Cooks | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 31 0.19 [8-45 yds] / **3 1 13 0** |
| SF | Christian Kirk | WR3 | 84% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.7 32 0.20 [9-45 yds] / **0 0 0 0** |
| SF | Jacob Cowing | WR4 | 100% |  | 0.3 1 0.02 [0-0 yds] / **1 10 0** | 1.5 0.9 12 0.08 [0-17 yds] / **5 3 38 0** |
| SF | Brandon Aiyuk (expected, did not play) | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **did not play** | 1.2 0.8 11 0.07 [0-14 yds] / **did not play** |
| SF | George Kittle | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 6.3 66 0.45 [37-87 yds] / **10 8 88 0** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-21 yds] / **1 1 14 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.04 [0-6 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Khalil Herbert (ATL RB: 0 att, 2 car, 1 tgt, 28 yds)

### Week 7: TB at CAR (2026_07_TB_CAR)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CAR win chance | 56% | 55% | 60% | lost |
| score CAR-TB | 25.1-23.0 | 23.2-21.1 | spread +3.0, total 44.5 | 13-43 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CAR | 40 [34-45] / **38** | 23 [19-28] / **18** | 361 [314-412] / **266.0** | 2.6 [1-4] / **5.0** | 1.3 [0-2] / **3.0** |
| TB | 38 [32-42] / **11** | 27 [22-31] / **47** | 338 [283-392] / **325.0** | 2.6 [1-4] / **0.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CAR | Bryce Young | QB1 | 100% | 22.6 34.4 262 1.7 0.8 [215-311 yds] / **14 27 163 1 2** | 3.9 16 0.14 [4-24 yds] / **1 9 0** |  |
| CAR | Chuba Hubbard | RB1 | 97% |  | 17.5 74 0.67 [47-96 yds] / **7 33 0** | 3.5 2.6 20 0.13 [4-32 yds] / **5 4 27 0** |
| CAR | Trevor Etienne | RB2 | 95% |  | 1.7 7 0.05 [0-8 yds] / **6 8 0** | 0.3 0.3 2 0.01 [0-0 yds] / **2 2 17 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 0.9 4 0.02 [0-2 yds] / **3 23 1** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.8 5.6 74 0.51 [42-100 yds] / **6 4 40 0** |
| CAR | Jalen Coker | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.8 64 0.40 [34-87 yds] / **4 1 9 0** |
| CAR | Brycen Tremayne | WR3 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.0 2.5 32 0.19 [9-46 yds] / **1 0 0 0** |
| CAR | John Metchie III | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 2.3 1.4 18 0.11 [0-27 yds] / **4 2 20 0** |
| CAR | David Moore | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.04 [0-6 yds] / **1 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.8 29 0.23 [10-41 yds] / **2 1 8 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.1 21 0.15 [2-31 yds] / **2 1 50 1** |
| TB | Baker Mayfield | QB1 | 100% | 20.7 31.7 225 1.4 0.7 [180-272 yds] / **7 11 64 1 0** | 4.4 20 0.16 [7-30 yds] / **1 1 0** |  |
| TB | Bucky Irving | RB1 | 96% |  | 16.4 69 0.53 [40-92 yds] / **24 106 2** | 3.8 2.8 21 0.13 [6-32 yds] / **2 1 4 0** |
| TB | Kenny Gainwell | RB2 | 96% |  | 4.1 17 0.13 [2-24 yds] / **14 88 0** | 3.1 2.3 17 0.11 [4-26 yds] / **0 0 0 0** |
| TB | Sean Tucker | RB3 | 100% |  | 2.7 11 0.09 [0-14 yds] / **7 52 1** | 0.3 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| TB | Chris Godwin Jr. | WR1 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 6.8 4.2 55 0.36 [28-76 yds] / **5 4 27 0** |
| TB | Ted Hurst III | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.0 41 0.21 [16-58 yds] / **1 0 0 0** |
| TB | David Sills | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 28 0.16 [7-41 yds] / **0 0 0 0** |
| TB | Tez Johnson | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 14 0** | 1.6 1.0 12 0.07 [0-17 yds] / **2 2 33 1** |
| TB | Kameron Johnson | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-8 yds] / **0 0 0 0** |
| TB | Cade Otton | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 4.2 42 0.29 [20-59 yds] / **1 0 0 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 9 0.06 [0-14 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Kenny Pickett (CAR QB: 4 att, 1 car, 0 tgt, 62 yds)

### Week 7: DEN at ARI (2026_07_DEN_ARI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ARI win chance | 49% | 39% | 33% | lost |
| score ARI-DEN | 22.1-22.5 | 20.3-24.4 | spread -4.5, total 44.5 | 16-30 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ARI | 37 [32-42] / **53** | 26 [21-31] / **24** | 333 [285-385] / **353.0** | 2.8 [2-4] / **3.0** | 1.3 [0-2] / **0.0** |
| DEN | 36 [31-40] / **32** | 26 [21-30] / **24** | 332 [281-382] / **379.0** | 2.4 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ARI | Jacoby Brissett | QB1 | 100% | 20.7 32.0 230 1.3 0.8 [188-272 yds] / **27 48 272 1 0** | 4.9 19 0.20 [6-29 yds] / **7 16 0** |  |
| ARI | Tyler Allgeier | RB1 | 97% |  | 12.7 52 0.43 [27-70 yds] / **8 19 0** | 2.1 1.6 12 0.06 [0-19 yds] / **3 3 30 0** |
| ARI | Bam Knight | RB2 | 96% |  | 9.3 39 0.28 [16-53 yds] / **7 48 0** | 1.3 1.0 8 0.05 [0-11 yds] / **5 3 15 0** |
| ARI | Michael Wilson | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **2 11 0** | 8.0 5.0 65 0.38 [37-87 yds] / **8 4 55 0** |
| ARI | Kendrick Bourne | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.9 3.0 39 0.20 [16-56 yds] / **6 3 9 0** |
| ARI | Jalen Brooks | WR3 | 96% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 3.1 1.9 22 0.11 [4-33 yds] / **6 1 35 0** |
| ARI | Reggie Virgil | WR4 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.04 [0-12 yds] / **0 0 0 0** |
| ARI | Trey McBride | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.7 6.1 62 0.36 [37-82 yds] / **13 10 111 1** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 11 0.09 [0-17 yds] / **3 3 17 0** |
| ARI | Teagan Quitoriano | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |
| DEN | Bo Nix | QB1 | 100% | 20.8 31.6 227 1.3 0.7 [180-274 yds] / **15 29 222 1 0** | 4.5 18 0.21 [7-25 yds] / **7 73 1** |  |
| DEN | J.K. Dobbins | RB1 | 95% |  | 12.0 51 0.41 [27-69 yds] / **6 23 1** | 2.3 1.7 14 0.07 [0-20 yds] / **0 0 0 0** |
| DEN | RJ Harvey | RB2 | 96% |  | 5.0 22 0.16 [5-30 yds] / **3 6 0** | 4.1 3.1 24 0.13 [7-34 yds] / **2 2 54 1** |
| DEN | Jonah Coleman | RB3 | 100% |  | 4.5 19 0.15 [2-27 yds] / **9 54 0** | 1.4 1.0 8 0.04 [0-12 yds] / **2 2 15 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| DEN | Courtland Sutton | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.7 3.6 49 0.30 [22-68 yds] / **5 3 45 0** |
| DEN | Jaylen Waddle | WR2 | 97% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.3 3.9 53 0.27 [27-71 yds] / **7 4 48 0** |
| DEN | Troy Franklin | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.8 1.7 21 0.11 [1-32 yds] / **2 0 0 0** |
| DEN | Marvin Mims Jr. | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 3 0** | 1.7 1.0 13 0.06 [0-19 yds] / **2 2 53 0** |
| DEN | Lil'Jordan Humphrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 11 0.06 [0-16 yds] / **1 1 5 0** |
| DEN | Evan Engram | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.6 25 0.17 [8-38 yds] / **3 1 2 0** |
| DEN | Adam Trautman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.07 [0-18 yds] / **1 0 0 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 10 0.06 [0-16 yds] / **0 0 0 0** |

### Week 7: GB at DET (2026_07_GB_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 60% | 62% | 63% | won |
| score DET-GB | 29.6-26.2 | 30.3-26.0 | spread +3.5, total 55.5 | 20-17 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 40 [35-45] / **33** | 24 [19-29] / **32** | 402 [349-457] / **416.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |
| GB | 42 [37-47] / **46** | 21 [16-25] / **19** | 372 [314-432] / **324.0** | 2.7 [1-4] / **1.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 24.5 35.5 290 2.2 0.7 [241-347 yds] / **22 32 303 2 0** | 2.7 7 0.11 [0-11 yds] / **2 -1 0** |  |
| DET | Jahmyr Gibbs | RB1 | 96% |  | 18.3 83 0.77 [52-107 yds] / **29 116 0** | 5.8 4.5 37 0.29 [14-53 yds] / **6 5 27 0** |
| DET | Sione Vaki | RB2 | 97% |  | 3.8 18 0.16 [1-24 yds] / **1 5 0** | 1.3 1.0 9 0.09 [0-11 yds] / **0 0 0 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 1.1 5 0.05 [0-2 yds] / **0 0 0** | 0.2 0.2 1 0.02 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.3 4.1 60 0.45 [29-83 yds] / **9 5 91 2** |
| DET | Amon-Ra St. Brown | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **1 -1 0** | 9.6 6.2 89 0.70 [55-119 yds] / **11 9 153 0** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.5 31 0.20 [8-46 yds] / **2 1 10 0** |
| DET | DeAndre Carter | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.03 [0-0 yds] / **0 0 0 0** |
| DET | Tay Martin | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 6 0.05 [0-6 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.9 5.1 55 0.41 [28-74 yds] / **2 1 18 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 13 0.11 [0-20 yds] / **0 0 0 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.05 [0-8 yds] / **1 1 4 0** |
| GB | Jordan Love | QB1 | 100% | 25.1 37.1 283 1.9 0.8 [230-336 yds] / **27 45 274 2 1** | 2.8 11 0.10 [0-16 yds] / **0 0 0** |  |
| GB | Josh Jacobs | RB1 | 95% |  | 9.0 39 0.39 [19-54 yds] / **11 36 0** | 3.4 2.6 20 0.15 [4-31 yds] / **7 5 55 1** |
| GB | Pierre Strong | RB2 | 96% |  | 5.5 24 0.21 [7-35 yds] / **0 0 0** | 3.7 2.8 22 0.16 [5-33 yds] / **0 0 0 0** |
| GB | MarShawn Lloyd | RB3 | 100% |  | 3.9 17 0.14 [2-24 yds] / **6 20 0** | 1.6 1.2 10 0.06 [0-13 yds] / **2 2 15 0** |
| GB | Christian Watson | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.2 4.6 65 0.42 [33-91 yds] / **8 5 57 0** |
| GB | Matthew Golden | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.2 5.3 73 0.47 [40-100 yds] / **12 6 39 0** |
| GB | Savion Williams | WR3 | 97% |  | 0.6 3 0.05 [0-4 yds] / **2 4 0** | 3.0 1.9 23 0.15 [2-34 yds] / **3 3 47 0** |
| GB | Bo Melton | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 10 0.06 [0-14 yds] / **2 1 4 0** |
| GB | J. Michael Sturdivant | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 8 0.06 [0-10 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.1 4.3 45 0.31 [21-63 yds] / **6 4 48 1** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 11 0.09 [0-16 yds] / **1 0 0 0** |

### Week 7: LA at LV (2026_07_LA_LV)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LV win chance | 39% | 37% | 38% | lost |
| score LV-LA | 22.4-25.9 | 21.2-25.8 | spread -3.5, total 49.5 | 21-35 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LV | 40 [35-46] / **49** | 22 [18-26] / **17** | 335 [281-388] / **350.0** | 3.1 [2-4] / **2.0** | 1.3 [0-2] / **0.0** |
| LA | 39 [34-44] / **30** | 23 [18-28] / **35** | 364 [310-416] / **389.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LV | Kirk Cousins | QB1 | 100% | 23.8 35.4 250 1.4 0.8 [206-300 yds] / **26 44 295 2 0** | 2.3 5 0.07 [0-9 yds] / **3 6 0** |  |
| LV | Ashton Jeanty | RB1 | 95% |  | 15.8 66 0.53 [40-86 yds] / **8 15 0** | 5.2 3.9 30 0.18 [11-42 yds] / **8 8 61 1** |
| LV | Mike Washington Jr. | RB2 | 34% |  | 5.0 19 0.16 [5-28 yds] / **6 27 0** | 1.1 0.8 6 0.04 [0-9 yds] / **1 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 2.4 10 0.09 [0-12 yds] / **0 0 0** | 0.9 0.7 5 0.03 [0-7 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.7 3 0.02 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **1 1 13 0** |
| LV | Tre Tucker | WR1 | 95% |  | 0.6 3 0.04 [0-1 yds] / **0 0 0** | 6.5 4.1 54 0.33 [27-74 yds] / **12 5 103 1** |
| LV | Jalen Nailor | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.6 2.9 37 0.19 [13-55 yds] / **5 2 14 0** |
| LV | Cody White | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 23 0.11 [4-35 yds] / **3 1 4 0** |
| LV | Dareke Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-6 yds] / **0 0 0 0** |
| LV | Malik Benson | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.06 [0-15 yds] / **1 0 0 0** |
| LV | Brock Bowers | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.1 6.4 65 0.39 [38-88 yds] / **8 6 73 0** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 27 0.17 [9-38 yds] / **3 3 32 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.04 [0-12 yds] / **1 1 8 0** |
| LA | Matthew Stafford | QB1 | 100% | 24.4 35.4 269 1.8 0.7 [222-313 yds] / **23 29 195 3 1** | 2.8 6 0.08 [0-11 yds] / **3 -3 0** |  |
| LA | Kyren Williams | RB1 | 95% |  | 13.4 59 0.50 [35-77 yds] / **16 99 1** | 6.8 5.2 43 0.31 [18-61 yds] / **2 2 22 0** |
| LA | Blake Corum | RB2 | 96% |  | 7.4 33 0.28 [11-46 yds] / **17 93 1** | 2.5 1.9 15 0.10 [0-22 yds] / **1 1 8 0** |
| LA | Dean Connors (expected, did not play) | RB3 | 100% |  | 0.9 4 0.02 [0-0 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| LA | Puka Nacua | WR1 | 52% |  | 0.6 3 0.03 [0-4 yds] / **2 10 0** | 10.9 7.0 98 0.66 [59-132 yds] / **10 8 68 1** |
| LA | Konata Mumpfield | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 2.9 41 0.27 [14-60 yds] / **2 1 15 0** |
| LA | Tutu Atwell | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.5 19 0.12 [0-30 yds] / **0 0 0 0** |
| LA | Jordan Whittington | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 10 0.07 [0-12 yds] / **0 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.8 4.9 51 0.35 [26-71 yds] / **3 2 14 0** |
| LA | Colby Parkinson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.3 23 0.16 [3-34 yds] / **6 5 48 0** |
| LA | Davis Allen | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.11 [0-16 yds] / **5 4 20 2** |

Played but not expected by the model (3+ attempts / carries / targets): Mike Washington Jr. (LV RB: 0 att, 6 car, 1 tgt, 27 yds)

### Week 7: KC at SEA (2026_07_KC_SEA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SEA win chance | 49% | 59% | 59% | won |
| score SEA-KC | 22.4-22.7 | 23.3-20.1 | spread +3.0, total 43.5 | 20-3 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SEA | 37 [32-42] / **30** | 24 [19-28] / **41** | 332 [282-386] / **410.0** | 2.8 [1-4] / **0.0** | 1.2 [0-2] / **1.0** |
| KC | 38 [33-43] / **36** | 25 [20-30] / **16** | 339 [288-388] / **213.0** | 2.5 [1-3] / **1.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SEA | Sam Darnold | QB1 | 100% | 21.4 32.5 240 1.4 0.7 [196-284 yds] / **20 28 257 1 1** | 3.0 9 0.08 [0-15 yds] / **2 17 0** |  |
| SEA | Emanuel Wilson | RB1 | 97% |  | 13.7 56 0.47 [31-74 yds] / **24 100 1** | 1.9 1.4 11 0.06 [0-16 yds] / **1 1 15 0** |
| SEA | George Holani | RB2 | 97% |  | 5.3 22 0.16 [5-31 yds] / **5 11 0** | 2.3 1.7 13 0.08 [0-19 yds] / **2 1 12 0** |
| SEA | Velus Jones Jr. | RB3 | 100% |  | 2.2 9 0.09 [0-12 yds] / **5 8 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| SEA | Brady Russell | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **2 13 0** | 10.3 6.5 84 0.47 [51-111 yds] / **12 9 150 1** |
| SEA | Cooper Kupp | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.4 44 0.25 [19-62 yds] / **2 2 20 0** |
| SEA | Rashid Shaheed | WR3 | 97% |  | 0.6 3 0.04 [0-4 yds] / **0 0 0** | 4.7 2.9 34 0.17 [11-49 yds] / **3 2 1 0** |
| SEA | Tory Horton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 13 0.06 [0-19 yds] / **1 0 0 0** |
| SEA | AJ Barner | TE1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **3 4 0** | 5.1 3.6 37 0.25 [17-52 yds] / **5 4 42 0** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.06 [0-11 yds] / **1 1 17 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.04 [0-7 yds] / **0 0 0 0** |
| KC | Patrick Mahomes | QB1 | 100% | 21.2 32.3 232 1.3 0.7 [187-279 yds] / **19 33 165 0 1** | 4.5 20 0.16 [7-29 yds] / **2 14 0** |  |
| KC | Kenneth Walker III | RB1 | 96% |  | 17.4 73 0.62 [45-96 yds] / **14 36 0** | 4.5 3.3 26 0.15 [10-37 yds] / **5 4 21 0** |
| KC | Emmett Johnson | RB2 | 95% |  | 4.1 18 0.16 [2-26 yds] / **0 0 0** | 1.9 1.4 11 0.05 [0-16 yds] / **3 2 17 0** |
| KC | Xavier Worthy | WR1 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 7.2 4.5 61 0.34 [30-84 yds] / **6 3 11 0** |
| KC | Jalen Royals | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.4 33 0.17 [9-48 yds] / **2 0 0 0** |
| KC | Andrew Armstrong | WR3 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.8 2.4 29 0.17 [7-43 yds] / **2 1 3 0** |
| KC | Cyrus Allen | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-8 yds] / **2 1 18 0** |
| KC | Travis Kelce | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.4 4.5 45 0.29 [22-65 yds] / **8 4 44 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.7 16 0.10 [0-24 yds] / **3 3 44 0** |

### Week 7: DAL at PHI (2026_07_DAL_PHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PHI win chance | 49% | 37% | 34% | lost |
| score PHI-DAL | 24.2-24.9 | 20.3-24.2 | spread -4.5, total 43.5 | 21-38 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PHI | 40 [35-45] / **38** | 25 [20-30] / **25** | 352 [300-405] / **321.0** | 2.8 [1-4] / **2.0** | 1.3 [0-2] / **1.0** |
| DAL | 40 [34-45] / **28** | 23 [19-28] / **38** | 357 [298-413] / **416.0** | 2.7 [1-4] / **0.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PHI | Tanner McKee | QB1 | 100% | 23.5 35.2 250 1.5 0.8 [206-300 yds] / **23 35 211 1 1** | 3.6 12 0.15 [2-18 yds] / **1 1 0** |  |
| PHI | Dameon Pierce | RB1 | 96% |  | 15.4 65 0.60 [36-89 yds] / **14 47 1** | 5.2 3.9 29 0.16 [12-42 yds] / **1 1 1 0** |
| PHI | Saquon Barkley | RB2 | 72% |  | 8.5 35 0.28 [14-51 yds] / **7 62 1** | 2.9 2.2 17 0.11 [3-25 yds] / **2 2 9 0** |
| PHI | Makai Lemon | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.5 4.7 63 0.40 [33-86 yds] / **8 7 67 1** |
| PHI | Darius Cooper | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 5.1 3.2 43 0.25 [18-59 yds] / **3 1 17 0** |
| PHI | Marquise Brown | WR3 | 96% |  | 0.8 4 0.04 [0-4 yds] / **0 0 0** | 2.9 1.8 20 0.12 [0-31 yds] / **5 2 30 0** |
| PHI | Elijah Moore | WR4 | 100% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-9 yds] / **2 2 16 0** |
| PHI | Britain Covey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-5 yds] / **0 0 0 0** |
| PHI | Dallas Goedert | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.7 5.5 55 0.35 [30-75 yds] / **7 5 48 0** |
| PHI | Johnny Mundt | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 12 0.09 [0-18 yds] / **0 0 0 0** |
| DAL | Dak Prescott | QB1 | 100% | 22.4 34.5 260 1.6 0.8 [212-310 yds] / **15 27 212 3 0** | 3.7 14 0.13 [4-21 yds] / **2 8 0** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 16.5 70 0.68 [41-94 yds] / **25 155 1** | 3.5 2.6 20 0.14 [5-31 yds] / **0 0 0 0** |
| DAL | Tyler Goodson | RB2 | 96% |  | 3.4 15 0.11 [0-21 yds] / **10 38 0** | 1.3 0.9 7 0.05 [0-9 yds] / **0 0 0 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **1 3 0** | 0.5 0.4 3 0.01 [0-1 yds] / **0 0 0 0** |
| DAL | George Pickens | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.8 65 0.42 [34-91 yds] / **6 4 57 1** |
| DAL | CeeDee Lamb | WR2 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 9.0 5.5 75 0.46 [43-100 yds] / **12 5 74 2** |
| DAL | Ryan Flournoy | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.5 41 0.23 [16-58 yds] / **4 4 70 0** |
| DAL | Jonathan Mingo | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-10 yds] / **1 0 0 0** |
| DAL | Camden Brown (expected, did not play) | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **did not play** | 1.2 0.8 10 0.06 [0-13 yds] / **did not play** |
| DAL | Jake Ferguson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 30 0.22 [10-45 yds] / **1 0 0 0** |
| DAL | Brevyn Spann-Ford | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.07 [0-16 yds] / **2 2 11 0** |
| DAL | Luke Schoonmaker | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 6 0.04 [0-7 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Elijah Mitchell (PHI RB: 0 att, 3 car, 4 tgt, 34 yds)

### Week 8: CAR at GB (2026_08_CAR_GB)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| GB win chance | 62% | 60% | 63% | won |
| score GB-CAR | 27.3-23.0 | 26.0-22.5 | spread +3.5, total 47.5 | 27-19 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| GB | 41 [35-46] / **41** | 23 [18-27] / **26** | 379 [323-431] / **354.0** | 2.5 [1-4] / **0.0** | 1.2 [0-2] / **2.0** |
| CAR | 40 [35-46] / **46** | 24 [19-29] / **23** | 345 [292-396] / **258.0** | 2.9 [2-4] / **6.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| GB | Jordan Love | QB1 | 100% | 24.9 36.3 279 2.0 0.7 [230-328 yds] / **30 41 288 3 1** | 3.3 10 0.12 [0-16 yds] / **0 0 0** |  |
| GB | Josh Jacobs | RB1 | 97% |  | 9.8 44 0.40 [21-60 yds] / **21 39 1** | 4.2 3.3 26 0.17 [8-37 yds] / **6 6 13 1** |
| GB | MarShawn Lloyd | RB2 | 96% |  | 6.1 27 0.24 [9-39 yds] / **3 7 0** | 2.5 1.9 15 0.12 [0-22 yds] / **1 1 9 0** |
| GB | Pierre Strong | RB3 | 100% |  | 3.9 18 0.15 [0-26 yds] / **1 2 0** | 2.3 1.7 14 0.09 [0-20 yds] / **0 0 0 0** |
| GB | Matthew Golden | WR1 | 77% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 8.5 5.4 76 0.58 [41-101 yds] / **13 7 79 1** |
| GB | Christian Watson | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.8 5.0 68 0.45 [38-91 yds] / **10 8 113 0** |
| GB | Savion Williams | WR3 | 97% |  | 1.0 5 0.07 [0-7 yds] / **1 18 0** | 3.5 2.2 28 0.18 [5-44 yds] / **2 1 5 0** |
| GB | Bo Melton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.07 [0-11 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.5 4.8 49 0.37 [24-68 yds] / **6 6 53 1** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.09 [0-15 yds] / **0 0 0 0** |
| GB | Josh Whyle | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.7 6 0.04 [0-9 yds] / **0 0 0 0** |
| CAR | Bryce Young | QB1 | 100% | 21.8 34.2 245 1.4 0.9 [197-296 yds] / **23 41 209 1 1** | 3.8 15 0.13 [4-23 yds] / **0 0 0** |  |
| CAR | Chuba Hubbard | RB1 | 96% |  | 15.5 64 0.56 [39-84 yds] / **22 81 1** | 3.8 2.7 21 0.14 [5-31 yds] / **8 7 38 0** |
| CAR | Trevor Etienne | RB2 | 95% |  | 3.4 15 0.14 [1-21 yds] / **1 1 0** | 1.3 1.0 7 0.04 [0-10 yds] / **0 0 0 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 2.2 8 0.07 [0-11 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.4 5.1 68 0.42 [35-93 yds] / **11 6 58 0** |
| CAR | Jalen Coker | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.3 57 0.33 [28-80 yds] / **5 2 36 1** |
| CAR | Brycen Tremayne | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 25 0.12 [4-37 yds] / **1 1 11 0** |
| CAR | John Metchie III | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.4 17 0.09 [0-26 yds] / **3 3 14 0** |
| CAR | David Moore | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-8 yds] / **0 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.7 28 0.19 [9-41 yds] / **3 1 19 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.0 19 0.12 [3-28 yds] / **2 1 11 0** |

### Week 8: ARI at DAL (2026_08_ARI_DAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DAL win chance | 65% | 75% | 74% | lost |
| score DAL-ARI | 29.3-24.7 | 32.4-23.2 | spread +7.0, total 54.5 | 30-33 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DAL | 39 [33-44] / **37** | 25 [20-29] / **38** | 396 [337-454] / **262.0** | 2.1 [1-3] / **4.0** | 1.1 [0-2] / **0.0** |
| ARI | 40 [35-45] / **50** | 25 [20-29] / **27** | 361 [303-412] / **467.0** | 2.8 [1-4] / **5.0** | 1.2 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DAL | Dak Prescott | QB1 | 100% | 23.3 34.0 286 2.1 0.7 [237-337 yds] / **19 29 195 1 0** | 3.8 13 0.12 [2-20 yds] / **7 20 1** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 16.7 74 0.74 [45-98 yds] / **24 56 0** | 3.2 2.5 20 0.17 [4-31 yds] / **2 1 1 0** |
| DAL | Tyler Goodson | RB2 | 96% |  | 5.0 23 0.20 [5-31 yds] / **7 14 0** | 1.2 1.0 8 0.07 [0-11 yds] / **2 2 19 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-0 yds] / **0 0 0 0** |
| DAL | CeeDee Lamb | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 10.7 6.9 100 0.76 [59-132 yds] / **11 7 58 0** |
| DAL | George Pickens | WR2 | 75% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.7 5.1 72 0.57 [38-100 yds] / **4 2 48 0** |
| DAL | Ryan Flournoy | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **1 3 0** | 6.3 4.1 53 0.33 [23-77 yds] / **4 3 38 1** |
| DAL | Jonathan Mingo | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.06 [0-12 yds] / **0 0 0 0** |
| DAL | Camden Brown | WR5 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 0.7 0.5 6 0.04 [0-3 yds] / **0 0 0 0** |
| DAL | Jake Ferguson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 3.0 33 0.25 [11-48 yds] / **0 0 0 0** |
| DAL | Brevyn Spann-Ford | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 15 0.13 [0-22 yds] / **5 4 31 0** |
| ARI | Jacoby Brissett | QB1 | 100% | 23.4 35.0 257 1.6 0.8 [210-304 yds] / **10 23 119 0 1** | 4.2 17 0.21 [5-25 yds] / **3 7 0** |  |
| ARI | Jeremiyah Love | RB1 | 96% |  | 10.9 47 0.35 [24-66 yds] / **9 23 0** | 2.6 2.0 15 0.09 [0-24 yds] / **0 0 0 0** |
| ARI | Tyler Allgeier | RB2 | 96% |  | 6.6 29 0.22 [9-42 yds] / **11 147 1** | 2.4 1.8 13 0.09 [0-20 yds] / **5 5 44 1** |
| ARI | Bam Knight | RB3 | 100% |  | 3.9 17 0.13 [0-24 yds] / **3 8 0** | 1.5 1.1 8 0.05 [0-12 yds] / **2 1 10 0** |
| ARI | Michael Wilson | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **1 17 0** | 8.3 5.2 71 0.43 [39-100 yds] / **15 8 111 1** |
| ARI | Kendrick Bourne | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.3 44 0.31 [19-62 yds] / **2 1 29 0** |
| ARI | Reggie Virgil | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.4 18 0.11 [0-26 yds] / **2 0 0 0** |
| ARI | Simi Fehoko | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-0 yds] / **1 1 17 0** |
| ARI | Devin Duvernay | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **2 2 14 0** |
| ARI | Trey McBride | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.8 7.0 72 0.47 [42-97 yds] / **8 7 72 1** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 15 0.10 [0-22 yds] / **4 2 10 0** |
| ARI | Teagan Quitoriano | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-16 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Gardner Minshew (ARI QB: 23 att, 0 car, 0 tgt, 188 yds)

### Week 8: ATL at TB (2026_08_ATL_TB)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| TB win chance | 55% | 60% | 54% | won |
| score TB-ATL | 22.1-20.6 | 21.8-19.5 | spread +2.5, total 42.5 | 16-0 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| TB | 34 [29-38] / **5** | 28 [23-33] / **55** | 331 [283-380] / **323.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| ATL | 34 [29-39] / **25** | 25 [20-30] / **28** | 312 [265-360] / **224.0** | 2.4 [1-3] / **0.0** | 1.2 [0-2] / **4.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| TB | Baker Mayfield | QB1 | 100% | 19.1 28.8 212 1.3 0.7 [172-257 yds] / **0 3 0 0 0** | 4.3 18 0.16 [6-27 yds] / **4 14 0** |  |
| TB | Bucky Irving | RB1 | 96% |  | 17.7 75 0.57 [47-95 yds] / **27 170 1** | 3.6 2.7 21 0.14 [6-31 yds] / **0 0 0 0** |
| TB | Kenny Gainwell | RB2 | 73% |  | 5.3 23 0.16 [5-32 yds] / **25 140 0** | 2.5 1.8 15 0.09 [0-21 yds] / **1 0 0 0** |
| TB | Sean Tucker | RB3 | 100% |  | 2.9 12 0.08 [0-18 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| TB | Chris Godwin Jr. | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.6 4.2 56 0.33 [29-78 yds] / **1 0 0 0** |
| TB | Ted Hurst III | WR2 | 95% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.7 37 0.22 [13-54 yds] / **1 0 0 0** |
| TB | Tez Johnson | WR3 | 96% |  | 0.5 3 0.05 [0-0 yds] / **0 0 0** | 3.1 2.0 23 0.14 [4-35 yds] / **0 0 0 0** |
| TB | David Sills | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 11 0.05 [0-17 yds] / **0 0 0 0** |
| TB | Kameron Johnson | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.03 [0-9 yds] / **0 0 0 0** |
| TB | Cade Otton | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.8 39 0.25 [19-56 yds] / **0 0 0 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-14 yds] / **0 0 0 0** |
| ATL | Michael Penix Jr. | QB1 | 100% | 19.0 29.6 209 1.2 0.7 [164-252 yds] / **8 24 125 0 4** | 3.4 14 0.10 [4-20 yds] / **5 11 0** |  |
| ATL | Bijan Robinson | RB1 | 95% |  | 17.9 76 0.58 [49-100 yds] / **19 76 0** | 4.4 3.2 24 0.13 [9-34 yds] / **1 0 0 0** |
| ATL | Khalil Herbert | RB2 | 96% |  | 4.2 18 0.14 [2-25 yds] / **4 12 0** | 1.0 0.8 6 0.03 [0-9 yds] / **1 1 3 0** |
| ATL | Drake London | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.0 4.9 65 0.37 [36-87 yds] / **6 1 8 0** |
| ATL | Jahan Dotson | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.5 34 0.19 [12-48 yds] / **5 2 95 0** |
| ATL | Olamide Zaccheaus | WR3 | 78% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.9 22 0.10 [3-33 yds] / **2 1 4 0** |
| ATL | Zachariah Branch | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.05 [0-12 yds] / **0 0 0 0** |
| ATL | Chris Blair | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 9 0.03 [0-12 yds] / **0 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.4 34 0.21 [13-49 yds] / **5 2 6 0** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.4 1.0 9 0.06 [0-14 yds] / **2 0 0 0** |

### Week 8: BAL at BUF (2026_08_BAL_BUF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BUF win chance | 61% | 53% | 59% | won |
| score BUF-BAL | 29.4-25.9 | 27.8-26.7 | spread +3.0, total 54.5 | 36-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BUF | 37 [32-42] / **37** | 26 [21-30] / **39** | 396 [339-453] / **428.0** | 1.8 [1-3] / **1.0** | 1.0 [0-2] / **2.0** |
| BAL | 38 [33-43] / **31** | 25 [20-29] / **18** | 369 [316-424] / **145.0** | 2.2 [1-3] / **4.0** | 1.2 [0-2] / **3.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BUF | Josh Allen | QB1 | 100% | 22.3 31.8 270 2.1 0.6 [221-320 yds] / **21 34 289 2 1** | 6.7 30 0.46 [14-41 yds] / **7 30 1** |  |
| BUF | James Cook | RB1 | 96% |  | 16.2 75 0.61 [46-98 yds] / **21 80 1** | 3.2 2.5 22 0.16 [4-32 yds] / **3 2 21 0** |
| BUF | Ty Johnson | RB2 | 96% |  | 1.8 9 0.06 [0-10 yds] / **4 4 0** | 2.8 2.2 19 0.16 [2-28 yds] / **3 3 19 0** |
| BUF | Ray Davis | RB3 | 100% |  | 1.7 8 0.05 [0-9 yds] / **6 30 0** | 0.7 0.6 5 0.06 [0-5 yds] / **0 0 0 0** |
| BUF | Keon Coleman | WR1 | 98% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 5.9 3.9 57 0.43 [26-81 yds] / **3 1 4 0** |
| BUF | Khalil Shakir | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 6.4 4.2 61 0.45 [28-84 yds] / **6 5 64 0** |
| BUF | DJ Moore | WR3 | 76% |  | 0.5 3 0.04 [0-2 yds] / **1 4 0** | 4.8 3.2 43 0.31 [15-63 yds] / **7 4 82 1** |
| BUF | Josh Palmer | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 16 0.10 [0-24 yds] / **1 0 0 0** |
| BUF | Greg Dortch | WR5 | 100% |  | 0.5 3 0.04 [0-3 yds] / **0 0 0** | 1.1 0.7 9 0.06 [0-12 yds] / **0 0 0 0** |
| BUF | Dalton Kincaid | TE1 | 70% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 4.1 44 0.37 [20-63 yds] / **6 4 86 1** |
| BUF | Dawson Knox | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.2 1.6 16 0.16 [0-25 yds] / **2 1 6 0** |
| BAL | Tyler Huntley | QB1 | 100% | 21.9 32.6 256 1.9 0.7 [204-307 yds] / **2 4 0 0 0** | 4.6 21 0.21 [8-29 yds] / **0 0 0** |  |
| BAL | Derrick Henry | RB1 | 96% |  | 16.6 75 0.59 [46-98 yds] / **11 53 1** | 2.2 1.7 13 0.10 [0-19 yds] / **2 2 7 0** |
| BAL | Justice Hill | RB2 | 97% |  | 3.2 14 0.13 [0-20 yds] / **3 15 0** | 2.8 2.2 19 0.13 [3-28 yds] / **8 4 20 0** |
| BAL | Rasheen Ali | RB3 | 100% |  | 1.4 7 0.05 [0-6 yds] / **2 5 0** | 0.4 0.3 3 0.03 [0-0 yds] / **0 0 0 0** |
| BAL | Zay Flowers | WR1 | 97% |  | 0.5 2 0.03 [0-1 yds] / **0 0 0** | 8.6 5.6 77 0.55 [41-107 yds] / **5 0 0 0** |
| BAL | Rashod Bateman | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.7 38 0.28 [13-56 yds] / **3 1 22 0** |
| BAL | Ja'Kobi Lane | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.8 35 0.25 [11-51 yds] / **1 1 13 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 11 0.07 [0-15 yds] / **0 0 0 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.05 [0-7 yds] / **0 0 0 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.5 37 0.26 [17-52 yds] / **4 3 14 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 13 0.10 [0-18 yds] / **1 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Joe Fagnano (BAL QB: 21 att, 3 car, 0 tgt, 94 yds)

### Week 8: CLE at PIT (2026_08_CLE_PIT)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PIT win chance | 58% | 64% | 64% | won |
| score PIT-CLE | 22.2-20.2 | 20.9-16.8 | spread +3.5, total 38.5 | 27-6 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PIT | 36 [31-41] / **25** | 25 [20-29] / **33** | 324 [276-372] / **361.0** | 2.7 [1-4] / **1.0** | 1.1 [0-2] / **1.0** |
| CLE | 37 [32-42] / **50** | 25 [20-30] / **14** | 309 [259-358] / **320.0** | 2.9 [2-4] / **8.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PIT | Aaron Rodgers | QB1 | 100% | 21.1 32.0 228 1.3 0.7 [186-270 yds] / **13 25 172 0 1** | 3.0 9 0.10 [0-14 yds] / **0 0 0** |  |
| PIT | Jaylen Warren | RB1 | 95% |  | 13.7 57 0.47 [31-78 yds] / **17 143 1** | 4.4 3.2 25 0.13 [10-34 yds] / **2 1 0 0** |
| PIT | Rico Dowdle | RB2 | 95% |  | 7.7 32 0.23 [12-46 yds] / **15 56 1** | 3.4 2.5 20 0.10 [5-29 yds] / **0 0 0 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.1 0.1 1 0.00 [0-0 yds] / **1 0 0 0** |
| PIT | DK Metcalf | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.7 4.9 65 0.36 [33-92 yds] / **6 1 4 0** |
| PIT | Germie Bernard | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.2 3.9 52 0.31 [26-71 yds] / **5 5 30 0** |
| PIT | Brandon Smith | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 1.8 21 0.10 [1-32 yds] / **0 0 0 0** |
| PIT | Brandon Johnson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **1 1 9 0** |
| PIT | Kaden Wetjen | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.6 26 0.17 [9-37 yds] / **5 3 94 0** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.2 1 0.01 [0-0 yds] / **1 1 1** | 3.1 2.1 20 0.14 [4-29 yds] / **2 2 35 0** |
| PIT | Robert Tonyan | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-4 yds] / **0 0 0 0** |
| CLE | Deshaun Watson | QB1 | 100% | 19.8 31.0 209 1.1 0.8 [167-250 yds] / **27 39 324 0 0** | 5.1 23 0.20 [10-33 yds] / **3 2 0** |  |
| CLE | Quinshon Judkins | RB1 | 96% |  | 12.5 49 0.38 [27-65 yds] / **11 25 0** | 3.1 2.3 17 0.10 [4-25 yds] / **2 2 24 0** |
| CLE | Dylan Sampson | RB2 | 96% |  | 4.4 18 0.14 [3-26 yds] / **1 7 0** | 2.2 1.5 12 0.06 [0-18 yds] / **8 6 62 0** |
| CLE | Jaleel McLaughlin | RB3 | 100% |  | 2.4 10 0.08 [0-13 yds] / **0 0 0** | 0.9 0.7 5 0.03 [0-6 yds] / **0 0 0 0** |
| CLE | Michael Burton | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.1 3.7 48 0.28 [24-68 yds] / **11 6 37 0** |
| CLE | KC Concepcion | WR2 | 97% |  | 1.1 6 0.06 [0-9 yds] / **0 0 0** | 5.9 3.5 45 0.24 [20-64 yds] / **4 3 37 0** |
| CLE | Jerry Jeudy | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.5 29 0.14 [9-41 yds] / **1 0 0 0** |
| CLE | Isaiah Bond | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-13 yds] / **0 0 0 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.8 37 0.21 [17-52 yds] / **12 10 154 0** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 7 0.04 [0-10 yds] / **1 1 9 0** |

### Week 8: IND at JAX (2026_08_IND_JAX)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| JAX win chance | 69% | 76% | 80% | won |
| score JAX-IND | 26.2-19.6 | 27.3-18.7 | spread +10.0, total 45.5 | 42-7 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| JAX | 35 [30-40] / **22** | 24 [20-29] / **33** | 359 [310-412] / **366.0** | 2.0 [1-3] / **3.0** | 1.0 [0-2] / **1.0** |
| IND | 35 [30-40] / **37** | 27 [22-32] / **24** | 306 [257-353] / **245.0** | 2.7 [1-4] / **4.0** | 1.2 [0-2] / **3.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| JAX | Trevor Lawrence | QB1 | 100% | 21.4 30.9 249 1.8 0.6 [202-298 yds] / **10 14 210 3 0** | 4.7 18 0.22 [6-26 yds] / **3 10 0** |  |
| JAX | Bhayshul Tuten | RB1 | 94% |  | 13.0 59 0.50 [33-79 yds] / **16 104 1** | 2.9 2.3 18 0.13 [3-26 yds] / **2 2 55 1** |
| JAX | Chris Rodriguez Jr. | RB2 | 97% |  | 6.1 27 0.24 [8-39 yds] / **6 41 1** | 0.9 0.7 6 0.04 [0-7 yds] / **1 1 17 0** |
| JAX | Jakobi Meyers | WR1 | 50% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 5.7 3.8 53 0.41 [23-75 yds] / **3 2 24 0** |
| JAX | Parker Washington | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **1 10 0** | 7.7 5.0 71 0.51 [39-96 yds] / **2 1 16 0** |
| JAX | Josh Cameron | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.4 30 0.20 [7-46 yds] / **1 0 0 0** |
| JAX | Brian Thomas Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 16 0.09 [0-24 yds] / **2 1 12 1** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.2 2 0.02 [0-0 yds] / **1 5 0** | 1.6 1.0 13 0.10 [0-20 yds] / **1 0 0 0** |
| JAX | Brenton Strange | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.4 4.7 51 0.40 [24-71 yds] / **2 2 55 0** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.10 [0-18 yds] / **1 1 31 1** |
| IND | Daniel Jones | QB1 | 100% | 18.4 29.2 199 1.1 0.7 [158-241 yds] / **19 28 144 1 2** | 4.3 19 0.19 [7-27 yds] / **4 7 0** |  |
| IND | Jonathan Taylor | RB1 | 95% |  | 15.6 63 0.43 [39-84 yds] / **8 23 0** | 3.1 2.2 17 0.10 [3-26 yds] / **5 4 24 0** |
| IND | Seth McGowan | RB2 | 96% |  | 4.5 18 0.12 [3-27 yds] / **5 29 0** | 0.9 0.7 5 0.04 [0-9 yds] / **0 0 0 0** |
| IND | DJ Giddens | RB3 | 100% |  | 2.8 11 0.08 [0-16 yds] / **6 43 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| IND | Josh Downs | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.4 3.3 43 0.24 [18-59 yds] / **5 4 23 1** |
| IND | Laquon Treadwell | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.1 28 0.14 [8-40 yds] / **2 1 18 0** |
| IND | Keenan Allen | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.1 37 0.18 [13-54 yds] / **7 7 67 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **1 3 0** | 1.1 0.7 7 0.05 [0-10 yds] / **0 0 0 0** |
| IND | Deion Burks | WR5 | 100% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-7 yds] / **1 1 2 0** |
| IND | Tyler Warren | TE1 | 99% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 5.4 3.7 37 0.18 [19-51 yds] / **10 4 18 0** |
| IND | Mo Alie-Cox | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.05 [0-13 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Ameer Abdullah (JAX RB: 0 att, 6 car, 0 tgt, 13 yds), Anthony Richardson (IND QB: 2 att, 2 car, 0 tgt, 12 yds), Quinn Ewers (JAX QB: 3 att, 0 car, 0 tgt, 8 yds)

### Week 8: LV at NYJ (2026_08_LV_NYJ)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYJ win chance | 54% | 59% | 53% | lost |
| score NYJ-LV | 23.1-21.6 | 25.3-22.4 | spread +1.5, total 46.5 | 33-38 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYJ | 37 [32-42] / **35** | 26 [21-31] / **27** | 340 [288-391] / **439.0** | 2.6 [1-4] / **2.0** | 1.2 [0-2] / **1.0** |
| LV | 39 [34-44] / **27** | 21 [17-25] / **31** | 328 [276-381] / **335.0** | 2.8 [2-4] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYJ | Geno Smith | QB1 | 100% | 21.3 32.1 231 1.3 0.7 [187-273 yds] / **20 32 290 2 1** | 3.8 14 0.12 [3-20 yds] / **1 4 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 17.1 72 0.57 [45-94 yds] / **21 147 1** | 3.6 2.7 21 0.13 [6-31 yds] / **2 2 6 0** |
| NYJ | Isaiah Davis | RB2 | 97% |  | 3.4 15 0.11 [0-20 yds] / **5 15 0** | 1.5 1.1 8 0.04 [0-12 yds] / **0 0 0 0** |
| NYJ | Kene Nwangwu (expected, did not play) | RB3 | 100% |  | 2.3 9 0.09 [0-12 yds] / **did not play** | 0.2 0.2 1 0.01 [0-0 yds] / **did not play** |
| NYJ | Garrett Wilson | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.5 60 0.35 [32-81 yds] / **12 6 83 0** |
| NYJ | Omar Cooper Jr. | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.0 38 0.24 [16-55 yds] / **0 0 0 0** |
| NYJ | Adonai Mitchell | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.0 36 0.19 [13-52 yds] / **9 7 142 1** |
| NYJ | Isaiah Williams | WR4 | 100% |  | 0.6 3 0.04 [0-3 yds] / **0 0 0** | 1.4 0.9 10 0.06 [0-15 yds] / **1 1 18 1** |
| NYJ | Malik McClain (expected, did not play) | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.4 0.3 3 0.01 [0-0 yds] / **did not play** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.4 34 0.20 [14-48 yds] / **5 3 19 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 2.2 1.5 15 0.08 [0-23 yds] / **2 1 22 0** |
| LV | Kirk Cousins | QB1 | 100% | 23.6 35.2 248 1.4 0.8 [200-296 yds] / **19 26 247 3 0** | 2.5 6 0.07 [0-10 yds] / **5 3 1** |  |
| LV | Ashton Jeanty | RB1 | 95% |  | 12.8 55 0.44 [31-72 yds] / **2 9 0** | 5.3 3.9 30 0.17 [12-43 yds] / **4 3 64 0** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 5.3 22 0.16 [5-31 yds] / **25 83 0** | 1.2 0.9 7 0.05 [0-10 yds] / **0 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.7 7 0.07 [0-8 yds] / **0 0 0** | 0.8 0.6 4 0.02 [0-4 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.6 2 0.02 [0-0 yds] / **1 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| LV | Tre Tucker | WR1 | 97% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 6.8 4.3 57 0.35 [29-78 yds] / **1 0 0 0** |
| LV | Jalen Nailor | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.7 37 0.21 [13-54 yds] / **4 4 38 1** |
| LV | Cody White (expected, did not play) | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 3.2 2.0 24 0.11 [4-38 yds] / **did not play** |
| LV | Jack Bech | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.06 [0-18 yds] / **0 0 0 0** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.03 [0-7 yds] / **0 0 0 0** |
| LV | Brock Bowers | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.8 5.5 53 0.31 [28-72 yds] / **10 7 92 2** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.4 22 0.14 [5-32 yds] / **6 5 53 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.04 [0-10 yds] / **0 0 0 0** |

### Week 8: MIN at DET (2026_08_MIN_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 66% | 57% | 60% | won |
| score DET-MIN | 26.3-21.7 | 23.6-21.3 | spread +3.0, total 46.5 | 19-15 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 38 [33-43] / **29** | 24 [20-29] / **37** | 366 [315-415] / **386.0** | 2.4 [1-3] / **4.0** | 1.2 [0-2] / **1.0** |
| MIN | 39 [33-43] / **33** | 25 [20-30] / **17** | 329 [279-379] / **267.0** | 2.7 [1-4] / **3.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 22.9 33.8 265 1.9 0.7 [221-313 yds] / **18 25 176 1 1** | 2.8 6 0.11 [0-10 yds] / **3 0 0** |  |
| DET | Jahmyr Gibbs | RB1 | 97% |  | 18.8 82 0.75 [50-109 yds] / **23 153 1** | 5.6 4.2 33 0.26 [13-48 yds] / **4 2 15 0** |
| DET | Sione Vaki | RB2 | 96% |  | 3.2 14 0.13 [0-18 yds] / **11 65 0** | 0.9 0.7 6 0.04 [0-8 yds] / **1 1 5 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 0.9 4 0.03 [0-1 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.6 4.3 60 0.44 [30-83 yds] / **6 4 70 1** |
| DET | Amon-Ra St. Brown | WR2 | 97% |  | 0.3 2 0.02 [0-0 yds] / **1 10 0** | 9.3 5.9 82 0.56 [47-109 yds] / **8 7 46 0** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 29 0.17 [6-42 yds] / **0 0 0 0** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.01 [0-0 yds] / **0 0 0 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 6.1 4.4 46 0.35 [23-65 yds] / **5 3 33 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.3 12 0.09 [0-18 yds] / **0 0 0 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 0.8 0.6 6 0.04 [0-8 yds] / **1 1 7 0** |
| MIN | Kyler Murray | QB1 | 100% | 20.9 32.5 224 1.3 0.8 [182-268 yds] / **17 29 210 2 1** | 4.3 20 0.20 [8-29 yds] / **4 35 0** |  |
| MIN | Jordan Mason | RB1 | 96% |  | 9.7 41 0.31 [18-56 yds] / **8 20 0** | 2.1 1.6 11 0.07 [0-18 yds] / **0 0 0 0** |
| MIN | Aaron Jones | RB2 | 97% |  | 11.0 47 0.33 [24-64 yds] / **5 22 0** | 3.5 2.6 20 0.14 [6-29 yds] / **2 2 18 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.7 4 0.02 [0-0 yds] / **1 4 0** | 0.6 0.4 3 0.02 [0-2 yds] / **0 0 0 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| MIN | Jordan Addison | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.3 3.9 51 0.28 [25-70 yds] / **8 3 66 0** |
| MIN | Justin Jefferson | WR2 | 95% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.9 4.2 54 0.30 [27-73 yds] / **9 5 33 1** |
| MIN | Jauan Jennings | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.0 24 0.12 [4-35 yds] / **2 2 11 0** |
| MIN | Tai Felton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.6 7 0.04 [0-10 yds] / **0 0 0 0** |
| MIN | Myles Price | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.04 [0-12 yds] / **0 0 0 0** |
| MIN | T.J. Hockenson | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.7 37 0.22 [18-52 yds] / **5 4 58 1** |
| MIN | Ben Yurosek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.08 [0-16 yds] / **2 1 24 0** |
| MIN | Gavin Bartholomew | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 11 0.08 [0-17 yds] / **0 0 0 0** |

### Week 8: TEN at CIN (2026_08_TEN_CIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CIN win chance | 79% | 86% | 86% | won |
| score CIN-TEN | 28.5-18.6 | 30.9-16.8 | spread +13.5, total 45.5 | 43-36 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CIN | 38 [33-42] / **53** | 23 [19-27] / **19** | 384 [331-437] / **510.0** | 2.0 [1-3] / **3.0** | 1.0 [0-2] / **4.0** |
| TEN | 37 [32-42] / **46** | 26 [21-30] / **28** | 309 [259-360] / **440.0** | 3.1 [2-4] / **2.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CIN | Joe Burrow | QB1 | 100% | 23.5 33.8 281 2.1 0.6 [235-332 yds] / **38 48 462 5 3** | 3.8 11 0.12 [2-17 yds] / **3 10 1** |  |
| CIN | Chase Brown | RB1 | 96% |  | 13.3 59 0.55 [33-79 yds] / **12 55 0** | 5.5 4.1 33 0.25 [13-48 yds] / **9 8 46 0** |
| CIN | Samaje Perine | RB2 | 96% |  | 5.8 26 0.21 [7-36 yds] / **4 10 0** | 1.9 1.5 12 0.11 [0-18 yds] / **1 1 9 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.9 8 0.08 [0-9 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Tee Higgins | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 5.7 82 0.63 [48-112 yds] / **11 10 155 2** |
| CIN | Ja'Marr Chase | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.3 5.4 78 0.55 [43-105 yds] / **16 11 141 1** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.7 2.5 33 0.24 [8-49 yds] / **3 3 34 0** |
| CIN | Colbie Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-0 yds] / **0 0 0 0** |
| CIN | Drew Sample | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.1 24 0.18 [7-35 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.7 1.9 20 0.15 [2-31 yds] / **6 4 76 1** |
| TEN | Cam Ward | QB1 | 100% | 19.5 31.3 209 1.0 0.8 [166-253 yds] / **26 40 304 2 0** | 3.4 15 0.13 [4-22 yds] / **7 41 0** |  |
| TEN | Tony Pollard | RB1 | 95% |  | 15.8 63 0.42 [38-84 yds] / **21 117 2** | 3.7 2.6 19 0.10 [6-28 yds] / **5 3 20 0** |
| TEN | Michael Carter | RB2 | 96% |  | 4.9 20 0.14 [4-29 yds] / **0 0 0** | 2.1 1.5 11 0.06 [0-16 yds] / **0 0 0 0** |
| TEN | Elic Ayomanor | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.9 3.5 44 0.24 [20-63 yds] / **5 3 34 0** |
| TEN | Wan'Dale Robinson | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.2 4.8 62 0.29 [33-85 yds] / **7 6 57 1** |
| TEN | Calvin Ridley | WR3 | 85% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.4 27 0.13 [8-40 yds] / **3 1 10 0** |
| TEN | Chimere Dike | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 10 0.05 [0-15 yds] / **6 5 71 1** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.3 33 0.16 [13-47 yds] / **9 5 76 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 14 0.09 [0-21 yds] / **4 3 36 0** |
| TEN | David Martin-Robinson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-6 yds] / **0 0 0 0** |

### Week 8: LAC at LA (2026_08_LAC_LA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LA win chance | 71% | 75% | 71% | won |
| score LA-LAC | 26.0-18.7 | 26.7-18.1 | spread +6.5, total 46.5 | 24-9 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LA | 37 [32-42] / **26** | 24 [20-29] / **27** | 360 [310-408] / **281.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| LAC | 36 [31-41] / **36** | 28 [23-32] / **25** | 305 [254-353] / **295.0** | 3.0 [2-4] / **2.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LA | Matthew Stafford | QB1 | 100% | 22.6 33.2 258 1.7 0.7 [214-305 yds] / **17 25 157 1 1** | 3.0 7 0.09 [0-12 yds] / **0 0 0** |  |
| LA | Kyren Williams | RB1 | 96% |  | 12.7 56 0.47 [31-76 yds] / **16 56 1** | 5.3 4.0 32 0.21 [13-44 yds] / **1 1 3 0** |
| LA | Blake Corum | RB2 | 97% |  | 8.9 39 0.32 [17-56 yds] / **11 73 1** | 2.2 1.6 12 0.10 [0-18 yds] / **1 0 0 0** |
| LA | Dean Connors (expected, did not play) | RB3 | 100% |  | 0.7 3 0.03 [0-0 yds] / **did not play** | 0.2 0.2 1 0.01 [0-0 yds] / **did not play** |
| LA | Puka Nacua | WR1 | 97% |  | 0.7 4 0.06 [0-6 yds] / **0 0 0** | 11.5 7.3 101 0.71 [65-129 yds] / **12 11 80 1** |
| LA | Konata Mumpfield | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.4 33 0.20 [10-51 yds] / **2 0 0 0** |
| LA | Tutu Atwell | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 16 0.09 [0-23 yds] / **4 2 52 0** |
| LA | Jordan Whittington | WR4 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.05 [0-13 yds] / **1 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.6 4.1 44 0.30 [21-60 yds] / **2 1 14 0** |
| LA | Davis Allen | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-21 yds] / **2 2 8 0** |
| LA | Max Klare | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| LAC | Justin Herbert | QB1 | 100% | 18.8 29.8 197 1.0 0.8 [156-236 yds] / **24 32 257 0 2** | 4.8 23 0.15 [9-31 yds] / **4 15 0** |  |
| LAC | Omarion Hampton | RB1 | 94% |  | 12.7 51 0.32 [28-69 yds] / **9 20 0** | 2.3 1.7 13 0.07 [0-19 yds] / **3 2 7 0** |
| LAC | Kimani Vidal | RB2 | 96% |  | 6.6 27 0.18 [9-39 yds] / **8 23 0** | 2.4 1.7 13 0.05 [0-19 yds] / **2 2 7 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 4.1 16 0.11 [1-24 yds] / **4 6 0** | 1.4 1.0 7 0.03 [0-11 yds] / **3 3 17 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 5.0 3.0 39 0.21 [16-56 yds] / **4 4 37 0** |
| LAC | Tre Harris | WR2 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.0 39 0.18 [15-56 yds] / **3 3 31 0** |
| LAC | KeAndre Lambert-Smith | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.5 28 0.13 [9-41 yds] / **0 0 0 0** |
| LAC | Ladd McConkey | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.06 [0-20 yds] / **6 4 86 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 0.7 0.4 4 0.03 [0-0 yds] / **0 0 0 0** |
| LAC | Charlie Kolar | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.8 28 0.16 [11-40 yds] / **4 1 20 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.7 1.8 17 0.09 [2-24 yds] / **5 5 52 0** |
| LAC | Hayden Rucci | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-9 yds] / **0 0 0 0** |

### Week 8: KC at DEN (2026_08_KC_DEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DEN win chance | 47% | 49% | 50% | won |
| score DEN-KC | 22.8-23.1 | 20.8-21.2 | spread +1.5, total 41.5 | 28-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DEN | 37 [32-42] / **34** | 25 [20-29] / **22** | 332 [281-384] / **295.0** | 2.5 [1-4] / **1.0** | 1.1 [0-2] / **0.0** |
| KC | 38 [32-42] / **44** | 26 [21-30] / **24** | 342 [291-388] / **399.0** | 2.4 [1-3] / **2.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DEN | Bo Nix | QB1 | 100% | 21.0 31.8 231 1.4 0.7 [186-278 yds] / **20 32 222 2 0** | 4.7 19 0.22 [7-28 yds] / **3 4 0** |  |
| DEN | J.K. Dobbins | RB1 | 96% |  | 11.4 49 0.38 [24-65 yds] / **7 13 0** | 2.2 1.7 13 0.08 [0-20 yds] / **0 0 0 0** |
| DEN | Jonah Coleman | RB2 | 96% |  | 8.3 35 0.27 [15-48 yds] / **11 41 1** | 3.1 2.3 17 0.10 [2-25 yds] / **5 4 63 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.4 1 0.02 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **1 1 10 0** |
| DEN | Courtland Sutton | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.5 59 0.34 [30-82 yds] / **4 4 53 0** |
| DEN | Jaylen Waddle | WR2 | 74% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 7.5 4.6 62 0.37 [32-88 yds] / **6 3 39 1** |
| DEN | Troy Franklin | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.4 2.1 25 0.15 [5-38 yds] / **2 1 3 0** |
| DEN | Marvin Mims Jr. | WR4 | 100% |  | 0.5 2 0.03 [0-2 yds] / **2 19 0** | 2.0 1.2 15 0.08 [0-22 yds] / **3 2 10 0** |
| DEN | Lil'Jordan Humphrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 13 0.08 [0-19 yds] / **1 1 10 0** |
| DEN | Adam Trautman | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.1 22 0.13 [5-33 yds] / **2 2 30 0** |
| DEN | Evan Engram | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.1 20 0.12 [4-30 yds] / **3 0 0 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.0 1.4 13 0.09 [0-19 yds] / **2 2 4 1** |
| KC | Patrick Mahomes | QB1 | 100% | 20.7 31.4 226 1.4 0.7 [185-269 yds] / **30 41 321 3 0** | 4.8 23 0.17 [10-33 yds] / **2 6 0** |  |
| KC | Kenneth Walker III | RB1 | 96% |  | 17.5 76 0.64 [48-98 yds] / **21 69 0** | 4.0 3.0 23 0.15 [8-34 yds] / **5 4 15 0** |
| KC | Emmett Johnson | RB2 | 97% |  | 3.7 16 0.12 [0-21 yds] / **1 15 0** | 2.0 1.5 11 0.07 [0-16 yds] / **5 5 128 1** |
| KC | Jaydn Ott | RB3 | 100% |  | 1.1 5 0.03 [0-3 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| KC | Xavier Worthy | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.3 4.0 54 0.34 [27-76 yds] / **6 3 13 0** |
| KC | Jalen Royals | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.0 28 0.16 [7-42 yds] / **1 1 4 0** |
| KC | Andrew Armstrong | WR3 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.0 1.9 23 0.14 [2-35 yds] / **0 0 0 0** |
| KC | Rashee Rice | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.0 1.9 23 0.12 [0-35 yds] / **8 7 53 1** |
| KC | Travis Kelce | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 4.4 45 0.29 [23-61 yds] / **7 5 67 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.6 15 0.10 [0-23 yds] / **2 2 15 1** |

Played but not expected by the model (3+ attempts / carries / targets): Cyrus Allen (KC WR: 0 att, 0 car, 3 tgt, 20 yds)

### Week 8: NE at MIA (2026_08_NE_MIA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIA win chance | 43% | 34% | 26% | lost |
| score MIA-NE | 22.7-25.2 | 18.0-23.5 | spread -7.0, total 41.5 | 19-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIA | 34 [29-39] / **37** | 30 [25-35] / **23** | 339 [290-387] / **269.0** | 2.3 [1-3] / **5.0** | 1.1 [0-2] / **1.0** |
| NE | 37 [32-42] / **26** | 23 [18-27] / **33** | 353 [299-404] / **316.0** | 2.1 [1-3] / **3.0** | 1.0 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIA | Malik Willis | QB1 | 100% | 18.5 28.1 208 1.2 0.7 [163-253 yds] / **21 32 211 2 1** | 5.9 30 0.26 [14-41 yds] / **1 2 0** |  |
| MIA | Ollie Gordon II | RB1 | 95% |  | 15.7 67 0.54 [41-87 yds] / **19 69 0** | 2.5 1.9 15 0.09 [0-21 yds] / **1 0 0 0** |
| MIA | Jaylen Wright | RB2 | 96% |  | 5.5 23 0.18 [6-33 yds] / **2 5 0** | 0.7 0.5 4 0.03 [0-6 yds] / **1 0 0 0** |
| MIA | Kaytron Allen | RB3 | 100% |  | 3.0 13 0.10 [0-18 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| MIA | DJ Herman | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-8 yds] / **0 0 0 0** |
| MIA | Malik Washington | WR1 | 97% |  | 1.3 7 0.08 [0-10 yds] / **0 0 0** | 6.0 3.9 52 0.34 [25-71 yds] / **6 5 40 1** |
| MIA | Caleb Douglas | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 5.1 3.2 42 0.23 [17-60 yds] / **6 4 43 0** |
| MIA | Chris Bell | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **1 -2 0** | 3.7 2.3 29 0.15 [8-42 yds] / **5 4 31 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 14 0.08 [0-23 yds] / **3 3 46 1** |
| MIA | Jalen Tolbert | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.04 [0-13 yds] / **1 1 8 0** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.4 35 0.22 [14-48 yds] / **6 4 43 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 11 0.06 [0-16 yds] / **1 0 0 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.03 [0-3 yds] / **0 0 0 0** |
| NE | Drake Maye | QB1 | 100% | 22.3 32.3 251 1.8 0.6 [201-298 yds] / **16 20 199 2 0** | 4.6 20 0.21 [8-30 yds] / **8 5 1** |  |
| NE | Rhamondre Stevenson | RB1 | 95% |  | 12.7 56 0.49 [32-74 yds] / **19 82 0** | 5.0 3.8 31 0.25 [10-45 yds] / **3 3 8 0** |
| NE | Corey Kiner | RB2 | 96% |  | 6.6 29 0.23 [8-40 yds] / **7 38 0** | 0.8 0.6 5 0.03 [0-5 yds] / **0 0 0 0** |
| NE | DeMario Douglas | WR1 | 95% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.9 4.5 63 0.44 [34-87 yds] / **3 3 76 1** |
| NE | Efton Chism III | WR2 | 95% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 4.9 3.2 44 0.29 [16-62 yds] / **5 5 37 0** |
| NE | Kyle Williams | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.0 26 0.17 [4-38 yds] / **1 1 43 1** |
| NE | Hunter Henry | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 5.5 58 0.41 [30-80 yds] / **3 3 30 0** |
| NE | Eli Raridon | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.5 25 0.19 [6-36 yds] / **4 1 5 0** |

### Week 8: PHI at WAS (2026_08_PHI_WAS)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| WAS win chance | 65% | 67% | 71% | won |
| score WAS-PHI | 25.1-20.1 | 23.2-17.4 | spread +6.0, total 40.5 | 27-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| WAS | 36 [31-41] / **33** | 28 [23-32] / **26** | 352 [303-401] / **339.0** | 2.1 [1-3] / **2.0** | 1.1 [0-2] / **1.0** |
| PHI | 38 [33-43] / **43** | 25 [20-29] / **29** | 315 [263-365] / **268.0** | 3.0 [2-4] / **5.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| WAS | Jayden Daniels | QB1 | 100% | 20.0 29.5 225 1.5 0.7 [181-271 yds] / **16 29 217 1 0** | 7.2 35 0.30 [20-48 yds] / **2 23 0** |  |
| WAS | Rachaad White | RB1 | 96% |  | 12.5 54 0.50 [30-74 yds] / **11 55 1** | 3.0 2.3 18 0.13 [3-27 yds] / **3 2 5 0** |
| WAS | Jeremy McNichols | RB2 | 96% |  | 6.0 25 0.22 [7-36 yds] / **5 21 0** | 1.1 0.8 6 0.05 [0-9 yds] / **1 1 7 0** |
| WAS | Austin Ekeler | RB3 | 100% |  | 3.9 17 0.13 [0-25 yds] / **8 36 0** | 1.0 0.7 6 0.04 [0-7 yds] / **0 0 0 0** |
| WAS | Antonio Williams | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.1 42 0.27 [16-61 yds] / **7 5 54 0** |
| WAS | Stefon Diggs | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.1 3.9 53 0.36 [25-74 yds] / **6 3 38 1** |
| WAS | Treylon Burks | WR3 | 77% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.8 2.4 30 0.15 [8-44 yds] / **5 3 81 0** |
| WAS | Dyami Brown | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.5 1.0 12 0.07 [0-18 yds] / **0 0 0 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.6 37 0.26 [17-52 yds] / **4 2 32 0** |
| WAS | John Bates | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.06 [0-15 yds] / **0 0 0 0** |
| PHI | Tanner McKee | QB1 | 100% | 20.7 32.5 221 1.2 0.8 [176-265 yds] / **23 34 212 0 1** | 3.4 14 0.12 [3-21 yds] / **4 25 0** |  |
| PHI | Jaydon Blue | RB1 | 96% |  | 9.8 39 0.31 [17-55 yds] / **0 0 0** | 1.9 1.4 11 0.07 [0-17 yds] / **1 1 9 0** |
| PHI | Saquon Barkley | RB2 | 96% |  | 9.6 40 0.32 [17-52 yds] / **13 30 1** | 2.4 1.7 12 0.08 [0-19 yds] / **1 1 24 0** |
| PHI | Elijah Mitchell | RB3 | 100% |  | 2.3 10 0.06 [0-12 yds] / **11 34 0** | 1.5 1.1 8 0.05 [0-11 yds] / **6 4 3 0** |
| PHI | Makai Lemon | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.2 4.5 58 0.33 [28-80 yds] / **9 6 57 0** |
| PHI | Darius Cooper | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 2.9 37 0.19 [15-53 yds] / **6 2 19 0** |
| PHI | Marquise Brown | WR3 | 96% |  | 0.5 3 0.02 [0-3 yds] / **0 0 0** | 3.7 2.2 26 0.12 [7-39 yds] / **2 2 17 0** |
| PHI | Elijah Moore | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-13 yds] / **0 0 0 0** |
| PHI | Dallas Goedert | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 7.1 4.9 50 0.28 [27-67 yds] / **4 4 30 0** |
| PHI | Johnny Mundt | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-14 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Eli Stowers (PHI TE: 0 att, 0 car, 3 tgt, 53 yds)

### Week 8: CHI at SEA (2026_08_CHI_SEA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SEA win chance | 54% | 59% | 60% | lost |
| score SEA-CHI | 23.3-22.1 | 24.8-21.8 | spread +3.0, total 46.5 | 17-34 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SEA | 36 [31-40] / **39** | 26 [21-30] / **19** | 337 [283-390] / **252.0** | 2.5 [1-3] / **3.0** | 1.1 [0-2] / **1.0** |
| CHI | 39 [33-44] / **36** | 25 [20-29] / **34** | 332 [278-385] / **364.0** | 2.7 [1-4] / **1.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SEA | Sam Darnold | QB1 | 100% | 21.2 31.6 234 1.5 0.7 [185-281 yds] / **17 34 188 2 1** | 2.9 8 0.09 [0-13 yds] / **2 20 0** |  |
| SEA | Zach Charbonnet | RB1 | 97% |  | 7.8 33 0.27 [13-47 yds] / **6 23 0** | 2.6 2.0 15 0.10 [0-22 yds] / **4 3 6 0** |
| SEA | Emanuel Wilson (expected, did not play) | RB2 | 96% |  | 9.6 41 0.32 [19-57 yds] / **did not play** | 1.8 1.3 10 0.07 [0-16 yds] / **did not play** |
| SEA | Brady Russell | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.5 4 0.02 [0-3 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 10.1 6.5 86 0.53 [52-112 yds] / **11 6 118 1** |
| SEA | Cooper Kupp | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.0 41 0.24 [15-61 yds] / **3 1 7 1** |
| SEA | Tory Horton | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.7 1.7 21 0.13 [1-32 yds] / **6 3 26 0** |
| SEA | Irvin Charles | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.2 0.1 2 0.01 [0-0 yds] / **0 0 0 0** |
| SEA | AJ Barner | TE1 | 98% |  | 0.4 2 0.03 [0-1 yds] / **0 0 0** | 5.1 3.6 37 0.23 [16-52 yds] / **5 2 23 0** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.07 [0-11 yds] / **0 0 0 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.06 [0-11 yds] / **0 0 0 0** |
| CHI | Caleb Williams | QB1 | 100% | 21.3 32.7 228 1.3 0.8 [182-277 yds] / **24 34 247 1 0** | 4.5 20 0.17 [7-28 yds] / **2 1 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 14.1 59 0.48 [34-79 yds] / **27 69 3** | 4.0 2.9 22 0.12 [7-32 yds] / **3 2 10 0** |
| CHI | Roschon Johnson | RB2 | 97% |  | 4.5 19 0.14 [3-27 yds] / **5 17 0** | 2.0 1.5 11 0.05 [0-15 yds] / **1 1 11 0** |
| CHI | Zavier Scott | RB3 | 100% |  | 1.9 8 0.05 [0-10 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| CHI | Rome Odunze | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.7 4.1 54 0.34 [26-75 yds] / **6 4 87 0** |
| CHI | Kalif Raymond | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **1 39 0** | 4.3 2.7 35 0.20 [13-51 yds] / **3 2 14 0** |
| CHI | Luther Burden III | WR3 | 97% |  | 0.9 5 0.05 [0-6 yds] / **0 0 0** | 6.3 3.9 46 0.25 [19-66 yds] / **9 7 56 1** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-7 yds] / **3 1 4 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-7 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.3 5.2 51 0.32 [29-68 yds] / **9 7 65 0** |
| CHI | Sam Roush | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.06 [0-12 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jadarian Price (SEA RB: 0 att, 10 car, 4 tgt, 37 yds)

### Week 9: JAX at BAL (2026_09_JAX_BAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BAL win chance | 39% | 26% | 21% | lost |
| score BAL-JAX | 22.1-25.2 | 16.7-24.5 | spread -8.5, total 40.5 | 10-33 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BAL | 37 [32-42] / **21** | 25 [20-29] / **34** | 330 [278-379] / **227.0** | 2.7 [1-4] / **1.0** | 1.3 [0-2] / **2.0** |
| JAX | 35 [30-39] / **26** | 25 [20-30] / **29** | 353 [300-405] / **320.0** | 2.0 [1-3] / **0.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BAL | Joe Fagnano | QB1 | 100% | 21.3 32.2 231 1.4 0.8 [189-277 yds] / **10 18 60 0 2** | 3.6 15 0.18 [4-21 yds] / **3 13 0** |  |
| BAL | Derrick Henry | RB1 | 96% |  | 16.6 70 0.56 [42-93 yds] / **17 57 0** | 2.1 1.6 12 0.07 [0-19 yds] / **0 0 0 0** |
| BAL | Justice Hill | RB2 | 96% |  | 3.6 15 0.10 [1-20 yds] / **9 85 1** | 3.7 2.7 21 0.12 [6-30 yds] / **3 3 7 0** |
| BAL | Rasheen Ali | RB3 | 100% |  | 1.8 8 0.07 [0-10 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| BAL | Zay Flowers | WR1 | 97% |  | 0.4 2 0.02 [0-0 yds] / **3 17 0** | 8.0 5.1 68 0.39 [38-91 yds] / **6 3 6 0** |
| BAL | Rashod Bateman | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.6 34 0.19 [12-51 yds] / **2 1 6 0** |
| BAL | Ja'Kobi Lane | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.0 2.5 30 0.16 [8-44 yds] / **0 0 0 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 9 0.05 [0-12 yds] / **0 0 0 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.04 [0-8 yds] / **1 1 14 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.0 0 0.01 [0-0 yds] / **2 0 0** | 4.9 3.5 35 0.24 [16-50 yds] / **2 2 19 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 10 0.04 [0-16 yds] / **2 1 5 0** |
| JAX | Trevor Lawrence | QB1 | 100% | 20.2 30.3 240 1.6 0.7 [196-285 yds] / **16 26 242 1 0** | 4.4 17 0.23 [5-25 yds] / **1 -1 0** |  |
| JAX | Bhayshul Tuten | RB1 | 38% |  | 13.3 58 0.48 [32-79 yds] / **12 29 1** | 2.8 2.0 16 0.11 [1-24 yds] / **0 0 0 0** |
| JAX | Chris Rodriguez Jr. | RB2 | 96% |  | 10.6 47 0.39 [16-68 yds] / **10 19 1** | 1.1 0.8 7 0.04 [0-9 yds] / **2 2 13 0** |
| JAX | Parker Washington | WR1 | 97% |  | 0.7 4 0.05 [0-5 yds] / **0 0 0** | 7.1 4.6 63 0.40 [31-86 yds] / **7 2 61 1** |
| JAX | Jakobi Meyers | WR2 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 5.6 3.5 49 0.36 [20-69 yds] / **6 4 65 0** |
| JAX | Brian Thomas Jr. | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 27 0.17 [6-40 yds] / **0 0 0 0** |
| JAX | Josh Cameron | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 15 0.10 [0-23 yds] / **1 1 6 0** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.8 4 0.05 [0-5 yds] / **0 0 0** | 1.4 0.9 12 0.07 [0-18 yds] / **1 1 -1 0** |
| JAX | Brenton Strange | TE1 | 99% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 5.6 4.0 42 0.31 [20-59 yds] / **2 2 22 0** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 11 0.09 [0-17 yds] / **3 2 61 0** |

Played but not expected by the model (3+ attempts / carries / targets): Ameer Abdullah (JAX RB: 0 att, 7 car, 0 tgt, 30 yds), Bhayshul Tuten (JAX RB: 0 att, 12 car, 0 tgt, 29 yds)

### Week 9: CIN at ATL (2026_09_CIN_ATL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ATL win chance | 41% | 41% | 38% | lost |
| score ATL-CIN | 22.1-25.3 | 25.6-28.5 | spread -3.0, total 52.5 | 17-34 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ATL | 36 [31-41] / **34** | 27 [22-32] / **24** | 332 [281-381] / **319.0** | 2.6 [1-4] / **0.0** | 1.2 [0-2] / **1.0** |
| CIN | 39 [34-44] / **32** | 20 [16-24] / **23** | 352 [298-406] / **389.0** | 2.5 [1-4] / **2.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ATL | Michael Penix Jr. | QB1 | 100% | 20.0 31.1 222 1.3 0.7 [175-267 yds] / **20 31 162 1 1** | 4.5 19 0.12 [7-28 yds] / **3 50 0** |  |
| ATL | Bijan Robinson | RB1 | 96% |  | 18.8 79 0.65 [49-101 yds] / **19 100 1** | 4.1 3.1 24 0.12 [8-34 yds] / **7 6 47 0** |
| ATL | Khalil Herbert | RB2 | 97% |  | 4.5 19 0.14 [2-28 yds] / **1 7 0** | 1.1 0.8 7 0.04 [0-10 yds] / **3 2 2 0** |
| ATL | Drake London | WR1 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 8.4 5.2 69 0.40 [40-92 yds] / **5 5 68 0** |
| ATL | Jahan Dotson | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.7 2.9 38 0.21 [14-55 yds] / **2 2 16 0** |
| ATL | Olamide Zaccheaus | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 24 0.13 [4-36 yds] / **3 1 5 0** |
| ATL | Chris Blair | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.04 [0-8 yds] / **1 0 0 0** |
| ATL | Beaux Collins | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.04 [0-10 yds] / **0 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.4 35 0.22 [16-48 yds] / **5 3 23 0** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 0 0** | 1.6 1.1 10 0.06 [0-14 yds] / **1 1 1 1** |
| CIN | Joe Burrow | QB1 | 100% | 23.5 34.9 269 1.8 0.7 [223-319 yds] / **24 29 271 3 0** | 3.4 11 0.14 [1-16 yds] / **3 7 1** |  |
| CIN | Chase Brown | RB1 | 97% |  | 11.8 51 0.47 [27-72 yds] / **9 57 0** | 5.3 4.0 32 0.23 [12-45 yds] / **3 3 18 0** |
| CIN | Samaje Perine | RB2 | 95% |  | 5.0 21 0.15 [5-31 yds] / **11 43 0** | 1.6 1.2 9 0.06 [0-13 yds] / **0 0 0 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.5 6 0.06 [0-7 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Ja'Marr Chase | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.7 5.6 78 0.53 [44-106 yds] / **12 10 155 1** |
| CIN | Tee Higgins | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.9 64 0.44 [34-90 yds] / **6 5 32 2** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **1 16 0** | 3.5 2.3 30 0.23 [6-45 yds] / **3 2 47 0** |
| CIN | Mitchell Tinsley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 14 0.07 [0-21 yds] / **1 1 4 0** |
| CIN | Colbie Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.06 [0-10 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.9 30 0.20 [10-43 yds] / **2 2 11 0** |
| CIN | Drew Sample | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.3 12 0.09 [0-18 yds] / **0 0 0 0** |

### Week 9: CLE at NO (2026_09_CLE_NO)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NO win chance | 66% | 65% | 66% | won |
| score NO-CLE | 24.0-18.5 | 23.9-19.3 | spread +4.5, total 43.5 | 23-22 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NO | 37 [32-42] / **45** | 26 [21-30] / **31** | 340 [289-389] / **397.0** | 2.6 [1-4] / **5.0** | 1.2 [0-2] / **1.0** |
| CLE | 39 [33-44] / **42** | 26 [21-30] / **33** | 296 [249-343] / **356.0** | 3.4 [2-5] / **5.0** | 1.4 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NO | Tyler Shough | QB1 | 100% | 21.3 32.4 235 1.4 0.7 [191-279 yds] / **21 35 265 1 0** | 5.6 21 0.28 [8-31 yds] / **10 51 0** |  |
| NO | Alvin Kamara | RB1 | 97% |  | 10.4 44 0.35 [20-61 yds] / **6 32 0** | 3.8 2.9 21 0.14 [6-32 yds] / **4 3 17 0** |
| NO | Audric Estime | RB2 | 95% |  | 10.5 45 0.35 [21-60 yds] / **15 72 1** | 1.9 1.4 11 0.06 [0-16 yds] / **1 1 5 0** |
| NO | Devaughn Vele | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.1 54 0.33 [28-73 yds] / **4 2 17 0** |
| NO | Chris Olave | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.2 5.1 67 0.42 [39-91 yds] / **12 7 98 0** |
| NO | Bryce Lance | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 26 0.14 [6-35 yds] / **1 0 0 0** |
| NO | Barion Brown | WR4 | 100% |  | 0.5 3 0.03 [0-1 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-4 yds] / **1 1 52 0** |
| NO | Jordyn Tyson | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.04 [0-9 yds] / **5 4 30 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.4 34 0.22 [15-48 yds] / **2 2 34 1** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 14 0.09 [0-21 yds] / **2 1 12 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.05 [0-13 yds] / **0 0 0 0** |
| CLE | Shedeur Sanders | QB1 | 100% | 19.3 31.5 200 1.0 0.8 [160-243 yds] / **19 31 297 2 0** | 4.1 19 0.16 [8-28 yds] / **10 28 0** |  |
| CLE | Quinshon Judkins | RB1 | 95% |  | 13.5 52 0.33 [30-70 yds] / **15 43 0** | 2.6 1.8 14 0.07 [0-22 yds] / **1 1 2 0** |
| CLE | Dylan Sampson | RB2 | 96% |  | 5.0 19 0.14 [4-27 yds] / **8 21 0** | 3.3 2.3 17 0.07 [4-24 yds] / **6 3 27 0** |
| CLE | Jaleel McLaughlin (expected, did not play) | RB3 | 100% |  | 2.4 10 0.06 [0-12 yds] / **did not play** | 0.8 0.5 4 0.01 [0-6 yds] / **did not play** |
| CLE | Michael Burton | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.5 3.8 48 0.23 [23-68 yds] / **7 6 98 0** |
| CLE | KC Concepcion | WR2 | 98% |  | 1.1 5 0.05 [0-9 yds] / **1 3 0** | 5.4 3.2 40 0.18 [17-57 yds] / **6 4 85 1** |
| CLE | Jerry Jeudy | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.1 23 0.12 [5-36 yds] / **4 2 37 0** |
| CLE | Tylan Wallace | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-0 yds] / **1 1 6 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.1 4.1 39 0.22 [19-53 yds] / **2 2 42 1** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 7 0.04 [0-10 yds] / **1 0 0 0** |

### Week 9: DAL at IND (2026_09_DAL_IND)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| IND win chance | 42% | 31% | 34% | lost |
| score IND-DAL | 23.3-25.5 | 22.3-28.4 | spread -4.5, total 51.5 | 23-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| IND | 35 [30-40] / **38** | 28 [23-32] / **23** | 340 [286-393] / **271.0** | 2.5 [1-3] / **2.0** | 1.2 [0-2] / **2.0** |
| DAL | 37 [32-42] / **38** | 25 [20-30] / **33** | 362 [312-411] / **509.0** | 2.4 [1-3] / **3.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| IND | Daniel Jones | QB1 | 100% | 19.7 30.1 222 1.3 0.7 [180-266 yds] / **20 34 180 1 1** | 4.6 19 0.21 [7-28 yds] / **3 11 0** |  |
| IND | Jonathan Taylor | RB1 | 96% |  | 15.3 65 0.55 [39-87 yds] / **13 46 0** | 3.7 2.8 21 0.14 [7-30 yds] / **5 5 18 0** |
| IND | Seth McGowan | RB2 | 96% |  | 4.9 21 0.15 [5-30 yds] / **6 45 1** | 0.9 0.7 5 0.04 [0-7 yds] / **1 1 -3 0** |
| IND | DJ Giddens (expected, did not play) | RB3 | 100% |  | 3.4 14 0.12 [0-20 yds] / **did not play** | 0.4 0.3 2 0.01 [0-0 yds] / **did not play** |
| IND | Josh Downs | WR1 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 5.8 3.7 50 0.31 [24-68 yds] / **6 3 24 0** |
| IND | Laquon Treadwell | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.4 33 0.19 [11-49 yds] / **1 0 0 0** |
| IND | Keenan Allen | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 3.6 44 0.23 [18-64 yds] / **8 4 26 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 3 0** | 1.1 0.7 9 0.04 [0-11 yds] / **2 1 55 1** |
| IND | Tyler Warren | TE1 | 98% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.7 4.7 48 0.34 [26-64 yds] / **7 4 44 0** |
| IND | Mo Alie-Cox | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.05 [0-13 yds] / **0 0 0 0** |
| IND | Andrew Ogletree | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.06 [0-12 yds] / **0 0 0 0** |
| DAL | Dak Prescott | QB1 | 100% | 21.6 32.5 254 1.8 0.7 [208-304 yds] / **21 34 335 2 0** | 3.6 14 0.12 [3-21 yds] / **2 1 0** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 16.6 72 0.63 [45-93 yds] / **20 101 1** | 3.5 2.7 21 0.15 [5-31 yds] / **5 4 23 0** |
| DAL | Tyler Goodson | RB2 | 96% |  | 5.2 23 0.18 [5-31 yds] / **12 77 0** | 1.6 1.3 10 0.06 [0-15 yds] / **1 0 0 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **0 0 0** | 0.6 0.5 4 0.03 [0-2 yds] / **0 0 0 0** |
| DAL | CeeDee Lamb | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 11.5 7.4 102 0.70 [64-132 yds] / **16 10 195 1** |
| DAL | Ryan Flournoy | WR2 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.1 3.9 54 0.36 [25-75 yds] / **3 2 53 0** |
| DAL | Jonathan Mingo | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.3 17 0.11 [0-25 yds] / **3 1 23 0** |
| DAL | Camden Brown | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| DAL | Brevyn Spann-Ford | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.8 29 0.23 [10-43 yds] / **3 2 20 0** |
| DAL | Jake Ferguson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.8 18 0.15 [0-27 yds] / **2 2 21 1** |
| DAL | James Mitchell | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.08 [0-18 yds] / **0 0 0 0** |

### Week 9: DEN at CAR (2026_09_DEN_CAR)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CAR win chance | 51% | 35% | 42% | lost |
| score CAR-DEN | 22.7-22.7 | 20.3-25.4 | spread -3.0, total 44.5 | 21-26 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CAR | 39 [33-44] / **43** | 25 [20-30] / **20** | 337 [290-382] / **353.0** | 2.9 [1-4] / **3.0** | 1.2 [0-2] / **2.0** |
| DEN | 36 [31-41] / **38** | 26 [21-30] / **26** | 334 [284-384] / **313.0** | 2.4 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CAR | Bryce Young | QB1 | 100% | 21.4 33.0 236 1.4 0.8 [194-280 yds] / **28 39 276 3 1** | 3.9 15 0.11 [3-23 yds] / **1 13 0** |  |
| CAR | Chuba Hubbard | RB1 | 95% |  | 17.4 72 0.59 [45-96 yds] / **16 79 0** | 4.1 3.0 23 0.15 [8-34 yds] / **5 4 17 0** |
| CAR | Trevor Etienne | RB2 | 97% |  | 3.0 12 0.11 [0-16 yds] / **2 7 0** | 0.8 0.6 5 0.03 [0-6 yds] / **0 0 0 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 2.1 8 0.07 [0-11 yds] / **0 0 0** | 0.3 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.1 5.0 65 0.39 [37-88 yds] / **6 4 56 1** |
| CAR | Jalen Coker | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **1 -3 0** | 6.2 3.8 51 0.27 [23-72 yds] / **5 4 29 0** |
| CAR | John Metchie III | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.3 27 0.13 [8-39 yds] / **2 2 40 0** |
| CAR | Brycen Tremayne | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.06 [0-15 yds] / **1 0 0 0** |
| CAR | David Moore | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.02 [0-6 yds] / **0 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.4 24 0.16 [8-35 yds] / **6 4 24 1** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.7 16 0.09 [0-24 yds] / **10 8 90 1** |
| DEN | Bo Nix | QB1 | 100% | 20.3 31.2 226 1.3 0.7 [181-272 yds] / **25 37 237 2 1** | 4.6 19 0.24 [7-27 yds] / **5 2 0** |  |
| DEN | Jonah Coleman | RB1 | 97% |  | 10.0 44 0.33 [20-61 yds] / **17 57 1** | 3.7 2.8 21 0.12 [6-32 yds] / **4 4 31 0** |
| DEN | J.K. Dobbins | RB2 | 96% |  | 9.7 42 0.34 [19-58 yds] / **4 18 0** | 1.5 1.1 9 0.06 [0-12 yds] / **1 1 4 0** |
| DEN | Cody Schrader | RB3 | 100% |  | 1.1 5 0.03 [0-3 yds] / **0 0 0** | 0.3 0.2 2 0.02 [0-0 yds] / **0 0 0 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.3 1 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| DEN | Courtland Sutton | WR1 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 6.0 3.7 50 0.33 [24-70 yds] / **9 5 45 1** |
| DEN | Troy Franklin | WR2 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.3 2.1 28 0.18 [7-42 yds] / **4 3 31 0** |
| DEN | Jaylen Waddle | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.4 4.0 49 0.23 [22-69 yds] / **1 1 22 0** |
| DEN | Pat Bryant | WR4 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.0 1.2 15 0.09 [0-24 yds] / **5 4 56 1** |
| DEN | Marvin Mims Jr. | WR5 | 100% |  | 0.7 4 0.04 [0-5 yds] / **1 5 0** | 1.9 1.2 15 0.06 [0-23 yds] / **2 1 0 0** |
| DEN | Adam Trautman | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.8 19 0.11 [3-29 yds] / **3 2 15 0** |
| DEN | Evan Engram | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.8 1.9 18 0.11 [0-28 yds] / **5 4 33 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.07 [0-17 yds] / **0 0 0 0** |

### Week 9: DET at MIA (2026_09_DET_MIA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIA win chance | 42% | 34% | 28% | lost |
| score MIA-DET | 24.9-27.7 | 22.1-27.6 | spread -6.5, total 49.5 | 9-19 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIA | 36 [30-40] / **30** | 29 [23-34] / **21** | 357 [305-407] / **228.0** | 2.3 [1-3] / **3.0** | 1.1 [0-2] / **1.0** |
| DET | 37 [32-41] / **30** | 24 [19-28] / **26** | 384 [327-434] / **272.0** | 2.0 [1-3] / **3.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIA | Malik Willis | QB1 | 100% | 19.7 29.4 226 1.4 0.6 [179-270 yds] / **13 25 128 0 1** | 5.3 25 0.23 [12-36 yds] / **2 7 0** |  |
| MIA | Ollie Gordon II | RB1 | 96% |  | 18.7 81 0.66 [52-105 yds] / **16 55 0** | 2.6 2.0 15 0.10 [1-22 yds] / **1 1 9 0** |
| MIA | Kaytron Allen | RB2 | 72% |  | 4.5 18 0.16 [3-26 yds] / **1 -1 0** | 0.1 0.1 1 0.01 [0-0 yds] / **1 1 46 0** |
| MIA | DJ Herman | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.8 7 0.05 [0-9 yds] / **0 0 0 0** |
| MIA | Caleb Douglas | WR1 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.0 3.9 52 0.35 [24-72 yds] / **8 6 70 0** |
| MIA | Malik Washington | WR2 | 96% |  | 1.7 10 0.11 [0-12 yds] / **1 0 0** | 6.5 4.2 56 0.37 [28-76 yds] / **3 2 21 0** |
| MIA | Chris Bell | WR3 | 97% |  | 0.6 3 0.03 [0-2 yds] / **0 0 0** | 4.2 2.7 33 0.19 [11-48 yds] / **1 0 0 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 16 0** | 1.8 1.1 13 0.06 [0-19 yds] / **0 0 0 0** |
| MIA | Jared Wayne | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 14 0.08 [0-22 yds] / **0 0 0 0** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.8 39 0.26 [18-55 yds] / **4 2 14 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-15 yds] / **2 1 6 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-6 yds] / **0 0 0 0** |
| DET | Jared Goff | QB1 | 100% | 23.0 33.3 277 2.1 0.6 [229-328 yds] / **17 25 170 0 1** | 2.6 6 0.09 [0-9 yds] / **4 5 0** |  |
| DET | Jahmyr Gibbs | RB1 | 97% |  | 20.1 92 0.80 [60-121 yds] / **20 74 1** | 5.9 4.5 38 0.33 [14-53 yds] / **1 0 0 0** |
| DET | Sione Vaki | RB2 | 33% |  | 3.9 17 0.13 [2-25 yds] / **3 14 0** | 1.3 0.9 9 0.06 [0-9 yds] / **2 2 7 0** |
| DET | Jameson Williams | WR1 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 9 0** | 7.4 4.8 71 0.56 [38-98 yds] / **2 1 31 0** |
| DET | Amon-Ra St. Brown | WR2 | 75% |  | 0.8 5 0.06 [0-2 yds] / **0 0 0** | 8.9 5.8 84 0.63 [47-112 yds] / **10 8 86 0** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.3 30 0.21 [6-44 yds] / **2 1 9 0** |
| DET | Tay Martin | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **1 1 11 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.03 [0-0 yds] / **1 1 5 0** |
| DET | Sam LaPorta | TE1 | 99% |  | 0.4 2 0.04 [0-0 yds] / **0 0 0** | 6.8 5.0 56 0.43 [28-79 yds] / **5 4 32 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-22 yds] / **0 0 0 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.07 [0-11 yds] / **1 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Sione Vaki (DET RB: 0 att, 3 car, 2 tgt, 21 yds)

### Week 9: LA at WAS (2026_09_LA_WAS)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| WAS win chance | 44% | 36% | 34% | lost |
| score WAS-LA | 23.5-25.8 | 21.6-26.2 | spread -4.5, total 48.5 | 13-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| WAS | 40 [35-44] / **41** | 26 [21-31] / **19** | 348 [295-403] / **313.0** | 2.5 [1-4] / **4.0** | 1.2 [0-2] / **2.0** |
| LA | 38 [33-43] / **44** | 23 [19-28] / **29** | 364 [309-419] / **343.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| WAS | Jayden Daniels | QB1 | 100% | 21.7 32.6 235 1.5 0.7 [190-280 yds] / **24 35 274 1 0** | 6.4 33 0.25 [18-46 yds] / **4 16 0** |  |
| WAS | Rachaad White | RB1 | 95% |  | 11.6 49 0.42 [26-67 yds] / **7 28 0** | 3.8 2.9 21 0.18 [7-31 yds] / **3 2 41 0** |
| WAS | Austin Ekeler | RB2 | 96% |  | 6.8 28 0.24 [9-40 yds] / **8 16 0** | 1.8 1.3 10 0.07 [0-15 yds] / **3 2 18 0** |
| WAS | Robert Henry Jr. (expected, did not play) | RB3 | 100% |  | 2.6 11 0.09 [0-15 yds] / **did not play** | 0.6 0.5 4 0.02 [0-3 yds] / **did not play** |
| WAS | Antonio Williams | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.8 4.2 55 0.34 [26-79 yds] / **6 3 25 0** |
| WAS | Stefon Diggs | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.8 4.9 64 0.36 [34-88 yds] / **5 3 51 0** |
| WAS | Van Jefferson | WR3 | 95% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.4 17 0.08 [0-26 yds] / **7 5 58 1** |
| WAS | Luke McCaffrey | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-6 yds] / **1 1 6 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.4 4.5 45 0.29 [21-62 yds] / **7 6 57 0** |
| WAS | John Bates | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.08 [0-18 yds] / **0 0 0 0** |
| LA | Matthew Stafford | QB1 | 100% | 23.1 34.0 266 1.8 0.7 [219-315 yds] / **26 43 228 1 1** | 2.7 7 0.10 [0-11 yds] / **1 1 0** |  |
| LA | Kyren Williams | RB1 | 97% |  | 12.1 54 0.44 [30-72 yds] / **15 45 0** | 4.5 3.4 28 0.19 [9-40 yds] / **4 3 16 0** |
| LA | Blake Corum | RB2 | 96% |  | 7.5 33 0.30 [13-47 yds] / **11 58 1** | 1.9 1.4 11 0.07 [0-16 yds] / **2 0 0 0** |
| LA | Ronnie Rivers | RB3 | 100% |  | 2.0 9 0.08 [0-11 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| LA | Puka Nacua | WR1 | 96% |  | 0.5 3 0.04 [0-4 yds] / **2 20 0** | 10.7 6.9 97 0.69 [59-127 yds] / **19 14 150 1** |
| LA | Konata Mumpfield | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 31 0.19 [6-47 yds] / **2 2 20 0** |
| LA | Tutu Atwell | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 20 0.12 [0-30 yds] / **5 2 16 0** |
| LA | Jordan Whittington | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-7 yds] / **0 0 0 0** |
| LA | CJ Daniels | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.03 [0-0 yds] / **0 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.5 37 0.27 [14-55 yds] / **5 1 13 0** |
| LA | Colby Parkinson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.0 20 0.15 [3-31 yds] / **4 4 13 0** |

### Week 9: NYG at PHI (2026_09_NYG_PHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PHI win chance | 56% | 41% | 41% | lost |
| score PHI-NYG | 22.4-21.0 | 18.1-21.2 | spread -3.0, total 38.5 | 11-19 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PHI | 36 [32-41] / **46** | 27 [22-31] / **25** | 332 [282-380] / **220.0** | 2.6 [1-4] / **7.0** | 1.2 [0-2] / **1.0** |
| NYG | 34 [29-39] / **36** | 27 [22-32] / **30** | 315 [263-366] / **244.0** | 2.6 [1-4] / **6.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PHI | Joe Milton III | QB1 | 100% | 20.4 30.9 222 1.3 0.7 [181-264 yds] / **18 34 169 0 0** | 5.0 21 0.18 [8-31 yds] / **9 64 0** |  |
| PHI | Elijah Mitchell | RB1 | 95% |  | 8.8 38 0.31 [17-51 yds] / **3 6 0** | 3.6 2.7 21 0.10 [7-29 yds] / **4 3 20 0** |
| PHI | Saquon Barkley | RB2 | 96% |  | 10.6 45 0.35 [22-62 yds] / **13 22 1** | 2.0 1.5 11 0.08 [0-17 yds] / **1 0 0 0** |
| PHI | Jaydon Blue | RB3 | 100% |  | 3.1 14 0.10 [0-20 yds] / **0 0 0** | 0.8 0.6 5 0.02 [0-6 yds] / **0 0 0 0** |
| PHI | Makai Lemon | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 7.1 4.4 60 0.35 [31-82 yds] / **9 6 61 0** |
| PHI | Darius Cooper | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.0 41 0.21 [17-57 yds] / **8 2 25 0** |
| PHI | Marquise Brown | WR3 | 97% |  | 0.4 2 0.03 [0-1 yds] / **0 0 0** | 3.1 1.9 22 0.14 [3-32 yds] / **1 1 16 0** |
| PHI | Elijah Moore | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.05 [0-12 yds] / **2 1 -3 0** |
| PHI | Dallas Goedert | TE1 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.0 4.3 43 0.29 [21-60 yds] / **6 5 50 0** |
| PHI | Eli Stowers | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.07 [0-15 yds] / **1 0 0 0** |
| NYG | J.J. McCarthy | QB1 | 100% | 18.2 28.9 202 1.1 0.8 [160-244 yds] / **12 19 127 0 0** | 6.8 30 0.18 [14-43 yds] / **4 22 0** |  |
| NYG | Devin Singletary | RB1 | 96% |  | 18.1 75 0.60 [47-97 yds] / **21 31 0** | 1.9 1.4 10 0.05 [0-15 yds] / **3 2 8 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.4 1 0.01 [0-0 yds] / **0 0 0** | 0.8 0.6 4 0.02 [0-6 yds] / **0 0 0 0** |
| NYG | Malik Nabers | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.2 5.1 67 0.42 [36-91 yds] / **8 5 43 0** |
| NYG | Malachi Fields | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 4.4 2.6 35 0.19 [12-49 yds] / **5 3 40 0** |
| NYG | Darnell Mooney | WR3 | 96% |  | 1.9 11 0.13 [0-12 yds] / **1 -4 0** | 3.0 1.8 21 0.10 [2-31 yds] / **4 3 54 0** |
| NYG | Charlie Jones | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-4 yds] / **0 0 0 0** |
| NYG | Jalin Hyatt | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.02 [0-7 yds] / **1 0 0 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.9 50 0.28 [27-66 yds] / **6 5 53 1** |
| NYG | Theo Johnson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.07 [0-17 yds] / **0 0 0 0** |
| NYG | Chris Manhertz | TE3 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 7 0.04 [0-11 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jameis Winston (NYG QB: 8 att, 2 car, 0 tgt, 82 yds), Gregory Desrosiers (NYG RB: 0 att, 3 car, 0 tgt, 20 yds)

### Week 9: NYJ at KC (2026_09_NYJ_KC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| KC win chance | 76% | 78% | 80% | won |
| score KC-NYJ | 28.7-19.8 | 28.9-19.1 | spread +9.5, total 47.5 | 35-12 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| KC | 38 [33-42] / **35** | 25 [20-29] / **31** | 385 [331-437] / **392.0** | 2.0 [1-3] / **2.0** | 1.0 [0-2] / **2.0** |
| NYJ | 38 [33-43] / **38** | 24 [19-28] / **25** | 314 [257-368] / **229.0** | 3.0 [2-4] / **5.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| KC | Patrick Mahomes | QB1 | 100% | 23.1 32.8 270 2.1 0.6 [225-319 yds] / **23 31 242 2 0** | 4.7 18 0.16 [6-26 yds] / **2 8 0** |  |
| KC | Kenneth Walker III | RB1 | 96% |  | 18.0 82 0.76 [52-107 yds] / **18 102 1** | 4.1 3.3 26 0.21 [8-39 yds] / **4 4 41 2** |
| KC | Emmett Johnson | RB2 | 97% |  | 3.0 13 0.11 [0-18 yds] / **6 34 1** | 2.5 1.9 15 0.14 [0-22 yds] / **0 0 0 0** |
| KC | Jaydn Ott | RB3 | 100% |  | 0.8 3 0.03 [0-0 yds] / **3 19 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| KC | Xavier Worthy | WR1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.5 4.3 63 0.46 [32-86 yds] / **6 6 48 0** |
| KC | Rashee Rice | WR2 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.0 4.0 56 0.41 [26-79 yds] / **7 5 49 0** |
| KC | Jalen Royals | WR3 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 2.5 1.7 21 0.15 [0-32 yds] / **2 2 18 0** |
| KC | Andrew Armstrong | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 14 0.08 [0-20 yds] / **0 0 0 0** |
| KC | Travis Kelce | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 1 1** | 6.1 4.5 49 0.39 [24-68 yds] / **6 4 72 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 15 0.13 [0-23 yds] / **1 1 11 0** |
| NYJ | Geno Smith | QB1 | 100% | 21.5 33.0 222 1.3 0.7 [179-268 yds] / **18 32 165 0 0** | 2.8 11 0.11 [1-17 yds] / **1 8 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 10.0 42 0.31 [20-58 yds] / **8 33 0** | 3.8 2.7 21 0.12 [6-31 yds] / **2 2 21 0** |
| NYJ | Breece Hall | RB2 | 96% |  | 9.1 39 0.25 [17-52 yds] / **15 61 0** | 3.4 2.5 19 0.10 [5-29 yds] / **4 3 26 0** |
| NYJ | Omar Cooper Jr. | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 3.6 48 0.29 [22-66 yds] / **11 8 58 0** |
| NYJ | Adonai Mitchell | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 3.8 50 0.26 [23-69 yds] / **7 0 0 0** |
| NYJ | Isaiah Williams | WR3 | 96% |  | 0.2 1 0.01 [0-0 yds] / **1 4 0** | 2.3 1.4 16 0.08 [0-25 yds] / **0 0 0 0** |
| NYJ | Malik McClain | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| NYJ | Mason Taylor | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.7 36 0.20 [16-52 yds] / **2 1 11 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 15 0.10 [0-23 yds] / **4 4 49 0** |

### Week 9: HOU at LAC (2026_09_HOU_LAC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LAC win chance | 48% | 32% | 33% | lost |
| score LAC-HOU | 19.7-20.6 | 17.5-23.3 | spread -5.5, total 40.5 | 22-44 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LAC | 35 [30-40] / **39** | 29 [24-33] / **30** | 305 [253-354] / **315.0** | 2.9 [1-4] / **8.0** | 1.2 [0-2] / **2.0** |
| HOU | 36 [31-41] / **40** | 24 [19-28] / **26** | 315 [265-364] / **487.0** | 2.7 [1-4] / **1.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LAC | Justin Herbert | QB1 | 100% | 18.6 28.8 192 0.9 0.7 [152-230 yds] / **13 23 193 1 1** | 5.0 22 0.20 [9-32 yds] / **1 7 0** |  |
| LAC | Omarion Hampton | RB1 | 96% |  | 13.1 54 0.37 [29-73 yds] / **13 60 0** | 2.3 1.6 13 0.06 [0-19 yds] / **0 0 0 0** |
| LAC | Kimani Vidal | RB2 | 96% |  | 7.2 29 0.20 [11-41 yds] / **7 30 0** | 2.6 1.9 14 0.08 [2-21 yds] / **3 1 6 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 4.0 16 0.10 [0-22 yds] / **7 33 0** | 1.6 1.1 8 0.04 [0-13 yds] / **4 3 34 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.01 [0-1 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **1 5 0** | 4.7 2.9 36 0.21 [13-53 yds] / **4 1 58 1** |
| LAC | Ladd McConkey (expected, did not play) | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 4.1 2.5 32 0.15 [10-47 yds] / **did not play** |
| LAC | Tre Harris | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.6 30 0.13 [10-44 yds] / **7 3 6 0** |
| LAC | KeAndre Lambert-Smith | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.06 [0-21 yds] / **4 1 50 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.01 [0-0 yds] / **2 1 15 1** |
| LAC | Charlie Kolar | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 3 0** | 3.9 2.7 27 0.16 [10-39 yds] / **3 3 31 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.8 1.9 18 0.08 [2-26 yds] / **3 2 17 0** |
| LAC | Hayden Rucci | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.03 [0-7 yds] / **0 0 0 0** |
| HOU | C.J. Stroud | QB1 | 100% | 20.2 31.5 221 1.2 0.8 [179-265 yds] / **21 35 384 5 1** | 4.2 16 0.14 [5-24 yds] / **2 20 0** |  |
| HOU | Woody Marks | RB1 | 97% |  | 14.2 58 0.45 [34-76 yds] / **18 70 0** | 3.2 2.4 18 0.10 [4-27 yds] / **4 1 4 0** |
| HOU | Emari Demercado | RB2 | 95% |  | 4.1 17 0.10 [3-25 yds] / **6 16 0** | 0.8 0.6 4 0.02 [0-5 yds] / **2 1 8 0** |
| HOU | Dare Ogunbowale | RB3 | 100% |  | 1.3 5 0.05 [0-5 yds] / **0 0 0** | 0.6 0.4 3 0.03 [0-2 yds] / **1 1 3 0** |
| HOU | Nico Collins | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 7.0 4.3 57 0.30 [27-79 yds] / **4 4 55 1** |
| HOU | Xavier Hutchinson | WR2 | 97% |  | 0.5 3 0.03 [0-2 yds] / **0 0 0** | 5.4 3.3 42 0.21 [18-61 yds] / **5 3 29 1** |
| HOU | Marvin Harrison Jr. | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.4 28 0.14 [7-40 yds] / **3 2 20 0** |
| HOU | Kayshon Boutte | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.06 [0-19 yds] / **5 4 125 2** |
| HOU | Tank Dell | WR5 | 100% |  | 0.6 3 0.04 [0-4 yds] / **0 0 0** | 1.4 0.8 10 0.05 [0-14 yds] / **9 4 105 1** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 4.1 41 0.24 [19-57 yds] / **4 2 42 0** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 12 0.07 [0-18 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Davis Mills (HOU QB: 2 att, 2 car, 0 tgt, 5 yds), DJ Uiagalelei (LAC QB: 7 att, 0 car, 0 tgt, 24 yds)

### Week 9: ARI at SEA (2026_09_ARI_SEA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SEA win chance | 65% | 74% | 79% | won |
| score SEA-ARI | 23.9-19.6 | 24.8-16.2 | spread +8.5, total 39.5 | 17-3 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SEA | 36 [31-41] / **29** | 26 [21-30] / **30** | 338 [288-388] / **297.0** | 2.4 [1-3] / **0.0** | 1.1 [0-2] / **0.0** |
| ARI | 37 [32-42] / **33** | 26 [21-30] / **18** | 309 [257-360] / **198.0** | 3.1 [2-4] / **3.0** | 1.4 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SEA | Drew Lock | QB1 | 100% | 21.6 32.1 236 1.5 0.6 [192-279 yds] / **19 28 175 1 0** | 3.1 8 0.12 [0-13 yds] / **5 16 0** |  |
| SEA | Zach Charbonnet | RB1 | 96% |  | 7.9 33 0.30 [13-46 yds] / **16 77 0** | 2.8 2.1 16 0.11 [3-22 yds] / **2 1 9 0** |
| SEA | Jadarian Price | RB2 | 96% |  | 7.0 30 0.21 [10-43 yds] / **9 24 0** | 2.6 1.9 15 0.09 [1-23 yds] / **4 4 54 0** |
| SEA | Brady Russell | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-1 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 97% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 10.2 6.5 85 0.53 [53-113 yds] / **10 7 51 0** |
| SEA | Cooper Kupp | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.0 41 0.23 [16-58 yds] / **4 3 32 0** |
| SEA | Tory Horton | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 27 0.15 [6-40 yds] / **3 2 22 0** |
| SEA | Irvin Charles (expected, did not play) | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.2 0.1 1 0.01 [0-0 yds] / **did not play** |
| SEA | AJ Barner | TE1 | 98% |  | 0.3 2 0.02 [0-0 yds] / **3 3 1** | 5.1 3.6 36 0.24 [17-50 yds] / **4 2 7 1** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.05 [0-11 yds] / **1 0 0 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 5 0.05 [0-7 yds] / **0 0 0 0** |
| ARI | Gardner Minshew | QB1 | 100% | 19.6 31.5 211 1.0 0.8 [172-254 yds] / **21 30 166 0 0** | 4.3 18 0.15 [6-25 yds] / **1 4 0** |  |
| ARI | Tyler Allgeier | RB1 | 96% |  | 16.9 68 0.55 [43-89 yds] / **17 46 0** | 2.9 2.0 15 0.06 [3-22 yds] / **3 2 0 0** |
| ARI | Evan Hull | RB2 | 98% |  | 4.0 16 0.11 [1-21 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **1 0 0 0** |
| ARI | Michael Wilson | WR1 | 96% |  | 1.0 5 0.06 [0-7 yds] / **0 0 0** | 8.7 5.2 66 0.34 [39-90 yds] / **7 6 60 0** |
| ARI | Reggie Virgil | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.8 22 0.11 [4-34 yds] / **4 1 25 0** |
| ARI | Harrison Wallace III | WR3 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.7 1.6 18 0.08 [0-30 yds] / **0 0 0 0** |
| ARI | Simi Fehoko | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.03 [0-12 yds] / **1 0 0 0** |
| ARI | Devin Duvernay | WR5 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.03 [0-11 yds] / **2 2 8 0** |
| ARI | Trey McBride | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.3 6.4 63 0.35 [38-84 yds] / **8 7 54 0** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.4 13 0.07 [0-20 yds] / **2 2 11 0** |
| ARI | Teagan Quitoriano | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 9 0.05 [0-13 yds] / **1 1 8 0** |

### Week 9: GB at NE (2026_09_GB_NE)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NE win chance | 57% | 58% | 62% | lost |
| score NE-GB | 25.7-24.0 | 23.5-20.4 | spread +3.0, total 44.5 | 27-45 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NE | 39 [34-44] / **46** | 26 [21-30] / **16** | 365 [315-414] / **387.0** | 2.4 [1-3] / **4.0** | 1.1 [0-2] / **4.0** |
| GB | 41 [36-46] / **33** | 21 [16-25] / **32** | 349 [292-404] / **478.0** | 2.8 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NE | Drake Maye | QB1 | 100% | 22.7 33.5 253 1.7 0.7 [209-301 yds] / **21 38 299 3 3** | 5.2 23 0.25 [9-33 yds] / **1 3 0** |  |
| NE | Rhamondre Stevenson | RB1 | 95% |  | 14.3 62 0.54 [36-84 yds] / **6 32 0** | 4.5 3.4 27 0.20 [9-39 yds] / **4 3 46 1** |
| NE | Corey Kiner | RB2 | 97% |  | 6.7 29 0.22 [9-40 yds] / **8 55 1** | 0.7 0.5 4 0.02 [0-4 yds] / **0 0 0 0** |
| NE | Lan Larison | RB3 | 100% |  | 1.2 5 0.04 [0-5 yds] / **1 4 0** | 0.7 0.5 4 0.03 [0-4 yds] / **1 0 0 0** |
| NE | Efton Chism III | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.4 3.5 47 0.34 [20-67 yds] / **5 5 49 1** |
| NE | DeMario Douglas | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.1 3.8 52 0.33 [24-72 yds] / **9 5 102 0** |
| NE | Kyle Williams | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 27 0.14 [6-39 yds] / **2 0 0 0** |
| NE | Mack Hollins | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 27 0.16 [6-40 yds] / **6 3 36 1** |
| NE | Eli Raridon | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.6 37 0.25 [16-52 yds] / **6 3 52 0** |
| NE | Hunter Henry | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 28 0.18 [8-40 yds] / **3 3 35 0** |
| GB | Jordan Love | QB1 | 100% | 23.6 35.8 263 1.7 0.8 [214-313 yds] / **23 29 372 3 0** | 2.8 9 0.09 [0-15 yds] / **1 13 1** |  |
| GB | Josh Jacobs | RB1 | 96% |  | 11.5 49 0.44 [25-67 yds] / **4 5 0** | 4.5 3.4 25 0.16 [8-37 yds] / **0 0 0 0** |
| GB | Pierre Strong | RB2 | 95% |  | 3.6 16 0.15 [2-22 yds] / **8 22 0** | 2.2 1.6 13 0.09 [0-18 yds] / **2 2 11 0** |
| GB | Kaleb Johnson | RB3 | 100% |  | 2.8 11 0.11 [0-16 yds] / **14 68 1** | 0.5 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| GB | Matthew Golden | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 9.1 5.7 77 0.47 [45-102 yds] / **10 10 164 1** |
| GB | Christian Watson | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.3 59 0.37 [30-81 yds] / **8 7 171 1** |
| GB | Savion Williams | WR3 | 97% |  | 0.9 4 0.06 [0-6 yds] / **3 13 0** | 3.3 2.1 25 0.13 [5-39 yds] / **4 3 25 1** |
| GB | Bo Melton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.06 [0-11 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **2 8 0** | 6.3 4.4 44 0.29 [21-61 yds] / **3 1 1 0** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-14 yds] / **0 0 0 0** |
| GB | Jonnu Smith | TE3 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.4 1.0 9 0.06 [0-14 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Tommy DeVito (NE QB: 3 att, 0 car, 0 tgt, 21 yds)

### Week 9: LV at SF (2026_09_LV_SF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SF win chance | 75% | 74% | 77% | won |
| score SF-LV | 29.1-20.4 | 28.7-20.8 | spread +8.5, total 51.5 | 38-17 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SF | 37 [32-42] / **30** | 26 [22-31] / **40** | 389 [336-441] / **417.0** | 1.8 [1-3] / **1.0** | 0.9 [0-1] / **1.0** |
| LV | 41 [36-46] / **32** | 21 [16-25] / **15** | 322 [269-375] / **240.0** | 3.2 [2-4] / **0.0** | 1.3 [0-2] / **5.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SF | Brock Purdy | QB1 | 100% | 23.6 32.8 266 2.0 0.5 [219-314 yds] / **17 25 232 2 1** | 5.5 22 0.18 [9-31 yds] / **7 40 1** |  |
| SF | Christian McCaffrey | RB1 | 96% |  | 12.6 58 0.53 [32-80 yds] / **18 68 1** | 6.5 5.0 43 0.34 [17-63 yds] / **3 2 19 1** |
| SF | Kaelon Black | RB2 | 96% |  | 8.0 37 0.33 [14-51 yds] / **11 70 0** | 1.7 1.3 12 0.09 [0-17 yds] / **0 0 0 0** |
| SF | Jordan James | RB3 | 100% |  | 1.6 7 0.06 [0-7 yds] / **3 11 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **1 4 0** | 1.5 1.2 10 0.07 [0-13 yds] / **0 0 0 0** |
| SF | Jordan Watkins | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.1 46 0.38 [18-65 yds] / **4 4 86 1** |
| SF | Brandin Cooks | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 32 0.23 [9-46 yds] / **2 2 25 0** |
| SF | Demarcus Robinson | WR3 | 75% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.3 2.2 29 0.19 [7-44 yds] / **4 3 22 0** |
| SF | Jacob Cowing | WR4 | 100% |  | 0.5 3 0.04 [0-2 yds] / **0 0 0** | 2.0 1.3 17 0.12 [0-26 yds] / **1 1 5 0** |
| SF | Brandon Aiyuk (expected, did not play) | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **did not play** | 1.2 0.8 11 0.08 [0-14 yds] / **did not play** |
| SF | George Kittle | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.5 6.4 71 0.54 [41-95 yds] / **7 4 58 0** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.10 [0-18 yds] / **1 0 0 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.04 [0-3 yds] / **0 0 0 0** |
| LV | Kirk Cousins | QB1 | 100% | 23.5 35.4 242 1.4 0.8 [192-295 yds] / **22 32 216 1 3** | 2.4 7 0.08 [0-12 yds] / **2 0 1** |  |
| LV | Ashton Jeanty | RB1 | 96% |  | 9.5 39 0.33 [18-53 yds] / **6 25 0** | 5.2 3.8 28 0.17 [11-40 yds] / **7 5 -5 0** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 7.6 32 0.23 [12-45 yds] / **6 -3 0** | 1.5 1.1 8 0.04 [0-11 yds] / **0 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.8 8 0.07 [0-9 yds] / **0 0 0** | 0.9 0.6 5 0.02 [0-6 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.5 2 0.01 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| LV | Tre Tucker | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.2 3.9 50 0.29 [22-72 yds] / **8 4 55 0** |
| LV | Jalen Nailor | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.7 36 0.18 [11-52 yds] / **4 2 9 0** |
| LV | Jack Bech | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.13 [5-39 yds] / **2 1 9 0** |
| LV | Cody White (expected, did not play) | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 1.4 0.9 10 0.04 [0-13 yds] / **did not play** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.04 [0-6 yds] / **0 0 0 0** |
| LV | Brock Bowers | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 8.6 6.0 59 0.36 [32-80 yds] / **8 7 111 1** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.7 25 0.15 [7-37 yds] / **3 3 37 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.04 [0-11 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Mac Jones (SF QB: 0 att, 3 car, 0 tgt, -3 yds)

### Week 9: TB at CHI (2026_09_TB_CHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CHI win chance | 68% | 67% | 71% | won |
| score CHI-TB | 24.4-19.1 | 26.3-21.3 | spread +6.5, total 47.5 | 27-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CHI | 36 [31-41] / **41** | 25 [21-30] / **20** | 348 [300-399] / **353.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **5.0** |
| TB | 32 [27-37] / **36** | 30 [24-34] / **28** | 307 [256-355] / **352.0** | 2.4 [1-3] / **4.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CHI | Caleb Williams | QB1 | 100% | 21.4 31.4 241 1.6 0.6 [197-284 yds] / **22 37 279 2 4** | 4.7 18 0.22 [6-27 yds] / **5 16 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 16.2 69 0.59 [41-91 yds] / **12 31 0** | 3.7 2.8 22 0.15 [7-32 yds] / **1 0 0 0** |
| CHI | Roschon Johnson | RB2 | 96% |  | 4.8 20 0.16 [4-28 yds] / **0 0 0** | 1.6 1.2 9 0.05 [0-13 yds] / **0 0 0 0** |
| CHI | Rome Odunze | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.0 56 0.37 [27-78 yds] / **7 4 60 1** |
| CHI | Kalif Raymond | WR2 | 95% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 4.0 2.6 36 0.21 [12-54 yds] / **7 4 32 0** |
| CHI | Luther Burden III | WR3 | 98% |  | 0.8 4 0.06 [0-5 yds] / **0 0 0** | 6.2 4.0 49 0.30 [22-67 yds] / **10 7 97 1** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.05 [0-9 yds] / **2 1 13 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-7 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.1 5.2 54 0.37 [30-72 yds] / **6 4 54 0** |
| CHI | Sam Roush | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.08 [0-16 yds] / **2 2 23 0** |
| CHI | Stephen Carlson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.03 [0-5 yds] / **0 0 0 0** |
| TB | Baker Mayfield | QB1 | 100% | 16.7 26.7 184 1.0 0.7 [140-226 yds] / **18 32 243 0 2** | 3.7 18 0.13 [6-26 yds] / **1 0 0** |  |
| TB | Bucky Irving | RB1 | 97% |  | 15.8 65 0.43 [38-86 yds] / **20 97 2** | 2.5 1.9 14 0.06 [1-21 yds] / **5 4 28 0** |
| TB | Kenny Gainwell | RB2 | 96% |  | 7.5 32 0.21 [10-46 yds] / **5 16 0** | 2.2 1.6 11 0.08 [0-17 yds] / **3 3 60 0** |
| TB | Sean Tucker | RB3 | 100% |  | 2.8 12 0.07 [0-16 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| TB | Emeka Egbuka | WR1 | 86% |  | 0.3 2 0.02 [0-0 yds] / **1 1 0** | 6.3 3.9 52 0.30 [25-71 yds] / **5 3 38 0** |
| TB | Chris Godwin Jr. | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **1 12 0** | 4.8 2.8 36 0.21 [15-53 yds] / **3 2 16 0** |
| TB | Ted Hurst III | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 1.9 23 0.10 [3-36 yds] / **1 0 0 0** |
| TB | Tez Johnson | WR4 | 100% |  | 0.4 2 0.02 [0-1 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-14 yds] / **5 2 76 0** |
| TB | Cade Otton | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.8 29 0.17 [10-41 yds] / **8 4 25 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.05 [0-11 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Salvon Ahmed (CHI RB: 0 att, 5 car, 0 tgt, 25 yds)

### Week 9: BUF at MIN (2026_09_BUF_MIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIN win chance | 36% | 44% | 38% | lost |
| score MIN-BUF | 21.0-25.4 | 21.7-23.4 | spread -3.0, total 45.5 | 6-23 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIN | 38 [33-43] / **33** | 24 [19-28] / **12** | 318 [271-367] / **178.0** | 3.0 [2-4] / **2.0** | 1.4 [0-2] / **3.0** |
| BUF | 36 [31-40] / **36** | 28 [23-32] / **40** | 357 [308-407] / **342.0** | 2.0 [1-3] / **4.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIN | Carson Wentz | QB1 | 100% | 21.0 32.6 228 1.3 0.9 [187-272 yds] / **8 25 81 0 2** | 3.3 13 0.13 [3-20 yds] / **1 0 0** |  |
| MIN | Aaron Jones | RB1 | 96% |  | 11.6 46 0.36 [23-63 yds] / **5 16 0** | 3.2 2.4 18 0.09 [5-26 yds] / **1 1 5 0** |
| MIN | Jordan Mason | RB2 | 96% |  | 8.6 35 0.25 [16-50 yds] / **6 35 0** | 1.7 1.3 10 0.04 [0-14 yds] / **3 2 7 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.9 4 0.03 [0-3 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-3 yds] / **1 1 2 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| MIN | Jordan Addison | WR1 | 96% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 7.4 4.6 61 0.36 [32-81 yds] / **3 2 28 0** |
| MIN | Justin Jefferson | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.2 4.9 64 0.38 [36-87 yds] / **11 3 58 0** |
| MIN | Tai Felton | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.1 13 0.06 [0-20 yds] / **0 0 0 0** |
| MIN | Myles Price | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-9 yds] / **4 1 6 0** |
| MIN | T.J. Hockenson | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 4.3 42 0.27 [22-59 yds] / **7 4 33 0** |
| MIN | Ben Yurosek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.06 [0-17 yds] / **0 0 0 0** |
| MIN | Gavin Bartholomew | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.09 [0-16 yds] / **0 0 0 0** |
| BUF | Josh Allen | QB1 | 100% | 20.4 30.3 230 1.5 0.7 [189-275 yds] / **21 31 234 1 1** | 7.2 32 0.44 [16-44 yds] / **6 15 0** |  |
| BUF | James Cook | RB1 | 96% |  | 16.4 73 0.52 [47-93 yds] / **31 107 1** | 3.0 2.3 18 0.11 [3-27 yds] / **1 0 0 0** |
| BUF | Ty Johnson | RB2 | 96% |  | 2.4 10 0.10 [0-14 yds] / **1 1 0** | 2.5 1.9 15 0.11 [0-23 yds] / **2 2 36 0** |
| BUF | Ray Davis | RB3 | 100% |  | 2.3 11 0.07 [0-13 yds] / **2 2 0** | 0.6 0.5 4 0.03 [0-2 yds] / **1 0 0 0** |
| BUF | Keon Coleman | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.2 44 0.29 [19-61 yds] / **6 3 17 0** |
| BUF | Khalil Shakir | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 3.8 53 0.36 [24-72 yds] / **4 4 58 0** |
| BUF | DJ Moore | WR3 | 97% |  | 0.6 3 0.04 [0-4 yds] / **1 11 0** | 5.2 3.3 42 0.23 [18-60 yds] / **5 3 25 0** |
| BUF | Greg Dortch | WR4 | 100% |  | 0.6 3 0.04 [0-3 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-4 yds] / **0 0 0 0** |
| BUF | Dawson Knox | TE1 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.1 22 0.15 [5-32 yds] / **5 4 37 0** |
| BUF | Dalton Kincaid | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.6 25 0.21 [8-38 yds] / **3 3 28 0** |

Played but not expected by the model (3+ attempts / carries / targets): Kyle Allen (BUF QB: 0 att, 3 car, 0 tgt, -2 yds), Max Brosmer (MIN QB: 7 att, 0 car, 0 tgt, 58 yds)

### Week 10: WAS at NYG (2026_10_WAS_NYG)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYG win chance | 48% | 53% | 53% | lost |
| score NYG-WAS | 21.7-22.5 | 21.4-20.3 | spread +1.5, total 40.5 | 21-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYG | 36 [30-40] / **40** | 26 [21-31] / **26** | 326 [273-378] / **400.0** | 2.6 [1-4] / **1.0** | 1.2 [0-2] / **2.0** |
| WAS | 37 [32-42] / **39** | 26 [22-31] / **30** | 334 [286-381] / **342.0** | 2.3 [1-3] / **1.0** | 1.2 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYG | J.J. McCarthy | QB1 | 100% | 20.0 30.4 219 1.3 0.7 [176-263 yds] / **23 36 293 1 1** | 3.8 16 0.15 [4-23 yds] / **6 34 0** |  |
| NYG | Devin Singletary | RB1 | 96% |  | 9.0 38 0.30 [17-52 yds] / **1 3 0** | 2.4 1.7 13 0.06 [0-21 yds] / **0 0 0 0** |
| NYG | Cam Skattebo | RB2 | 97% |  | 12.4 52 0.37 [26-72 yds] / **18 78 2** | 2.3 1.7 13 0.08 [0-19 yds] / **4 3 44 0** |
| NYG | Gregory Desrosiers | RB3 | 100% |  | 1.8 8 0.06 [0-10 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 3 0.02 [0-4 yds] / **0 0 0 0** |
| NYG | Malachi Fields | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 2.9 39 0.24 [14-58 yds] / **4 3 62 0** |
| NYG | Malik Nabers | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.7 4.7 62 0.37 [33-85 yds] / **7 5 44 0** |
| NYG | Darnell Mooney | WR3 | 97% |  | 0.5 3 0.03 [0-2 yds] / **0 0 0** | 3.3 2.1 25 0.13 [6-37 yds] / **5 2 8 0** |
| NYG | Jalin Hyatt | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-3 yds] / **0 0 0 0** |
| NYG | Charlie Jones | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.04 [0-6 yds] / **0 0 0 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.6 47 0.29 [24-64 yds] / **11 9 127 1** |
| NYG | Chris Manhertz | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.05 [0-12 yds] / **0 0 0 0** |
| NYG | Theo Johnson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 10 0.07 [0-16 yds] / **3 1 8 0** |
| WAS | Jayden Daniels | QB1 | 100% | 19.9 30.5 220 1.3 0.7 [179-258 yds] / **23 33 249 3 2** | 6.3 31 0.23 [16-43 yds] / **11 28 0** |  |
| WAS | Rachaad White | RB1 | 96% |  | 11.2 47 0.40 [24-63 yds] / **11 47 0** | 3.1 2.3 18 0.10 [4-26 yds] / **2 1 5 0** |
| WAS | Austin Ekeler | RB2 | 96% |  | 8.1 35 0.29 [15-49 yds] / **9 26 0** | 1.9 1.4 11 0.08 [0-16 yds] / **4 4 26 0** |
| WAS | Robert Henry Jr. | RB3 | 100% |  | 2.4 10 0.10 [0-13 yds] / **2 4 0** | 0.5 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| WAS | Antonio Williams | WR1 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 5.5 3.5 46 0.29 [20-66 yds] / **2 2 42 1** |
| WAS | Stefon Diggs | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.9 3.6 49 0.26 [21-70 yds] / **10 6 83 1** |
| WAS | Treylon Burks | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.5 30 0.17 [8-45 yds] / **3 2 27 0** |
| WAS | Van Jefferson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.3 15 0.08 [0-23 yds] / **0 0 0 0** |
| WAS | Luke McCaffrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.02 [0-5 yds] / **0 0 0 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.8 39 0.28 [17-55 yds] / **8 4 24 0** |
| WAS | Ben Sinnott | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.05 [0-12 yds] / **4 4 42 1** |
| WAS | John Bates | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |

### Week 10: NE at DET (2026_10_NE_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 53% | 53% | 57% | won |
| score DET-NE | 26.8-25.8 | 26.1-25.2 | spread +2.5, total 50.5 | 35-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 39 [33-44] / **34** | 25 [20-29] / **31** | 376 [320-429] / **496.0** | 2.3 [1-3] / **2.0** | 1.2 [0-2] / **2.0** |
| NE | 40 [35-45] / **36** | 24 [20-29] / **21** | 371 [315-421] / **152.0** | 2.4 [1-3] / **5.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 23.8 35.1 271 1.9 0.7 [220-322 yds] / **20 31 303 3 2** | 2.5 6 0.07 [0-9 yds] / **1 3 0** |  |
| DET | Jahmyr Gibbs | RB1 | 96% |  | 19.0 85 0.76 [54-109 yds] / **22 153 2** | 5.5 4.2 33 0.27 [12-48 yds] / **8 7 99 0** |
| DET | Sione Vaki | RB2 | 66% |  | 4.0 19 0.18 [2-25 yds] / **6 28 0** | 1.5 1.1 9 0.09 [0-13 yds] / **1 1 17 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 1.1 5 0.04 [0-1 yds] / **2 9 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 97% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 7.1 4.5 62 0.45 [30-85 yds] / **7 4 50 0** |
| DET | Amon-Ra St. Brown | WR2 | 75% |  | 0.5 3 0.03 [0-0 yds] / **0 0 0** | 9.9 6.3 88 0.57 [51-118 yds] / **5 4 98 2** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.4 28 0.18 [6-42 yds] / **5 2 19 1** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.03 [0-0 yds] / **0 0 0 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 6 0.04 [0-5 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 7.1 5.2 55 0.43 [29-74 yds] / **4 1 16 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-22 yds] / **2 2 11 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.05 [0-14 yds] / **0 0 0 0** |
| NE | Drake Maye | QB1 | 100% | 23.0 34.2 261 1.8 0.7 [211-312 yds] / **3 4 48 0 0** | 4.9 23 0.23 [9-34 yds] / **1 11 0** |  |
| NE | Rhamondre Stevenson | RB1 | 67% |  | 12.2 53 0.48 [27-70 yds] / **6 4 0** | 4.0 3.0 22 0.17 [5-33 yds] / **1 1 1 0** |
| NE | Corey Kiner | RB2 | 96% |  | 9.7 43 0.34 [14-61 yds] / **10 25 0** | 0.6 0.4 4 0.03 [0-1 yds] / **0 0 0 0** |
| NE | Lan Larison | RB3 | 100% |  | 1.9 8 0.07 [0-9 yds] / **1 2 0** | 0.8 0.6 5 0.03 [0-4 yds] / **3 2 15 1** |
| NE | Reggie Gilliam | FB | 100% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 0.9 0.7 5 0.04 [0-6 yds] / **1 1 6 0** |
| NE | A.J. Brown | WR1 | 75% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 7.5 4.9 67 0.49 [34-93 yds] / **6 2 27 0** |
| NE | DeMario Douglas | WR2 | 96% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 6.3 4.1 55 0.36 [26-76 yds] / **3 1 4 0** |
| NE | Mack Hollins | WR3 | 96% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 5.6 3.6 44 0.27 [16-63 yds] / **6 5 48 0** |
| NE | Kyle Williams | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.0 1.3 15 0.10 [0-23 yds] / **1 0 0 0** |
| NE | Efton Chism III | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 2.8 1.8 21 0.15 [0-32 yds] / **1 0 0 0** |
| NE | Eli Raridon | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.5 35 0.21 [13-51 yds] / **1 1 6 0** |
| NE | Hunter Henry | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.5 24 0.18 [5-35 yds] / **3 2 22 0** |
| NE | Cameron Latu | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 3 0.03 [0-0 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Joshua Dobbs (DET QB: 1 att, 3 car, 0 tgt, 5 yds), Tommy DeVito (NE QB: 24 att, 4 car, 0 tgt, 100 yds)

### Week 10: BUF at NYJ (2026_10_BUF_NYJ)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYJ win chance | 30% | 27% | 20% | lost |
| score NYJ-BUF | 21.2-28.1 | 21.8-29.5 | spread -8.5, total 50.5 | 12-31 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYJ | 38 [33-43] / **48** | 24 [20-29] / **23** | 328 [273-378] / **376.0** | 3.0 [2-4] / **4.0** | 1.3 [0-2] / **3.0** |
| BUF | 35 [30-40] / **22** | 27 [22-32] / **29** | 383 [329-434] / **392.0** | 1.8 [1-3] / **1.0** | 1.0 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYJ | Geno Smith | QB1 | 100% | 21.4 32.8 231 1.3 0.8 [183-280 yds] / **13 21 148 0 0** | 2.9 11 0.11 [1-17 yds] / **0 0 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 9.7 40 0.30 [20-53 yds] / **8 40 0** | 3.0 2.3 17 0.10 [4-25 yds] / **1 1 6 0** |
| NYJ | Breece Hall | RB2 | 96% |  | 9.6 41 0.32 [19-56 yds] / **11 41 0** | 3.1 2.3 18 0.10 [4-26 yds] / **4 4 67 0** |
| NYJ | Garrett Wilson | WR1 | 84% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.5 4.8 63 0.38 [33-87 yds] / **14 7 106 0** |
| NYJ | Omar Cooper Jr. | WR2 | 86% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 3.8 51 0.27 [25-72 yds] / **0 0 0 0** |
| NYJ | Adonai Mitchell | WR3 | 86% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 3.6 42 0.23 [17-61 yds] / **8 3 59 0** |
| NYJ | Isaiah Williams | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.04 [0-13 yds] / **7 4 24 0** |
| NYJ | Malik McClain | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.9 29 0.19 [10-42 yds] / **4 4 20 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.6 15 0.08 [0-24 yds] / **2 1 3 0** |
| BUF | Josh Allen | QB1 | 100% | 21.1 30.4 251 1.9 0.6 [206-297 yds] / **11 21 196 1 1** | 6.6 29 0.44 [13-40 yds] / **5 5 2** |  |
| BUF | James Cook | RB1 | 97% |  | 17.4 82 0.61 [50-105 yds] / **18 157 1** | 2.5 1.9 17 0.13 [0-24 yds] / **1 0 0 0** |
| BUF | Ty Johnson | RB2 | 96% |  | 1.7 8 0.06 [0-10 yds] / **0 0 0** | 2.4 1.9 15 0.13 [0-22 yds] / **1 1 4 0** |
| BUF | Ray Davis | RB3 | 100% |  | 1.9 9 0.05 [0-11 yds] / **3 8 0** | 0.6 0.4 4 0.03 [0-1 yds] / **0 0 0 0** |
| BUF | Keon Coleman | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.1 46 0.36 [17-68 yds] / **3 1 11 0** |
| BUF | Khalil Shakir | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **3 29 0** | 5.2 3.4 49 0.37 [22-71 yds] / **3 2 26 0** |
| BUF | DJ Moore | WR3 | 97% |  | 0.6 4 0.04 [0-3 yds] / **1 4 0** | 5.0 3.3 44 0.28 [16-65 yds] / **6 4 90 1** |
| BUF | Skyler Bell | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 12 0.08 [0-16 yds] / **0 0 0 0** |
| BUF | Greg Dortch | WR5 | 100% |  | 0.6 4 0.04 [0-3 yds] / **0 0 0** | 1.1 0.7 9 0.06 [0-12 yds] / **1 0 0 0** |
| BUF | Dawson Knox | TE1 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.3 2.5 27 0.22 [7-39 yds] / **3 1 7 0** |
| BUF | Dalton Kincaid | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.4 25 0.18 [5-38 yds] / **3 2 58 0** |

Played but not expected by the model (3+ attempts / carries / targets): Cade Klubnik (NYJ QB: 20 att, 3 car, 0 tgt, 163 yds)

### Week 10: CAR at NO (2026_10_CAR_NO)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NO win chance | 55% | 53% | 50% | lost |
| score NO-CAR | 25.4-23.5 | 23.7-22.6 | spread +1.5, total 48.5 | 17-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NO | 39 [33-44] / **43** | 25 [20-30] / **23** | 357 [303-409] / **222.0** | 2.6 [1-4] / **3.0** | 1.2 [0-2] / **2.0** |
| CAR | 40 [34-45] / **34** | 25 [20-29] / **32** | 350 [297-402] / **283.0** | 2.7 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NO | Tyler Shough | QB1 | 100% | 22.6 33.4 250 1.6 0.7 [206-301 yds] / **25 35 187 1 1** | 5.0 20 0.30 [7-28 yds] / **6 25 0** |  |
| NO | Alvin Kamara | RB1 | 96% |  | 6.8 30 0.24 [10-42 yds] / **2 4 1** | 3.9 2.9 22 0.14 [6-31 yds] / **4 3 10 1** |
| NO | Audric Estime | RB2 | 96% |  | 8.8 38 0.28 [17-51 yds] / **7 6 0** | 2.0 1.5 12 0.08 [0-16 yds] / **1 1 5 0** |
| NO | Travis Etienne | RB3 | 100% |  | 5.9 25 0.19 [5-37 yds] / **8 14 0** | 1.9 1.5 11 0.08 [0-17 yds] / **5 3 20 0** |
| NO | Devaughn Vele | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 3.9 52 0.35 [24-70 yds] / **2 2 14 0** |
| NO | Chris Olave | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.5 5.3 72 0.43 [40-97 yds] / **4 3 30 0** |
| NO | Bryce Lance | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 24 0.15 [4-33 yds] / **0 0 0 0** |
| NO | Jordyn Tyson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 15 0.10 [0-22 yds] / **13 11 80 0** |
| NO | Barion Brown | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-9 yds] / **0 0 0 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 30 0.19 [11-44 yds] / **3 2 28 0** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 14 0.10 [0-21 yds] / **1 0 0 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.06 [0-12 yds] / **0 0 0 0** |
| CAR | Bryce Young | QB1 | 100% | 22.1 34.0 248 1.5 0.8 [202-295 yds] / **17 30 200 0 0** | 3.7 16 0.11 [5-24 yds] / **1 1 0** |  |
| CAR | Chuba Hubbard | RB1 | 96% |  | 16.8 71 0.65 [44-94 yds] / **27 92 2** | 4.4 3.3 24 0.15 [8-35 yds] / **5 5 80 0** |
| CAR | Trevor Etienne | RB2 | 97% |  | 2.9 12 0.08 [0-17 yds] / **3 1 0** | 0.7 0.5 4 0.03 [0-5 yds] / **2 2 9 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 1.8 7 0.05 [0-8 yds] / **0 0 0** | 0.2 0.1 1 0.00 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.1 5.1 69 0.43 [39-95 yds] / **7 3 35 0** |
| CAR | Jalen Coker | WR2 | 96% |  | 0.3 1 0.01 [0-0 yds] / **1 3 0** | 6.5 4.0 53 0.32 [26-74 yds] / **4 0 0 0** |
| CAR | Xavier Legette | WR3 | 85% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 27 0.15 [6-41 yds] / **0 0 0 0** |
| CAR | John Metchie III | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.1 13 0.08 [0-21 yds] / **1 1 4 0** |
| CAR | Brycen Tremayne | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.07 [0-18 yds] / **0 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 29 0.20 [11-42 yds] / **5 4 48 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.3 22 0.15 [4-34 yds] / **4 2 24 0** |

### Week 10: HOU at CLE (2026_10_HOU_CLE)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CLE win chance | 45% | 36% | 36% | won |
| score CLE-HOU | 20.9-22.8 | 18.2-22.6 | spread -4.5, total 40.5 | 27-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CLE | 40 [34-45] / **46** | 25 [20-30] / **22** | 320 [269-374] / **380.0** | 3.2 [2-4] / **4.0** | 1.4 [0-2] / **1.0** |
| HOU | 38 [33-43] / **42** | 23 [19-28] / **24** | 333 [280-383] / **290.0** | 2.6 [1-4] / **1.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CLE | Deshaun Watson | QB1 | 100% | 21.3 33.0 222 1.2 0.8 [178-266 yds] / **25 40 312 0 1** | 5.1 22 0.18 [8-33 yds] / **8 49 1** |  |
| CLE | Dylan Sampson | RB1 | 95% |  | 6.0 24 0.16 [7-35 yds] / **4 6 0** | 4.3 3.1 23 0.12 [8-34 yds] / **6 4 31 0** |
| CLE | Quinshon Judkins | RB2 | 95% |  | 11.6 46 0.37 [24-63 yds] / **10 38 1** | 2.7 2.0 14 0.09 [1-21 yds] / **5 3 33 0** |
| CLE | Jaleel McLaughlin | RB3 | 100% |  | 2.4 10 0.07 [0-13 yds] / **0 0 0** | 0.9 0.7 5 0.03 [0-7 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 75% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.4 58 0.30 [29-80 yds] / **2 1 16 0** |
| CLE | KC Concepcion | WR2 | 97% |  | 0.9 4 0.06 [0-6 yds] / **1 6 1** | 6.6 4.0 50 0.26 [25-71 yds] / **8 3 21 0** |
| CLE | Jerry Jeudy | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.6 30 0.13 [10-44 yds] / **4 2 74 0** |
| CLE | Tylan Wallace | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-2 yds] / **2 2 9 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.5 4.5 43 0.25 [22-60 yds] / **9 7 91 0** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 6 0.04 [0-10 yds] / **1 0 0 0** |
| HOU | C.J. Stroud | QB1 | 100% | 21.3 32.8 236 1.4 0.8 [193-279 yds] / **20 38 211 3 1** | 4.1 15 0.14 [4-23 yds] / **3 20 0** |  |
| HOU | Woody Marks | RB1 | 96% |  | 13.4 57 0.48 [31-76 yds] / **12 50 0** | 3.4 2.5 19 0.11 [5-27 yds] / **1 1 15 0** |
| HOU | Emari Demercado | RB2 | 96% |  | 4.5 19 0.15 [4-28 yds] / **7 16 0** | 1.2 0.9 7 0.04 [0-11 yds] / **2 1 -1 0** |
| HOU | Dare Ogunbowale | RB3 | 100% |  | 1.0 4 0.03 [0-2 yds] / **1 2 0** | 0.7 0.5 4 0.03 [0-4 yds] / **1 1 13 0** |
| HOU | Nico Collins | WR1 | 96% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.8 4.2 56 0.33 [27-78 yds] / **16 9 94 1** |
| HOU | Xavier Hutchinson | WR2 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 5.8 3.5 47 0.27 [21-68 yds] / **9 4 58 1** |
| HOU | Tank Dell | WR3 | 97% |  | 0.4 2 0.02 [0-0 yds] / **1 0 0** | 4.7 3.0 34 0.18 [11-50 yds] / **4 3 21 0** |
| HOU | Kayshon Boutte | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 15 0.07 [0-23 yds] / **1 0 0 0** |
| HOU | Nikko Remigio | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.5 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 4.1 41 0.23 [19-57 yds] / **2 1 11 1** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 12 0.07 [0-20 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Malachi Corley (CLE WR: 0 att, 0 car, 3 tgt, 37 yds)

### Week 10: JAX at TEN (2026_10_JAX_TEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| TEN win chance | 30% | 22% | 17% | lost |
| score TEN-JAX | 19.8-26.8 | 17.0-27.4 | spread -10.5, total 45.5 | 23-40 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| TEN | 38 [33-43] / **43** | 25 [20-30] / **17** | 312 [256-368] / **327.0** | 3.2 [2-4] / **1.0** | 1.3 [0-2] / **1.0** |
| JAX | 35 [30-39] / **37** | 26 [22-31] / **36** | 373 [322-425] / **459.0** | 1.9 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| TEN | Cam Ward | QB1 | 100% | 20.3 31.8 216 1.1 0.8 [171-260 yds] / **28 39 231 2 1** | 3.8 17 0.16 [5-25 yds] / **3 39 0** |  |
| TEN | Tony Pollard | RB1 | 96% |  | 17.4 72 0.55 [45-95 yds] / **9 33 0** | 3.6 2.6 20 0.09 [6-30 yds] / **9 8 66 1** |
| TEN | Tyjae Spears | RB2 | 72% |  | 4.4 19 0.13 [2-25 yds] / **4 28 0** | 3.4 2.5 19 0.10 [6-27 yds] / **1 1 0 0** |
| TEN | Julius Chestnut (expected, did not play) | RB3 | 100% |  | 1.1 4 0.03 [0-2 yds] / **did not play** | 0.2 0.2 1 0.00 [0-0 yds] / **did not play** |
| TEN | Wan'Dale Robinson | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.8 4.7 59 0.32 [32-81 yds] / **4 3 10 0** |
| TEN | Elic Ayomanor | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 2.8 37 0.16 [16-52 yds] / **10 5 79 0** |
| TEN | Chimere Dike | WR3 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 5 0** | 3.9 2.4 28 0.12 [8-41 yds] / **3 2 16 0** |
| TEN | Calvin Ridley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 14 0.06 [0-20 yds] / **0 0 0 0** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.4 34 0.21 [15-50 yds] / **4 4 23 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 13 0.07 [0-19 yds] / **3 2 6 1** |
| JAX | Trevor Lawrence | QB1 | 100% | 21.2 31.0 254 1.8 0.6 [210-301 yds] / **25 35 352 3 1** | 4.6 17 0.22 [5-25 yds] / **4 27 0** |  |
| JAX | Bhayshul Tuten | RB1 | 97% |  | 13.1 59 0.45 [32-79 yds] / **26 88 1** | 2.2 1.7 14 0.11 [0-20 yds] / **4 3 25 0** |
| JAX | Chris Rodriguez Jr. | RB2 | 96% |  | 7.0 31 0.21 [10-47 yds] / **4 5 0** | 1.3 1.0 8 0.07 [0-11 yds] / **0 0 0 0** |
| JAX | Parker Washington | WR1 | 97% |  | 0.2 2 0.02 [0-0 yds] / **0 0 0** | 6.9 4.5 66 0.49 [32-90 yds] / **9 7 152 1** |
| JAX | Jakobi Meyers | WR2 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 0 0** | 5.5 3.5 50 0.34 [20-72 yds] / **6 3 34 0** |
| JAX | Josh Cameron | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.0 26 0.18 [5-39 yds] / **3 3 67 1** |
| JAX | Brian Thomas Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 16 0.10 [0-23 yds] / **4 3 29 0** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 3 0** | 1.3 0.8 12 0.08 [0-16 yds] / **2 2 16 0** |
| JAX | Brenton Strange | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.7 39 0.31 [15-56 yds] / **3 2 9 1** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 13 0.11 [0-19 yds] / **2 1 12 0** |

Played but not expected by the model (3+ attempts / carries / targets): Xavier Restrepo (TEN WR: 0 att, 0 car, 3 tgt, 31 yds)

### Week 10: KC at ATL (2026_10_KC_ATL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ATL win chance | 37% | 33% | 39% | lost |
| score ATL-KC | 21.7-26.4 | 21.2-26.3 | spread -3.0, total 47.5 | 13-35 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ATL | 37 [32-42] / **48** | 26 [21-30] / **20** | 328 [281-377] / **370.0** | 2.9 [2-4] / **3.0** | 1.3 [0-2] / **2.0** |
| KC | 37 [32-42] / **38** | 25 [20-30] / **27** | 368 [315-421] / **461.0** | 2.1 [1-3] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ATL | Michael Penix Jr. | QB1 | 100% | 20.7 31.8 224 1.3 0.8 [182-268 yds] / **23 43 286 0 1** | 4.3 18 0.13 [6-27 yds] / **4 29 0** |  |
| ATL | Bijan Robinson | RB1 | 96% |  | 18.1 75 0.57 [47-98 yds] / **16 71 1** | 4.9 3.6 27 0.17 [11-39 yds] / **5 4 6 0** |
| ATL | Khalil Herbert | RB2 | 96% |  | 3.6 16 0.12 [0-21 yds] / **0 0 0** | 1.7 1.3 10 0.05 [0-15 yds] / **3 2 7 0** |
| ATL | Drake London | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 8.4 5.3 69 0.39 [40-93 yds] / **12 6 109 0** |
| ATL | Jahan Dotson | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.7 2.9 38 0.23 [15-56 yds] / **6 3 63 0** |
| ATL | Olamide Zaccheaus | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 1.9 23 0.12 [5-35 yds] / **4 2 17 0** |
| ATL | Chris Blair | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.04 [0-9 yds] / **4 1 26 0** |
| ATL | Beaux Collins | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-5 yds] / **2 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.6 37 0.23 [16-52 yds] / **5 4 50 0** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.5 2 0.04 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-14 yds] / **0 0 0 0** |
| KC | Patrick Mahomes | QB1 | 100% | 21.0 31.9 251 1.7 0.7 [204-298 yds] / **22 35 348 5 0** | 8.1 37 0.24 [18-51 yds] / **2 15 0** |  |
| KC | Emmett Johnson | RB1 | 96% |  | 15.6 67 0.70 [42-87 yds] / **22 101 0** | 1.9 1.4 11 0.08 [0-17 yds] / **7 6 70 2** |
| KC | Josh Downs | WR1 | 96% |  | 0.7 4 0.06 [0-5 yds] / **0 0 0** | 6.1 3.9 53 0.36 [27-71 yds] / **5 4 53 1** |
| KC | Xavier Worthy | WR2 | 96% |  | 0.5 2 0.03 [0-1 yds] / **0 0 0** | 6.0 3.8 53 0.35 [24-74 yds] / **3 0 0 0** |
| KC | Rashee Rice | WR3 | 97% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 6.0 3.9 47 0.28 [22-67 yds] / **6 5 82 0** |
| KC | Jalen Royals | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.3 0.8 10 0.07 [0-13 yds] / **0 0 0 0** |
| KC | Travis Kelce | TE1 | 97% |  | 0.9 5 0.07 [0-6 yds] / **0 0 0** | 6.1 4.3 47 0.32 [22-65 yds] / **2 2 30 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.4 14 0.11 [0-20 yds] / **3 1 6 0** |

Played but not expected by the model (3+ attempts / carries / targets): Cyrus Allen (KC WR: 0 att, 0 car, 4 tgt, 44 yds)

### Week 10: MIA at IND (2026_10_MIA_IND)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| IND win chance | 58% | 61% | 66% | won |
| score IND-MIA | 21.8-19.6 | 20.4-16.9 | spread +4.5, total 37.5 | 24-22 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| IND | 34 [29-39] / **25** | 26 [21-31] / **32** | 322 [273-368] / **279.0** | 2.4 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |
| MIA | 32 [27-37] / **37** | 28 [23-33] / **26** | 305 [258-350] / **293.0** | 2.5 [1-4] / **3.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| IND | Daniel Jones | QB1 | 100% | 19.9 29.7 213 1.3 0.6 [173-252 yds] / **11 22 108 1 2** | 4.5 18 0.18 [6-26 yds] / **5 9 0** |  |
| IND | Jonathan Taylor | RB1 | 97% |  | 14.5 62 0.47 [36-81 yds] / **16 83 0** | 5.1 3.8 30 0.20 [12-42 yds] / **4 2 20 0** |
| IND | Seth McGowan | RB2 | 96% |  | 4.6 20 0.14 [4-28 yds] / **12 77 1** | 1.3 1.0 7 0.04 [0-11 yds] / **0 0 0 0** |
| IND | DJ Giddens | RB3 | 100% |  | 3.5 15 0.10 [0-21 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-1 yds] / **0 0 0 0** |
| IND | Laquon Treadwell | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.4 47 0.27 [19-70 yds] / **3 3 24 1** |
| IND | Ashton Dulin | WR2 | 97% |  | 0.5 3 0.03 [0-3 yds] / **0 0 0** | 2.9 1.8 25 0.14 [5-37 yds] / **2 1 30 0** |
| IND | Deion Burks | WR3 | 98% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.0 1.3 16 0.07 [0-24 yds] / **2 0 0 0** |
| IND | Nick Westbrook-Ikhine | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.04 [0-7 yds] / **1 0 0 0** |
| IND | Anthony Gould | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-10 yds] / **4 2 28 0** |
| IND | Tyler Warren | TE1 | 98% |  | 0.2 1 0.01 [0-0 yds] / **1 3 0** | 9.2 6.6 67 0.41 [42-87 yds] / **3 2 1 0** |
| IND | Andrew Ogletree | TE2 | 100% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.07 [0-17 yds] / **2 1 5 0** |
| IND | Pharaoh Brown | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **0 0 0 0** |
| MIA | Kyle McCord | QB1 | 100% | 17.6 27.6 192 1.1 0.7 [153-230 yds] / **17 32 209 0 0** | 3.6 14 0.14 [4-21 yds] / **2 4 1** |  |
| MIA | Ollie Gordon II | RB1 | 96% |  | 17.3 72 0.47 [44-94 yds] / **20 76 0** | 2.5 1.8 13 0.07 [1-20 yds] / **5 4 39 0** |
| MIA | Jaylen Wright | RB2 | 96% |  | 4.5 19 0.13 [3-27 yds] / **3 -2 0** | 0.8 0.6 4 0.02 [0-6 yds] / **2 2 17 0** |
| MIA | Kaytron Allen | RB3 | 100% |  | 2.5 11 0.08 [0-15 yds] / **1 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **1 1 -4 0** |
| MIA | DJ Herman | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.03 [0-8 yds] / **1 1 10 0** |
| MIA | Caleb Douglas | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.0 52 0.31 [26-71 yds] / **8 3 71 0** |
| MIA | Malik Washington | WR2 | 96% |  | 1.3 7 0.08 [0-11 yds] / **0 0 0** | 6.1 3.7 48 0.25 [22-66 yds] / **3 3 50 0** |
| MIA | Kevin Coleman Jr. | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.8 1.7 20 0.10 [0-32 yds] / **6 1 6 0** |
| MIA | Jalen Tolbert | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **2 2 49 1** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.6 36 0.22 [17-50 yds] / **2 0 0 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 10 0.06 [0-16 yds] / **1 1 5 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 5 0.03 [0-7 yds] / **0 0 0 0** |

### Week 10: MIN at GB (2026_10_MIN_GB)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| GB win chance | 68% | 57% | 57% | lost |
| score GB-MIN | 25.8-19.2 | 22.1-19.3 | spread +2.5, total 42.5 | 10-30 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| GB | 40 [35-44] / **37** | 23 [18-28] / **17** | 359 [306-411] / **220.0** | 2.7 [1-4] / **8.0** | 1.2 [0-2] / **3.0** |
| MIN | 39 [34-44] / **36** | 23 [18-27] / **30** | 303 [255-351] / **313.0** | 3.5 [2-5] / **3.0** | 1.4 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| GB | Jordan Love | QB1 | 100% | 23.0 35.0 263 1.7 0.7 [219-310 yds] / **17 27 220 1 1** | 3.8 11 0.09 [1-18 yds] / **1 0 0** |  |
| GB | MarShawn Lloyd | RB1 | 96% |  | 9.2 39 0.37 [17-54 yds] / **4 13 0** | 1.9 1.5 11 0.09 [0-16 yds] / **3 3 26 0** |
| GB | Chris Brooks | RB2 | 66% |  | 5.0 22 0.20 [6-30 yds] / **2 1 0** | 1.5 1.1 8 0.07 [0-11 yds] / **1 1 2 0** |
| GB | Kaleb Johnson | RB3 | 100% |  | 5.4 22 0.19 [5-33 yds] / **10 42 0** | 0.6 0.5 3 0.03 [0-2 yds] / **0 0 0 0** |
| GB | Matthew Golden | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 9.5 6.0 79 0.51 [46-108 yds] / **9 5 70 0** |
| GB | Christian Watson | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.7 4.8 64 0.39 [33-89 yds] / **5 3 37 0** |
| GB | Savion Williams | WR3 | 97% |  | 1.7 9 0.13 [0-14 yds] / **0 0 0** | 3.5 2.2 26 0.17 [5-40 yds] / **2 2 27 0** |
| GB | Bo Melton | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-11 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 99% |  | 0.6 3 0.04 [0-3 yds] / **0 0 0** | 6.2 4.4 45 0.31 [23-62 yds] / **4 1 19 0** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 9 0.07 [0-14 yds] / **1 1 5 0** |
| GB | Jonnu Smith | TE3 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-15 yds] / **0 0 0 0** |
| MIN | Kirk Cousins | QB1 | 100% | 20.9 33.5 220 1.1 0.8 [175-268 yds] / **21 31 207 2 1** | 2.9 9 0.12 [0-14 yds] / **3 11 0** |  |
| MIN | Jordan Mason | RB1 | 96% |  | 9.6 39 0.28 [18-53 yds] / **16 59 0** | 3.0 2.2 16 0.10 [4-23 yds] / **1 0 0 0** |
| MIN | Aaron Jones | RB2 | 96% |  | 10.1 41 0.26 [21-54 yds] / **11 47 1** | 4.4 3.2 24 0.10 [8-34 yds] / **1 1 8 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 1.1 5 0.03 [0-3 yds] / **0 0 0** | 1.0 0.7 5 0.02 [0-7 yds] / **0 0 0 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.02 [0-4 yds] / **1 0 0 0** |
| MIN | Justin Jefferson | WR1 | 96% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 13.4 8.0 100 0.53 [65-129 yds] / **13 9 74 0** |
| MIN | Myles Price | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **1 12 0** | 4.6 2.8 35 0.17 [14-51 yds] / **4 4 49 1** |
| MIN | Tai Felton | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.6 18 0.07 [0-27 yds] / **5 3 33 0** |
| MIN | Ben Yurosek | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.1 21 0.11 [6-32 yds] / **1 1 7 0** |
| MIN | Gavin Bartholomew | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.5 15 0.09 [0-22 yds] / **4 3 36 1** |

Played but not expected by the model (3+ attempts / carries / targets): J. Michael Sturdivant (GB WR: 0 att, 0 car, 4 tgt, 37 yds)

### Week 10: LA at ARI (2026_10_LA_ARI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ARI win chance | 29% | 22% | 19% | lost |
| score ARI-LA | 19.6-26.1 | 14.7-24.7 | spread -10.0, total 38.5 | 6-34 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ARI | 40 [34-45] / **24** | 25 [20-29] / **11** | 315 [262-370] / **123.0** | 3.3 [2-5] / **5.0** | 1.3 [0-2] / **2.0** |
| LA | 37 [32-42] / **28** | 24 [19-28] / **44** | 361 [310-414] / **438.0** | 2.1 [1-3] / **2.0** | 1.0 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ARI | Carson Beck | QB1 | 100% | 21.9 33.3 221 1.1 0.8 [179-263 yds] / **11 18 108 0 2** | 3.8 16 0.15 [4-24 yds] / **1 1 0** |  |
| ARI | Tyler Allgeier | RB1 | 95% |  | 13.6 55 0.39 [31-71 yds] / **5 14 0** | 4.0 2.9 21 0.13 [7-31 yds] / **1 0 0 0** |
| ARI | Bam Knight | RB2 | 96% |  | 7.2 29 0.19 [10-41 yds] / **5 19 0** | 2.6 1.9 14 0.07 [2-22 yds] / **2 0 0 0** |
| ARI | Evan Hull (expected, did not play) | RB3 | 100% |  | 1.4 6 0.04 [0-6 yds] / **did not play** | 0.5 0.4 3 0.01 [0-0 yds] / **did not play** |
| ARI | Simi Fehoko | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 26 0.13 [7-37 yds] / **2 1 21 0** |
| ARI | Reggie Virgil | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.5 33 0.16 [11-50 yds] / **0 0 0 0** |
| ARI | Devin Duvernay | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 1.8 21 0.09 [3-33 yds] / **3 2 35 0** |
| ARI | Harrison Wallace III | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-7 yds] / **1 1 9 0** |
| ARI | Trey McBride | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 11.0 7.7 76 0.43 [49-99 yds] / **5 5 37 0** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.7 1.8 17 0.08 [0-26 yds] / **0 0 0 0** |
| LA | Matthew Stafford | QB1 | 100% | 23.6 33.8 260 1.8 0.6 [212-310 yds] / **18 26 249 3 1** | 3.0 7 0.09 [0-11 yds] / **2 -2 0** |  |
| LA | Kyren Williams | RB1 | 96% |  | 12.4 55 0.47 [30-74 yds] / **12 23 0** | 5.3 4.1 34 0.26 [13-50 yds] / **5 2 9 0** |
| LA | Blake Corum | RB2 | 97% |  | 8.0 37 0.30 [14-51 yds] / **17 100 1** | 2.5 1.9 16 0.12 [0-24 yds] / **4 3 19 0** |
| LA | Ronnie Rivers | RB3 | 100% |  | 2.2 10 0.08 [0-13 yds] / **15 81 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| LA | Konata Mumpfield | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.8 40 0.27 [14-58 yds] / **4 3 81 0** |
| LA | Tutu Atwell | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.5 36 0.25 [10-54 yds] / **2 1 31 0** |
| LA | Xavier Smith | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 29 0.20 [6-44 yds] / **2 2 40 1** |
| LA | CJ Daniels | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-7 yds] / **2 1 22 0** |
| LA | Brennan Presley | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 10 0.06 [0-12 yds] / **0 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.1 4.5 48 0.35 [24-64 yds] / **4 3 17 1** |
| LA | Colby Parkinson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.7 26 0.20 [8-38 yds] / **2 2 11 0** |

### Week 10: SEA at LV (2026_10_SEA_LV)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LV win chance | 41% | 38% | 28% | lost |
| score LV-SEA | 19.3-22.8 | 18.6-22.6 | spread -6.5, total 40.5 | 13-21 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LV | 39 [33-44] / **39** | 24 [19-28] / **24** | 301 [249-353] / **163.0** | 3.3 [2-4] / **6.0** | 1.2 [0-2] / **0.0** |
| SEA | 35 [30-40] / **22** | 26 [21-31] / **32** | 331 [282-378] / **385.0** | 2.4 [1-3] / **3.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LV | Fernando Mendoza | QB1 | 100% | 21.2 33.0 212 1.1 0.8 [168-254 yds] / **17 29 143 0 0** | 3.7 14 0.15 [4-22 yds] / **6 22 1** |  |
| LV | Ashton Jeanty | RB1 | 95% |  | 10.6 43 0.29 [21-58 yds] / **9 18 0** | 4.9 3.6 26 0.14 [10-37 yds] / **4 4 46 0** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 8.5 34 0.23 [14-46 yds] / **8 23 0** | 1.1 0.8 6 0.03 [0-9 yds] / **1 1 4 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.7 7 0.05 [0-7 yds] / **0 0 0** | 0.6 0.5 3 0.01 [0-3 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.4 2 0.01 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **2 2 6 0** |
| LV | Tre Tucker | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.1 3.7 45 0.23 [22-62 yds] / **2 1 9 0** |
| LV | Jalen Nailor | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.6 32 0.17 [11-47 yds] / **4 1 -1 0** |
| LV | Jack Bech | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.8 1.6 19 0.08 [0-28 yds] / **7 2 10 0** |
| LV | Cody White | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-13 yds] / **1 1 22 0** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.02 [0-5 yds] / **0 0 0 0** |
| LV | Brock Bowers | TE1 | 98% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.1 5.5 53 0.29 [30-73 yds] / **2 2 18 0** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 3.4 2.4 21 0.12 [5-32 yds] / **3 2 16 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.03 [0-9 yds] / **1 1 13 0** |
| SEA | Drew Lock | QB1 | 100% | 20.3 31.1 225 1.3 0.7 [182-267 yds] / **14 17 240 2 0** | 3.1 10 0.11 [0-15 yds] / **6 20 0** |  |
| SEA | Zach Charbonnet | RB1 | 96% |  | 11.6 49 0.39 [24-68 yds] / **20 94 0** | 2.7 2.0 15 0.11 [1-23 yds] / **0 0 0 0** |
| SEA | Jadarian Price | RB2 | 96% |  | 9.1 38 0.27 [16-54 yds] / **9 36 1** | 2.7 2.1 15 0.11 [2-23 yds] / **1 1 8 0** |
| SEA | George Holani (expected, did not play) | RB3 | 100% |  | 2.7 11 0.09 [0-15 yds] / **did not play** | 0.9 0.7 5 0.04 [0-7 yds] / **did not play** |
| SEA | Brady Russell | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 96% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 9.0 5.6 75 0.43 [45-101 yds] / **10 8 171 1** |
| SEA | Cooper Kupp | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.5 33 0.18 [11-47 yds] / **1 1 34 1** |
| SEA | Tory Horton | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.1 24 0.13 [5-36 yds] / **0 0 0 0** |
| SEA | Rashid Shaheed | WR4 | 100% |  | 0.4 2 0.03 [0-2 yds] / **0 0 0** | 2.1 1.3 16 0.08 [0-25 yds] / **2 1 8 0** |
| SEA | Irvin Charles | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.2 3 0.02 [0-0 yds] / **0 0 0 0** |
| SEA | AJ Barner | TE1 | 98% |  | 0.8 4 0.04 [0-5 yds] / **0 0 0** | 4.7 3.2 34 0.21 [14-48 yds] / **3 3 19 0** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 7 0.04 [0-10 yds] / **0 0 0 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 7 0.04 [0-10 yds] / **0 0 0 0** |

### Week 10: SF at DAL (2026_10_SF_DAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DAL win chance | 44% | 40% | 36% | lost |
| score DAL-SF | 27.8-29.0 | 26.9-29.8 | spread -3.5, total 55.5 | 40-46 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DAL | 40 [34-45] / **54** | 25 [20-29] / **23** | 388 [330-443] / **440.0** | 2.5 [1-4] / **1.0** | 1.3 [0-2] / **2.0** |
| SF | 39 [33-43] / **35** | 26 [21-31] / **29** | 399 [344-451] / **584.0** | 2.0 [1-3] / **5.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DAL | Dak Prescott | QB1 | 100% | 22.9 34.4 278 2.0 0.8 [225-331 yds] / **30 51 343 5 1** | 3.8 15 0.12 [4-22 yds] / **4 7 0** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 19.7 86 0.82 [56-109 yds] / **16 63 0** | 3.5 2.7 22 0.16 [4-32 yds] / **1 1 4 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.7 3 0.03 [0-0 yds] / **1 9 0** | 0.5 0.4 3 0.03 [0-0 yds] / **1 1 6 0** |
| DAL | CeeDee Lamb | WR1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 11.6 7.5 104 0.76 [67-135 yds] / **13 7 72 1** |
| DAL | Ryan Flournoy | WR2 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 5.6 3.6 50 0.39 [23-69 yds] / **7 6 71 1** |
| DAL | George Pickens | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.6 57 0.33 [27-80 yds] / **18 11 145 3** |
| DAL | Camden Brown | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.7 8 0.06 [0-10 yds] / **0 0 0 0** |
| DAL | KaVontae Turpin | WR5 | 100% |  | 1.0 6 0.08 [0-6 yds] / **1 9 0** | 1.4 0.9 11 0.07 [0-16 yds] / **3 1 10 0** |
| DAL | Brevyn Spann-Ford | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.7 27 0.22 [10-40 yds] / **3 1 26 0** |
| DAL | James Mitchell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.06 [0-10 yds] / **0 0 0 0** |
| DAL | Luke Schoonmaker | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.06 [0-9 yds] / **2 1 12 0** |
| SF | Brock Purdy | QB1 | 100% | 23.0 33.5 274 2.1 0.7 [221-326 yds] / **22 28 389 3 0** | 5.1 22 0.19 [9-32 yds] / **2 21 0** |  |
| SF | Christian McCaffrey | RB1 | 96% |  | 11.7 54 0.47 [27-72 yds] / **13 62 1** | 5.2 3.9 34 0.27 [12-49 yds] / **4 4 161 2** |
| SF | Kaelon Black | RB2 | 96% |  | 7.2 33 0.31 [12-46 yds] / **11 53 1** | 1.3 1.0 9 0.07 [0-12 yds] / **2 2 13 0** |
| SF | Jordan James | RB3 | 100% |  | 1.5 7 0.06 [0-6 yds] / **0 0 0** | 0.3 0.2 2 0.02 [0-0 yds] / **0 0 0 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.05 [0-10 yds] / **0 0 0 0** |
| SF | Jordan Watkins | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.7 41 0.33 [15-58 yds] / **3 2 49 0** |
| SF | Deebo Samuel Sr. | WR2 | 97% |  | 1.6 9 0.12 [0-13 yds] / **3 78 1** | 4.8 3.1 46 0.36 [16-66 yds] / **3 3 31 1** |
| SF | Keenan Allen | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 3.9 52 0.37 [22-73 yds] / **7 5 61 0** |
| SF | Demarcus Robinson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.3 18 0.12 [0-26 yds] / **0 0 0 0** |
| SF | Jacob Cowing | WR5 | 100% |  | 0.3 2 0.03 [0-0 yds] / **0 0 0** | 1.7 1.1 15 0.12 [0-22 yds] / **0 0 0 0** |
| SF | George Kittle | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.2 5.3 58 0.44 [32-80 yds] / **9 6 74 0** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Israel Abanikanda (DAL RB: 0 att, 2 car, 1 tgt, 10 yds)

### Week 10: PIT at CIN (2026_10_PIT_CIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CIN win chance | 67% | 65% | 66% | won |
| score CIN-PIT | 27.3-22.0 | 27.5-22.5 | spread +4.5, total 49.5 | 38-18 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CIN | 40 [35-45] / **44** | 20 [16-24] / **20** | 372 [315-425] / **484.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| PIT | 37 [32-42] / **36** | 25 [20-29] / **22** | 331 [278-381] / **223.0** | 2.7 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CIN | Joe Burrow | QB1 | 100% | 24.4 35.5 287 2.1 0.7 [243-340 yds] / **35 44 409 4 0** | 3.4 10 0.16 [0-16 yds] / **1 8 0** |  |
| CIN | Chase Brown | RB1 | 96% |  | 11.0 48 0.45 [25-64 yds] / **10 44 0** | 5.0 3.8 31 0.23 [11-44 yds] / **9 8 39 2** |
| CIN | Samaje Perine | RB2 | 95% |  | 5.6 25 0.23 [6-35 yds] / **6 14 1** | 1.6 1.2 10 0.09 [0-14 yds] / **4 4 25 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.5 6 0.05 [0-7 yds] / **3 12 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Ja'Marr Chase | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.6 6.2 87 0.60 [51-115 yds] / **14 11 231 0** |
| CIN | Tee Higgins | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.7 5.0 70 0.50 [37-94 yds] / **6 5 66 0** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.4 2.3 29 0.18 [7-44 yds] / **2 2 20 1** |
| CIN | Colbie Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-8 yds] / **0 0 0 0** |
| CIN | Mitchell Tinsley | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 15 0.10 [0-24 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.8 30 0.21 [11-44 yds] / **2 1 9 0** |
| CIN | Drew Sample | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.5 14 0.12 [0-21 yds] / **3 3 15 1** |
| PIT | Aaron Rodgers | QB1 | 100% | 21.0 32.4 233 1.4 0.8 [188-278 yds] / **15 29 143 2 0** | 2.6 8 0.06 [0-13 yds] / **2 -1 0** |  |
| PIT | Jaylen Warren | RB1 | 96% |  | 13.1 55 0.45 [31-74 yds] / **7 15 0** | 3.9 2.9 23 0.12 [7-33 yds] / **6 5 26 0** |
| PIT | Rico Dowdle | RB2 | 96% |  | 8.3 35 0.28 [15-48 yds] / **5 26 0** | 3.1 2.4 18 0.12 [5-26 yds] / **2 2 8 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | DK Metcalf | WR1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 8.1 5.0 67 0.43 [36-92 yds] / **6 2 54 1** |
| PIT | Germie Bernard | WR2 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 10 0** | 6.4 4.0 55 0.30 [27-74 yds] / **3 0 0 0** |
| PIT | Brandon Smith | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.7 1.6 20 0.11 [0-30 yds] / **3 2 15 0** |
| PIT | Ben Skowronek | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.02 [0-6 yds] / **1 1 0 0** |
| PIT | Kaden Wetjen | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.2 3 0.02 [0-0 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 30 0.18 [12-42 yds] / **3 1 5 0** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 3.0 2.0 20 0.15 [2-31 yds] / **3 2 35 1** |
| PIT | Robert Tonyan | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-3 yds] / **1 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Mason Rudolph (PIT QB: 3 att, 1 car, 0 tgt, 11 yds), Lew Nichols III (PIT RB: 0 att, 6 car, 1 tgt, 45 yds)

### Week 10: LAC at BAL (2026_10_LAC_BAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BAL win chance | 65% | 63% | 66% | lost |
| score BAL-LAC | 23.0-18.4 | 22.0-18.1 | spread +4.5, total 39.5 | 20-23 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BAL | 33 [28-37] / **50** | 28 [24-33] / **15** | 333 [289-384] / **347.0** | 2.2 [1-3] / **2.0** | 1.1 [0-2] / **2.0** |
| LAC | 34 [29-39] / **27** | 27 [22-32] / **34** | 293 [245-340] / **287.0** | 2.7 [1-4] / **2.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BAL | Jacoby Brissett | QB1 | 100% | 19.1 28.8 216 1.3 0.6 [172-261 yds] / **33 49 340 0 1** | 4.9 18 0.23 [6-26 yds] / **2 2 0** |  |
| BAL | Derrick Henry | RB1 | 95% |  | 17.4 74 0.54 [48-95 yds] / **10 10 2** | 1.9 1.4 11 0.07 [0-16 yds] / **5 5 10 0** |
| BAL | Justice Hill | RB2 | 96% |  | 5.0 22 0.16 [4-30 yds] / **3 4 0** | 3.3 2.5 19 0.14 [5-28 yds] / **7 5 34 0** |
| BAL | Rasheen Ali (expected, did not play) | RB3 | 100% |  | 1.8 8 0.05 [0-8 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| BAL | Zay Flowers | WR1 | 96% |  | 0.9 5 0.05 [0-6 yds] / **0 0 0** | 7.4 4.7 64 0.36 [35-89 yds] / **7 6 74 0** |
| BAL | Rashod Bateman | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.3 32 0.18 [10-47 yds] / **5 3 42 0** |
| BAL | Ja'Kobi Lane | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 27 0.15 [6-41 yds] / **11 3 61 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-10 yds] / **0 0 0 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-7 yds] / **0 0 0 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 4.2 3.0 31 0.21 [12-45 yds] / **8 8 82 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 11 0.07 [0-16 yds] / **0 0 0 0** |
| LAC | Justin Herbert | QB1 | 100% | 18.1 28.3 184 1.0 0.7 [146-223 yds] / **12 18 129 0 0** | 4.7 21 0.17 [8-29 yds] / **7 51 1** |  |
| LAC | Omarion Hampton | RB1 | 96% |  | 12.1 50 0.34 [26-66 yds] / **22 105 1** | 1.9 1.3 10 0.06 [0-14 yds] / **2 1 0 0** |
| LAC | Kimani Vidal | RB2 | 96% |  | 7.0 28 0.15 [9-39 yds] / **2 0 0** | 2.4 1.7 13 0.05 [0-20 yds] / **2 2 14 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 3.9 16 0.10 [0-23 yds] / **3 4 0** | 1.5 1.1 8 0.05 [0-12 yds] / **1 0 0 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.6 0.5 3 0.02 [0-3 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 96% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 4.6 2.8 36 0.20 [14-54 yds] / **1 1 6 0** |
| LAC | Tre Harris | WR2 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.8 2.8 37 0.19 [14-53 yds] / **5 5 86 0** |
| LAC | Theo Wease Jr. | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 2.5 1.5 17 0.08 [0-26 yds] / **1 0 0 0** |
| LAC | KeAndre Lambert-Smith | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.3 15 0.05 [0-23 yds] / **0 0 0 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 0.7 0.4 4 0.02 [0-1 yds] / **0 0 0 0** |
| LAC | Charlie Kolar | TE1 | 99% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.7 2.6 25 0.14 [9-36 yds] / **3 2 16 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 14 0.08 [0-22 yds] / **1 1 7 0** |
| LAC | David Njoku | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 14 0.08 [0-21 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Josh Cuevas (BAL TE: 0 att, 0 car, 3 tgt, 37 yds)

### Week 11: IND at HOU (2026_11_IND_HOU)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| HOU win chance | 70% | 84% | 85% | won |
| score HOU-IND | 25.5-18.5 | 29.0-16.4 | spread +12.5, total 44.5 | 26-3 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| HOU | 37 [32-41] / **31** | 23 [19-28] / **36** | 354 [301-408] / **355.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| IND | 36 [31-41] / **32** | 27 [22-32] / **17** | 301 [249-349] / **167.0** | 3.1 [2-4] / **2.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| HOU | C.J. Stroud | QB1 | 100% | 21.9 32.5 255 1.7 0.7 [211-302 yds] / **21 27 194 3 1** | 4.6 16 0.14 [4-23 yds] / **6 27 0** |  |
| HOU | David Montgomery | RB1 | 96% |  | 11.6 49 0.45 [27-68 yds] / **26 107 0** | 1.8 1.3 10 0.07 [0-15 yds] / **4 3 17 0** |
| HOU | Emari Demercado | RB2 | 96% |  | 6.4 28 0.24 [10-39 yds] / **5 33 0** | 1.5 1.1 9 0.06 [0-14 yds] / **2 2 -4 0** |
| HOU | Nico Collins | WR1 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 8.8 5.7 78 0.55 [44-105 yds] / **5 3 58 1** |
| HOU | Xavier Hutchinson | WR2 | 96% |  | 0.4 2 0.01 [0-0 yds] / **0 0 0** | 6.7 4.4 59 0.37 [31-80 yds] / **3 2 13 0** |
| HOU | Kayshon Boutte | WR3 | 95% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.2 28 0.19 [7-42 yds] / **2 2 40 1** |
| HOU | Tank Dell | WR4 | 100% |  | 0.6 3 0.04 [0-4 yds] / **0 0 0** | 2.6 1.7 21 0.13 [0-32 yds] / **4 3 27 0** |
| HOU | Nikko Remigio | WR5 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.03 [0-0 yds] / **0 0 0 0** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 4.0 41 0.27 [18-57 yds] / **1 1 11 0** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.3 12 0.10 [0-19 yds] / **1 1 8 0** |
| IND | Daniel Jones | QB1 | 100% | 18.7 29.8 194 0.9 0.7 [153-237 yds] / **12 27 144 0 1** | 4.2 19 0.17 [6-28 yds] / **1 3 0** |  |
| IND | Jonathan Taylor | RB1 | 97% |  | 14.5 59 0.39 [34-79 yds] / **11 21 0** | 4.7 3.4 27 0.12 [11-39 yds] / **5 4 6 0** |
| IND | Seth McGowan | RB2 | 96% |  | 5.8 24 0.15 [5-35 yds] / **3 7 0** | 1.2 0.8 6 0.03 [0-10 yds] / **1 1 1 0** |
| IND | DJ Giddens | RB3 | 100% |  | 3.0 12 0.07 [0-17 yds] / **1 5 0** | 0.4 0.3 2 0.01 [0-0 yds] / **1 1 11 0** |
| IND | Laquon Treadwell | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.1 40 0.20 [17-57 yds] / **1 0 0 0** |
| IND | Deion Burks | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.7 1.6 21 0.11 [0-32 yds] / **3 0 0 0** |
| IND | Anthony Gould | WR3 | 85% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.8 20 0.08 [2-29 yds] / **3 2 48 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 1.4 0.8 10 0.04 [0-14 yds] / **4 2 30 0** |
| IND | Tyler Warren | TE1 | 98% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 8.0 5.4 53 0.26 [30-72 yds] / **5 1 22 0** |
| IND | Andrew Ogletree | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 10 0.04 [0-15 yds] / **0 0 0 0** |
| IND | Pharaoh Brown | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 7 0.03 [0-9 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Quez Watkins (IND WR: 0 att, 0 car, 3 tgt, 26 yds), Anthony Richardson (IND QB: 2 att, 1 car, 0 tgt, 2 yds), Marlin Klein (HOU TE: 0 att, 0 car, 4 tgt, 24 yds)

### Week 11: ARI at KC (2026_11_ARI_KC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| KC win chance | 80% | 86% | 90% | won |
| score KC-ARI | 30.0-19.5 | 27.4-13.1 | spread +15.5, total 40.5 | 34-7 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| KC | 39 [34-43] / **40** | 25 [20-29] / **29** | 400 [346-451] / **437.0** | 1.9 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| ARI | 40 [35-45] / **36** | 26 [21-31] / **21** | 315 [263-367] / **205.0** | 3.3 [2-4] / **3.0** | 1.4 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| KC | Patrick Mahomes | QB1 | 100% | 23.1 33.2 282 2.2 0.7 [235-335 yds] / **27 39 324 3 0** | 5.4 21 0.18 [9-31 yds] / **0 0 0** |  |
| KC | Emmett Johnson | RB1 | 94% |  | 13.2 60 0.59 [34-79 yds] / **23 105 1** | 3.3 2.6 22 0.18 [5-32 yds] / **4 4 38 0** |
| KC | Nate Carter | RB2 | 96% |  | 4.7 21 0.18 [4-30 yds] / **1 3 0** | 0.5 0.4 4 0.03 [0-1 yds] / **0 0 0 0** |
| KC | Jaydn Ott | RB3 | 100% |  | 2.7 12 0.12 [0-17 yds] / **5 12 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| KC | Ben VanSumeren | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.1 0.1 1 0.00 [0-0 yds] / **0 0 0 0** |
| KC | Xavier Worthy | WR1 | 96% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.2 4.1 59 0.48 [29-81 yds] / **4 2 38 1** |
| KC | Rashee Rice | WR2 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.8 4.5 65 0.47 [31-90 yds] / **6 6 53 0** |
| KC | Josh Downs | WR3 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 5.6 3.7 48 0.37 [19-69 yds] / **5 4 59 0** |
| KC | Cyrus Allen | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 12 0.08 [0-17 yds] / **4 2 41 0** |
| KC | Noah Gray | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.5 28 0.22 [8-40 yds] / **5 3 21 0** |
| KC | Travis Kelce | TE2 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 4.0 2.9 30 0.26 [9-44 yds] / **7 6 74 2** |
| KC | Jake Briningstool | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 1.0 10 0.07 [0-14 yds] / **0 0 0 0** |
| ARI | Josh Johnson | QB1 | 100% | 20.7 32.5 209 1.1 0.8 [164-253 yds] / **18 31 155 1 0** | 4.9 27 0.18 [12-39 yds] / **2 5 0** |  |
| ARI | Tyler Allgeier | RB1 | 96% |  | 13.1 53 0.40 [28-70 yds] / **7 23 0** | 3.2 2.3 17 0.08 [5-26 yds] / **0 0 0 0** |
| ARI | Bam Knight | RB2 | 96% |  | 7.9 32 0.24 [12-46 yds] / **7 35 0** | 2.6 1.9 14 0.07 [1-21 yds] / **1 1 10 0** |
| ARI | Evan Hull (expected, did not play) | RB3 | 100% |  | 1.2 5 0.03 [0-4 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| ARI | Simi Fehoko | WR1 | 96% |  | 0.1 0 0.01 [0-0 yds] / **3 7 0** | 3.8 2.3 29 0.14 [9-42 yds] / **5 1 2 1** |
| ARI | Reggie Virgil | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.2 29 0.14 [8-44 yds] / **0 0 0 0** |
| ARI | Devin Duvernay | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 1.9 21 0.09 [3-31 yds] / **0 0 0 0** |
| ARI | Zay Jones | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 1 0** | 1.4 0.8 10 0.04 [0-15 yds] / **2 1 17 0** |
| ARI | Harrison Wallace III | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-11 yds] / **7 4 57 0** |
| ARI | Trey McBride | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 4 0** | 9.4 6.5 63 0.36 [40-83 yds] / **14 9 54 0** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.5 15 0.07 [0-22 yds] / **1 1 4 0** |

Played but not expected by the model (3+ attempts / carries / targets): Justin Fields (KC QB: 1 att, 2 car, 0 tgt, -2 yds)

### Week 11: BAL at CAR (2026_11_BAL_CAR)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CAR win chance | 56% | 58% | 56% | won |
| score CAR-BAL | 23.9-22.5 | 23.6-22.1 | spread +2.5, total 44.5 | 35-33 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CAR | 38 [32-43] / **33** | 25 [20-29] / **33** | 344 [293-397] / **380.0** | 2.6 [1-4] / **3.0** | 1.2 [0-2] / **1.0** |
| BAL | 36 [31-40] / **39** | 26 [21-31] / **22** | 334 [283-386] / **421.0** | 2.5 [1-4] / **2.0** | 1.2 [0-2] / **3.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CAR | Bryce Young | QB1 | 100% | 21.7 32.5 241 1.5 0.7 [197-285 yds] / **22 30 254 2 1** | 3.7 14 0.11 [3-20 yds] / **2 -2 0** |  |
| CAR | Chuba Hubbard | RB1 | 96% |  | 17.2 74 0.65 [46-99 yds] / **27 120 2** | 4.5 3.4 27 0.18 [9-39 yds] / **0 0 0 0** |
| CAR | Trevor Etienne | RB2 | 96% |  | 2.9 13 0.11 [0-16 yds] / **6 29 0** | 1.0 0.8 6 0.04 [0-9 yds] / **1 1 7 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 1.7 7 0.06 [0-8 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.0 5.0 67 0.44 [38-91 yds] / **9 6 71 1** |
| CAR | Jalen Coker | WR2 | 96% |  | 0.5 3 0.02 [0-1 yds] / **0 0 0** | 6.1 3.8 52 0.32 [24-75 yds] / **7 4 47 0** |
| CAR | John Metchie III | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.0 24 0.13 [3-35 yds] / **3 1 19 0** |
| CAR | Brycen Tremayne | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-11 yds] / **1 1 6 0** |
| CAR | Xavier Legette (expected, did not play) | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 1.8 1.2 14 0.10 [0-21 yds] / **did not play** |
| CAR | Tommy Tremble | TE1 | 73% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 3.1 31 0.20 [11-44 yds] / **1 1 18 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.3 21 0.13 [5-32 yds] / **3 3 42 0** |
| BAL | Jacoby Brissett | QB1 | 100% | 20.5 31.4 223 1.3 0.7 [178-270 yds] / **24 37 276 1 1** | 4.3 18 0.20 [6-25 yds] / **2 7 0** |  |
| BAL | Derrick Henry | RB1 | 97% |  | 16.1 70 0.55 [42-92 yds] / **13 94 1** | 2.4 1.8 13 0.08 [0-20 yds] / **5 4 17 0** |
| BAL | Justice Hill | RB2 | 96% |  | 4.7 20 0.12 [4-29 yds] / **6 69 1** | 3.7 2.8 21 0.12 [6-30 yds] / **5 4 27 0** |
| BAL | Rasheen Ali (expected, did not play) | RB3 | 100% |  | 1.7 7 0.06 [0-7 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| BAL | Zay Flowers | WR1 | 98% |  | 0.6 3 0.05 [0-4 yds] / **1 -13 0** | 7.1 4.4 60 0.37 [32-82 yds] / **11 8 97 0** |
| BAL | Rashod Bateman | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.5 33 0.19 [12-47 yds] / **6 2 67 1** |
| BAL | Ja'Kobi Lane | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 2.9 35 0.20 [11-49 yds] / **0 0 0 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.04 [0-8 yds] / **1 1 34 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.03 [0-7 yds] / **0 0 0 0** |
| BAL | Mark Andrews | TE1 | 99% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.7 3.3 33 0.23 [15-47 yds] / **3 2 14 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 9 0.04 [0-14 yds] / **2 2 12 0** |

Played but not expected by the model (3+ attempts / carries / targets): Mitchell Evans (CAR TE: 0 att, 0 car, 5 tgt, 44 yds), Josh Cuevas (BAL TE: 0 att, 0 car, 3 tgt, 8 yds)

### Week 11: MIA at BUF (2026_11_MIA_BUF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BUF win chance | 85% | 89% | 91% | won |
| score BUF-MIA | 30.1-17.4 | 30.3-15.0 | spread +16.5, total 45.5 | 26-9 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BUF | 33 [28-37] / **49** | 29 [24-34] / **26** | 390 [334-441] / **406.0** | 1.5 [0-2] / **3.0** | 0.9 [0-1] / **2.0** |
| MIA | 35 [30-40] / **37** | 26 [21-31] / **20** | 294 [241-345] / **185.0** | 3.2 [2-4] / **2.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BUF | Josh Allen | QB1 | 100% | 20.1 28.5 248 1.9 0.5 [203-295 yds] / **27 45 304 1 2** | 7.3 30 0.53 [15-41 yds] / **0 0 0** |  |
| BUF | James Cook | RB1 | 96% |  | 18.2 86 0.67 [56-110 yds] / **22 89 1** | 2.7 2.1 18 0.15 [2-28 yds] / **2 2 3 0** |
| BUF | Ty Johnson | RB2 | 97% |  | 1.8 9 0.07 [0-10 yds] / **1 2 0** | 2.3 1.8 16 0.15 [0-24 yds] / **8 7 55 0** |
| BUF | Ray Davis | RB3 | 100% |  | 2.2 10 0.07 [0-13 yds] / **1 3 0** | 0.6 0.4 4 0.03 [0-3 yds] / **2 1 6 0** |
| BUF | Khalil Shakir | WR1 | 96% |  | 0.5 3 0.04 [0-3 yds] / **2 2 0** | 5.6 3.8 57 0.44 [28-79 yds] / **9 5 101 0** |
| BUF | DJ Moore | WR2 | 96% |  | 0.8 5 0.05 [0-6 yds] / **0 0 0** | 5.5 3.7 54 0.41 [24-76 yds] / **10 8 91 1** |
| BUF | Keon Coleman | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.2 41 0.29 [15-60 yds] / **4 2 17 0** |
| BUF | Tyrell Shavers | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 14 0.11 [0-20 yds] / **2 0 0 0** |
| BUF | Greg Dortch | WR5 | 100% |  | 0.3 2 0.03 [0-0 yds] / **0 0 0** | 1.1 0.7 10 0.08 [0-13 yds] / **0 0 0 0** |
| BUF | Dawson Knox | TE1 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.7 2.8 30 0.25 [10-43 yds] / **3 2 31 0** |
| BUF | Jackson Hawes | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 11 0.10 [0-16 yds] / **0 0 0 0** |
| BUF | Keleki Latu | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.7 7 0.07 [0-10 yds] / **4 1 30 0** |
| MIA | Kyle McCord | QB1 | 100% | 18.0 29.6 193 1.0 0.8 [151-237 yds] / **12 33 102 0 1** | 3.0 13 0.15 [3-20 yds] / **2 9 0** |  |
| MIA | Ollie Gordon II | RB1 | 95% |  | 16.9 69 0.43 [42-89 yds] / **11 69 0** | 2.7 2.0 15 0.07 [2-21 yds] / **3 2 -2 0** |
| MIA | Jaylen Wright | RB2 | 95% |  | 4.2 17 0.10 [2-22 yds] / **5 10 0** | 1.0 0.7 5 0.02 [0-8 yds] / **0 0 0 0** |
| MIA | Kaytron Allen | RB3 | 100% |  | 1.9 8 0.03 [0-8 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| MIA | DJ Herman | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 5 0.04 [0-7 yds] / **1 1 7 0** |
| MIA | Malik Washington | WR1 | 96% |  | 0.9 4 0.05 [0-6 yds] / **2 11 0** | 5.7 3.4 43 0.22 [19-60 yds] / **6 3 30 0** |
| MIA | Caleb Douglas | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.5 3.8 48 0.23 [24-67 yds] / **10 2 30 0** |
| MIA | Chris Bell | WR3 | 96% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 4.0 2.4 26 0.13 [7-40 yds] / **4 1 8 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.0 1.2 13 0.05 [0-19 yds] / **1 0 0 0** |
| MIA | Jalen Tolbert | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.03 [0-12 yds] / **1 1 17 0** |
| MIA | Greg Dulcich | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 3.1 30 0.18 [13-43 yds] / **7 2 12 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.05 [0-12 yds] / **0 0 0 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-7 yds] / **0 0 0 0** |

### Week 11: NO at CHI (2026_11_NO_CHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CHI win chance | 66% | 83% | 84% | won |
| score CHI-NO | 26.3-21.2 | 29.1-17.2 | spread +11.5, total 47.5 | 21-13 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CHI | 39 [33-44] / **27** | 26 [21-31] / **31** | 370 [315-421] / **313.0** | 2.3 [1-3] / **2.0** | 1.1 [0-2] / **2.0** |
| NO | 40 [35-45] / **51** | 22 [18-27] / **22** | 322 [268-374] / **307.0** | 3.1 [2-4] / **6.0** | 1.4 [1-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CHI | Caleb Williams | QB1 | 100% | 22.8 33.3 255 1.7 0.7 [207-303 yds] / **15 23 181 2 1** | 4.6 18 0.20 [6-26 yds] / **4 11 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 11.0 48 0.41 [24-65 yds] / **13 51 0** | 3.2 2.4 19 0.14 [4-29 yds] / **2 2 8 1** |
| CHI | Kyle Monangai | RB2 | 96% |  | 7.2 32 0.26 [12-45 yds] / **8 18 0** | 1.9 1.4 11 0.08 [0-16 yds] / **1 0 0 0** |
| CHI | Rome Odunze | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 4.0 55 0.38 [27-77 yds] / **4 4 45 0** |
| CHI | Kalif Raymond | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.3 2.7 38 0.24 [14-54 yds] / **4 1 14 0** |
| CHI | Luther Burden III | WR3 | 96% |  | 0.4 2 0.02 [0-2 yds] / **1 3 0** | 6.4 4.1 51 0.33 [24-72 yds] / **3 2 10 0** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **1 30 0** | 1.0 0.6 8 0.06 [0-9 yds] / **3 2 56 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.05 [0-9 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.9 5.1 52 0.38 [29-71 yds] / **3 3 29 1** |
| CHI | Sam Roush | TE2 | 100% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.08 [0-18 yds] / **1 1 19 0** |
| CHI | Stephen Carlson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.7 7 0.04 [0-9 yds] / **0 0 0 0** |
| NO | Tyler Shough | QB1 | 100% | 21.7 33.9 233 1.3 0.8 [183-279 yds] / **25 42 222 1 1** | 4.5 19 0.24 [7-27 yds] / **3 34 0** |  |
| NO | Travis Etienne | RB1 | 95% |  | 10.3 44 0.32 [21-58 yds] / **14 76 0** | 3.1 2.3 17 0.12 [4-24 yds] / **1 0 0 0** |
| NO | Alvin Kamara | RB2 | 96% |  | 6.3 26 0.15 [8-37 yds] / **1 1 0** | 3.6 2.6 19 0.13 [5-28 yds] / **2 1 1 1** |
| NO | CJ Donaldson | RB3 | 100% |  | 2.3 10 0.06 [0-14 yds] / **1 5 0** | 0.7 0.5 4 0.02 [0-4 yds] / **4 4 12 0** |
| NO | Chris Olave | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.9 4.9 63 0.37 [34-84 yds] / **15 9 102 0** |
| NO | Devaughn Vele | WR2 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 5.2 3.2 40 0.22 [16-58 yds] / **7 7 76 0** |
| NO | Jordyn Tyson | WR3 | 98% |  | 0.1 0 0.00 [0-0 yds] / **1 4 0** | 6.5 4.0 47 0.22 [23-65 yds] / **2 1 6 0** |
| NO | Bryce Lance | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.06 [0-14 yds] / **1 0 0 0** |
| NO | Barion Brown | WR5 | 100% |  | 0.3 1 0.01 [0-0 yds] / **2 0 0** | 0.9 0.5 6 0.03 [0-6 yds] / **0 0 0 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.8 28 0.17 [9-41 yds] / **1 0 0 0** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 10 0.07 [0-16 yds] / **5 2 19 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **1 1 6 0** |

Played but not expected by the model (3+ attempts / carries / targets): Salvon Ahmed (CHI RB: 0 att, 6 car, 0 tgt, 33 yds)

### Week 11: PIT at PHI (2026_11_PIT_PHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PHI win chance | 49% | 37% | 36% | won |
| score PHI-PIT | 21.2-21.2 | 16.2-20.7 | spread -3.5, total 37.5 | 19-16 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PHI | 37 [32-42] / **24** | 27 [22-32] / **24** | 320 [270-371] / **217.0** | 2.9 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |
| PIT | 35 [30-40] / **52** | 25 [20-30] / **20** | 313 [262-360] / **255.0** | 2.6 [1-4] / **5.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PHI | Joe Milton III | QB1 | 100% | 19.5 31.0 213 1.2 0.8 [171-255 yds] / **11 21 141 0 0** | 6.7 31 0.25 [16-43 yds] / **5 7 0** |  |
| PHI | Saquon Barkley | RB1 | 95% |  | 15.3 62 0.47 [36-84 yds] / **17 75 1** | 1.7 1.2 9 0.05 [0-15 yds] / **0 0 0 0** |
| PHI | Will Shipley | RB2 | 35% |  | 5.5 24 0.16 [6-33 yds] / **4 9 0** | 1.4 1.1 8 0.05 [0-11 yds] / **0 0 0 0** |
| PHI | Jaydon Blue | RB3 | 100% |  | 3.5 14 0.09 [0-18 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| PHI | Makai Lemon | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.9 3.6 47 0.28 [22-65 yds] / **3 1 3 0** |
| PHI | Darius Cooper | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.7 34 0.19 [12-49 yds] / **5 4 59 0** |
| PHI | DeVonta Smith | WR3 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 7.1 4.3 50 0.24 [25-69 yds] / **12 5 41 0** |
| PHI | Marquise Brown (expected, did not play) | WR4 | 100% |  | 0.5 2 0.02 [0-1 yds] / **did not play** | 1.3 0.8 9 0.05 [0-13 yds] / **did not play** |
| PHI | Dallas Goedert | TE1 | 98% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 4.9 3.4 33 0.21 [14-47 yds] / **1 1 38 0** |
| PHI | Eli Stowers (expected, did not play) | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 1.0 0.7 6 0.04 [0-8 yds] / **did not play** |
| PIT | Aaron Rodgers | QB1 | 100% | 19.9 30.9 216 1.2 0.7 [173-258 yds] / **30 44 227 1 0** | 2.9 8 0.07 [0-13 yds] / **5 29 0** |  |
| PIT | Jaylen Warren | RB1 | 95% |  | 12.6 53 0.40 [28-72 yds] / **9 28 0** | 3.9 2.9 22 0.12 [8-32 yds] / **3 2 1 0** |
| PIT | Rico Dowdle | RB2 | 96% |  | 7.8 33 0.23 [13-45 yds] / **5 15 0** | 3.0 2.2 17 0.12 [4-26 yds] / **5 4 19 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | Germie Bernard | WR1 | 97% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.0 3.7 48 0.29 [23-67 yds] / **10 6 40 0** |
| PIT | DK Metcalf | WR2 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 7.2 4.3 56 0.29 [29-76 yds] / **4 1 2 0** |
| PIT | Roman Wilson | WR3 | 85% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.0 25 0.15 [5-37 yds] / **6 3 43 0** |
| PIT | Ben Skowronek | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-5 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.6 27 0.16 [8-38 yds] / **3 3 22 0** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 1 0** | 2.6 1.8 18 0.10 [0-27 yds] / **5 5 39 0** |
| PIT | Robert Tonyan (expected, did not play) | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.7 0.5 5 0.04 [0-6 yds] / **did not play** |

Played but not expected by the model (3+ attempts / carries / targets): Will Shipley (PHI RB: 0 att, 4 car, 0 tgt, 9 yds), Max Hurleman (PIT WR: 0 att, 0 car, 7 tgt, 61 yds)

### Week 11: TB at DET (2026_11_TB_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 66% | 67% | 66% | won |
| score DET-TB | 24.5-19.9 | 26.7-21.7 | spread +3.5, total 48.5 | 31-21 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 36 [31-41] / **30** | 25 [20-29] / **27** | 353 [304-403] / **388.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| TB | 32 [28-37] / **42** | 30 [25-35] / **28** | 309 [262-355] / **274.0** | 2.3 [1-3] / **4.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 21.9 32.4 251 1.7 0.7 [202-299 yds] / **20 28 279 2 0** | 2.8 6 0.09 [0-10 yds] / **5 12 0** |  |
| DET | Jahmyr Gibbs | RB1 | 96% |  | 18.6 80 0.73 [50-103 yds] / **23 98 2** | 5.0 3.8 30 0.21 [12-43 yds] / **5 4 20 0** |
| DET | Sione Vaki | RB2 | 63% |  | 4.3 19 0.14 [3-29 yds] / **1 -1 0** | 1.2 0.9 7 0.05 [0-10 yds] / **1 1 7 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 1.5 6 0.06 [0-5 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 97% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.2 3.9 53 0.34 [25-75 yds] / **4 4 93 1** |
| DET | Amon-Ra St. Brown | WR2 | 95% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 8.2 5.3 75 0.48 [41-101 yds] / **6 5 37 1** |
| DET | Isaac TeSlaa | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 29 0.19 [6-44 yds] / **3 0 0 0** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.03 [0-0 yds] / **0 0 0 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-4 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 5.9 4.3 45 0.33 [23-63 yds] / **6 3 62 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 12 0.07 [0-18 yds] / **2 2 42 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.07 [0-11 yds] / **1 1 18 0** |
| TB | Baker Mayfield | QB1 | 100% | 17.0 27.1 185 1.0 0.7 [142-225 yds] / **20 33 187 2 0** | 3.6 17 0.14 [5-25 yds] / **6 36 0** |  |
| TB | Bucky Irving | RB1 | 95% |  | 16.3 70 0.47 [41-92 yds] / **18 68 1** | 3.0 2.2 17 0.11 [4-25 yds] / **4 3 32 0** |
| TB | Kenny Gainwell | RB2 | 97% |  | 7.4 30 0.21 [11-41 yds] / **4 16 0** | 2.4 1.7 13 0.07 [0-20 yds] / **5 4 43 0** |
| TB | Sean Tucker (expected, did not play) | RB3 | 100% |  | 2.7 12 0.07 [0-16 yds] / **did not play** | 0.2 0.1 1 0.01 [0-0 yds] / **did not play** |
| TB | Chris Godwin Jr. | WR1 | 97% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 4.8 3.0 40 0.23 [16-57 yds] / **3 3 13 0** |
| TB | Emeka Egbuka | WR2 | 98% |  | 0.5 2 0.03 [0-2 yds] / **0 0 0** | 6.1 3.6 47 0.25 [21-68 yds] / **5 2 18 0** |
| TB | Tez Johnson | WR3 | 97% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 2.9 1.7 21 0.10 [0-31 yds] / **3 2 17 0** |
| TB | Ted Hurst III | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 10 0.05 [0-15 yds] / **7 5 56 2** |
| TB | Kameron Johnson | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-2 yds] / **0 0 0 0** |
| TB | Cade Otton | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.2 32 0.18 [14-45 yds] / **3 1 8 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 7 0.03 [0-10 yds] / **0 0 0 0** |

### Week 11: TEN at DAL (2026_11_TEN_DAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DAL win chance | 72% | 76% | 75% | won |
| score DAL-TEN | 30.9-23.7 | 32.7-24.0 | spread +7.5, total 55.5 | 51-30 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DAL | 38 [33-43] / **36** | 27 [22-31] / **29** | 412 [357-467] / **481.0** | 2.0 [1-3] / **0.0** | 1.1 [0-2] / **0.0** |
| TEN | 40 [35-45] / **35** | 26 [21-30] / **28** | 352 [297-407] / **346.0** | 2.9 [2-4] / **5.0** | 1.4 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DAL | Dak Prescott | QB1 | 100% | 22.9 33.6 289 2.2 0.7 [244-341 yds] / **28 33 325 4 0** | 4.3 15 0.15 [4-21 yds] / **4 9 1** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 21.1 95 0.87 [63-124 yds] / **18 67 1** | 3.1 2.3 20 0.17 [2-28 yds] / **3 3 24 1** |
| DAL | Hunter Luepke | FB | 100% |  | 0.8 3 0.03 [0-0 yds] / **0 0 0** | 0.5 0.4 4 0.03 [0-0 yds] / **0 0 0 0** |
| DAL | CeeDee Lamb | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 10.9 7.2 105 0.86 [66-137 yds] / **12 11 132 1** |
| DAL | Ryan Flournoy | WR2 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 5.5 3.6 50 0.38 [21-71 yds] / **1 1 11 0** |
| DAL | George Pickens | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **1 6 0** | 8.2 5.4 70 0.50 [35-97 yds] / **10 7 102 1** |
| DAL | KaVontae Turpin | WR4 | 100% |  | 1.5 8 0.10 [0-8 yds] / **2 41 1** | 1.1 0.7 10 0.07 [0-12 yds] / **1 0 0 0** |
| DAL | Camden Brown | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.7 9 0.06 [0-11 yds] / **0 0 0 0** |
| DAL | Brevyn Spann-Ford | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.5 26 0.22 [8-38 yds] / **2 2 5 1** |
| DAL | Luke Schoonmaker | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.8 8 0.06 [0-11 yds] / **1 1 6 0** |
| DAL | James Mitchell | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 6 0.04 [0-7 yds] / **2 2 40 0** |
| TEN | Cam Ward | QB1 | 100% | 21.7 34.0 244 1.4 0.9 [197-294 yds] / **21 30 248 2 0** | 4.2 19 0.21 [6-28 yds] / **2 3 1** |  |
| TEN | Tony Pollard | RB1 | 97% |  | 19.7 82 0.64 [54-104 yds] / **21 110 0** | 4.6 3.4 26 0.16 [10-38 yds] / **1 0 0 0** |
| TEN | Julius Chestnut | RB2 | 97% |  | 1.5 6 0.06 [0-6 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| TEN | Carnell Tate | WR1 | 86% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.8 5.4 73 0.42 [41-98 yds] / **5 2 58 1** |
| TEN | Elic Ayomanor | WR2 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.5 4.0 52 0.31 [24-73 yds] / **3 3 27 0** |
| TEN | Chimere Dike | WR3 | 96% |  | 0.7 4 0.05 [0-0 yds] / **1 4 0** | 4.4 2.6 32 0.16 [9-47 yds] / **7 6 69 0** |
| TEN | Calvin Ridley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 12 0.06 [0-18 yds] / **6 5 68 1** |
| TEN | Xavier Restrepo | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.8 1.1 13 0.07 [0-20 yds] / **1 1 5 0** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.6 37 0.23 [15-53 yds] / **3 2 14 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.6 15 0.10 [0-24 yds] / **1 1 5 0** |

Played but not expected by the model (3+ attempts / carries / targets): Michael Carter (TEN RB: 0 att, 4 car, 1 tgt, 11 yds), Jashaun Corbin (DAL RB: 0 att, 5 car, 1 tgt, 37 yds)

### Week 11: NYJ at LAC (2026_11_NYJ_LAC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LAC win chance | 57% | 57% | 62% | lost |
| score LAC-NYJ | 21.4-19.1 | 23.1-21.1 | spread +3.0, total 43.5 | 24-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LAC | 34 [29-39] / **32** | 29 [24-34] / **30** | 317 [266-371] / **261.0** | 2.5 [1-3] / **6.0** | 1.0 [0-2] / **0.0** |
| NYJ | 36 [31-41] / **23** | 25 [20-30] / **37** | 300 [251-345] / **341.0** | 2.9 [2-4] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LAC | Justin Herbert | QB1 | 100% | 19.0 28.7 200 1.2 0.6 [158-241 yds] / **15 21 131 2 0** | 5.2 23 0.18 [9-32 yds] / **8 32 1** |  |
| LAC | Omarion Hampton | RB1 | 96% |  | 14.9 62 0.48 [35-82 yds] / **14 89 0** | 2.2 1.7 13 0.09 [0-19 yds] / **1 1 4 0** |
| LAC | Kimani Vidal | RB2 | 97% |  | 5.9 24 0.17 [7-32 yds] / **7 36 0** | 2.6 1.9 14 0.07 [0-22 yds] / **2 2 18 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 3.6 16 0.11 [0-22 yds] / **0 0 0** | 1.6 1.2 9 0.04 [0-13 yds] / **1 1 6 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.03 [0-3 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **1 1 0** | 4.5 2.8 37 0.24 [14-51 yds] / **2 1 9 0** |
| LAC | Tre Harris | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.4 45 0.25 [19-63 yds] / **2 2 28 0** |
| LAC | Ladd McConkey | WR3 | 78% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.4 27 0.15 [6-43 yds] / **8 5 37 2** |
| LAC | Theo Wease Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.04 [0-12 yds] / **0 0 0 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.03 [0-8 yds] / **0 0 0 0** |
| LAC | Charlie Kolar | TE1 | 74% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.0 2.9 29 0.14 [11-42 yds] / **1 1 8 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 2.3 1.6 15 0.11 [0-23 yds] / **0 0 0 0** |
| LAC | David Njoku | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 14 0.09 [0-22 yds] / **4 2 21 0** |
| NYJ | Geno Smith | QB1 | 100% | 19.5 30.7 207 1.1 0.8 [165-247 yds] / **17 21 176 3 0** | 3.1 11 0.10 [2-18 yds] / **1 4 0** |  |
| NYJ | Braelon Allen | RB1 | 97% |  | 9.6 38 0.24 [17-52 yds] / **16 75 0** | 2.6 1.9 14 0.08 [2-21 yds] / **1 1 9 0** |
| NYJ | Breece Hall | RB2 | 96% |  | 10.0 40 0.29 [19-55 yds] / **20 86 0** | 3.1 2.3 17 0.11 [4-25 yds] / **3 3 14 1** |
| NYJ | Garrett Wilson | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.1 4.9 64 0.29 [35-88 yds] / **5 3 39 0** |
| NYJ | Adonai Mitchell | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 3.8 48 0.25 [24-65 yds] / **3 2 30 0** |
| NYJ | Tim Patrick | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.4 17 0.08 [0-26 yds] / **1 1 5 0** |
| NYJ | Malik McClain (expected, did not play) | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.2 0.1 1 0.01 [0-0 yds] / **did not play** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 3.0 29 0.15 [11-42 yds] / **2 2 25 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.3 13 0.06 [0-20 yds] / **3 3 30 0** |

### Week 11: JAX at NYG (2026_11_JAX_NYG)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYG win chance | 41% | 30% | 31% | won |
| score NYG-JAX | 21.7-24.8 | 19.5-26.2 | spread -6.0, total 45.5 | 23-18 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYG | 37 [32-42] / **43** | 24 [19-29] / **22** | 328 [281-376] / **243.0** | 2.6 [1-4] / **1.0** | 1.2 [0-2] / **1.0** |
| JAX | 35 [30-40] / **50** | 25 [20-29] / **17** | 353 [300-407] / **355.0** | 2.1 [1-3] / **3.0** | 1.0 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYG | J.J. McCarthy | QB1 | 100% | 21.4 32.5 233 1.4 0.8 [191-274 yds] / **18 38 173 1 0** | 3.8 15 0.16 [5-23 yds] / **7 33 0** |  |
| NYG | Cam Skattebo | RB1 | 95% |  | 14.4 59 0.46 [34-79 yds] / **14 34 0** | 2.9 2.1 16 0.10 [3-24 yds] / **7 3 14 0** |
| NYG | Devin Singletary | RB2 | 97% |  | 6.8 29 0.21 [9-41 yds] / **1 5 0** | 1.9 1.4 11 0.06 [0-16 yds] / **1 1 5 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.03 [0-4 yds] / **0 0 0 0** |
| NYG | Malachi Fields | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.1 40 0.25 [17-57 yds] / **5 2 25 0** |
| NYG | Malik Nabers | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 7.7 4.8 62 0.34 [34-84 yds] / **12 7 55 1** |
| NYG | Darnell Mooney | WR3 | 97% |  | 0.4 2 0.02 [0-1 yds] / **0 0 0** | 3.7 2.4 28 0.13 [7-42 yds] / **5 0 0 0** |
| NYG | Jalin Hyatt | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-4 yds] / **2 1 4 0** |
| NYG | Xavier Gipson | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-4 yds] / **1 1 6 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 5.3 54 0.38 [31-74 yds] / **3 1 35 0** |
| NYG | Theo Johnson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.08 [0-18 yds] / **1 1 15 0** |
| NYG | Chris Manhertz | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.05 [0-11 yds] / **1 1 14 0** |
| JAX | Trevor Lawrence | QB1 | 100% | 20.7 30.8 241 1.6 0.6 [194-288 yds] / **25 47 301 1 2** | 4.3 17 0.20 [5-24 yds] / **3 7 0** |  |
| JAX | Bhayshul Tuten | RB1 | 96% |  | 13.4 61 0.50 [35-79 yds] / **10 33 0** | 2.7 2.0 16 0.10 [2-23 yds] / **3 3 20 0** |
| JAX | Chris Rodriguez Jr. | RB2 | 96% |  | 5.3 24 0.16 [6-33 yds] / **4 28 0** | 1.0 0.7 6 0.04 [0-7 yds] / **1 1 13 0** |
| JAX | Jakobi Meyers | WR1 | 98% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.8 3.7 52 0.36 [24-73 yds] / **10 4 85 0** |
| JAX | Parker Washington | WR2 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 7.1 4.5 64 0.41 [32-88 yds] / **17 8 103 0** |
| JAX | Brian Thomas Jr. | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 25 0.17 [5-38 yds] / **3 1 18 1** |
| JAX | Josh Cameron | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 13 0.10 [0-18 yds] / **7 3 44 0** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.4 2 0.02 [0-0 yds] / **1 9 0** | 1.2 0.7 9 0.06 [0-12 yds] / **1 1 3 0** |
| JAX | Brenton Strange | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.5 37 0.27 [15-52 yds] / **3 3 16 0** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 13 0.09 [0-19 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jameis Winston (NYG QB: 1 att, 3 car, 0 tgt, 5 yds)

### Week 11: LV at DEN (2026_11_LV_DEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DEN win chance | 74% | 81% | 83% | won |
| score DEN-LV | 26.1-17.8 | 26.4-15.3 | spread +11.5, total 41.5 | 38-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DEN | 36 [31-40] / **37** | 26 [21-30] / **32** | 358 [307-408] / **353.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| LV | 39 [33-43] / **44** | 24 [20-28] / **24** | 292 [242-340] / **370.0** | 3.3 [2-5] / **5.0** | 1.4 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DEN | Bo Nix | QB1 | 100% | 21.8 31.8 246 1.7 0.6 [200-290 yds] / **19 35 225 1 1** | 5.2 18 0.24 [6-26 yds] / **6 5 0** |  |
| DEN | Jonah Coleman | RB1 | 95% |  | 12.2 54 0.46 [28-73 yds] / **24 111 3** | 4.2 3.2 26 0.19 [9-39 yds] / **5 4 18 0** |
| DEN | J.K. Dobbins | RB2 | 96% |  | 8.7 38 0.31 [16-54 yds] / **1 0 0** | 1.4 1.1 9 0.05 [0-13 yds] / **0 0 0 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **1 3 0** | 0.4 0.3 2 0.02 [0-0 yds] / **0 0 0 0** |
| DEN | Courtland Sutton | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.9 4.5 62 0.43 [33-85 yds] / **2 0 0 0** |
| DEN | Pat Bryant | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.2 2.7 37 0.22 [13-53 yds] / **4 3 32 0** |
| DEN | Troy Franklin | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 26 0.17 [6-38 yds] / **2 0 0 0** |
| DEN | Jaylen Waddle | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.1 2.0 25 0.15 [2-39 yds] / **6 3 61 0** |
| DEN | Marvin Mims Jr. | WR5 | 100% |  | 0.8 4 0.05 [0-6 yds] / **1 11 0** | 1.9 1.2 16 0.11 [0-24 yds] / **2 1 36 0** |
| DEN | Adam Trautman | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.1 21 0.16 [5-33 yds] / **1 1 1 1** |
| DEN | Evan Engram | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.3 23 0.16 [6-33 yds] / **8 6 74 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.08 [0-19 yds] / **2 1 3 0** |
| LV | Fernando Mendoza | QB1 | 100% | 19.9 31.9 202 1.0 0.8 [158-247 yds] / **18 37 267 3 1** | 4.6 21 0.18 [9-30 yds] / **4 22 0** |  |
| LV | Ashton Jeanty | RB1 | 97% |  | 10.6 43 0.29 [21-57 yds] / **11 79 0** | 5.6 4.0 29 0.15 [12-40 yds] / **8 5 90 1** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 8.0 31 0.21 [13-44 yds] / **9 42 0** | 1.2 0.9 6 0.03 [0-10 yds] / **0 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.4 6 0.04 [0-6 yds] / **0 0 0** | 0.8 0.5 4 0.02 [0-5 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.4 2 0.01 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-1 yds] / **0 0 0 0** |
| LV | Tre Tucker | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.4 3.9 48 0.25 [24-67 yds] / **10 2 50 0** |
| LV | Jalen Nailor | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.1 38 0.17 [16-55 yds] / **5 1 16 0** |
| LV | Jack Bech | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.7 29 0.11 [10-42 yds] / **9 8 88 1** |
| LV | Cody White | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 8 0.04 [0-11 yds] / **0 0 0 0** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.01 [0-6 yds] / **0 0 0 0** |
| LV | Michael Mayer | TE1 | 99% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.5 3.6 36 0.18 [18-49 yds] / **4 1 4 0** |
| LV | Ian Thomas | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-9 yds] / **1 1 19 1** |
| LV | Carter Runyon | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 4 0.02 [0-0 yds] / **0 0 0 0** |

### Week 11: MIN at SF (2026_11_MIN_SF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SF win chance | 65% | 62% | 64% | won |
| score SF-MIN | 25.7-20.1 | 23.1-19.4 | spread +4.5, total 44.5 | 35-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SF | 37 [32-42] / **28** | 26 [21-30] / **22** | 360 [310-411] / **344.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| MIN | 40 [35-45] / **44** | 22 [17-26] / **21** | 316 [264-368] / **324.0** | 3.3 [2-4] / **1.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SF | Brock Purdy | QB1 | 100% | 21.8 32.0 242 1.6 0.6 [197-289 yds] / **21 26 255 3 0** | 5.2 21 0.20 [8-30 yds] / **0 0 0** |  |
| SF | Christian McCaffrey | RB1 | 97% |  | 12.1 53 0.45 [26-73 yds] / **12 49 1** | 4.9 3.7 30 0.20 [12-42 yds] / **3 2 13 0** |
| SF | Kaelon Black | RB2 | 96% |  | 6.9 31 0.25 [12-43 yds] / **6 8 0** | 1.4 1.1 8 0.06 [0-13 yds] / **1 1 7 0** |
| SF | Jordan James | RB3 | 100% |  | 1.6 7 0.07 [0-8 yds] / **2 7 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 5 0.04 [0-7 yds] / **2 2 13 0** |
| SF | Deebo Samuel Sr. | WR1 | 96% |  | 1.5 8 0.13 [0-14 yds] / **2 27 0** | 4.4 2.8 38 0.29 [15-55 yds] / **4 3 20 0** |
| SF | Jordan Watkins | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 3.8 2.4 33 0.20 [10-49 yds] / **1 1 19 0** |
| SF | Mike Evans | WR3 | 77% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.6 3.7 46 0.27 [19-65 yds] / **7 6 109 1** |
| SF | Keenan Allen | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 27 0.14 [4-43 yds] / **4 3 38 0** |
| SF | Jacob Cowing | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 1.4 0.9 11 0.07 [0-16 yds] / **0 0 0 0** |
| SF | George Kittle | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.3 5.3 56 0.36 [30-77 yds] / **3 3 34 2** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.07 [0-11 yds] / **1 1 7 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| MIN | Kirk Cousins | QB1 | 100% | 22.2 34.6 235 1.2 0.9 [186-284 yds] / **26 38 235 0 1** | 2.8 9 0.10 [0-15 yds] / **1 0 0** |  |
| MIN | Jordan Mason | RB1 | 96% |  | 10.0 42 0.31 [19-58 yds] / **11 38 0** | 2.1 1.5 12 0.05 [0-17 yds] / **1 1 -1 0** |
| MIN | Aaron Jones | RB2 | 96% |  | 9.1 37 0.29 [18-50 yds] / **8 30 1** | 2.9 2.1 15 0.07 [2-22 yds] / **1 1 13 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.7 3 0.03 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-1 yds] / **1 1 10 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **0 0 0 0** |
| MIN | Justin Jefferson | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **1 1 0** | 10.0 6.1 78 0.43 [48-104 yds] / **9 7 86 0** |
| MIN | Jauan Jennings | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.1 27 0.14 [8-40 yds] / **6 3 20 0** |
| MIN | Tai Felton | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.0 23 0.09 [5-35 yds] / **12 6 42 0** |
| MIN | Myles Price | WR4 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 2.1 1.3 14 0.06 [0-22 yds] / **2 2 26 0** |
| MIN | Jeshaun Jones | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-4 yds] / **1 1 8 0** |
| MIN | T.J. Hockenson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.7 4.6 45 0.26 [24-62 yds] / **7 6 55 0** |
| MIN | Gavin Bartholomew | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.7 15 0.09 [0-24 yds] / **3 1 5 0** |
| MIN | Ben Yurosek | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 11 0.07 [0-16 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Carson Wentz (MIN QB: 5 att, 0 car, 0 tgt, 29 yds), Mac Jones (SF QB: 1 att, 3 car, 0 tgt, 4 yds)

### Week 11: CIN at WAS (2026_11_CIN_WAS)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| WAS win chance | 45% | 34% | 28% | won |
| score WAS-CIN | 26.3-28.1 | 24.3-29.5 | spread -6.0, total 54.5 | 22-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| WAS | 41 [35-46] / **40** | 26 [21-31] / **26** | 377 [323-431] / **428.0** | 2.4 [1-3] / **3.0** | 1.2 [0-2] / **0.0** |
| CIN | 41 [36-46] / **43** | 19 [15-23] / **13** | 382 [327-433] / **313.0** | 2.3 [1-3] / **3.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| WAS | Jayden Daniels | QB1 | 100% | 22.4 33.3 255 1.7 0.8 [210-302 yds] / **23 35 289 0 0** | 6.3 33 0.32 [17-47 yds] / **6 55 0** |  |
| WAS | Rachaad White | RB1 | 37% |  | 8.3 36 0.30 [16-51 yds] / **0 0 0** | 3.0 2.3 20 0.16 [5-27 yds] / **0 0 0 0** |
| WAS | Austin Ekeler | RB2 | 95% |  | 8.7 37 0.32 [13-55 yds] / **7 41 0** | 2.5 1.8 14 0.10 [0-21 yds] / **3 2 3 0** |
| WAS | Jacory Croskey-Merritt | RB3 | 100% |  | 9.2 40 0.34 [13-58 yds] / **13 54 1** | 1.1 0.8 7 0.04 [0-10 yds] / **3 2 23 0** |
| WAS | Antonio Williams | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.8 3.7 51 0.35 [24-71 yds] / **11 9 122 0** |
| WAS | Stefon Diggs | WR2 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.9 4.4 59 0.37 [30-81 yds] / **6 4 45 0** |
| WAS | Treylon Burks | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.8 35 0.21 [12-51 yds] / **3 2 30 0** |
| WAS | Van Jefferson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 18 0.11 [0-27 yds] / **1 0 0 0** |
| WAS | Luke McCaffrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-9 yds] / **0 0 0 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.6 46 0.36 [25-64 yds] / **5 4 66 0** |
| WAS | Ben Sinnott | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.4 13 0.10 [0-20 yds] / **0 0 0 0** |
| CIN | Joe Burrow | QB1 | 100% | 24.8 36.4 295 2.2 0.8 [246-346 yds] / **28 40 300 2 0** | 3.2 11 0.18 [1-17 yds] / **2 -1 0** |  |
| CIN | Chase Brown | RB1 | 95% |  | 10.4 47 0.43 [23-64 yds] / **6 6 0** | 5.8 4.5 37 0.28 [14-52 yds] / **8 5 30 0** |
| CIN | Samaje Perine | RB2 | 96% |  | 5.6 25 0.22 [6-36 yds] / **6 26 0** | 2.0 1.5 13 0.09 [0-17 yds] / **4 4 71 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.5 7 0.05 [0-7 yds] / **0 0 0** | 0.2 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Ja'Marr Chase | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 10.4 6.7 94 0.73 [57-122 yds] / **9 5 31 0** |
| CIN | Tee Higgins | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.9 70 0.53 [36-94 yds] / **3 2 43 1** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.2 2.1 27 0.20 [5-41 yds] / **2 1 2 0** |
| CIN | Colbie Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 10 0.08 [0-13 yds] / **2 1 4 1** |
| CIN | Mitchell Tinsley | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 13 0.08 [0-19 yds] / **0 0 0 0** |
| CIN | Drew Sample | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.3 24 0.18 [6-35 yds] / **1 1 9 0** |
| CIN | Mike Gesicki | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.8 18 0.13 [0-29 yds] / **6 5 77 0** |
| CIN | Jack Endries | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.07 [0-10 yds] / **5 4 33 0** |

