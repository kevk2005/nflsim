**BACKTEST (run after the games, not blind): v2.2 refit**

# Game report: 2026 weeks 7-11, model before kickoff vs what happened (locked blind predictions, v2: availability input fix)

70 games. Unanchored = the model's own picture (no shift to the betting line); anchored = shifted so the mean score matches the closing spread / total (as live runs); sportsbook = nflverse closing moneylines, no-vig. Player and team lines below are the unanchored model. Ranges = the model's 25th-75th percentile.

## Summary

### Are the averages right? (unanchored, players who played)

| stat | slot | n | model mean | real mean | bias |
|---|---|---:|---:|---:|---:|
| pass_att | QB1 | 140 | 32.11 | 31.01 | +1.09 |
| pass_cmp | QB1 | 140 | 21.20 | 19.85 | +1.35 |
| pass_yds | QB1 | 140 | 235.69 | 226.45 | +9.24 |
| pass_td | QB1 | 140 | 1.47 | 1.47 | -0.00 |
| pass_int | QB1 | 140 | 0.72 | 0.72 | -0.00 |
| rush_att | QB1 | 140 | 4.27 | 3.28 | +0.99 |
| rush_att | RB1 | 140 | 13.99 | 14.59 | -0.59 |
| rush_att | RB2 | 134 | 6.03 | 6.46 | -0.43 |
| rush_att | WR1 | 140 | 0.21 | 0.20 | +0.01 |
| rush_att | WR2 | 139 | 0.21 | 0.18 | +0.03 |
| rush_att | WR3 | 139 | 0.18 | 0.16 | +0.02 |
| rush_att | TE1 | 140 | 0.07 | 0.12 | -0.05 |
| rush_yds | QB1 | 140 | 17.17 | 13.32 | +3.84 |
| rush_yds | RB1 | 140 | 59.68 | 61.45 | -1.77 |
| rush_yds | RB2 | 134 | 25.66 | 27.97 | -2.31 |
| rush_yds | WR1 | 140 | 1.13 | 1.01 | +0.12 |
| rush_yds | WR2 | 139 | 1.10 | 1.77 | -0.67 |
| rush_yds | WR3 | 139 | 0.95 | 0.75 | +0.20 |
| rush_yds | TE1 | 140 | 0.36 | 0.23 | +0.13 |
| rush_td | QB1 | 140 | 0.17 | 0.16 | +0.01 |
| rush_td | RB1 | 140 | 0.48 | 0.49 | -0.01 |
| rush_td | RB2 | 134 | 0.20 | 0.22 | -0.03 |
| rush_td | WR1 | 140 | 0.01 | 0.00 | +0.01 |
| rush_td | WR2 | 139 | 0.01 | 0.01 | -0.00 |
| rush_td | WR3 | 139 | 0.01 | 0.00 | +0.01 |
| rush_td | TE1 | 140 | 0.00 | 0.01 | -0.01 |
| targets | RB1 | 140 | 3.59 | 3.20 | +0.39 |
| targets | RB2 | 134 | 1.91 | 1.93 | -0.01 |
| targets | WR1 | 140 | 7.12 | 6.96 | +0.15 |
| targets | WR2 | 139 | 5.68 | 5.01 | +0.67 |
| targets | WR3 | 139 | 3.83 | 3.50 | +0.33 |
| targets | TE1 | 140 | 5.47 | 4.54 | +0.92 |
| rec | RB1 | 140 | 2.68 | 2.51 | +0.18 |
| rec | RB2 | 134 | 1.42 | 1.53 | -0.11 |
| rec | WR1 | 140 | 4.48 | 4.40 | +0.08 |
| rec | WR2 | 139 | 3.54 | 3.01 | +0.53 |
| rec | WR3 | 139 | 2.41 | 2.06 | +0.35 |
| rec | TE1 | 140 | 3.87 | 3.11 | +0.77 |
| rec_yds | RB1 | 140 | 20.84 | 18.91 | +1.93 |
| rec_yds | RB2 | 134 | 10.95 | 13.54 | -2.58 |
| rec_yds | WR1 | 140 | 60.26 | 58.94 | +1.32 |
| rec_yds | WR2 | 139 | 47.59 | 38.61 | +8.98 |
| rec_yds | WR3 | 139 | 29.25 | 25.53 | +3.72 |
| rec_yds | TE1 | 140 | 39.49 | 33.94 | +5.55 |
| rec_td | RB1 | 140 | 0.14 | 0.14 | -0.01 |
| rec_td | RB2 | 134 | 0.07 | 0.04 | +0.03 |
| rec_td | WR1 | 140 | 0.38 | 0.36 | +0.03 |
| rec_td | WR2 | 139 | 0.29 | 0.22 | +0.07 |
| rec_td | WR3 | 139 | 0.17 | 0.17 | -0.00 |
| rec_td | TE1 | 140 | 0.26 | 0.21 | +0.05 |
| td | QB1 | 140 | 0.17 | 0.16 | +0.01 |
| td | RB1 | 140 | 0.62 | 0.64 | -0.02 |
| td | RB2 | 134 | 0.27 | 0.26 | +0.01 |
| td | WR1 | 140 | 0.40 | 0.36 | +0.04 |
| td | WR2 | 139 | 0.30 | 0.24 | +0.07 |
| td | WR3 | 139 | 0.18 | 0.17 | +0.01 |
| td | TE1 | 140 | 0.26 | 0.23 | +0.04 |

| team stat | n | model mean | real mean | bias |
|---|---:|---:|---:|---:|
| dropbacks | 140 | 37.3 | 36.1 | +1.2 |
| rush_att | 140 | 25.2 | 26.5 | -1.3 |
| total_yds | 140 | 341.0 | 333.1 | +7.8 |
| sacks | 140 | 2.6 | 2.5 | +0.0 |
| turnovers | 140 | 1.2 | 1.2 | -0.0 |

### Are the ranges right? Share of real values inside the model's range

Should be about 50% for 25-75 and 80% for 10-90. Players: mid-PIT (discrete stats). Teams: real value within the stored quantiles, inclusive, so small-count stats (sacks, turnovers) read high. TDs (mostly 0 / 1) read high by construction; their calibration is in the props report.

| stat | n | inside 25-75 | inside 10-90 |
|---|---:|---:|---:|
| pass_att (main slots) | 140 | 48% | 81% |
| pass_cmp (main slots) | 140 | 49% | 77% |
| pass_yds (main slots) | 140 | 46% | 78% |
| pass_td (main slots) | 140 | 44% | 84% |
| pass_int (main slots) | 140 | 64% | 93% |
| rush_att (QB1/RB1/RB2) | 414 | 50% | 80% |
| rush_yds (QB1/RB1/RB2) | 414 | 45% | 79% |
| targets (RB1/RB2/WR1/WR2/WR3/TE1) | 832 | 52% | 81% |
| rec (RB1/RB2/WR1/WR2/WR3/TE1) | 832 | 51% | 82% |
| rec_yds (RB1/RB2/WR1/WR2/WR3/TE1) | 832 | 49% | 80% |
| td (main slots) | 972 | 78% | 93% |
| team dropbacks | 140 | 55% | 81% |
| team rush_att | 140 | 54% | 83% |
| team total_yds | 140 | 53% | 78% |
| team sacks | 140 | 67% | 88% |
| team turnovers | 140 | 90% | 96% |

### Are the win chances right?

Both teams of every game (each game counted twice, once per side). Ties count as half a win.

| win chance | games x sides | unanchored model: won | sportsbook: games x sides | sportsbook: won |
|---|---:|---:|---:|---:|
| 0%-20% | 1 | 0% (avg 15%) | 10 | 10% (avg 16%) |
| 20%-35% | 20 | 5% (avg 30%) | 27 | 19% (avg 29%) |
| 35%-50% | 49 | 37% (avg 43%) | 32 | 31% (avg 41%) |
| 50%-65% | 48 | 62% (avg 57%) | 34 | 68% (avg 59%) |
| 65%-80% | 21 | 95% (avg 70%) | 27 | 81% (avg 71%) |
| 80%-100% | 1 | 100% (avg 85%) | 10 | 90% (avg 84%) |

- unanchored model: Brier 0.198, log loss 0.583 (home side, 70 games)
- anchored model: Brier 0.184, log loss 0.551 (home side, 70 games)
- sportsbook: Brier 0.179, log loss 0.538 (home side, 70 games)

## Games

### Week 7: NE at CHI (2026_07_NE_CHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CHI win chance | 53% | 65% | 58% | won |
| score CHI-NE | 25.1-23.8 | 27.6-22.6 | spread +3.0, total 50.5 | 30-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CHI | 38 [33-44] / **39** | 26 [21-31] / **29** | 358 [306-407] / **406.0** | 2.5 [1-3] / **3.0** | 1.2 [0-2] / **0.0** |
| NE | 39 [33-44] / **35** | 25 [20-29] / **17** | 346 [298-396] / **380.0** | 2.5 [1-4] / **2.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CHI | Caleb Williams | QB1 | 100% | 21.9 32.7 244 1.6 0.7 [196-289 yds] / **22 33 308 2 0** | 5.1 23 0.22 [9-33 yds] / **5 18 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 14.4 62 0.52 [36-86 yds] / **22 78 1** | 3.7 2.8 21 0.15 [6-31 yds] / **4 4 12 0** |
| CHI | Roschon Johnson | RB2 | 94% |  | 6.3 28 0.21 [8-39 yds] / **2 13 0** | 2.6 1.9 15 0.09 [1-23 yds] / **0 0 0 0** |
| CHI | Rome Odunze | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.7 4.3 58 0.38 [29-83 yds] / **5 4 69 0** |
| CHI | Luther Burden III | WR2 | 96% |  | 1.2 6 0.08 [0-9 yds] / **1 7 0** | 6.4 4.0 56 0.36 [27-80 yds] / **4 4 130 1** |
| CHI | Kalif Raymond | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.1 2.6 31 0.17 [9-46 yds] / **2 0 0 0** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-8 yds] / **0 0 0 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-6 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 4.3 43 0.32 [22-59 yds] / **12 7 69 1** |
| CHI | Cole Kmet | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.3 13 0.10 [0-20 yds] / **3 3 28 0** |
| CHI | Sam Roush | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.07 [0-13 yds] / **0 0 0 0** |
| NE | Drake Maye | QB1 | 100% | 21.8 32.9 241 1.6 0.8 [195-288 yds] / **24 31 321 2 1** | 4.9 23 0.23 [9-32 yds] / **4 26 1** |  |
| NE | Rhamondre Stevenson | RB1 | 96% |  | 10.2 44 0.34 [20-60 yds] / **6 22 0** | 3.7 2.8 21 0.15 [6-32 yds] / **5 5 93 1** |
| NE | TreVeyon Henderson | RB2 | 96% |  | 7.2 31 0.22 [12-43 yds] / **3 9 0** | 1.7 1.3 10 0.07 [0-15 yds] / **2 2 14 0** |
| NE | Corey Kiner | RB3 | 100% |  | 3.7 16 0.13 [0-23 yds] / **4 13 0** | 0.6 0.5 3 0.02 [0-1 yds] / **0 0 0 0** |
| NE | A.J. Brown | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.9 5.0 67 0.42 [37-91 yds] / **6 3 48 0** |
| NE | Efton Chism III | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.2 2.6 34 0.23 [12-48 yds] / **1 1 16 0** |
| NE | DeMario Douglas | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.3 39 0.23 [15-56 yds] / **4 3 23 0** |
| NE | Kyle Williams | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 11 0.06 [0-17 yds] / **1 0 0 0** |
| NE | Hunter Henry | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.7 4.1 42 0.31 [19-58 yds] / **7 7 71 0** |
| NE | Eli Raridon | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.9 18 0.11 [0-26 yds] / **4 3 56 1** |
| NE | Cameron Latu | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 6 0.04 [0-6 yds] / **0 0 0 0** |

### Week 7: PIT at NO (2026_07_PIT_NO)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NO win chance | 50% | 37% | 41% | lost |
| score NO-PIT | 22.1-22.1 | 19.6-23.7 | spread -3.0, total 43.5 | 10-16 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NO | 37 [32-42] / **41** | 25 [20-30] / **17** | 329 [278-379] / **281.0** | 2.7 [1-4] / **2.0** | 1.2 [0-2] / **1.0** |
| PIT | 38 [33-43] / **34** | 24 [19-28] / **28** | 333 [279-387] / **345.0** | 2.7 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NO | Tyler Shough | QB1 | 100% | 20.6 31.9 227 1.3 0.7 [184-271 yds] / **30 38 278 1 1** | 5.0 18 0.25 [7-27 yds] / **3 7 0** |  |
| NO | Kendre Miller | RB1 | 96% |  | 11.0 46 0.36 [23-61 yds] / **8 6 0** | 1.6 1.2 9 0.06 [0-14 yds] / **5 3 22 0** |
| NO | Alvin Kamara | RB2 | 96% |  | 7.1 31 0.24 [11-44 yds] / **6 5 0** | 3.1 2.3 17 0.09 [5-27 yds] / **7 7 57 0** |
| NO | CJ Donaldson | RB3 | 100% |  | 3.2 14 0.09 [0-20 yds] / **0 0 0** | 0.9 0.6 5 0.03 [0-7 yds] / **0 0 0 0** |
| NO | Devaughn Vele | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.1 52 0.31 [26-72 yds] / **5 5 54 1** |
| NO | Chris Olave | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.7 4.8 64 0.36 [32-88 yds] / **10 6 56 0** |
| NO | Bryce Lance | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.11 [5-36 yds] / **2 2 12 0** |
| NO | Barion Brown | WR4 | 100% |  | 0.5 3 0.03 [0-3 yds] / **0 0 0** | 0.4 0.2 3 0.01 [0-0 yds] / **3 3 57 0** |
| NO | Cedric Tillman | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-12 yds] / **0 0 0 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.4 34 0.23 [14-48 yds] / **3 1 7 0** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 14 0.07 [0-21 yds] / **2 2 11 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-15 yds] / **1 1 2 0** |
| PIT | Aaron Rodgers | QB1 | 100% | 21.6 33.5 239 1.3 0.8 [195-283 yds] / **19 30 212 1 0** | 2.7 8 0.07 [0-13 yds] / **3 6 0** |  |
| PIT | Jaylen Warren | RB1 | 97% |  | 14.6 61 0.50 [35-80 yds] / **18 101 0** | 4.9 3.6 27 0.15 [11-39 yds] / **4 3 36 0** |
| PIT | Rico Dowdle | RB2 | 65% |  | 7.0 29 0.25 [10-40 yds] / **9 41 0** | 3.2 2.4 18 0.10 [4-28 yds] / **6 6 45 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | DK Metcalf | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.4 5.2 69 0.41 [38-94 yds] / **6 2 56 0** |
| PIT | Germie Bernard | WR2 | 97% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 7.0 4.3 58 0.29 [29-82 yds] / **5 3 27 0** |
| PIT | Brandon Smith | WR3 | 97% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 2.9 1.8 23 0.10 [1-33 yds] / **2 2 24 0** |
| PIT | Brandon Johnson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.2 3 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | Kaden Wetjen | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 3.1 31 0.16 [11-45 yds] / **1 1 4 1** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 3.3 2.2 22 0.14 [5-30 yds] / **4 2 20 0** |
| PIT | Robert Tonyan | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-5 yds] / **0 0 0 0** |

### Week 7: CIN at BAL (2026_07_CIN_BAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BAL win chance | 52% | 42% | 41% | lost |
| score BAL-CIN | 23.9-23.4 | 21.9-23.9 | spread -3.0, total 46.5 | 13-35 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BAL | 36 [31-41] / **40** | 28 [23-32] / **27** | 348 [298-393] / **359.0** | 2.3 [1-3] / **4.0** | 1.1 [0-2] / **1.0** |
| CIN | 38 [33-43] / **32** | 22 [17-26] / **20** | 340 [289-391] / **357.0** | 2.4 [1-3] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BAL | Tyler Huntley | QB1 | 100% | 20.2 30.4 226 1.4 0.7 [183-272 yds] / **23 34 298 1 1** | 5.8 27 0.26 [12-39 yds] / **3 12 0** |  |
| BAL | Derrick Henry | RB1 | 96% |  | 18.4 80 0.65 [51-103 yds] / **17 45 0** | 2.2 1.7 13 0.08 [0-20 yds] / **2 1 4 0** |
| BAL | Justice Hill | RB2 | 96% |  | 3.7 15 0.11 [0-19 yds] / **3 7 0** | 2.5 1.9 14 0.09 [0-21 yds] / **4 3 26 0** |
| BAL | Rasheen Ali | RB3 | 100% |  | 0.8 3 0.02 [0-0 yds] / **4 19 0** | 0.5 0.4 3 0.03 [0-0 yds] / **0 0 0 0** |
| BAL | Zay Flowers | WR1 | 96% |  | 0.7 4 0.04 [0-4 yds] / **0 0 0** | 7.9 5.0 68 0.44 [37-93 yds] / **11 8 137 1** |
| BAL | Rashod Bateman | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.3 31 0.20 [10-45 yds] / **4 2 33 0** |
| BAL | Devontez Walker | WR3 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 2.5 1.6 20 0.11 [0-31 yds] / **0 0 0 0** |
| BAL | Ja'Kobi Lane | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.3 16 0.09 [0-25 yds] / **5 3 25 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-8 yds] / **1 1 15 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.5 37 0.23 [16-53 yds] / **4 3 23 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.08 [0-17 yds] / **0 0 0 0** |
| CIN | Joe Burrow | QB1 | 100% | 22.3 33.7 251 1.6 0.8 [202-299 yds] / **22 30 292 4 0** | 3.3 12 0.12 [1-18 yds] / **2 12 0** |  |
| CIN | Chase Brown | RB1 | 96% |  | 12.7 54 0.45 [29-72 yds] / **11 39 0** | 4.5 3.4 27 0.18 [10-39 yds] / **5 4 19 0** |
| CIN | Samaje Perine | RB2 | 95% |  | 5.8 25 0.21 [7-35 yds] / **4 16 1** | 2.1 1.5 12 0.07 [0-18 yds] / **0 0 0 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.2 5 0.04 [0-5 yds] / **3 6 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Tee Higgins | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.5 4.7 64 0.42 [33-88 yds] / **7 6 148 1** |
| CIN | Ja'Marr Chase | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.2 4.6 61 0.39 [30-86 yds] / **7 5 62 1** |
| CIN | Dohnte Meyers | WR3 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.5 2.3 28 0.17 [6-41 yds] / **2 0 0 0** |
| CIN | Mitchell Tinsley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 13 0.09 [0-21 yds] / **1 1 7 0** |
| CIN | Colbie Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-10 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.5 25 0.18 [10-37 yds] / **1 1 6 1** |
| CIN | Drew Sample | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 12 0.08 [0-19 yds] / **2 2 24 1** |

Played but not expected by the model (3+ attempts / carries / targets): Erick All (CIN TE: 0 att, 0 car, 3 tgt, 26 yds), Josh Cuevas (BAL TE: 0 att, 0 car, 3 tgt, 35 yds)

### Week 7: CLE at TEN (2026_07_CLE_TEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| TEN win chance | 46% | 49% | 46% | lost |
| score TEN-CLE | 19.9-21.0 | 18.5-18.8 | spread -1.5, total 36.5 | 24-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| TEN | 35 [30-41] / **33** | 27 [22-32] / **30** | 302 [253-349] / **322.0** | 3.0 [2-4] / **1.0** | 1.3 [0-2] / **2.0** |
| CLE | 38 [33-43] / **38** | 25 [21-30] / **29** | 318 [274-365] / **491.0** | 2.8 [1-4] / **1.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| TEN | Cam Ward | QB1 | 100% | 18.5 29.8 202 1.0 0.8 [160-243 yds] / **20 31 181 0 1** | 3.8 15 0.14 [5-22 yds] / **2 5 0** |  |
| TEN | Tony Pollard | RB1 | 96% |  | 16.7 65 0.46 [39-85 yds] / **25 129 3** | 3.0 2.2 16 0.08 [4-24 yds] / **3 3 26 0** |
| TEN | Michael Carter | RB2 | 96% |  | 6.6 27 0.16 [9-37 yds] / **3 7 0** | 1.8 1.3 9 0.05 [0-14 yds] / **1 1 7 0** |
| TEN | Julius Chestnut | RB3 | 100% |  | 1.1 5 0.03 [0-4 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| TEN | Carnell Tate | WR1 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 7.9 4.7 60 0.33 [34-81 yds] / **7 5 69 0** |
| TEN | Wan'Dale Robinson | WR2 | 96% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 7.1 4.2 53 0.28 [28-71 yds] / **6 4 7 0** |
| TEN | Elic Ayomanor | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.2 25 0.10 [7-37 yds] / **7 3 44 0** |
| TEN | Chimere Dike | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.2 0.7 9 0.04 [0-12 yds] / **0 0 0 0** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.5 25 0.16 [9-36 yds] / **4 3 24 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 12 0.06 [0-18 yds] / **2 1 4 0** |
| TEN | David Martin-Robinson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-6 yds] / **0 0 0 0** |
| CLE | Deshaun Watson | QB1 | 100% | 20.4 31.7 214 1.1 0.8 [174-255 yds] / **25 36 308 0 1** | 5.6 24 0.22 [11-34 yds] / **3 19 1** |  |
| CLE | Quinshon Judkins | RB1 | 96% |  | 13.2 54 0.39 [30-73 yds] / **17 96 2** | 3.8 2.8 20 0.10 [6-30 yds] / **1 1 8 0** |
| CLE | Jaleel McLaughlin | RB2 | 96% |  | 3.8 16 0.12 [2-23 yds] / **0 0 0** | 1.9 1.3 10 0.05 [0-15 yds] / **0 0 0 0** |
| CLE | Dylan Sampson | RB3 | 100% |  | 2.5 10 0.07 [0-13 yds] / **6 45 0** | 1.0 0.7 5 0.03 [0-8 yds] / **3 3 32 0** |
| CLE | Michael Burton | FB | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 3.8 49 0.27 [24-68 yds] / **8 3 27 0** |
| CLE | KC Concepcion | WR2 | 96% |  | 0.8 4 0.04 [0-6 yds] / **3 23 0** | 5.4 3.2 41 0.20 [17-58 yds] / **10 8 129 0** |
| CLE | Jerry Jeudy | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.7 2.9 33 0.16 [11-47 yds] / **4 4 21 0** |
| CLE | Isaiah Bond | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.06 [0-16 yds] / **0 0 0 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.9 38 0.21 [18-53 yds] / **9 6 91 0** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 7 0.05 [0-11 yds] / **0 0 0 0** |
| CLE | Carsen Ryan (expected, did not play) | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.2 0.2 2 0.01 [0-0 yds] / **did not play** |

### Week 7: IND at MIN (2026_07_IND_MIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIN win chance | 62% | 72% | 73% | won |
| score MIN-IND | 22.5-18.9 | 24.0-17.4 | spread +6.5, total 41.5 | 16-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIN | 36 [31-40] / **29** | 26 [22-31] / **27** | 326 [275-375] / **277.0** | 2.4 [1-3] / **3.0** | 1.1 [0-2] / **0.0** |
| IND | 35 [30-40] / **27** | 26 [20-30] / **33** | 296 [245-343] / **218.0** | 2.9 [2-4] / **4.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIN | Kyler Murray | QB1 | 100% | 20.0 30.1 216 1.3 0.7 [176-260 yds] / **14 24 150 1 0** | 4.9 20 0.19 [7-29 yds] / **5 39 0** |  |
| MIN | Aaron Jones | RB1 | 96% |  | 15.7 67 0.49 [38-90 yds] / **8 26 0** | 4.1 2.9 23 0.15 [8-33 yds] / **1 1 0 0** |
| MIN | Jordan Mason | RB2 | 74% |  | 7.3 31 0.22 [12-43 yds] / **15 68 0** | 1.2 0.9 7 0.05 [0-10 yds] / **2 0 0 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.9 4 0.03 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.01 [0-1 yds] / **0 0 0 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.02 [0-0 yds] / **1 0 0 0** |
| MIN | Jordan Addison | WR1 | 97% |  | 0.3 2 0.03 [0-0 yds] / **1 3 0** | 6.1 4.0 52 0.31 [26-73 yds] / **3 2 20 0** |
| MIN | Jauan Jennings | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 27 0.18 [7-42 yds] / **3 2 34 0** |
| MIN | Justin Jefferson | WR3 | 98% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 5.7 3.6 42 0.20 [18-59 yds] / **7 4 44 0** |
| MIN | Tai Felton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.07 [0-17 yds] / **1 0 0 0** |
| MIN | Myles Price | WR5 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.04 [0-13 yds] / **0 0 0 0** |
| MIN | T.J. Hockenson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 3.3 32 0.24 [13-46 yds] / **5 4 35 1** |
| MIN | Ben Yurosek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.06 [0-12 yds] / **0 0 0 0** |
| MIN | Gavin Bartholomew | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 13 0.09 [0-19 yds] / **1 1 17 0** |
| IND | Daniel Jones | QB1 | 100% | 18.2 29.8 197 1.0 0.8 [158-239 yds] / **13 22 108 0 1** | 4.1 17 0.16 [6-25 yds] / **4 13 0** |  |
| IND | Jonathan Taylor | RB1 | 97% |  | 16.2 66 0.48 [40-87 yds] / **18 95 1** | 3.5 2.5 19 0.08 [6-29 yds] / **3 2 15 0** |
| IND | Seth McGowan | RB2 | 95% |  | 3.4 13 0.09 [1-18 yds] / **11 46 0** | 0.9 0.7 5 0.03 [0-8 yds] / **1 1 2 0** |
| IND | DJ Giddens (expected, did not play) | RB3 | 100% |  | 2.4 10 0.07 [0-13 yds] / **did not play** | 0.6 0.4 3 0.01 [0-3 yds] / **did not play** |
| IND | Josh Downs | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.1 3.6 47 0.23 [23-66 yds] / **4 2 18 0** |
| IND | Laquon Treadwell | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.6 33 0.18 [12-48 yds] / **2 2 19 0** |
| IND | Keenan Allen | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.4 3.8 45 0.20 [19-64 yds] / **3 3 31 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.05 [0-16 yds] / **0 0 0 0** |
| IND | Deion Burks | WR5 | 100% |  | 0.6 3 0.03 [0-3 yds] / **0 0 0** | 1.1 0.6 7 0.02 [0-9 yds] / **1 1 11 0** |
| IND | Will Mallory | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.2 22 0.12 [7-33 yds] / **3 0 0 0** |
| IND | Mo Alie-Cox | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 7 0.06 [0-12 yds] / **2 0 0 0** |

### Week 7: MIA at NYJ (2026_07_MIA_NYJ)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYJ win chance | 54% | 62% | 66% | lost |
| score NYJ-MIA | 23.0-21.3 | 21.7-18.5 | spread +3.5, total 39.5 | 25-28 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYJ | 35 [30-39] / **33** | 25 [20-30] / **20** | 330 [279-376] / **378.0** | 2.5 [1-4] / **2.0** | 1.1 [0-2] / **1.0** |
| MIA | 33 [28-38] / **28** | 30 [25-34] / **39** | 323 [271-373] / **362.0** | 2.3 [1-3] / **2.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYJ | Geno Smith | QB1 | 100% | 20.1 30.6 227 1.4 0.7 [180-272 yds] / **23 30 287 3 1** | 3.8 14 0.14 [3-21 yds] / **2 0 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 17.0 72 0.61 [44-93 yds] / **17 104 0** | 2.6 2.0 15 0.09 [2-23 yds] / **7 6 30 0** |
| NYJ | Isaiah Davis | RB2 | 96% |  | 4.6 19 0.17 [3-28 yds] / **1 5 0** | 1.0 0.7 6 0.03 [0-8 yds] / **3 3 49 0** |
| NYJ | Garrett Wilson | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.3 58 0.36 [31-78 yds] / **3 2 26 0** |
| NYJ | Adonai Mitchell | WR2 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 5.5 3.5 48 0.28 [20-69 yds] / **3 0 0 0** |
| NYJ | Tim Patrick | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.9 22 0.11 [3-34 yds] / **0 0 0 0** |
| NYJ | Omar Cooper Jr. | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 17 0.09 [0-26 yds] / **5 5 115 1** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.7 28 0.20 [10-41 yds] / **6 5 62 2** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.1 1.4 14 0.09 [0-21 yds] / **1 1 6 0** |
| MIA | Malik Willis | QB1 | 100% | 17.2 27.2 197 1.1 0.7 [153-240 yds] / **14 21 208 2 0** | 6.1 28 0.23 [13-40 yds] / **8 37 1** |  |
| MIA | Ollie Gordon II | RB1 | 96% |  | 14.2 58 0.43 [34-78 yds] / **25 103 1** | 1.8 1.3 10 0.07 [0-14 yds] / **3 1 0 0** |
| MIA | Jaylen Wright | RB2 | 96% |  | 5.9 25 0.19 [7-36 yds] / **6 8 0** | 0.6 0.4 3 0.03 [0-3 yds] / **1 0 0 0** |
| MIA | Kaytron Allen (expected, did not play) | RB3 | 100% |  | 3.1 14 0.09 [0-18 yds] / **did not play** | 0.2 0.2 1 0.01 [0-0 yds] / **did not play** |
| MIA | DJ Herman | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 4 0.03 [0-6 yds] / **0 0 0 0** |
| MIA | Caleb Douglas | WR1 | 96% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 5.1 3.2 42 0.25 [18-61 yds] / **3 2 70 2** |
| MIA | Malik Washington | WR2 | 97% |  | 1.5 8 0.10 [0-12 yds] / **2 8 0** | 5.9 3.6 49 0.28 [21-69 yds] / **3 3 27 0** |
| MIA | Chris Bell | WR3 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.13 [6-39 yds] / **4 3 25 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.3 16 0.07 [0-23 yds] / **1 0 0 0** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.8 28 0.17 [10-42 yds] / **5 5 86 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 9 0.05 [0-14 yds] / **0 0 0 0** |

### Week 7: NYG at HOU (2026_07_NYG_HOU)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| HOU win chance | 65% | 74% | 80% | lost |
| score HOU-NYG | 24.7-19.3 | 26.5-17.8 | spread +10.0, total 42.5 | 21-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| HOU | 37 [32-41] / **30** | 24 [19-28] / **25** | 347 [296-399] / **237.0** | 2.3 [1-3] / **1.0** | 1.2 [0-2] / **0.0** |
| NYG | 37 [33-43] / **30** | 25 [20-30] / **34** | 304 [251-354] / **420.0** | 3.1 [2-4] / **3.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| HOU | C.J. Stroud | QB1 | 100% | 21.5 32.2 246 1.6 0.7 [197-296 yds] / **17 28 153 2 0** | 5.0 18 0.16 [6-26 yds] / **2 4 0** |  |
| HOU | Woody Marks | RB1 | 97% |  | 16.0 69 0.60 [43-91 yds] / **19 66 0** | 3.2 2.5 19 0.13 [4-28 yds] / **1 1 15 0** |
| HOU | Dare Ogunbowale | RB2 | 95% |  | 1.5 6 0.05 [0-8 yds] / **0 0 0** | 0.7 0.5 4 0.03 [0-5 yds] / **0 0 0 0** |
| HOU | Nico Collins | WR1 | 97% |  | 0.6 3 0.05 [0-3 yds] / **0 0 0** | 7.2 4.6 64 0.41 [34-86 yds] / **5 2 6 0** |
| HOU | Marvin Harrison Jr. | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.5 33 0.19 [11-48 yds] / **4 1 6 1** |
| HOU | Jaylin Noel | WR3 | 98% |  | 0.8 5 0.05 [0-6 yds] / **0 0 0** | 3.7 2.3 28 0.16 [7-42 yds] / **2 2 -3 0** |
| HOU | Xavier Hutchinson | WR4 | 100% |  | 0.4 2 0.03 [0-0 yds] / **2 12 0** | 2.7 1.8 22 0.12 [0-34 yds] / **6 3 17 1** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.8 39 0.25 [17-56 yds] / **6 5 45 0** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.4 13 0.09 [0-21 yds] / **0 0 0 0** |
| NYG | J.J. McCarthy | QB1 | 100% | 19.8 31.5 208 1.1 0.8 [167-251 yds] / **20 28 252 0 0** | 4.0 17 0.16 [5-25 yds] / **1 1 0** |  |
| NYG | Cam Skattebo | RB1 | 96% |  | 13.5 54 0.38 [32-71 yds] / **17 124 1** | 2.4 1.7 13 0.07 [0-19 yds] / **1 1 -3 0** |
| NYG | Devin Singletary | RB2 | 96% |  | 5.6 23 0.16 [5-33 yds] / **5 41 1** | 1.8 1.3 10 0.06 [0-15 yds] / **3 3 14 0** |
| NYG | Tyrone Tracy Jr. | RB3 | 100% |  | 3.2 13 0.09 [0-19 yds] / **6 15 1** | 1.1 0.8 6 0.03 [0-8 yds] / **1 1 2 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.01 [0-4 yds] / **0 0 0 0** |
| NYG | Malik Nabers | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 5.2 66 0.34 [38-89 yds] / **9 7 111 0** |
| NYG | Malachi Fields | WR2 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.7 35 0.17 [11-51 yds] / **5 4 83 0** |
| NYG | Darnell Mooney | WR3 | 97% |  | 0.3 1 0.01 [0-0 yds] / **1 3 0** | 3.2 1.9 21 0.09 [2-31 yds] / **3 1 4 0** |
| NYG | Charlie Jones | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-7 yds] / **0 0 0 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.7 5.2 50 0.26 [27-69 yds] / **4 2 12 0** |
| NYG | Chris Manhertz | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.03 [0-8 yds] / **0 0 0 0** |
| NYG | Thomas Fidone II | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-9 yds] / **1 1 29 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jameis Winston (NYG QB: 0 att, 4 car, 0 tgt, 4 yds)

### Week 7: SF at ATL (2026_07_SF_ATL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ATL win chance | 45% | 42% | 42% | won |
| score ATL-SF | 23.3-24.7 | 23.6-26.4 | spread -2.5, total 49.5 | 29-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ATL | 36 [31-41] / **34** | 27 [22-31] / **26** | 341 [291-393] / **298.0** | 2.5 [1-3] / **0.0** | 1.2 [0-2] / **0.0** |
| SF | 38 [33-42] / **41** | 23 [19-27] / **23** | 356 [304-408] / **400.0** | 2.1 [1-3] / **2.0** | 1.1 [0-2] / **4.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ATL | Michael Penix Jr. | QB1 | 100% | 20.2 30.8 227 1.3 0.7 [183-274 yds] / **25 34 213 3 0** | 3.9 16 0.12 [5-23 yds] / **5 -1 0** |  |
| ATL | Bijan Robinson | RB1 | 96% |  | 22.9 98 0.87 [66-125 yds] / **20 63 0** | 4.9 3.6 28 0.17 [12-40 yds] / **5 5 59 0** |
| ATL | Drake London | WR1 | 96% |  | 0.9 4 0.06 [0-0 yds] / **0 0 0** | 9.6 6.0 80 0.47 [47-105 yds] / **10 7 66 1** |
| ATL | Jahan Dotson | WR2 | 95% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.3 3.3 43 0.23 [18-62 yds] / **3 1 6 0** |
| ATL | Zachariah Branch | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **1 8 0** | 2.4 1.5 18 0.11 [0-28 yds] / **2 1 9 0** |
| ATL | Chris Blair | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.04 [0-9 yds] / **1 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 5.6 3.9 41 0.25 [20-57 yds] / **5 5 22 1** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 3 0** | 1.7 1.2 11 0.08 [0-17 yds] / **1 1 9 0** |
| SF | Brock Purdy | QB1 | 100% | 23.2 33.1 249 1.7 0.6 [200-298 yds] / **27 40 288 1 2** | 4.7 20 0.20 [7-28 yds] / **2 5 0** |  |
| SF | Christian McCaffrey | RB1 | 96% |  | 12.2 56 0.41 [30-74 yds] / **7 39 1** | 7.3 5.6 45 0.30 [21-63 yds] / **7 6 61 0** |
| SF | Kaelon Black | RB2 | 95% |  | 5.9 27 0.19 [9-38 yds] / **12 63 1** | 1.2 0.9 7 0.05 [0-10 yds] / **3 1 -4 0** |
| SF | Jordan James | RB3 | 100% |  | 1.8 8 0.06 [0-10 yds] / **1 6 0** | 0.2 0.2 1 0.01 [0-0 yds] / **1 1 11 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 9 0.06 [0-11 yds] / **3 3 11 1** |
| SF | Jordan Watkins | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.4 34 0.24 [10-51 yds] / **6 3 56 0** |
| SF | Brandin Cooks | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 31 0.19 [7-44 yds] / **3 1 13 0** |
| SF | Christian Kirk | WR3 | 84% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.7 33 0.21 [10-48 yds] / **0 0 0 0** |
| SF | Jacob Cowing | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 10 0** | 1.5 0.9 12 0.09 [0-17 yds] / **5 3 38 0** |
| SF | Brandon Aiyuk (expected, did not play) | WR5 | 100% |  | 0.0 0 0.01 [0-0 yds] / **did not play** | 1.2 0.8 11 0.08 [0-13 yds] / **did not play** |
| SF | George Kittle | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 6.3 65 0.46 [36-88 yds] / **10 8 88 0** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-21 yds] / **1 1 14 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.04 [0-6 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Khalil Herbert (ATL RB: 0 att, 2 car, 1 tgt, 28 yds)

### Week 7: TB at CAR (2026_07_TB_CAR)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CAR win chance | 57% | 53% | 60% | lost |
| score CAR-TB | 25.5-22.7 | 22.2-20.7 | spread +3.0, total 44.5 | 13-43 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CAR | 40 [34-45] / **38** | 24 [19-28] / **18** | 361 [313-409] / **266.0** | 2.6 [1-4] / **5.0** | 1.2 [0-2] / **3.0** |
| TB | 38 [32-42] / **11** | 27 [22-32] / **47** | 336 [282-389] / **325.0** | 2.6 [1-4] / **0.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CAR | Bryce Young | QB1 | 100% | 22.6 34.2 261 1.7 0.8 [216-307 yds] / **14 27 163 1 2** | 4.0 15 0.14 [4-23 yds] / **1 9 0** |  |
| CAR | Chuba Hubbard | RB1 | 97% |  | 17.7 75 0.68 [47-98 yds] / **7 33 0** | 3.6 2.7 21 0.13 [5-32 yds] / **5 4 27 0** |
| CAR | Trevor Etienne | RB2 | 95% |  | 1.7 7 0.05 [0-8 yds] / **6 8 0** | 0.3 0.2 2 0.01 [0-0 yds] / **2 2 17 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 0.9 4 0.03 [0-1 yds] / **3 23 1** | 0.3 0.2 2 0.02 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.9 5.6 75 0.52 [43-99 yds] / **6 4 40 0** |
| CAR | Jalen Coker | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.5 4.7 64 0.39 [32-87 yds] / **4 1 9 0** |
| CAR | Brycen Tremayne | WR3 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.9 2.5 31 0.19 [8-46 yds] / **1 0 0 0** |
| CAR | John Metchie III | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 2.2 1.4 17 0.11 [0-27 yds] / **4 2 20 0** |
| CAR | David Moore | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-5 yds] / **1 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.8 28 0.23 [10-42 yds] / **2 1 8 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.1 21 0.15 [2-31 yds] / **2 1 50 1** |
| TB | Baker Mayfield | QB1 | 100% | 20.7 31.8 225 1.4 0.7 [181-266 yds] / **7 11 64 1 0** | 4.4 21 0.15 [8-30 yds] / **1 1 0** |  |
| TB | Bucky Irving | RB1 | 96% |  | 16.4 69 0.53 [41-91 yds] / **24 106 2** | 3.8 2.8 21 0.14 [6-32 yds] / **2 1 4 0** |
| TB | Kenny Gainwell | RB2 | 96% |  | 4.1 17 0.13 [2-24 yds] / **14 88 0** | 3.1 2.3 18 0.11 [4-26 yds] / **0 0 0 0** |
| TB | Sean Tucker | RB3 | 100% |  | 2.7 11 0.08 [0-15 yds] / **7 52 1** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| TB | Chris Godwin Jr. | WR1 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 6.8 4.2 54 0.35 [27-77 yds] / **5 4 27 0** |
| TB | Ted Hurst III | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.0 40 0.21 [15-58 yds] / **1 0 0 0** |
| TB | David Sills | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.2 27 0.16 [6-39 yds] / **0 0 0 0** |
| TB | Tez Johnson | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 14 0** | 1.6 1.0 12 0.06 [0-18 yds] / **2 2 33 1** |
| TB | Kameron Johnson | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-8 yds] / **0 0 0 0** |
| TB | Cade Otton | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 4.2 42 0.28 [21-59 yds] / **1 0 0 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Kenny Pickett (CAR QB: 4 att, 1 car, 0 tgt, 62 yds)

### Week 7: DEN at ARI (2026_07_DEN_ARI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ARI win chance | 48% | 40% | 33% | lost |
| score ARI-DEN | 22.1-22.9 | 21.1-24.5 | spread -4.5, total 44.5 | 16-30 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ARI | 37 [32-42] / **53** | 26 [21-31] / **24** | 332 [283-383] / **353.0** | 2.8 [2-4] / **3.0** | 1.3 [0-2] / **0.0** |
| DEN | 36 [31-41] / **32** | 26 [21-30] / **24** | 334 [282-380] / **379.0** | 2.4 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ARI | Jacoby Brissett | QB1 | 100% | 20.7 32.0 230 1.3 0.8 [188-273 yds] / **27 48 272 1 0** | 4.8 19 0.20 [6-27 yds] / **7 16 0** |  |
| ARI | Tyler Allgeier | RB1 | 97% |  | 12.5 51 0.41 [27-67 yds] / **8 19 0** | 2.1 1.6 12 0.07 [0-19 yds] / **3 3 30 0** |
| ARI | Bam Knight | RB2 | 96% |  | 9.2 38 0.27 [16-52 yds] / **7 48 0** | 1.3 1.0 7 0.05 [0-11 yds] / **5 3 15 0** |
| ARI | Michael Wilson | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **2 11 0** | 8.1 5.0 67 0.40 [37-89 yds] / **8 4 55 0** |
| ARI | Kendrick Bourne | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.0 40 0.21 [16-58 yds] / **6 3 9 0** |
| ARI | Jalen Brooks | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 1.9 22 0.10 [4-33 yds] / **6 1 35 0** |
| ARI | Reggie Virgil | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.04 [0-12 yds] / **0 0 0 0** |
| ARI | Trey McBride | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 6.0 60 0.36 [35-79 yds] / **13 10 111 1** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 11 0.08 [0-17 yds] / **3 3 17 0** |
| ARI | Teagan Quitoriano | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.07 [0-13 yds] / **0 0 0 0** |
| DEN | Bo Nix | QB1 | 100% | 20.9 31.7 229 1.3 0.7 [184-275 yds] / **15 29 222 1 0** | 4.5 18 0.21 [7-26 yds] / **7 73 1** |  |
| DEN | J.K. Dobbins | RB1 | 95% |  | 11.9 51 0.42 [27-69 yds] / **6 23 1** | 2.2 1.7 13 0.08 [0-19 yds] / **0 0 0 0** |
| DEN | RJ Harvey | RB2 | 96% |  | 5.1 22 0.17 [5-30 yds] / **3 6 0** | 4.1 3.1 23 0.14 [7-34 yds] / **2 2 54 1** |
| DEN | Jonah Coleman | RB3 | 100% |  | 4.5 19 0.16 [2-27 yds] / **9 54 0** | 1.4 1.0 8 0.04 [0-12 yds] / **2 2 15 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| DEN | Courtland Sutton | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.7 3.6 49 0.30 [21-69 yds] / **5 3 45 0** |
| DEN | Jaylen Waddle | WR2 | 97% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.3 4.0 53 0.29 [26-71 yds] / **7 4 48 0** |
| DEN | Troy Franklin | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.8 1.7 22 0.10 [1-33 yds] / **2 0 0 0** |
| DEN | Marvin Mims Jr. | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 3 0** | 1.7 1.0 13 0.05 [0-19 yds] / **2 2 53 0** |
| DEN | Lil'Jordan Humphrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 11 0.06 [0-16 yds] / **1 1 5 0** |
| DEN | Evan Engram | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.6 26 0.17 [9-40 yds] / **3 1 2 0** |
| DEN | Adam Trautman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.07 [0-18 yds] / **1 0 0 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 10 0.06 [0-16 yds] / **0 0 0 0** |

### Week 7: GB at DET (2026_07_GB_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 60% | 52% | 63% | won |
| score DET-GB | 29.6-26.1 | 28.9-27.6 | spread +3.5, total 55.5 | 20-17 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 40 [35-44] / **33** | 24 [19-29] / **32** | 400 [350-451] / **416.0** | 2.3 [1-3] / **1.0** | 1.2 [0-2] / **2.0** |
| GB | 42 [37-47] / **46** | 21 [16-26] / **19** | 372 [309-432] / **324.0** | 2.7 [1-4] / **1.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 24.5 35.5 289 2.2 0.7 [242-343 yds] / **22 32 303 2 0** | 2.7 7 0.11 [0-11 yds] / **2 -1 0** |  |
| DET | Jahmyr Gibbs | RB1 | 96% |  | 18.2 83 0.76 [53-105 yds] / **29 116 0** | 5.8 4.5 37 0.28 [14-53 yds] / **6 5 27 0** |
| DET | Sione Vaki | RB2 | 97% |  | 3.8 17 0.18 [1-24 yds] / **1 5 0** | 1.3 1.1 9 0.09 [0-11 yds] / **0 0 0 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 1.1 5 0.05 [0-2 yds] / **0 0 0** | 0.2 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.3 4.1 59 0.45 [28-85 yds] / **9 5 91 2** |
| DET | Amon-Ra St. Brown | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **1 -1 0** | 9.5 6.2 88 0.67 [51-117 yds] / **11 9 153 0** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.5 32 0.22 [8-47 yds] / **2 1 10 0** |
| DET | DeAndre Carter | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| DET | Tay Martin | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 7 0.05 [0-6 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 5.2 55 0.45 [29-77 yds] / **2 1 18 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 13 0.10 [0-19 yds] / **0 0 0 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.05 [0-8 yds] / **1 1 4 0** |
| GB | Jordan Love | QB1 | 100% | 25.1 37.2 282 1.9 0.8 [229-337 yds] / **27 45 274 2 1** | 2.9 11 0.11 [1-16 yds] / **0 0 0** |  |
| GB | Josh Jacobs | RB1 | 95% |  | 9.0 40 0.38 [19-53 yds] / **11 36 0** | 3.3 2.5 20 0.14 [3-29 yds] / **7 5 55 1** |
| GB | Pierre Strong | RB2 | 96% |  | 5.5 24 0.23 [6-36 yds] / **0 0 0** | 3.8 2.9 22 0.17 [5-33 yds] / **0 0 0 0** |
| GB | MarShawn Lloyd | RB3 | 100% |  | 4.0 17 0.14 [2-25 yds] / **6 20 0** | 1.6 1.2 9 0.06 [0-13 yds] / **2 2 15 0** |
| GB | Christian Watson | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.3 4.7 65 0.40 [34-92 yds] / **8 5 57 0** |
| GB | Matthew Golden | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 8.2 5.2 71 0.47 [38-99 yds] / **12 6 39 0** |
| GB | Savion Williams | WR3 | 97% |  | 0.6 3 0.04 [0-4 yds] / **2 4 0** | 3.0 1.9 23 0.16 [2-36 yds] / **3 3 47 0** |
| GB | Bo Melton | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 10 0.06 [0-14 yds] / **2 1 4 0** |
| GB | J. Michael Sturdivant | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.06 [0-11 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 98% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.1 4.4 46 0.32 [22-64 yds] / **6 4 48 1** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.08 [0-15 yds] / **1 0 0 0** |

### Week 7: LA at LV (2026_07_LA_LV)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LV win chance | 40% | 39% | 38% | lost |
| score LV-LA | 22.2-25.7 | 22.1-26.1 | spread -3.5, total 49.5 | 21-35 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LV | 40 [35-46] / **49** | 22 [18-27] / **17** | 333 [280-387] / **350.0** | 3.1 [2-4] / **2.0** | 1.3 [0-2] / **0.0** |
| LA | 39 [34-44] / **30** | 23 [18-28] / **35** | 362 [308-416] / **389.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LV | Kirk Cousins | QB1 | 100% | 23.8 35.5 249 1.4 0.8 [204-298 yds] / **26 44 295 2 0** | 2.3 5 0.06 [0-9 yds] / **3 6 0** |  |
| LV | Ashton Jeanty | RB1 | 95% |  | 15.9 66 0.52 [39-87 yds] / **8 15 0** | 5.2 3.9 29 0.17 [11-41 yds] / **8 8 61 1** |
| LV | Mike Washington Jr. | RB2 | 34% |  | 5.0 19 0.16 [5-29 yds] / **6 27 0** | 1.1 0.8 6 0.03 [0-9 yds] / **1 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 2.4 10 0.09 [0-12 yds] / **0 0 0** | 0.9 0.7 5 0.03 [0-7 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.7 3 0.02 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **1 1 13 0** |
| LV | Tre Tucker | WR1 | 95% |  | 0.6 3 0.03 [0-2 yds] / **0 0 0** | 6.5 4.1 54 0.34 [27-73 yds] / **12 5 103 1** |
| LV | Jalen Nailor | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 4.6 2.9 37 0.20 [13-52 yds] / **5 2 14 0** |
| LV | Cody White | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 23 0.13 [4-36 yds] / **3 1 4 0** |
| LV | Dareke Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-5 yds] / **0 0 0 0** |
| LV | Malik Benson | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.05 [0-14 yds] / **1 0 0 0** |
| LV | Brock Bowers | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.0 6.3 63 0.38 [35-88 yds] / **8 6 73 0** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 27 0.16 [9-39 yds] / **3 3 32 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.05 [0-12 yds] / **1 1 8 0** |
| LA | Matthew Stafford | QB1 | 100% | 24.2 35.2 266 1.8 0.7 [217-314 yds] / **23 29 195 3 1** | 2.8 7 0.10 [0-10 yds] / **3 -3 0** |  |
| LA | Kyren Williams | RB1 | 95% |  | 13.4 59 0.51 [34-79 yds] / **16 99 1** | 6.8 5.2 42 0.29 [17-59 yds] / **2 2 22 0** |
| LA | Blake Corum | RB2 | 96% |  | 7.2 32 0.25 [11-45 yds] / **17 93 1** | 2.5 1.9 15 0.09 [0-23 yds] / **1 1 8 0** |
| LA | Dean Connors (expected, did not play) | RB3 | 100% |  | 0.9 4 0.03 [0-1 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| LA | Puka Nacua | WR1 | 52% |  | 0.6 3 0.02 [0-4 yds] / **2 10 0** | 10.9 7.0 98 0.69 [60-130 yds] / **10 8 68 1** |
| LA | Konata Mumpfield | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.9 40 0.27 [14-57 yds] / **2 1 15 0** |
| LA | Tutu Atwell | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.5 19 0.12 [0-29 yds] / **0 0 0 0** |
| LA | Jordan Whittington | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 10 0.06 [0-13 yds] / **0 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.8 4.8 51 0.36 [26-70 yds] / **3 2 14 0** |
| LA | Colby Parkinson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.2 22 0.16 [3-33 yds] / **6 5 48 0** |
| LA | Davis Allen | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 12 0.10 [0-17 yds] / **5 4 20 2** |

Played but not expected by the model (3+ attempts / carries / targets): Mike Washington Jr. (LV RB: 0 att, 6 car, 1 tgt, 27 yds)

### Week 7: KC at SEA (2026_07_KC_SEA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SEA win chance | 48% | 59% | 59% | won |
| score SEA-KC | 22.2-22.8 | 23.1-20.2 | spread +3.0, total 43.5 | 20-3 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SEA | 37 [32-41] / **30** | 24 [19-28] / **41** | 331 [277-382] / **410.0** | 2.7 [1-4] / **0.0** | 1.2 [0-2] / **1.0** |
| KC | 38 [33-43] / **36** | 25 [20-30] / **16** | 338 [286-387] / **213.0** | 2.4 [1-3] / **1.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SEA | Sam Darnold | QB1 | 100% | 21.4 32.5 239 1.4 0.7 [190-282 yds] / **20 28 257 1 1** | 3.0 9 0.09 [0-14 yds] / **2 17 0** |  |
| SEA | Emanuel Wilson | RB1 | 97% |  | 13.8 57 0.48 [32-76 yds] / **24 100 1** | 1.9 1.4 11 0.06 [0-16 yds] / **1 1 15 0** |
| SEA | George Holani | RB2 | 97% |  | 5.4 22 0.16 [5-32 yds] / **5 11 0** | 2.3 1.7 13 0.09 [0-18 yds] / **2 1 12 0** |
| SEA | Velus Jones Jr. | RB3 | 100% |  | 2.1 9 0.08 [0-12 yds] / **5 8 0** | 0.4 0.3 2 0.02 [0-0 yds] / **0 0 0 0** |
| SEA | Brady Russell | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **2 13 0** | 10.2 6.4 84 0.49 [50-112 yds] / **12 9 150 1** |
| SEA | Cooper Kupp | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.4 44 0.25 [19-60 yds] / **2 2 20 0** |
| SEA | Rashid Shaheed | WR3 | 97% |  | 0.6 3 0.04 [0-4 yds] / **0 0 0** | 4.6 2.9 34 0.17 [11-50 yds] / **3 2 1 0** |
| SEA | Tory Horton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 12 0.07 [0-19 yds] / **1 0 0 0** |
| SEA | AJ Barner | TE1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **3 4 0** | 5.1 3.6 36 0.23 [16-51 yds] / **5 4 42 0** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.05 [0-11 yds] / **1 1 17 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-6 yds] / **0 0 0 0** |
| KC | Patrick Mahomes | QB1 | 100% | 21.1 32.0 231 1.4 0.7 [189-277 yds] / **19 33 165 0 1** | 4.5 20 0.16 [7-29 yds] / **2 14 0** |  |
| KC | Kenneth Walker III | RB1 | 96% |  | 17.3 72 0.61 [45-95 yds] / **14 36 0** | 4.5 3.3 26 0.16 [10-37 yds] / **5 4 21 0** |
| KC | Emmett Johnson | RB2 | 95% |  | 4.2 18 0.16 [2-26 yds] / **0 0 0** | 1.9 1.5 11 0.05 [0-16 yds] / **3 2 17 0** |
| KC | Xavier Worthy | WR1 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 7.1 4.4 61 0.34 [31-84 yds] / **6 3 11 0** |
| KC | Jalen Royals | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.4 32 0.16 [9-47 yds] / **2 0 0 0** |
| KC | Andrew Armstrong | WR3 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.8 2.4 28 0.18 [7-43 yds] / **2 1 3 0** |
| KC | Cyrus Allen | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.04 [0-7 yds] / **2 1 18 0** |
| KC | Travis Kelce | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.4 4.5 46 0.30 [23-65 yds] / **8 4 44 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.5 1.7 17 0.11 [0-25 yds] / **3 3 44 0** |

### Week 7: DAL at PHI (2026_07_DAL_PHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PHI win chance | 49% | 37% | 34% | lost |
| score PHI-DAL | 24.3-24.7 | 20.0-24.2 | spread -4.5, total 43.5 | 21-38 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PHI | 41 [35-46] / **38** | 25 [20-30] / **25** | 350 [297-403] / **321.0** | 2.9 [1-4] / **2.0** | 1.3 [0-2] / **1.0** |
| DAL | 40 [34-45] / **28** | 23 [18-28] / **38** | 357 [299-412] / **416.0** | 2.6 [1-4] / **0.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PHI | Tanner McKee | QB1 | 100% | 23.4 35.2 249 1.6 0.7 [204-297 yds] / **23 35 211 1 1** | 3.6 12 0.14 [2-18 yds] / **1 1 0** |  |
| PHI | Dameon Pierce | RB1 | 96% |  | 15.5 65 0.58 [36-87 yds] / **14 47 1** | 5.3 3.9 30 0.19 [12-44 yds] / **1 1 1 0** |
| PHI | Saquon Barkley | RB2 | 72% |  | 8.5 35 0.28 [13-51 yds] / **7 62 1** | 2.9 2.2 17 0.10 [3-25 yds] / **2 2 9 0** |
| PHI | Makai Lemon | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.5 4.8 64 0.40 [33-88 yds] / **8 7 67 1** |
| PHI | Darius Cooper | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.2 43 0.24 [18-60 yds] / **3 1 17 0** |
| PHI | Marquise Brown | WR3 | 96% |  | 0.8 4 0.04 [0-4 yds] / **0 0 0** | 2.8 1.7 19 0.12 [0-29 yds] / **5 2 30 0** |
| PHI | Elijah Moore | WR4 | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.04 [0-9 yds] / **2 2 16 0** |
| PHI | Britain Covey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-4 yds] / **0 0 0 0** |
| PHI | Dallas Goedert | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.8 5.5 55 0.36 [31-75 yds] / **7 5 48 0** |
| PHI | Johnny Mundt | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 12 0.09 [0-18 yds] / **0 0 0 0** |
| DAL | Dak Prescott | QB1 | 100% | 22.2 34.3 258 1.6 0.8 [209-308 yds] / **15 27 212 3 0** | 3.8 15 0.13 [4-22 yds] / **2 8 0** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 16.5 71 0.65 [41-93 yds] / **25 155 1** | 3.4 2.5 20 0.14 [4-29 yds] / **0 0 0 0** |
| DAL | Tyler Goodson | RB2 | 96% |  | 3.4 15 0.11 [1-21 yds] / **10 38 0** | 1.2 0.9 6 0.04 [0-9 yds] / **0 0 0 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **1 3 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| DAL | George Pickens | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.8 65 0.43 [34-91 yds] / **6 4 57 1** |
| DAL | CeeDee Lamb | WR2 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 9.0 5.6 74 0.44 [42-99 yds] / **12 5 74 2** |
| DAL | Ryan Flournoy | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.4 41 0.23 [16-57 yds] / **4 4 70 0** |
| DAL | Jonathan Mingo | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.06 [0-12 yds] / **1 0 0 0** |
| DAL | Camden Brown (expected, did not play) | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **did not play** | 1.2 0.7 9 0.06 [0-12 yds] / **did not play** |
| DAL | Jake Ferguson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.9 31 0.22 [11-45 yds] / **1 0 0 0** |
| DAL | Brevyn Spann-Ford | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.08 [0-17 yds] / **2 2 11 0** |
| DAL | Luke Schoonmaker | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 6 0.03 [0-7 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Elijah Mitchell (PHI RB: 0 att, 3 car, 4 tgt, 34 yds)

### Week 8: CAR at GB (2026_08_CAR_GB)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| GB win chance | 62% | 58% | 63% | won |
| score GB-CAR | 27.0-22.6 | 25.5-23.0 | spread +3.5, total 47.5 | 27-19 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| GB | 41 [35-45] / **41** | 23 [18-28] / **26** | 377 [323-427] / **354.0** | 2.5 [1-4] / **0.0** | 1.2 [0-2] / **2.0** |
| CAR | 40 [35-45] / **46** | 24 [19-29] / **23** | 342 [290-391] / **258.0** | 2.9 [2-4] / **6.0** | 1.4 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| GB | Jordan Love | QB1 | 100% | 24.9 36.3 280 2.0 0.7 [232-329 yds] / **30 41 288 3 1** | 3.3 10 0.11 [0-15 yds] / **0 0 0** |  |
| GB | Josh Jacobs | RB1 | 97% |  | 9.8 43 0.39 [20-61 yds] / **21 39 1** | 4.2 3.3 26 0.17 [8-38 yds] / **6 6 13 1** |
| GB | MarShawn Lloyd | RB2 | 96% |  | 6.2 27 0.23 [9-38 yds] / **3 7 0** | 2.5 2.0 15 0.13 [0-22 yds] / **1 1 9 0** |
| GB | Pierre Strong | RB3 | 100% |  | 3.9 18 0.15 [1-25 yds] / **1 2 0** | 2.3 1.7 14 0.10 [0-20 yds] / **0 0 0 0** |
| GB | Matthew Golden | WR1 | 77% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 8.6 5.5 77 0.57 [42-104 yds] / **13 7 79 1** |
| GB | Christian Watson | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.7 4.9 68 0.46 [38-92 yds] / **10 8 113 0** |
| GB | Savion Williams | WR3 | 97% |  | 0.9 5 0.06 [0-7 yds] / **1 18 0** | 3.5 2.2 28 0.17 [6-43 yds] / **2 1 5 0** |
| GB | Bo Melton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.06 [0-12 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.4 4.6 48 0.36 [24-66 yds] / **6 6 53 1** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.09 [0-15 yds] / **0 0 0 0** |
| GB | Josh Whyle | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.7 6 0.04 [0-8 yds] / **0 0 0 0** |
| CAR | Bryce Young | QB1 | 100% | 21.8 34.3 244 1.5 0.9 [196-293 yds] / **23 41 209 1 1** | 3.7 16 0.12 [5-23 yds] / **0 0 0** |  |
| CAR | Chuba Hubbard | RB1 | 96% |  | 15.4 64 0.53 [38-85 yds] / **22 81 1** | 3.8 2.7 21 0.14 [5-31 yds] / **8 7 38 0** |
| CAR | Trevor Etienne | RB2 | 95% |  | 3.5 15 0.12 [1-22 yds] / **1 1 0** | 1.3 1.0 7 0.04 [0-10 yds] / **0 0 0 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 2.2 9 0.08 [0-12 yds] / **0 0 0** | 0.3 0.2 2 0.02 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.5 5.2 68 0.40 [37-92 yds] / **11 6 58 0** |
| CAR | Jalen Coker | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.2 56 0.32 [28-78 yds] / **5 2 36 1** |
| CAR | Brycen Tremayne | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 25 0.14 [3-38 yds] / **1 1 11 0** |
| CAR | John Metchie III | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.4 16 0.09 [0-25 yds] / **3 3 14 0** |
| CAR | David Moore | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-8 yds] / **0 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.7 27 0.19 [8-41 yds] / **3 1 19 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.8 1.9 19 0.14 [2-28 yds] / **2 1 11 0** |

### Week 8: ARI at DAL (2026_08_ARI_DAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DAL win chance | 64% | 70% | 74% | lost |
| score DAL-ARI | 29.2-24.5 | 31.3-23.8 | spread +7.0, total 54.5 | 30-33 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DAL | 39 [33-43] / **37** | 25 [20-29] / **38** | 395 [337-453] / **262.0** | 2.2 [1-3] / **4.0** | 1.1 [0-2] / **0.0** |
| ARI | 40 [35-45] / **50** | 25 [20-29] / **27** | 361 [306-411] / **467.0** | 2.7 [1-4] / **5.0** | 1.2 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DAL | Dak Prescott | QB1 | 100% | 23.2 34.0 284 2.2 0.7 [235-338 yds] / **19 29 195 1 0** | 3.7 12 0.12 [2-19 yds] / **7 20 1** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 16.6 75 0.71 [46-99 yds] / **24 56 0** | 3.3 2.5 21 0.17 [4-31 yds] / **2 1 1 0** |
| DAL | Tyler Goodson | RB2 | 96% |  | 5.0 23 0.21 [5-31 yds] / **7 14 0** | 1.3 1.0 8 0.06 [0-11 yds] / **2 2 19 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.03 [0-1 yds] / **0 0 0 0** |
| DAL | CeeDee Lamb | WR1 | 96% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 10.6 6.9 98 0.75 [58-131 yds] / **11 7 58 0** |
| DAL | George Pickens | WR2 | 75% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 7.6 5.0 70 0.55 [37-94 yds] / **4 2 48 0** |
| DAL | Ryan Flournoy | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **1 3 0** | 6.3 4.1 54 0.36 [23-78 yds] / **4 3 38 1** |
| DAL | Jonathan Mingo | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 10 0.06 [0-13 yds] / **0 0 0 0** |
| DAL | Camden Brown | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 6 0.04 [0-3 yds] / **0 0 0 0** |
| DAL | Jake Ferguson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 3.1 33 0.26 [11-48 yds] / **0 0 0 0** |
| DAL | Brevyn Spann-Ford | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 15 0.15 [0-24 yds] / **5 4 31 0** |
| ARI | Jacoby Brissett | QB1 | 100% | 23.4 34.8 257 1.6 0.8 [211-303 yds] / **10 23 119 0 1** | 4.1 16 0.23 [5-25 yds] / **3 7 0** |  |
| ARI | Jeremiyah Love | RB1 | 96% |  | 10.9 47 0.34 [24-66 yds] / **9 23 0** | 2.6 2.0 16 0.08 [0-22 yds] / **0 0 0 0** |
| ARI | Tyler Allgeier | RB2 | 96% |  | 6.7 29 0.23 [10-43 yds] / **11 147 1** | 2.4 1.8 14 0.09 [0-21 yds] / **5 5 44 1** |
| ARI | Bam Knight | RB3 | 100% |  | 3.9 17 0.13 [0-24 yds] / **3 8 0** | 1.5 1.1 8 0.05 [0-12 yds] / **2 1 10 0** |
| ARI | Michael Wilson | WR1 | 97% |  | 0.3 2 0.01 [0-0 yds] / **1 17 0** | 8.2 5.2 70 0.45 [39-98 yds] / **15 8 111 1** |
| ARI | Kendrick Bourne | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.3 45 0.29 [19-62 yds] / **2 1 29 0** |
| ARI | Reggie Virgil | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.4 18 0.10 [0-26 yds] / **2 0 0 0** |
| ARI | Simi Fehoko | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.02 [0-0 yds] / **1 1 17 0** |
| ARI | Devin Duvernay | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **2 2 14 0** |
| ARI | Trey McBride | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.7 6.9 71 0.49 [41-95 yds] / **8 7 72 1** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 14 0.10 [0-23 yds] / **4 2 10 0** |
| ARI | Teagan Quitoriano | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-16 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Gardner Minshew (ARI QB: 23 att, 0 car, 0 tgt, 188 yds)

### Week 8: ATL at TB (2026_08_ATL_TB)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| TB win chance | 54% | 57% | 54% | won |
| score TB-ATL | 22.0-20.4 | 21.8-20.1 | spread +2.5, total 42.5 | 16-0 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| TB | 34 [29-38] / **5** | 28 [23-33] / **55** | 329 [280-379] / **323.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| ATL | 34 [29-39] / **25** | 25 [20-30] / **28** | 311 [262-358] / **224.0** | 2.5 [1-3] / **0.0** | 1.2 [0-2] / **4.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| TB | Baker Mayfield | QB1 | 100% | 19.0 28.7 210 1.2 0.7 [168-255 yds] / **0 3 0 0 0** | 4.2 18 0.16 [6-27 yds] / **4 14 0** |  |
| TB | Bucky Irving | RB1 | 96% |  | 17.7 75 0.58 [47-95 yds] / **27 170 1** | 3.6 2.7 21 0.13 [7-30 yds] / **0 0 0 0** |
| TB | Kenny Gainwell | RB2 | 73% |  | 5.3 23 0.15 [6-31 yds] / **25 140 0** | 2.5 1.9 15 0.09 [0-22 yds] / **1 0 0 0** |
| TB | Sean Tucker | RB3 | 100% |  | 2.8 12 0.08 [0-17 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| TB | Chris Godwin Jr. | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.5 4.2 55 0.33 [27-76 yds] / **1 0 0 0** |
| TB | Ted Hurst III | WR2 | 95% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.6 37 0.22 [13-54 yds] / **1 0 0 0** |
| TB | Tez Johnson | WR3 | 96% |  | 0.5 2 0.04 [0-0 yds] / **0 0 0** | 3.0 1.9 23 0.13 [4-34 yds] / **0 0 0 0** |
| TB | David Sills | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.06 [0-17 yds] / **0 0 0 0** |
| TB | Kameron Johnson | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.03 [0-9 yds] / **0 0 0 0** |
| TB | Cade Otton | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.9 39 0.25 [19-56 yds] / **0 0 0 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-15 yds] / **0 0 0 0** |
| ATL | Michael Penix Jr. | QB1 | 100% | 18.9 29.5 207 1.1 0.7 [163-252 yds] / **8 24 125 0 4** | 3.4 14 0.09 [3-21 yds] / **5 11 0** |  |
| ATL | Bijan Robinson | RB1 | 95% |  | 18.1 76 0.57 [49-100 yds] / **19 76 0** | 4.4 3.2 24 0.13 [9-34 yds] / **1 0 0 0** |
| ATL | Khalil Herbert | RB2 | 96% |  | 4.3 18 0.14 [2-25 yds] / **4 12 0** | 1.0 0.7 6 0.03 [0-9 yds] / **1 1 3 0** |
| ATL | Drake London | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.0 4.9 64 0.35 [35-86 yds] / **6 1 8 0** |
| ATL | Jahan Dotson | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.5 34 0.19 [13-48 yds] / **5 2 95 0** |
| ATL | Olamide Zaccheaus | WR3 | 78% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.8 22 0.10 [3-34 yds] / **2 1 4 0** |
| ATL | Zachariah Branch | WR4 | 100% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-12 yds] / **0 0 0 0** |
| ATL | Chris Blair | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 9 0.03 [0-12 yds] / **0 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.4 35 0.22 [13-50 yds] / **5 2 6 0** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-15 yds] / **2 0 0 0** |

### Week 8: BAL at BUF (2026_08_BAL_BUF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BUF win chance | 61% | 56% | 59% | won |
| score BUF-BAL | 29.5-25.9 | 28.4-26.1 | spread +3.0, total 54.5 | 36-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BUF | 37 [32-42] / **37** | 26 [21-30] / **39** | 397 [342-452] / **428.0** | 1.8 [1-3] / **1.0** | 1.0 [0-2] / **2.0** |
| BAL | 38 [33-43] / **31** | 25 [20-29] / **18** | 370 [315-426] / **145.0** | 2.2 [1-3] / **4.0** | 1.2 [0-2] / **3.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BUF | Josh Allen | QB1 | 100% | 22.5 32.0 273 2.1 0.6 [223-325 yds] / **21 34 289 2 1** | 6.7 30 0.49 [14-41 yds] / **7 30 1** |  |
| BUF | James Cook | RB1 | 96% |  | 16.2 75 0.62 [46-98 yds] / **21 80 1** | 3.2 2.6 22 0.17 [4-33 yds] / **3 2 21 0** |
| BUF | Ty Johnson | RB2 | 96% |  | 1.8 8 0.05 [0-10 yds] / **4 4 0** | 2.8 2.2 20 0.17 [2-28 yds] / **3 3 19 0** |
| BUF | Ray Davis | RB3 | 100% |  | 1.7 8 0.07 [0-10 yds] / **6 30 0** | 0.7 0.6 5 0.05 [0-5 yds] / **0 0 0 0** |
| BUF | Keon Coleman | WR1 | 98% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 6.0 3.9 59 0.44 [27-83 yds] / **3 1 4 0** |
| BUF | Khalil Shakir | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.1 60 0.44 [29-84 yds] / **6 5 64 0** |
| BUF | DJ Moore | WR3 | 76% |  | 0.5 3 0.04 [0-2 yds] / **1 4 0** | 4.8 3.2 43 0.31 [14-64 yds] / **7 4 82 1** |
| BUF | Josh Palmer | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 15 0.09 [0-24 yds] / **1 0 0 0** |
| BUF | Greg Dortch | WR5 | 100% |  | 0.5 3 0.04 [0-2 yds] / **0 0 0** | 1.1 0.7 9 0.06 [0-12 yds] / **0 0 0 0** |
| BUF | Dalton Kincaid | TE1 | 70% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 4.1 46 0.34 [20-64 yds] / **6 4 86 1** |
| BUF | Dawson Knox | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.2 1.6 16 0.13 [0-25 yds] / **2 1 6 0** |
| BAL | Tyler Huntley | QB1 | 100% | 22.0 32.5 256 1.9 0.7 [206-309 yds] / **2 4 0 0 0** | 4.6 21 0.22 [9-30 yds] / **0 0 0** |  |
| BAL | Derrick Henry | RB1 | 96% |  | 16.6 74 0.59 [45-96 yds] / **11 53 1** | 2.2 1.7 13 0.09 [0-19 yds] / **2 2 7 0** |
| BAL | Justice Hill | RB2 | 97% |  | 3.3 15 0.12 [0-21 yds] / **3 15 0** | 2.8 2.2 19 0.14 [3-27 yds] / **8 4 20 0** |
| BAL | Rasheen Ali | RB3 | 100% |  | 1.4 6 0.05 [0-6 yds] / **2 5 0** | 0.4 0.3 3 0.03 [0-0 yds] / **0 0 0 0** |
| BAL | Zay Flowers | WR1 | 97% |  | 0.5 2 0.03 [0-1 yds] / **0 0 0** | 8.6 5.5 77 0.55 [41-108 yds] / **5 0 0 0** |
| BAL | Rashod Bateman | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.7 38 0.28 [13-56 yds] / **3 1 22 0** |
| BAL | Ja'Kobi Lane | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.8 35 0.24 [11-52 yds] / **1 1 13 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 11 0.07 [0-16 yds] / **0 0 0 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-7 yds] / **0 0 0 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.5 38 0.28 [16-54 yds] / **4 3 14 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 12 0.10 [0-18 yds] / **1 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Joe Fagnano (BAL QB: 21 att, 3 car, 0 tgt, 94 yds)

### Week 8: CLE at PIT (2026_08_CLE_PIT)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PIT win chance | 59% | 62% | 64% | won |
| score PIT-CLE | 22.5-19.9 | 21.2-17.1 | spread +3.5, total 38.5 | 27-6 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PIT | 36 [31-41] / **25** | 25 [20-29] / **33** | 327 [278-378] / **361.0** | 2.6 [1-4] / **1.0** | 1.1 [0-2] / **1.0** |
| CLE | 37 [32-42] / **50** | 25 [20-30] / **14** | 305 [254-356] / **320.0** | 2.9 [2-4] / **8.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PIT | Aaron Rodgers | QB1 | 100% | 21.1 31.9 229 1.3 0.7 [186-272 yds] / **13 25 172 0 1** | 3.0 8 0.09 [0-13 yds] / **0 0 0** |  |
| PIT | Jaylen Warren | RB1 | 95% |  | 13.8 58 0.48 [32-77 yds] / **17 143 1** | 4.4 3.2 24 0.13 [9-34 yds] / **2 1 0 0** |
| PIT | Rico Dowdle | RB2 | 95% |  | 7.7 32 0.21 [12-46 yds] / **15 56 1** | 3.5 2.7 21 0.12 [6-31 yds] / **0 0 0 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.1 0.1 1 0.00 [0-0 yds] / **1 0 0 0** |
| PIT | DK Metcalf | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.7 4.9 65 0.38 [34-92 yds] / **6 1 4 0** |
| PIT | Germie Bernard | WR2 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.2 3.9 51 0.31 [26-71 yds] / **5 5 30 0** |
| PIT | Brandon Smith | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 1.8 22 0.10 [2-32 yds] / **0 0 0 0** |
| PIT | Brandon Johnson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **1 1 9 0** |
| PIT | Kaden Wetjen | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.5 25 0.17 [9-36 yds] / **5 3 94 0** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.3 1 0.01 [0-0 yds] / **1 1 1** | 3.1 2.1 20 0.13 [5-30 yds] / **2 2 35 0** |
| PIT | Robert Tonyan | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-4 yds] / **0 0 0 0** |
| CLE | Deshaun Watson | QB1 | 100% | 19.6 30.9 207 1.1 0.8 [165-248 yds] / **27 39 324 0 0** | 5.1 24 0.22 [10-34 yds] / **3 2 0** |  |
| CLE | Quinshon Judkins | RB1 | 96% |  | 12.4 49 0.38 [27-63 yds] / **11 25 0** | 3.0 2.2 16 0.09 [4-24 yds] / **2 2 24 0** |
| CLE | Dylan Sampson | RB2 | 96% |  | 4.4 18 0.13 [3-26 yds] / **1 7 0** | 2.2 1.6 12 0.06 [0-18 yds] / **8 6 62 0** |
| CLE | Jaleel McLaughlin | RB3 | 100% |  | 2.4 10 0.08 [0-13 yds] / **0 0 0** | 0.9 0.7 5 0.02 [0-7 yds] / **0 0 0 0** |
| CLE | Michael Burton | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 2 0.01 [0-0 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.1 3.7 47 0.25 [23-67 yds] / **11 6 37 0** |
| CLE | KC Concepcion | WR2 | 97% |  | 1.1 6 0.06 [0-8 yds] / **0 0 0** | 5.8 3.5 44 0.25 [18-63 yds] / **4 3 37 0** |
| CLE | Jerry Jeudy | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.5 28 0.15 [9-41 yds] / **1 0 0 0** |
| CLE | Isaiah Bond | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-13 yds] / **0 0 0 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.8 37 0.19 [17-52 yds] / **12 10 154 0** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.05 [0-11 yds] / **1 1 9 0** |

### Week 8: IND at JAX (2026_08_IND_JAX)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| JAX win chance | 69% | 81% | 80% | won |
| score JAX-IND | 26.1-19.5 | 28.6-17.3 | spread +10.0, total 45.5 | 42-7 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| JAX | 35 [30-40] / **22** | 24 [20-29] / **33** | 359 [310-412] / **366.0** | 2.0 [1-3] / **3.0** | 0.9 [0-1] / **1.0** |
| IND | 35 [30-40] / **37** | 27 [22-32] / **24** | 309 [261-353] / **245.0** | 2.7 [1-4] / **4.0** | 1.2 [0-2] / **3.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| JAX | Trevor Lawrence | QB1 | 100% | 21.5 31.1 251 1.8 0.6 [202-295 yds] / **10 14 210 3 0** | 4.7 18 0.21 [5-26 yds] / **3 10 0** |  |
| JAX | Bhayshul Tuten | RB1 | 94% |  | 12.9 59 0.48 [32-80 yds] / **16 104 1** | 2.9 2.2 18 0.13 [3-25 yds] / **2 2 55 1** |
| JAX | Chris Rodriguez Jr. | RB2 | 97% |  | 6.1 27 0.25 [8-39 yds] / **6 41 1** | 0.9 0.7 5 0.04 [0-7 yds] / **1 1 17 0** |
| JAX | Jakobi Meyers | WR1 | 50% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 5.7 3.8 53 0.43 [23-74 yds] / **3 2 24 0** |
| JAX | Parker Washington | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **1 10 0** | 7.7 5.0 71 0.50 [38-95 yds] / **2 1 16 0** |
| JAX | Josh Cameron | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.4 31 0.22 [8-47 yds] / **1 0 0 0** |
| JAX | Brian Thomas Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 16 0.10 [0-24 yds] / **2 1 12 1** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.2 1 0.02 [0-0 yds] / **1 5 0** | 1.6 1.1 14 0.09 [0-21 yds] / **1 0 0 0** |
| JAX | Brenton Strange | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.4 4.7 50 0.41 [24-69 yds] / **2 2 55 0** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.09 [0-18 yds] / **1 1 31 1** |
| IND | Daniel Jones | QB1 | 100% | 18.6 29.4 202 1.1 0.8 [164-243 yds] / **19 28 144 1 2** | 4.2 19 0.20 [7-27 yds] / **4 7 0** |  |
| IND | Jonathan Taylor | RB1 | 95% |  | 15.6 63 0.44 [39-83 yds] / **8 23 0** | 3.0 2.2 17 0.09 [4-26 yds] / **5 4 24 0** |
| IND | Seth McGowan | RB2 | 96% |  | 4.6 18 0.11 [3-26 yds] / **5 29 0** | 0.9 0.7 5 0.04 [0-9 yds] / **0 0 0 0** |
| IND | DJ Giddens | RB3 | 100% |  | 2.8 11 0.08 [0-16 yds] / **6 43 0** | 0.5 0.4 3 0.01 [0-1 yds] / **0 0 0 0** |
| IND | Josh Downs | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.4 3.3 44 0.24 [19-62 yds] / **5 4 23 1** |
| IND | Laquon Treadwell | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.2 29 0.15 [8-42 yds] / **2 1 18 0** |
| IND | Keenan Allen | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.1 37 0.19 [13-53 yds] / **7 7 67 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **1 3 0** | 1.1 0.6 7 0.04 [0-9 yds] / **0 0 0 0** |
| IND | Deion Burks | WR5 | 100% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-7 yds] / **1 1 2 0** |
| IND | Tyler Warren | TE1 | 99% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 5.4 3.7 37 0.18 [19-51 yds] / **10 4 18 0** |
| IND | Mo Alie-Cox | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.05 [0-14 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Ameer Abdullah (JAX RB: 0 att, 6 car, 0 tgt, 13 yds), Anthony Richardson (IND QB: 2 att, 2 car, 0 tgt, 12 yds), Quinn Ewers (JAX QB: 3 att, 0 car, 0 tgt, 8 yds)

### Week 8: LV at NYJ (2026_08_LV_NYJ)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYJ win chance | 55% | 53% | 53% | lost |
| score NYJ-LV | 23.4-21.6 | 23.4-22.4 | spread +1.5, total 46.5 | 33-38 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYJ | 37 [32-42] / **35** | 26 [22-31] / **27** | 341 [292-390] / **439.0** | 2.6 [1-4] / **2.0** | 1.1 [0-2] / **1.0** |
| LV | 39 [34-44] / **27** | 21 [17-25] / **31** | 326 [270-378] / **335.0** | 2.8 [2-4] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYJ | Geno Smith | QB1 | 100% | 21.4 32.1 231 1.4 0.7 [186-276 yds] / **20 32 290 2 1** | 3.9 14 0.13 [3-21 yds] / **1 4 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 17.1 73 0.57 [46-94 yds] / **21 147 1** | 3.6 2.7 21 0.14 [6-31 yds] / **2 2 6 0** |
| NYJ | Isaiah Davis | RB2 | 97% |  | 3.4 15 0.10 [0-20 yds] / **5 15 0** | 1.5 1.1 8 0.04 [0-13 yds] / **0 0 0 0** |
| NYJ | Kene Nwangwu (expected, did not play) | RB3 | 100% |  | 2.3 10 0.07 [0-13 yds] / **did not play** | 0.2 0.2 1 0.01 [0-0 yds] / **did not play** |
| NYJ | Garrett Wilson | WR1 | 96% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 7.0 4.4 60 0.37 [32-82 yds] / **12 6 83 0** |
| NYJ | Omar Cooper Jr. | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.0 39 0.23 [16-56 yds] / **0 0 0 0** |
| NYJ | Adonai Mitchell | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.1 37 0.18 [14-53 yds] / **9 7 142 1** |
| NYJ | Isaiah Williams | WR4 | 100% |  | 0.5 3 0.04 [0-2 yds] / **0 0 0** | 1.4 0.9 10 0.05 [0-14 yds] / **1 1 18 1** |
| NYJ | Malik McClain (expected, did not play) | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.4 0.3 3 0.01 [0-0 yds] / **did not play** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.4 34 0.22 [15-49 yds] / **5 3 19 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.2 1.5 14 0.09 [0-23 yds] / **2 1 22 0** |
| LV | Kirk Cousins | QB1 | 100% | 23.6 35.2 247 1.4 0.7 [199-293 yds] / **19 26 247 3 0** | 2.5 6 0.07 [0-10 yds] / **5 3 1** |  |
| LV | Ashton Jeanty | RB1 | 95% |  | 12.7 54 0.42 [30-71 yds] / **2 9 0** | 5.2 3.8 30 0.18 [12-42 yds] / **4 3 64 0** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 5.3 22 0.17 [5-30 yds] / **25 83 0** | 1.2 0.9 7 0.05 [0-10 yds] / **0 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.7 7 0.06 [0-9 yds] / **0 0 0** | 0.8 0.6 4 0.02 [0-5 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **1 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| LV | Tre Tucker | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.8 4.3 56 0.34 [28-78 yds] / **1 0 0 0** |
| LV | Jalen Nailor | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.7 36 0.20 [12-52 yds] / **4 4 38 1** |
| LV | Cody White (expected, did not play) | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 3.1 1.9 23 0.12 [4-37 yds] / **did not play** |
| LV | Jack Bech | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.05 [0-18 yds] / **0 0 0 0** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-7 yds] / **0 0 0 0** |
| LV | Brock Bowers | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.9 5.6 55 0.30 [29-74 yds] / **10 7 92 2** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.4 22 0.14 [6-33 yds] / **6 5 53 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.05 [0-10 yds] / **0 0 0 0** |

### Week 8: MIN at DET (2026_08_MIN_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 66% | 60% | 60% | won |
| score DET-MIN | 26.1-21.5 | 25.0-21.5 | spread +3.0, total 46.5 | 19-15 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 38 [32-42] / **29** | 24 [19-29] / **37** | 366 [314-413] / **386.0** | 2.4 [1-3] / **4.0** | 1.2 [0-2] / **1.0** |
| MIN | 39 [33-44] / **33** | 25 [20-29] / **17** | 328 [274-381] / **267.0** | 2.8 [1-4] / **3.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 22.9 33.6 263 1.8 0.7 [218-313 yds] / **18 25 176 1 1** | 2.8 6 0.10 [0-10 yds] / **3 0 0** |  |
| DET | Jahmyr Gibbs | RB1 | 97% |  | 18.8 82 0.75 [49-108 yds] / **23 153 1** | 5.7 4.3 33 0.24 [14-47 yds] / **4 2 15 0** |
| DET | Sione Vaki | RB2 | 96% |  | 3.3 14 0.14 [0-19 yds] / **11 65 0** | 0.9 0.7 5 0.04 [0-7 yds] / **1 1 5 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 0.9 4 0.04 [0-0 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.5 4.2 61 0.41 [31-84 yds] / **6 4 70 1** |
| DET | Amon-Ra St. Brown | WR2 | 97% |  | 0.3 2 0.02 [0-0 yds] / **1 10 0** | 9.3 6.0 83 0.55 [49-109 yds] / **8 7 46 0** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 28 0.19 [7-43 yds] / **0 0 0 0** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 6.1 4.4 46 0.35 [23-64 yds] / **5 3 33 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.10 [0-18 yds] / **0 0 0 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **1 1 7 0** |
| MIN | Kyler Murray | QB1 | 100% | 21.0 32.6 225 1.3 0.8 [180-271 yds] / **17 29 210 2 1** | 4.2 21 0.20 [8-30 yds] / **4 35 0** |  |
| MIN | Jordan Mason | RB1 | 96% |  | 9.6 40 0.32 [17-56 yds] / **8 20 0** | 2.1 1.5 12 0.07 [0-18 yds] / **0 0 0 0** |
| MIN | Aaron Jones | RB2 | 97% |  | 10.7 45 0.32 [23-62 yds] / **5 22 0** | 3.4 2.5 19 0.13 [5-28 yds] / **2 2 18 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.8 4 0.02 [0-0 yds] / **1 4 0** | 0.6 0.4 4 0.02 [0-2 yds] / **0 0 0 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| MIN | Jordan Addison | WR1 | 97% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 6.3 3.9 51 0.28 [26-71 yds] / **8 3 66 0** |
| MIN | Justin Jefferson | WR2 | 95% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.1 4.3 54 0.32 [25-74 yds] / **9 5 33 1** |
| MIN | Jauan Jennings | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 24 0.11 [5-35 yds] / **2 2 11 0** |
| MIN | Tai Felton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.6 8 0.04 [0-11 yds] / **0 0 0 0** |
| MIN | Myles Price | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-10 yds] / **0 0 0 0** |
| MIN | T.J. Hockenson | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.7 38 0.23 [18-52 yds] / **5 4 58 1** |
| MIN | Ben Yurosek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-15 yds] / **2 1 24 0** |
| MIN | Gavin Bartholomew | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 11 0.07 [0-17 yds] / **0 0 0 0** |

### Week 8: TEN at CIN (2026_08_TEN_CIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CIN win chance | 76% | 86% | 86% | won |
| score CIN-TEN | 28.4-19.0 | 30.4-16.9 | spread +13.5, total 45.5 | 43-36 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CIN | 38 [34-42] / **53** | 23 [19-27] / **19** | 383 [329-434] / **510.0** | 2.1 [1-3] / **3.0** | 1.0 [0-2] / **4.0** |
| TEN | 37 [32-42] / **46** | 26 [21-30] / **28** | 308 [256-359] / **440.0** | 3.1 [2-4] / **2.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CIN | Joe Burrow | QB1 | 100% | 23.6 34.1 282 2.1 0.6 [236-332 yds] / **38 48 462 5 3** | 3.8 12 0.12 [2-18 yds] / **3 10 1** |  |
| CIN | Chase Brown | RB1 | 96% |  | 13.3 59 0.55 [33-78 yds] / **12 55 0** | 5.5 4.2 35 0.26 [13-51 yds] / **9 8 46 0** |
| CIN | Samaje Perine | RB2 | 96% |  | 5.8 26 0.21 [7-37 yds] / **4 10 0** | 1.9 1.5 12 0.10 [0-17 yds] / **1 1 9 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.8 8 0.08 [0-9 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Tee Higgins | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 5.7 81 0.62 [46-110 yds] / **11 10 155 2** |
| CIN | Ja'Marr Chase | WR2 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 8.4 5.5 78 0.54 [45-106 yds] / **16 11 141 1** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.8 2.5 33 0.25 [7-49 yds] / **3 3 34 0** |
| CIN | Colbie Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 6 0.04 [0-0 yds] / **0 0 0 0** |
| CIN | Drew Sample | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.2 24 0.17 [7-35 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 2.0 20 0.14 [1-30 yds] / **6 4 76 1** |
| TEN | Cam Ward | QB1 | 100% | 19.5 31.3 210 1.1 0.8 [166-252 yds] / **26 40 304 2 0** | 3.4 15 0.12 [4-23 yds] / **7 41 0** |  |
| TEN | Tony Pollard | RB1 | 95% |  | 15.7 63 0.43 [38-83 yds] / **21 117 2** | 3.7 2.7 19 0.10 [6-28 yds] / **5 3 20 0** |
| TEN | Michael Carter | RB2 | 96% |  | 4.9 21 0.14 [5-29 yds] / **0 0 0** | 2.1 1.5 10 0.05 [0-15 yds] / **0 0 0 0** |
| TEN | Elic Ayomanor | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.9 3.5 45 0.23 [21-66 yds] / **5 3 34 0** |
| TEN | Wan'Dale Robinson | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.1 4.8 62 0.30 [32-85 yds] / **7 6 57 1** |
| TEN | Calvin Ridley | WR3 | 85% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.4 27 0.13 [8-39 yds] / **3 1 10 0** |
| TEN | Chimere Dike | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 11 0.06 [0-17 yds] / **6 5 71 1** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.2 32 0.17 [14-45 yds] / **9 5 76 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.4 13 0.09 [0-20 yds] / **4 3 36 0** |
| TEN | David Martin-Robinson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 5 0.03 [0-7 yds] / **0 0 0 0** |

### Week 8: LAC at LA (2026_08_LAC_LA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LA win chance | 71% | 74% | 71% | won |
| score LA-LAC | 26.0-18.7 | 27.0-18.9 | spread +6.5, total 46.5 | 24-9 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LA | 37 [32-42] / **26** | 24 [20-28] / **27** | 360 [312-411] / **281.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| LAC | 36 [31-41] / **36** | 28 [23-32] / **25** | 306 [258-353] / **295.0** | 3.1 [2-4] / **2.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LA | Matthew Stafford | QB1 | 100% | 22.5 33.3 258 1.7 0.7 [213-303 yds] / **17 25 157 1 1** | 3.0 7 0.09 [0-11 yds] / **0 0 0** |  |
| LA | Kyren Williams | RB1 | 96% |  | 12.7 56 0.49 [31-76 yds] / **16 56 1** | 5.3 4.0 32 0.19 [13-45 yds] / **1 1 3 0** |
| LA | Blake Corum | RB2 | 97% |  | 8.8 39 0.33 [16-56 yds] / **11 73 1** | 2.2 1.7 13 0.10 [0-19 yds] / **1 0 0 0** |
| LA | Dean Connors (expected, did not play) | RB3 | 100% |  | 0.7 3 0.02 [0-0 yds] / **did not play** | 0.2 0.2 1 0.01 [0-0 yds] / **did not play** |
| LA | Puka Nacua | WR1 | 97% |  | 0.7 4 0.06 [0-6 yds] / **0 0 0** | 11.5 7.3 101 0.67 [65-131 yds] / **12 11 80 1** |
| LA | Konata Mumpfield | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.4 33 0.20 [10-50 yds] / **2 0 0 0** |
| LA | Tutu Atwell | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 16 0.09 [0-25 yds] / **4 2 52 0** |
| LA | Jordan Whittington | WR4 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.05 [0-12 yds] / **1 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.6 4.1 44 0.30 [21-60 yds] / **2 1 14 0** |
| LA | Davis Allen | TE2 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.12 [0-21 yds] / **2 2 8 0** |
| LA | Max Klare | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| LAC | Justin Herbert | QB1 | 100% | 18.9 30.0 197 1.0 0.7 [155-240 yds] / **24 32 257 0 2** | 4.8 23 0.16 [10-32 yds] / **4 15 0** |  |
| LAC | Omarion Hampton | RB1 | 94% |  | 12.6 51 0.34 [28-70 yds] / **9 20 0** | 2.3 1.7 12 0.07 [0-19 yds] / **3 2 7 0** |
| LAC | Kimani Vidal | RB2 | 96% |  | 6.7 28 0.18 [9-40 yds] / **8 23 0** | 2.4 1.7 13 0.06 [0-20 yds] / **2 2 7 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 4.1 16 0.11 [1-24 yds] / **4 6 0** | 1.5 1.0 8 0.03 [0-12 yds] / **3 3 17 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 4.9 3.0 38 0.20 [16-56 yds] / **4 4 37 0** |
| LAC | Tre Harris | WR2 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.0 39 0.17 [15-57 yds] / **3 3 31 0** |
| LAC | KeAndre Lambert-Smith | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.6 29 0.14 [8-42 yds] / **0 0 0 0** |
| LAC | Ladd McConkey | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.06 [0-20 yds] / **6 4 86 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-0 yds] / **0 0 0 0** |
| LAC | Charlie Kolar | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.9 29 0.16 [11-42 yds] / **4 1 20 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.7 1.8 16 0.08 [1-24 yds] / **5 5 52 0** |
| LAC | Hayden Rucci | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-8 yds] / **0 0 0 0** |

### Week 8: KC at DEN (2026_08_KC_DEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DEN win chance | 48% | 54% | 50% | won |
| score DEN-KC | 23.0-22.9 | 21.1-20.3 | spread +1.5, total 41.5 | 28-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DEN | 37 [32-41] / **34** | 25 [20-29] / **22** | 335 [286-386] / **295.0** | 2.5 [1-4] / **1.0** | 1.1 [0-2] / **0.0** |
| KC | 37 [32-42] / **44** | 26 [21-30] / **24** | 341 [290-387] / **399.0** | 2.5 [1-3] / **2.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DEN | Bo Nix | QB1 | 100% | 21.0 31.8 231 1.4 0.7 [185-279 yds] / **20 32 222 2 0** | 4.7 19 0.22 [7-28 yds] / **3 4 0** |  |
| DEN | J.K. Dobbins | RB1 | 96% |  | 11.5 50 0.39 [25-66 yds] / **7 13 0** | 2.2 1.7 13 0.07 [0-20 yds] / **0 0 0 0** |
| DEN | Jonah Coleman | RB2 | 96% |  | 8.3 35 0.26 [15-49 yds] / **11 41 1** | 3.1 2.2 17 0.10 [2-24 yds] / **5 4 63 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.4 1 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **1 1 10 0** |
| DEN | Courtland Sutton | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.5 59 0.36 [29-82 yds] / **4 4 53 0** |
| DEN | Jaylen Waddle | WR2 | 74% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 7.5 4.7 62 0.39 [32-86 yds] / **6 3 39 1** |
| DEN | Troy Franklin | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.4 2.2 25 0.14 [6-38 yds] / **2 1 3 0** |
| DEN | Marvin Mims Jr. | WR4 | 100% |  | 0.4 2 0.02 [0-1 yds] / **2 19 0** | 1.9 1.2 15 0.08 [0-23 yds] / **3 2 10 0** |
| DEN | Lil'Jordan Humphrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 13 0.08 [0-18 yds] / **1 1 10 0** |
| DEN | Adam Trautman | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.1 22 0.15 [5-32 yds] / **2 2 30 0** |
| DEN | Evan Engram | TE2 | 100% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.1 20 0.13 [4-30 yds] / **3 0 0 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.0 1.3 13 0.09 [0-20 yds] / **2 2 4 1** |
| KC | Patrick Mahomes | QB1 | 100% | 20.7 31.3 226 1.4 0.7 [186-271 yds] / **30 41 321 3 0** | 4.8 23 0.16 [10-33 yds] / **2 6 0** |  |
| KC | Kenneth Walker III | RB1 | 96% |  | 17.5 75 0.62 [46-97 yds] / **21 69 0** | 4.1 3.1 23 0.15 [8-34 yds] / **5 4 15 0** |
| KC | Emmett Johnson | RB2 | 97% |  | 3.6 16 0.12 [0-21 yds] / **1 15 0** | 2.0 1.4 11 0.07 [0-16 yds] / **5 5 128 1** |
| KC | Jaydn Ott | RB3 | 100% |  | 1.1 5 0.04 [0-3 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| KC | Xavier Worthy | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.2 4.0 54 0.35 [26-76 yds] / **6 3 13 0** |
| KC | Jalen Royals | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 28 0.16 [6-41 yds] / **1 1 4 0** |
| KC | Andrew Armstrong | WR3 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.0 1.9 23 0.14 [2-35 yds] / **0 0 0 0** |
| KC | Rashee Rice | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 3.0 1.9 23 0.11 [0-35 yds] / **8 7 53 1** |
| KC | Travis Kelce | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 4.4 44 0.29 [23-60 yds] / **7 5 67 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.6 15 0.09 [0-22 yds] / **2 2 15 1** |

Played but not expected by the model (3+ attempts / carries / targets): Cyrus Allen (KC WR: 0 att, 0 car, 3 tgt, 20 yds)

### Week 8: NE at MIA (2026_08_NE_MIA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIA win chance | 44% | 31% | 26% | lost |
| score MIA-NE | 22.9-25.3 | 18.0-24.4 | spread -7.0, total 41.5 | 19-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIA | 35 [29-39] / **37** | 30 [25-35] / **23** | 339 [292-389] / **269.0** | 2.4 [1-3] / **5.0** | 1.1 [0-2] / **1.0** |
| NE | 37 [32-42] / **26** | 23 [18-27] / **33** | 353 [299-399] / **316.0** | 2.1 [1-3] / **3.0** | 1.0 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIA | Malik Willis | QB1 | 100% | 18.8 28.5 211 1.3 0.6 [168-256 yds] / **21 32 211 2 1** | 5.8 29 0.26 [14-39 yds] / **1 2 0** |  |
| MIA | Ollie Gordon II | RB1 | 95% |  | 15.5 65 0.53 [39-85 yds] / **19 69 0** | 2.6 1.9 15 0.10 [2-21 yds] / **1 0 0 0** |
| MIA | Jaylen Wright | RB2 | 96% |  | 5.5 23 0.18 [5-31 yds] / **2 5 0** | 0.7 0.5 4 0.04 [0-5 yds] / **1 0 0 0** |
| MIA | Kaytron Allen | RB3 | 100% |  | 3.0 13 0.09 [0-18 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| MIA | DJ Herman | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-8 yds] / **0 0 0 0** |
| MIA | Malik Washington | WR1 | 97% |  | 1.3 7 0.09 [0-10 yds] / **0 0 0** | 6.2 4.0 52 0.35 [27-71 yds] / **6 5 40 1** |
| MIA | Caleb Douglas | WR2 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 5.2 3.2 43 0.26 [18-61 yds] / **6 4 43 0** |
| MIA | Chris Bell | WR3 | 97% |  | 0.2 1 0.02 [0-0 yds] / **1 -2 0** | 3.7 2.4 29 0.16 [8-43 yds] / **5 4 31 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 15 0.08 [0-24 yds] / **3 3 46 1** |
| MIA | Jalen Tolbert | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 9 0.04 [0-14 yds] / **1 1 8 0** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.4 35 0.21 [15-48 yds] / **6 4 43 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.07 [0-16 yds] / **1 0 0 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-2 yds] / **0 0 0 0** |
| NE | Drake Maye | QB1 | 100% | 22.2 32.1 251 1.8 0.6 [202-297 yds] / **16 20 199 2 0** | 4.7 21 0.22 [8-30 yds] / **8 5 1** |  |
| NE | Rhamondre Stevenson | RB1 | 95% |  | 12.8 56 0.45 [32-75 yds] / **19 82 0** | 4.9 3.7 30 0.26 [10-42 yds] / **3 3 8 0** |
| NE | Corey Kiner | RB2 | 96% |  | 6.5 28 0.26 [9-39 yds] / **7 38 0** | 0.8 0.6 5 0.03 [0-5 yds] / **0 0 0 0** |
| NE | DeMario Douglas | WR1 | 95% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 7.0 4.6 63 0.44 [33-87 yds] / **3 3 76 1** |
| NE | Efton Chism III | WR2 | 95% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 4.9 3.2 44 0.30 [17-63 yds] / **5 5 37 0** |
| NE | Kyle Williams | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.0 27 0.18 [4-39 yds] / **1 1 43 1** |
| NE | Hunter Henry | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.5 5.5 58 0.41 [31-78 yds] / **3 3 30 0** |
| NE | Eli Raridon | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.5 24 0.19 [6-36 yds] / **4 1 5 0** |

### Week 8: PHI at WAS (2026_08_PHI_WAS)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| WAS win chance | 63% | 69% | 71% | won |
| score WAS-PHI | 24.8-20.1 | 23.6-17.2 | spread +6.0, total 40.5 | 27-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| WAS | 36 [32-41] / **33** | 28 [23-32] / **26** | 352 [302-400] / **339.0** | 2.1 [1-3] / **2.0** | 1.1 [0-2] / **1.0** |
| PHI | 38 [32-43] / **43** | 25 [20-29] / **29** | 314 [264-364] / **268.0** | 2.9 [2-4] / **5.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| WAS | Jayden Daniels | QB1 | 100% | 20.2 29.9 226 1.5 0.7 [181-271 yds] / **16 29 217 1 0** | 7.2 36 0.31 [20-48 yds] / **2 23 0** |  |
| WAS | Rachaad White | RB1 | 96% |  | 12.5 54 0.48 [29-73 yds] / **11 55 1** | 3.0 2.3 19 0.13 [3-29 yds] / **3 2 5 0** |
| WAS | Jeremy McNichols | RB2 | 96% |  | 5.9 25 0.22 [7-34 yds] / **5 21 0** | 1.1 0.8 7 0.05 [0-9 yds] / **1 1 7 0** |
| WAS | Austin Ekeler | RB3 | 100% |  | 3.8 17 0.12 [0-24 yds] / **8 36 0** | 1.0 0.7 6 0.04 [0-8 yds] / **0 0 0 0** |
| WAS | Antonio Williams | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.1 41 0.27 [16-60 yds] / **7 5 54 0** |
| WAS | Stefon Diggs | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.2 3.9 52 0.35 [25-74 yds] / **6 3 38 1** |
| WAS | Treylon Burks | WR3 | 77% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.9 2.5 30 0.17 [10-44 yds] / **5 3 81 0** |
| WAS | Dyami Brown | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.07 [0-18 yds] / **0 0 0 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.6 37 0.26 [16-54 yds] / **4 2 32 0** |
| WAS | John Bates | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.06 [0-15 yds] / **0 0 0 0** |
| PHI | Tanner McKee | QB1 | 100% | 20.5 32.4 220 1.2 0.8 [176-265 yds] / **23 34 212 0 1** | 3.4 14 0.12 [3-21 yds] / **4 25 0** |  |
| PHI | Jaydon Blue | RB1 | 96% |  | 9.6 39 0.30 [17-55 yds] / **0 0 0** | 1.9 1.4 11 0.06 [0-17 yds] / **1 1 9 0** |
| PHI | Saquon Barkley | RB2 | 96% |  | 9.6 40 0.32 [18-54 yds] / **13 30 1** | 2.4 1.7 12 0.08 [0-18 yds] / **1 1 24 0** |
| PHI | Elijah Mitchell | RB3 | 100% |  | 2.4 10 0.07 [0-12 yds] / **11 34 0** | 1.5 1.1 8 0.05 [0-12 yds] / **6 4 3 0** |
| PHI | Makai Lemon | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.1 4.3 56 0.32 [27-78 yds] / **9 6 57 0** |
| PHI | Darius Cooper | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.9 2.9 38 0.19 [15-53 yds] / **6 2 19 0** |
| PHI | Marquise Brown | WR3 | 96% |  | 0.6 3 0.03 [0-3 yds] / **0 0 0** | 3.7 2.2 26 0.12 [6-39 yds] / **2 2 17 0** |
| PHI | Elijah Moore | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-14 yds] / **0 0 0 0** |
| PHI | Dallas Goedert | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 7.2 4.9 50 0.29 [27-66 yds] / **4 4 30 0** |
| PHI | Johnny Mundt | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 9 0.07 [0-14 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Eli Stowers (PHI TE: 0 att, 0 car, 3 tgt, 53 yds)

### Week 8: CHI at SEA (2026_08_CHI_SEA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SEA win chance | 55% | 61% | 60% | lost |
| score SEA-CHI | 23.1-21.9 | 25.1-21.4 | spread +3.0, total 46.5 | 17-34 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SEA | 36 [31-41] / **39** | 25 [20-30] / **19** | 337 [287-388] / **252.0** | 2.5 [1-3] / **3.0** | 1.1 [0-2] / **1.0** |
| CHI | 39 [33-44] / **36** | 25 [20-29] / **34** | 332 [278-384] / **364.0** | 2.7 [1-4] / **1.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SEA | Sam Darnold | QB1 | 100% | 21.4 31.8 235 1.5 0.7 [187-282 yds] / **17 34 188 2 1** | 2.8 8 0.09 [0-12 yds] / **2 20 0** |  |
| SEA | Zach Charbonnet | RB1 | 97% |  | 7.7 33 0.25 [14-45 yds] / **6 23 0** | 2.6 1.9 15 0.10 [1-23 yds] / **4 3 6 0** |
| SEA | Emanuel Wilson (expected, did not play) | RB2 | 96% |  | 9.6 41 0.31 [18-56 yds] / **did not play** | 1.9 1.4 11 0.07 [0-16 yds] / **did not play** |
| SEA | Brady Russell | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.02 [0-3 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 10.2 6.5 86 0.55 [53-111 yds] / **11 6 118 1** |
| SEA | Cooper Kupp | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.0 40 0.22 [15-60 yds] / **3 1 7 1** |
| SEA | Tory Horton | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.8 1.8 21 0.12 [0-31 yds] / **6 3 26 0** |
| SEA | Irvin Charles | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.2 0.1 2 0.01 [0-0 yds] / **0 0 0 0** |
| SEA | AJ Barner | TE1 | 98% |  | 0.4 2 0.03 [0-1 yds] / **0 0 0** | 5.1 3.7 38 0.24 [16-53 yds] / **5 2 23 0** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.07 [0-11 yds] / **0 0 0 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.06 [0-12 yds] / **0 0 0 0** |
| CHI | Caleb Williams | QB1 | 100% | 21.4 32.9 228 1.3 0.8 [183-277 yds] / **24 34 247 1 0** | 4.5 20 0.17 [7-29 yds] / **2 1 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 14.1 59 0.46 [34-77 yds] / **27 69 3** | 4.1 3.0 23 0.13 [7-34 yds] / **3 2 10 0** |
| CHI | Roschon Johnson | RB2 | 97% |  | 4.5 19 0.14 [3-27 yds] / **5 17 0** | 2.0 1.5 11 0.06 [0-16 yds] / **1 1 11 0** |
| CHI | Zavier Scott | RB3 | 100% |  | 1.9 8 0.05 [0-9 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| CHI | Rome Odunze | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.7 4.1 54 0.34 [26-75 yds] / **6 4 87 0** |
| CHI | Kalif Raymond | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **1 39 0** | 4.3 2.7 35 0.19 [13-49 yds] / **3 2 14 0** |
| CHI | Luther Burden III | WR3 | 97% |  | 0.9 4 0.05 [0-6 yds] / **0 0 0** | 6.3 3.9 46 0.24 [18-68 yds] / **9 7 56 1** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.03 [0-7 yds] / **3 1 4 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 7 0.03 [0-7 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.4 5.2 52 0.32 [29-70 yds] / **9 7 65 0** |
| CHI | Sam Roush | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.06 [0-12 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jadarian Price (SEA RB: 0 att, 10 car, 4 tgt, 37 yds)

### Week 9: JAX at BAL (2026_09_JAX_BAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BAL win chance | 42% | 24% | 21% | lost |
| score BAL-JAX | 22.1-24.9 | 16.4-25.0 | spread -8.5, total 40.5 | 10-33 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BAL | 37 [32-42] / **21** | 25 [20-30] / **34** | 329 [275-379] / **227.0** | 2.7 [1-4] / **1.0** | 1.2 [0-2] / **2.0** |
| JAX | 35 [30-39] / **26** | 25 [20-30] / **29** | 352 [298-403] / **320.0** | 2.0 [1-3] / **0.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BAL | Joe Fagnano | QB1 | 100% | 21.3 32.1 232 1.4 0.7 [191-277 yds] / **10 18 60 0 2** | 3.6 14 0.17 [4-21 yds] / **3 13 0** |  |
| BAL | Derrick Henry | RB1 | 96% |  | 16.7 70 0.56 [42-93 yds] / **17 57 0** | 2.1 1.6 12 0.07 [0-19 yds] / **0 0 0 0** |
| BAL | Justice Hill | RB2 | 96% |  | 3.6 15 0.09 [1-20 yds] / **9 85 1** | 3.6 2.7 21 0.12 [6-29 yds] / **3 3 7 0** |
| BAL | Rasheen Ali | RB3 | 100% |  | 1.8 8 0.06 [0-9 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| BAL | Zay Flowers | WR1 | 97% |  | 0.4 2 0.02 [0-0 yds] / **3 17 0** | 7.9 5.0 67 0.40 [38-90 yds] / **6 3 6 0** |
| BAL | Rashod Bateman | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.6 34 0.20 [13-51 yds] / **2 1 6 0** |
| BAL | Ja'Kobi Lane | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.9 2.5 30 0.17 [8-43 yds] / **0 0 0 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.04 [0-11 yds] / **0 0 0 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.05 [0-9 yds] / **1 1 14 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.0 0 0.01 [0-0 yds] / **2 0 0** | 4.9 3.5 35 0.23 [16-50 yds] / **2 2 19 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.05 [0-15 yds] / **2 1 5 0** |
| JAX | Trevor Lawrence | QB1 | 100% | 20.3 30.4 240 1.6 0.7 [196-283 yds] / **16 26 242 1 0** | 4.3 17 0.23 [6-26 yds] / **1 -1 0** |  |
| JAX | Bhayshul Tuten | RB1 | 38% |  | 13.1 59 0.50 [29-80 yds] / **12 29 1** | 2.8 2.0 16 0.11 [2-23 yds] / **0 0 0 0** |
| JAX | Chris Rodriguez Jr. | RB2 | 96% |  | 10.6 47 0.38 [16-70 yds] / **10 19 1** | 1.0 0.8 6 0.04 [0-8 yds] / **2 2 13 0** |
| JAX | Parker Washington | WR1 | 97% |  | 0.7 4 0.04 [0-4 yds] / **0 0 0** | 7.1 4.6 64 0.43 [33-87 yds] / **7 2 61 1** |
| JAX | Jakobi Meyers | WR2 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 5.6 3.5 48 0.33 [21-67 yds] / **6 4 65 0** |
| JAX | Brian Thomas Jr. | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 26 0.17 [5-38 yds] / **0 0 0 0** |
| JAX | Josh Cameron | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 16 0.11 [0-24 yds] / **1 1 6 0** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.8 5 0.05 [0-5 yds] / **0 0 0** | 1.4 0.9 12 0.07 [0-17 yds] / **1 1 -1 0** |
| JAX | Brenton Strange | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.6 4.0 43 0.30 [19-60 yds] / **2 2 22 0** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 11 0.09 [0-16 yds] / **3 2 61 0** |

Played but not expected by the model (3+ attempts / carries / targets): Ameer Abdullah (JAX RB: 0 att, 7 car, 0 tgt, 30 yds), Bhayshul Tuten (JAX RB: 0 att, 12 car, 0 tgt, 29 yds)

### Week 9: CIN at ATL (2026_09_CIN_ATL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ATL win chance | 41% | 42% | 38% | lost |
| score ATL-CIN | 21.8-25.0 | 25.6-27.8 | spread -3.0, total 52.5 | 17-34 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ATL | 36 [31-41] / **34** | 27 [22-31] / **24** | 328 [280-374] / **319.0** | 2.7 [1-4] / **0.0** | 1.1 [0-2] / **1.0** |
| CIN | 40 [34-45] / **32** | 20 [16-24] / **23** | 352 [300-406] / **389.0** | 2.6 [1-4] / **2.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ATL | Michael Penix Jr. | QB1 | 100% | 19.8 30.8 219 1.3 0.7 [175-264 yds] / **20 31 162 1 1** | 4.5 19 0.11 [6-28 yds] / **3 50 0** |  |
| ATL | Bijan Robinson | RB1 | 96% |  | 18.7 79 0.64 [49-100 yds] / **19 100 1** | 4.1 3.0 23 0.12 [7-34 yds] / **7 6 47 0** |
| ATL | Khalil Herbert | RB2 | 97% |  | 4.3 19 0.13 [2-28 yds] / **1 7 0** | 1.1 0.8 7 0.03 [0-10 yds] / **3 2 2 0** |
| ATL | Drake London | WR1 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 8.2 5.1 68 0.37 [39-91 yds] / **5 5 68 0** |
| ATL | Jahan Dotson | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.6 2.8 37 0.19 [13-53 yds] / **2 2 16 0** |
| ATL | Olamide Zaccheaus | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 24 0.14 [4-36 yds] / **3 1 5 0** |
| ATL | Chris Blair | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-7 yds] / **1 0 0 0** |
| ATL | Beaux Collins | WR5 | 100% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 1.0 0.6 8 0.05 [0-10 yds] / **0 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.4 34 0.24 [15-47 yds] / **5 3 23 0** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.3 2 0.02 [0-0 yds] / **1 0 0** | 1.6 1.1 9 0.06 [0-14 yds] / **1 1 1 1** |
| CIN | Joe Burrow | QB1 | 100% | 23.6 35.1 270 1.8 0.7 [225-317 yds] / **24 29 271 3 0** | 3.4 11 0.15 [2-17 yds] / **3 7 1** |  |
| CIN | Chase Brown | RB1 | 97% |  | 11.9 51 0.46 [26-69 yds] / **9 57 0** | 5.3 4.1 32 0.23 [13-47 yds] / **3 3 18 0** |
| CIN | Samaje Perine | RB2 | 95% |  | 5.0 21 0.16 [6-31 yds] / **11 43 0** | 1.5 1.1 9 0.06 [0-12 yds] / **0 0 0 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.4 6 0.06 [0-6 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Ja'Marr Chase | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.8 5.7 79 0.53 [44-106 yds] / **12 10 155 1** |
| CIN | Tee Higgins | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.8 64 0.42 [33-89 yds] / **6 5 32 2** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.1 1 0.01 [0-0 yds] / **1 16 0** | 3.5 2.3 29 0.22 [5-43 yds] / **3 2 47 0** |
| CIN | Mitchell Tinsley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 15 0.08 [0-22 yds] / **1 1 4 0** |
| CIN | Colbie Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.06 [0-10 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.9 30 0.19 [11-43 yds] / **2 2 11 0** |
| CIN | Drew Sample | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 13 0.08 [0-19 yds] / **0 0 0 0** |

### Week 9: CLE at NO (2026_09_CLE_NO)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NO win chance | 65% | 64% | 66% | won |
| score NO-CLE | 23.8-18.8 | 23.7-19.0 | spread +4.5, total 43.5 | 23-22 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NO | 37 [32-42] / **45** | 26 [20-30] / **31** | 340 [290-387] / **397.0** | 2.6 [1-4] / **5.0** | 1.2 [0-2] / **1.0** |
| CLE | 39 [33-43] / **42** | 26 [21-30] / **33** | 299 [251-344] / **356.0** | 3.3 [2-5] / **5.0** | 1.4 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NO | Tyler Shough | QB1 | 100% | 21.4 32.5 236 1.4 0.7 [193-280 yds] / **21 35 265 1 0** | 5.6 21 0.26 [8-31 yds] / **10 51 0** |  |
| NO | Alvin Kamara | RB1 | 97% |  | 10.3 43 0.33 [20-59 yds] / **6 32 0** | 3.8 2.8 21 0.13 [6-31 yds] / **4 3 17 0** |
| NO | Audric Estime | RB2 | 95% |  | 10.5 44 0.33 [21-60 yds] / **15 72 1** | 1.9 1.5 12 0.06 [0-18 yds] / **1 1 5 0** |
| NO | Devaughn Vele | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.1 54 0.32 [28-74 yds] / **4 2 17 0** |
| NO | Chris Olave | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.3 5.2 68 0.44 [39-92 yds] / **12 7 98 0** |
| NO | Bryce Lance | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.14 [6-36 yds] / **1 0 0 0** |
| NO | Barion Brown | WR4 | 100% |  | 0.5 3 0.03 [0-1 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-4 yds] / **1 1 52 0** |
| NO | Jordyn Tyson | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-10 yds] / **5 4 30 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.4 34 0.22 [14-47 yds] / **2 2 34 1** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 14 0.09 [0-21 yds] / **2 1 12 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |
| CLE | Shedeur Sanders | QB1 | 100% | 19.4 31.4 200 1.0 0.8 [157-242 yds] / **19 31 297 2 0** | 4.1 20 0.16 [8-28 yds] / **10 28 0** |  |
| CLE | Quinshon Judkins | RB1 | 95% |  | 13.6 53 0.37 [30-70 yds] / **15 43 0** | 2.6 1.8 13 0.08 [0-22 yds] / **1 1 2 0** |
| CLE | Dylan Sampson | RB2 | 96% |  | 5.0 20 0.13 [5-27 yds] / **8 21 0** | 3.3 2.3 17 0.07 [4-25 yds] / **6 3 27 0** |
| CLE | Jaleel McLaughlin (expected, did not play) | RB3 | 100% |  | 2.4 10 0.06 [0-12 yds] / **did not play** | 0.7 0.5 4 0.01 [0-5 yds] / **did not play** |
| CLE | Michael Burton | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.5 3.9 49 0.22 [25-68 yds] / **7 6 98 0** |
| CLE | KC Concepcion | WR2 | 98% |  | 1.1 6 0.04 [0-9 yds] / **1 3 0** | 5.4 3.2 40 0.18 [17-59 yds] / **6 4 85 1** |
| CLE | Jerry Jeudy | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.1 23 0.11 [5-36 yds] / **4 2 37 0** |
| CLE | Tylan Wallace | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.01 [0-1 yds] / **1 1 6 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 4.2 40 0.22 [20-54 yds] / **2 2 42 1** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 7 0.04 [0-10 yds] / **1 0 0 0** |

### Week 9: DAL at IND (2026_09_DAL_IND)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| IND win chance | 44% | 38% | 34% | lost |
| score IND-DAL | 23.2-25.2 | 24.4-28.4 | spread -4.5, total 51.5 | 23-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| IND | 36 [30-40] / **38** | 28 [22-32] / **23** | 342 [289-394] / **271.0** | 2.5 [1-3] / **2.0** | 1.2 [0-2] / **2.0** |
| DAL | 37 [32-42] / **38** | 25 [20-30] / **33** | 358 [306-409] / **509.0** | 2.3 [1-3] / **3.0** | 1.2 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| IND | Daniel Jones | QB1 | 100% | 19.9 30.2 222 1.3 0.7 [180-265 yds] / **20 34 180 1 1** | 4.5 20 0.21 [6-29 yds] / **3 11 0** |  |
| IND | Jonathan Taylor | RB1 | 96% |  | 15.3 66 0.56 [39-88 yds] / **13 46 0** | 3.6 2.7 22 0.14 [7-31 yds] / **5 5 18 0** |
| IND | Seth McGowan | RB2 | 96% |  | 4.9 21 0.15 [5-30 yds] / **6 45 1** | 0.9 0.7 5 0.03 [0-8 yds] / **1 1 -3 0** |
| IND | DJ Giddens (expected, did not play) | RB3 | 100% |  | 3.5 15 0.12 [0-21 yds] / **did not play** | 0.4 0.3 2 0.01 [0-0 yds] / **did not play** |
| IND | Josh Downs | WR1 | 97% |  | 0.1 1 0.02 [0-0 yds] / **0 0 0** | 5.8 3.7 49 0.29 [24-68 yds] / **6 3 24 0** |
| IND | Laquon Treadwell | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.5 33 0.20 [11-48 yds] / **1 0 0 0** |
| IND | Keenan Allen | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.9 3.7 44 0.23 [18-63 yds] / **8 4 26 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.3 1 0.01 [0-0 yds] / **1 3 0** | 1.1 0.7 9 0.04 [0-12 yds] / **2 1 55 1** |
| IND | Tyler Warren | TE1 | 98% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 6.7 4.7 48 0.33 [26-65 yds] / **7 4 44 0** |
| IND | Mo Alie-Cox | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.05 [0-12 yds] / **0 0 0 0** |
| IND | Andrew Ogletree | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.06 [0-12 yds] / **0 0 0 0** |
| DAL | Dak Prescott | QB1 | 100% | 21.6 32.3 250 1.7 0.7 [208-298 yds] / **21 34 335 2 0** | 3.6 13 0.13 [3-21 yds] / **2 1 0** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 16.6 73 0.60 [44-95 yds] / **20 101 1** | 3.5 2.6 21 0.13 [5-30 yds] / **5 4 23 0** |
| DAL | Tyler Goodson | RB2 | 96% |  | 5.0 22 0.18 [5-30 yds] / **12 77 0** | 1.7 1.3 10 0.06 [0-15 yds] / **1 0 0 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.5 2 0.02 [0-0 yds] / **0 0 0** | 0.6 0.5 4 0.03 [0-3 yds] / **0 0 0 0** |
| DAL | CeeDee Lamb | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 11.5 7.4 101 0.71 [65-134 yds] / **16 10 195 1** |
| DAL | Ryan Flournoy | WR2 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 6.1 3.9 53 0.37 [25-75 yds] / **3 2 53 0** |
| DAL | Jonathan Mingo | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 17 0.11 [0-25 yds] / **3 1 23 0** |
| DAL | Camden Brown | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| DAL | Brevyn Spann-Ford | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.8 29 0.22 [10-42 yds] / **3 2 20 0** |
| DAL | Jake Ferguson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.5 1.8 17 0.13 [0-26 yds] / **2 2 21 1** |
| DAL | James Mitchell | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.08 [0-18 yds] / **0 0 0 0** |

### Week 9: DEN at CAR (2026_09_DEN_CAR)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CAR win chance | 48% | 35% | 42% | lost |
| score CAR-DEN | 22.3-22.9 | 20.3-25.0 | spread -3.0, total 44.5 | 21-26 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CAR | 39 [34-44] / **43** | 25 [20-30] / **20** | 337 [289-382] / **353.0** | 2.9 [1-4] / **3.0** | 1.2 [0-2] / **2.0** |
| DEN | 36 [31-40] / **38** | 26 [21-30] / **26** | 334 [280-386] / **313.0** | 2.4 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CAR | Bryce Young | QB1 | 100% | 21.4 33.1 236 1.4 0.7 [197-276 yds] / **28 39 276 3 1** | 3.9 16 0.10 [4-23 yds] / **1 13 0** |  |
| CAR | Chuba Hubbard | RB1 | 95% |  | 17.3 71 0.59 [44-94 yds] / **16 79 0** | 4.2 3.1 23 0.14 [8-35 yds] / **5 4 17 0** |
| CAR | Trevor Etienne | RB2 | 97% |  | 3.0 12 0.12 [0-16 yds] / **2 7 0** | 0.8 0.6 4 0.03 [0-6 yds] / **0 0 0 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 2.0 8 0.06 [0-10 yds] / **0 0 0** | 0.3 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 8.1 5.0 65 0.38 [37-87 yds] / **6 4 56 1** |
| CAR | Jalen Coker | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **1 -3 0** | 6.3 3.9 51 0.29 [23-73 yds] / **5 4 29 0** |
| CAR | John Metchie III | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.2 27 0.12 [7-39 yds] / **2 2 40 0** |
| CAR | Brycen Tremayne | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.06 [0-16 yds] / **1 0 0 0** |
| CAR | David Moore | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-6 yds] / **0 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.3 23 0.15 [8-34 yds] / **6 4 24 1** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 16 0.11 [0-24 yds] / **10 8 90 1** |
| DEN | Bo Nix | QB1 | 100% | 20.4 31.3 225 1.3 0.7 [180-271 yds] / **25 37 237 2 1** | 4.7 19 0.23 [7-28 yds] / **5 2 0** |  |
| DEN | Jonah Coleman | RB1 | 97% |  | 10.0 44 0.32 [20-62 yds] / **17 57 1** | 3.7 2.8 22 0.13 [6-32 yds] / **4 4 31 0** |
| DEN | J.K. Dobbins | RB2 | 96% |  | 9.9 42 0.35 [19-58 yds] / **4 18 0** | 1.5 1.1 8 0.06 [0-12 yds] / **1 1 4 0** |
| DEN | Cody Schrader | RB3 | 100% |  | 1.1 5 0.04 [0-3 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.3 1 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| DEN | Courtland Sutton | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 3.7 50 0.34 [22-71 yds] / **9 5 45 1** |
| DEN | Troy Franklin | WR2 | 97% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 27 0.17 [6-41 yds] / **4 3 31 0** |
| DEN | Jaylen Waddle | WR3 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 6.3 4.0 47 0.23 [21-66 yds] / **1 1 22 0** |
| DEN | Pat Bryant | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.0 1.3 15 0.08 [0-24 yds] / **5 4 56 1** |
| DEN | Marvin Mims Jr. | WR5 | 100% |  | 0.7 4 0.04 [0-5 yds] / **1 5 0** | 1.9 1.2 15 0.07 [0-22 yds] / **2 1 0 0** |
| DEN | Adam Trautman | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.8 19 0.11 [3-29 yds] / **3 2 15 0** |
| DEN | Evan Engram | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.8 1.9 19 0.12 [0-27 yds] / **5 4 33 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.7 1.2 11 0.08 [0-17 yds] / **0 0 0 0** |

### Week 9: DET at MIA (2026_09_DET_MIA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIA win chance | 42% | 33% | 28% | lost |
| score MIA-DET | 24.9-27.6 | 22.2-27.7 | spread -6.5, total 49.5 | 9-19 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIA | 36 [30-41] / **30** | 29 [24-34] / **21** | 356 [304-407] / **228.0** | 2.4 [1-3] / **3.0** | 1.1 [0-2] / **1.0** |
| DET | 36 [31-41] / **30** | 24 [19-28] / **26** | 381 [328-431] / **272.0** | 2.0 [1-3] / **3.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIA | Malik Willis | QB1 | 100% | 19.8 29.5 226 1.5 0.6 [180-272 yds] / **13 25 128 0 1** | 5.4 27 0.23 [12-37 yds] / **2 7 0** |  |
| MIA | Ollie Gordon II | RB1 | 96% |  | 18.7 81 0.64 [51-105 yds] / **16 55 0** | 2.7 2.0 15 0.10 [1-22 yds] / **1 1 9 0** |
| MIA | Kaytron Allen | RB2 | 72% |  | 4.5 19 0.16 [3-27 yds] / **1 -1 0** | 0.1 0.1 1 0.01 [0-0 yds] / **1 1 46 0** |
| MIA | DJ Herman | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.0 0.8 6 0.05 [0-9 yds] / **0 0 0 0** |
| MIA | Caleb Douglas | WR1 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 5.9 3.9 52 0.35 [25-73 yds] / **8 6 70 0** |
| MIA | Malik Washington | WR2 | 96% |  | 1.7 9 0.11 [0-12 yds] / **1 0 0** | 6.4 4.2 55 0.38 [28-75 yds] / **3 2 21 0** |
| MIA | Chris Bell | WR3 | 97% |  | 0.6 3 0.03 [0-3 yds] / **0 0 0** | 4.3 2.7 34 0.20 [10-51 yds] / **1 0 0 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 16 0** | 1.8 1.1 13 0.07 [0-19 yds] / **0 0 0 0** |
| MIA | Jared Wayne | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 13 0.07 [0-19 yds] / **0 0 0 0** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.8 38 0.26 [18-55 yds] / **4 2 14 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 11 0.08 [0-15 yds] / **2 1 6 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.03 [0-6 yds] / **0 0 0 0** |
| DET | Jared Goff | QB1 | 100% | 22.8 33.0 274 2.1 0.7 [225-327 yds] / **17 25 170 0 1** | 2.5 5 0.08 [0-9 yds] / **4 5 0** |  |
| DET | Jahmyr Gibbs | RB1 | 97% |  | 20.1 93 0.81 [60-121 yds] / **20 74 1** | 5.9 4.5 37 0.31 [14-53 yds] / **1 0 0 0** |
| DET | Sione Vaki | RB2 | 33% |  | 3.8 18 0.13 [2-24 yds] / **3 14 0** | 1.3 1.0 8 0.05 [0-9 yds] / **2 2 7 0** |
| DET | Jameson Williams | WR1 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 9 0** | 7.3 4.8 70 0.56 [36-94 yds] / **2 1 31 0** |
| DET | Amon-Ra St. Brown | WR2 | 75% |  | 0.8 5 0.06 [0-2 yds] / **0 0 0** | 8.9 5.8 84 0.64 [46-111 yds] / **10 8 86 0** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 30 0.20 [6-45 yds] / **2 1 9 0** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.02 [0-0 yds] / **1 1 11 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 4 0.03 [0-0 yds] / **1 1 5 0** |
| DET | Sam LaPorta | TE1 | 99% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 6.9 5.0 55 0.41 [28-76 yds] / **5 4 32 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-21 yds] / **0 0 0 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.07 [0-11 yds] / **1 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Sione Vaki (DET RB: 0 att, 3 car, 2 tgt, 21 yds)

### Week 9: LA at WAS (2026_09_LA_WAS)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| WAS win chance | 45% | 34% | 34% | lost |
| score WAS-LA | 23.7-25.7 | 21.3-26.4 | spread -4.5, total 48.5 | 13-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| WAS | 39 [35-44] / **41** | 26 [21-30] / **19** | 347 [296-399] / **313.0** | 2.5 [1-3] / **4.0** | 1.2 [0-2] / **2.0** |
| LA | 38 [33-43] / **44** | 24 [19-28] / **29** | 363 [309-419] / **343.0** | 2.3 [1-3] / **1.0** | 1.2 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| WAS | Jayden Daniels | QB1 | 100% | 21.6 32.3 234 1.5 0.7 [188-280 yds] / **24 35 274 1 0** | 6.3 33 0.26 [17-46 yds] / **4 16 0** |  |
| WAS | Rachaad White | RB1 | 95% |  | 11.6 49 0.43 [26-66 yds] / **7 28 0** | 3.8 2.9 21 0.18 [7-30 yds] / **3 2 41 0** |
| WAS | Austin Ekeler | RB2 | 96% |  | 6.8 28 0.24 [9-39 yds] / **8 16 0** | 1.8 1.3 10 0.07 [0-15 yds] / **3 2 18 0** |
| WAS | Robert Henry Jr. (expected, did not play) | RB3 | 100% |  | 2.6 11 0.09 [0-14 yds] / **did not play** | 0.6 0.5 3 0.03 [0-3 yds] / **did not play** |
| WAS | Antonio Williams | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.8 4.2 56 0.33 [26-79 yds] / **6 3 25 0** |
| WAS | Stefon Diggs | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 7.7 4.9 64 0.37 [32-87 yds] / **5 3 51 0** |
| WAS | Van Jefferson | WR3 | 95% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.4 17 0.10 [0-26 yds] / **7 5 58 1** |
| WAS | Luke McCaffrey | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 6 0.03 [0-5 yds] / **1 1 6 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.5 45 0.28 [23-62 yds] / **7 6 57 0** |
| WAS | John Bates | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.08 [0-17 yds] / **0 0 0 0** |
| LA | Matthew Stafford | QB1 | 100% | 23.0 33.9 264 1.8 0.7 [215-313 yds] / **26 43 228 1 1** | 2.7 7 0.09 [0-11 yds] / **1 1 0** |  |
| LA | Kyren Williams | RB1 | 97% |  | 12.2 53 0.45 [30-72 yds] / **15 45 0** | 4.5 3.4 28 0.19 [9-40 yds] / **4 3 16 0** |
| LA | Blake Corum | RB2 | 96% |  | 7.5 34 0.29 [13-48 yds] / **11 58 1** | 1.9 1.4 12 0.08 [0-16 yds] / **2 0 0 0** |
| LA | Ronnie Rivers | RB3 | 100% |  | 2.1 9 0.08 [0-11 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| LA | Puka Nacua | WR1 | 96% |  | 0.5 3 0.04 [0-4 yds] / **2 20 0** | 10.7 6.9 96 0.71 [59-127 yds] / **19 14 150 1** |
| LA | Konata Mumpfield | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 30 0.19 [7-46 yds] / **2 2 20 0** |
| LA | Tutu Atwell | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.5 19 0.11 [0-28 yds] / **5 2 16 0** |
| LA | Jordan Whittington | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-8 yds] / **0 0 0 0** |
| LA | CJ Daniels | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.03 [0-0 yds] / **0 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.9 3.5 37 0.26 [14-55 yds] / **5 1 13 0** |
| LA | Colby Parkinson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.0 20 0.15 [4-31 yds] / **4 4 13 0** |

### Week 9: NYG at PHI (2026_09_NYG_PHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PHI win chance | 56% | 42% | 41% | lost |
| score PHI-NYG | 22.4-20.8 | 18.4-21.2 | spread -3.0, total 38.5 | 11-19 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PHI | 37 [32-41] / **46** | 27 [22-31] / **25** | 332 [282-381] / **220.0** | 2.6 [1-4] / **7.0** | 1.2 [0-2] / **1.0** |
| NYG | 34 [29-38] / **36** | 27 [22-32] / **30** | 314 [263-362] / **244.0** | 2.6 [1-4] / **6.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PHI | Joe Milton III | QB1 | 100% | 20.3 30.8 221 1.3 0.7 [180-264 yds] / **18 34 169 0 0** | 5.0 20 0.17 [8-29 yds] / **9 64 0** |  |
| PHI | Elijah Mitchell | RB1 | 95% |  | 8.9 39 0.30 [17-50 yds] / **3 6 0** | 3.6 2.7 21 0.10 [7-29 yds] / **4 3 20 0** |
| PHI | Saquon Barkley | RB2 | 96% |  | 10.6 44 0.35 [22-61 yds] / **13 22 1** | 2.0 1.5 11 0.08 [0-16 yds] / **1 0 0 0** |
| PHI | Jaydon Blue | RB3 | 100% |  | 3.1 14 0.11 [0-20 yds] / **0 0 0** | 0.8 0.6 5 0.03 [0-7 yds] / **0 0 0 0** |
| PHI | Makai Lemon | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 7.0 4.4 59 0.36 [32-82 yds] / **9 6 61 0** |
| PHI | Darius Cooper | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.1 41 0.22 [17-58 yds] / **8 2 25 0** |
| PHI | Marquise Brown | WR3 | 97% |  | 0.4 2 0.03 [0-1 yds] / **0 0 0** | 3.1 1.9 22 0.14 [3-33 yds] / **1 1 16 0** |
| PHI | Elijah Moore | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.05 [0-12 yds] / **2 1 -3 0** |
| PHI | Dallas Goedert | TE1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.1 4.3 42 0.28 [22-59 yds] / **6 5 50 0** |
| PHI | Eli Stowers | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.06 [0-15 yds] / **1 0 0 0** |
| NYG | J.J. McCarthy | QB1 | 100% | 18.1 28.8 201 1.1 0.8 [158-240 yds] / **12 19 127 0 0** | 6.8 30 0.20 [14-43 yds] / **4 22 0** |  |
| NYG | Devin Singletary | RB1 | 96% |  | 18.1 76 0.60 [49-97 yds] / **21 31 0** | 1.8 1.3 10 0.04 [0-15 yds] / **3 2 8 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.4 1 0.01 [0-0 yds] / **0 0 0** | 0.8 0.6 4 0.03 [0-6 yds] / **0 0 0 0** |
| NYG | Malik Nabers | WR1 | 97% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 8.2 5.1 67 0.39 [36-91 yds] / **8 5 43 0** |
| NYG | Malachi Fields | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 4.4 2.6 34 0.21 [12-48 yds] / **5 3 40 0** |
| NYG | Darnell Mooney | WR3 | 96% |  | 1.9 11 0.12 [0-12 yds] / **1 -4 0** | 3.0 1.8 21 0.10 [2-31 yds] / **4 3 54 0** |
| NYG | Charlie Jones | WR4 | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-5 yds] / **0 0 0 0** |
| NYG | Jalin Hyatt | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.02 [0-6 yds] / **1 0 0 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.9 49 0.27 [26-66 yds] / **6 5 53 1** |
| NYG | Theo Johnson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 11 0.06 [0-17 yds] / **0 0 0 0** |
| NYG | Chris Manhertz | TE3 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 7 0.04 [0-10 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jameis Winston (NYG QB: 8 att, 2 car, 0 tgt, 82 yds), Gregory Desrosiers (NYG RB: 0 att, 3 car, 0 tgt, 20 yds)

### Week 9: NYJ at KC (2026_09_NYJ_KC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| KC win chance | 76% | 78% | 80% | won |
| score KC-NYJ | 29.0-19.9 | 29.0-18.6 | spread +9.5, total 47.5 | 35-12 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| KC | 38 [33-42] / **35** | 25 [20-30] / **31** | 390 [334-443] / **392.0** | 2.0 [1-3] / **2.0** | 1.0 [0-2] / **2.0** |
| NYJ | 38 [33-43] / **38** | 24 [19-28] / **25** | 314 [257-367] / **229.0** | 3.0 [2-4] / **5.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| KC | Patrick Mahomes | QB1 | 100% | 23.2 32.7 273 2.1 0.6 [225-323 yds] / **23 31 242 2 0** | 4.7 18 0.15 [6-26 yds] / **2 8 0** |  |
| KC | Kenneth Walker III | RB1 | 96% |  | 18.2 82 0.77 [51-105 yds] / **18 102 1** | 4.2 3.3 27 0.24 [8-39 yds] / **4 4 41 2** |
| KC | Emmett Johnson | RB2 | 97% |  | 3.0 14 0.11 [0-18 yds] / **6 34 1** | 2.5 1.9 15 0.13 [0-23 yds] / **0 0 0 0** |
| KC | Jaydn Ott | RB3 | 100% |  | 0.8 4 0.03 [0-0 yds] / **3 19 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| KC | Xavier Worthy | WR1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.5 4.3 63 0.50 [31-87 yds] / **6 6 48 0** |
| KC | Rashee Rice | WR2 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 5.9 3.9 57 0.43 [28-80 yds] / **7 5 49 0** |
| KC | Jalen Royals | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.5 1.7 21 0.16 [0-32 yds] / **2 2 18 0** |
| KC | Andrew Armstrong | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.6 1.1 14 0.08 [0-21 yds] / **0 0 0 0** |
| KC | Travis Kelce | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 1 1** | 6.2 4.6 49 0.39 [25-69 yds] / **6 4 72 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 15 0.11 [0-23 yds] / **1 1 11 0** |
| NYJ | Geno Smith | QB1 | 100% | 21.2 32.8 221 1.2 0.7 [176-265 yds] / **18 32 165 0 0** | 2.8 11 0.10 [1-17 yds] / **1 8 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 10.0 43 0.31 [21-58 yds] / **8 33 0** | 3.8 2.8 21 0.12 [5-30 yds] / **2 2 21 0** |
| NYJ | Breece Hall | RB2 | 96% |  | 9.1 38 0.27 [16-52 yds] / **15 61 0** | 3.5 2.5 20 0.10 [5-29 yds] / **4 3 26 0** |
| NYJ | Omar Cooper Jr. | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 3.5 48 0.28 [22-66 yds] / **11 8 58 0** |
| NYJ | Adonai Mitchell | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 3.7 49 0.24 [24-67 yds] / **7 0 0 0** |
| NYJ | Isaiah Williams | WR3 | 96% |  | 0.2 1 0.01 [0-0 yds] / **1 4 0** | 2.3 1.4 16 0.09 [0-25 yds] / **0 0 0 0** |
| NYJ | Malik McClain | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| NYJ | Mason Taylor | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.6 35 0.19 [15-50 yds] / **2 1 11 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 15 0.10 [0-23 yds] / **4 4 49 0** |

### Week 9: HOU at LAC (2026_09_HOU_LAC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LAC win chance | 49% | 39% | 33% | lost |
| score LAC-HOU | 19.8-20.5 | 18.1-22.0 | spread -5.5, total 40.5 | 22-44 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LAC | 35 [30-39] / **39** | 29 [24-33] / **30** | 306 [255-358] / **315.0** | 2.8 [1-4] / **8.0** | 1.1 [0-2] / **2.0** |
| HOU | 37 [31-41] / **40** | 24 [19-28] / **26** | 314 [265-363] / **487.0** | 2.8 [1-4] / **1.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LAC | Justin Herbert | QB1 | 100% | 18.6 28.9 193 0.9 0.7 [153-236 yds] / **13 23 193 1 1** | 5.1 23 0.21 [9-32 yds] / **1 7 0** |  |
| LAC | Omarion Hampton | RB1 | 96% |  | 13.1 54 0.40 [29-72 yds] / **13 60 0** | 2.2 1.6 12 0.06 [0-18 yds] / **0 0 0 0** |
| LAC | Kimani Vidal | RB2 | 96% |  | 7.2 29 0.20 [11-41 yds] / **7 30 0** | 2.5 1.9 14 0.07 [2-21 yds] / **3 1 6 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 4.0 16 0.11 [0-22 yds] / **7 33 0** | 1.6 1.1 8 0.04 [0-14 yds] / **4 3 34 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.01 [0-1 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 97% |  | 0.3 1 0.01 [0-0 yds] / **1 5 0** | 4.8 2.9 37 0.21 [14-53 yds] / **4 1 58 1** |
| LAC | Ladd McConkey (expected, did not play) | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 4.2 2.5 32 0.15 [11-48 yds] / **did not play** |
| LAC | Tre Harris | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.6 30 0.12 [10-44 yds] / **7 3 6 0** |
| LAC | KeAndre Lambert-Smith | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.06 [0-20 yds] / **4 1 50 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.01 [0-0 yds] / **2 1 15 1** |
| LAC | Charlie Kolar | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 3 0** | 3.9 2.8 27 0.16 [10-39 yds] / **3 3 31 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 2.7 1.8 17 0.08 [2-25 yds] / **3 2 17 0** |
| LAC | Hayden Rucci | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.03 [0-8 yds] / **0 0 0 0** |
| HOU | C.J. Stroud | QB1 | 100% | 20.2 31.6 221 1.2 0.8 [181-265 yds] / **21 35 384 5 1** | 4.3 17 0.15 [5-24 yds] / **2 20 0** |  |
| HOU | Woody Marks | RB1 | 97% |  | 14.3 58 0.43 [34-77 yds] / **18 70 0** | 3.2 2.4 18 0.10 [4-27 yds] / **4 1 4 0** |
| HOU | Emari Demercado | RB2 | 95% |  | 4.1 17 0.10 [3-25 yds] / **6 16 0** | 0.8 0.6 4 0.02 [0-5 yds] / **2 1 8 0** |
| HOU | Dare Ogunbowale | RB3 | 100% |  | 1.2 5 0.04 [0-5 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **1 1 3 0** |
| HOU | Nico Collins | WR1 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 7.1 4.4 57 0.32 [28-79 yds] / **4 4 55 1** |
| HOU | Xavier Hutchinson | WR2 | 97% |  | 0.5 2 0.03 [0-2 yds] / **0 0 0** | 5.3 3.3 42 0.21 [17-60 yds] / **5 3 29 1** |
| HOU | Marvin Harrison Jr. | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.3 27 0.13 [7-38 yds] / **3 2 20 0** |
| HOU | Kayshon Boutte | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.06 [0-20 yds] / **5 4 125 2** |
| HOU | Tank Dell | WR5 | 100% |  | 0.6 3 0.04 [0-4 yds] / **0 0 0** | 1.4 0.8 9 0.05 [0-13 yds] / **9 4 105 1** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.8 4.0 41 0.23 [19-58 yds] / **4 2 42 0** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.3 12 0.07 [0-18 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Davis Mills (HOU QB: 2 att, 2 car, 0 tgt, 5 yds), DJ Uiagalelei (LAC QB: 7 att, 0 car, 0 tgt, 24 yds)

### Week 9: ARI at SEA (2026_09_ARI_SEA)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SEA win chance | 62% | 74% | 79% | won |
| score SEA-ARI | 23.9-19.9 | 24.8-16.2 | spread +8.5, total 39.5 | 17-3 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SEA | 36 [31-41] / **29** | 25 [20-30] / **30** | 337 [283-386] / **297.0** | 2.4 [1-3] / **0.0** | 1.1 [0-2] / **0.0** |
| ARI | 37 [32-42] / **33** | 26 [21-30] / **18** | 312 [258-364] / **198.0** | 3.0 [2-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SEA | Drew Lock | QB1 | 100% | 21.6 32.1 237 1.5 0.6 [192-282 yds] / **19 28 175 1 0** | 3.1 8 0.12 [0-13 yds] / **5 16 0** |  |
| SEA | Zach Charbonnet | RB1 | 96% |  | 7.8 33 0.30 [13-46 yds] / **16 77 0** | 2.8 2.1 16 0.11 [3-23 yds] / **2 1 9 0** |
| SEA | Jadarian Price | RB2 | 96% |  | 6.9 29 0.21 [10-41 yds] / **9 24 0** | 2.6 1.9 15 0.10 [2-23 yds] / **4 4 54 0** |
| SEA | Brady Russell | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 97% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 10.1 6.5 86 0.53 [54-112 yds] / **10 7 51 0** |
| SEA | Cooper Kupp | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 3.0 39 0.22 [16-56 yds] / **4 3 32 0** |
| SEA | Tory Horton | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.15 [6-38 yds] / **3 2 22 0** |
| SEA | Irvin Charles (expected, did not play) | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.2 0.1 1 0.01 [0-0 yds] / **did not play** |
| SEA | AJ Barner | TE1 | 98% |  | 0.3 2 0.02 [0-0 yds] / **3 3 1** | 5.1 3.6 37 0.24 [16-52 yds] / **4 2 7 1** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.05 [0-12 yds] / **1 0 0 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 5 0.04 [0-7 yds] / **0 0 0 0** |
| ARI | Gardner Minshew | QB1 | 100% | 19.6 31.3 211 1.1 0.8 [168-255 yds] / **21 30 166 0 0** | 4.4 18 0.15 [5-27 yds] / **1 4 0** |  |
| ARI | Tyler Allgeier | RB1 | 96% |  | 16.9 69 0.52 [42-91 yds] / **17 46 0** | 2.8 2.1 16 0.07 [3-23 yds] / **3 2 0 0** |
| ARI | Evan Hull | RB2 | 98% |  | 4.0 17 0.11 [1-22 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **1 0 0 0** |
| ARI | Michael Wilson | WR1 | 96% |  | 1.0 5 0.06 [0-7 yds] / **0 0 0** | 8.6 5.2 66 0.34 [39-88 yds] / **7 6 60 0** |
| ARI | Reggie Virgil | WR2 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 2.9 1.8 22 0.11 [4-33 yds] / **4 1 25 0** |
| ARI | Harrison Wallace III | WR3 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.7 1.6 18 0.09 [0-29 yds] / **0 0 0 0** |
| ARI | Simi Fehoko | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-12 yds] / **1 0 0 0** |
| ARI | Devin Duvernay | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.03 [0-12 yds] / **2 2 8 0** |
| ARI | Trey McBride | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.3 6.4 64 0.37 [38-84 yds] / **8 7 54 0** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 13 0.07 [0-20 yds] / **2 2 11 0** |
| ARI | Teagan Quitoriano | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 9 0.06 [0-14 yds] / **1 1 8 0** |

### Week 9: GB at NE (2026_09_GB_NE)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NE win chance | 56% | 59% | 62% | lost |
| score NE-GB | 25.9-23.8 | 23.8-21.1 | spread +3.0, total 44.5 | 27-45 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NE | 40 [34-44] / **46** | 26 [21-31] / **16** | 365 [310-415] / **387.0** | 2.4 [1-3] / **4.0** | 1.1 [0-2] / **4.0** |
| GB | 41 [36-46] / **33** | 21 [16-25] / **32** | 351 [297-402] / **478.0** | 2.8 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NE | Drake Maye | QB1 | 100% | 22.9 33.6 252 1.7 0.7 [206-300 yds] / **21 38 299 3 3** | 5.1 22 0.27 [9-33 yds] / **1 3 0** |  |
| NE | Rhamondre Stevenson | RB1 | 95% |  | 14.4 62 0.54 [36-82 yds] / **6 32 0** | 4.5 3.4 27 0.20 [9-38 yds] / **4 3 46 1** |
| NE | Corey Kiner | RB2 | 97% |  | 6.7 29 0.23 [10-40 yds] / **8 55 1** | 0.7 0.5 4 0.03 [0-4 yds] / **0 0 0 0** |
| NE | Lan Larison | RB3 | 100% |  | 1.2 5 0.05 [0-5 yds] / **1 4 0** | 0.7 0.5 4 0.03 [0-3 yds] / **1 0 0 0** |
| NE | Efton Chism III | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.4 3.5 47 0.32 [21-66 yds] / **5 5 49 1** |
| NE | DeMario Douglas | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.2 3.9 52 0.32 [24-71 yds] / **9 5 102 0** |
| NE | Kyle Williams | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 27 0.13 [5-39 yds] / **2 0 0 0** |
| NE | Mack Hollins | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.3 28 0.17 [6-42 yds] / **6 3 36 1** |
| NE | Eli Raridon | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.6 36 0.26 [16-52 yds] / **6 3 52 0** |
| NE | Hunter Henry | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.9 27 0.17 [8-39 yds] / **3 3 35 0** |
| GB | Jordan Love | QB1 | 100% | 23.5 35.8 263 1.7 0.8 [216-313 yds] / **23 29 372 3 0** | 2.8 9 0.09 [0-14 yds] / **1 13 1** |  |
| GB | Josh Jacobs | RB1 | 96% |  | 11.6 50 0.42 [26-68 yds] / **4 5 0** | 4.5 3.3 25 0.16 [8-36 yds] / **0 0 0 0** |
| GB | Pierre Strong | RB2 | 95% |  | 3.6 16 0.15 [2-21 yds] / **8 22 0** | 2.2 1.7 12 0.09 [0-19 yds] / **2 2 11 0** |
| GB | Kaleb Johnson | RB3 | 100% |  | 2.8 11 0.09 [0-16 yds] / **14 68 1** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| GB | Matthew Golden | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 9.2 5.8 77 0.49 [46-102 yds] / **10 10 164 1** |
| GB | Christian Watson | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 7.2 4.4 59 0.38 [30-81 yds] / **8 7 171 1** |
| GB | Savion Williams | WR3 | 97% |  | 0.9 4 0.06 [0-6 yds] / **3 13 0** | 3.3 2.1 25 0.13 [4-39 yds] / **4 3 25 1** |
| GB | Bo Melton | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.7 9 0.05 [0-10 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 98% |  | 0.1 1 0.02 [0-0 yds] / **2 8 0** | 6.2 4.4 45 0.29 [20-64 yds] / **3 1 1 0** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 9 0.07 [0-14 yds] / **0 0 0 0** |
| GB | Jonnu Smith | TE3 | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 9 0.06 [0-15 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Tommy DeVito (NE QB: 3 att, 0 car, 0 tgt, 21 yds)

### Week 9: LV at SF (2026_09_LV_SF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SF win chance | 72% | 72% | 77% | won |
| score SF-LV | 28.8-20.9 | 29.2-21.0 | spread +8.5, total 51.5 | 38-17 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SF | 37 [32-42] / **30** | 26 [21-30] / **40** | 387 [334-439] / **417.0** | 1.9 [1-3] / **1.0** | 0.9 [0-1] / **1.0** |
| LV | 41 [36-46] / **32** | 21 [16-25] / **15** | 324 [272-374] / **240.0** | 3.2 [2-4] / **0.0** | 1.3 [0-2] / **5.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SF | Brock Purdy | QB1 | 100% | 23.5 32.8 265 2.0 0.5 [220-312 yds] / **17 25 232 2 1** | 5.4 22 0.19 [9-31 yds] / **7 40 1** |  |
| SF | Christian McCaffrey | RB1 | 96% |  | 12.4 58 0.50 [30-81 yds] / **18 68 1** | 6.4 5.0 41 0.34 [16-59 yds] / **3 2 19 1** |
| SF | Kaelon Black | RB2 | 96% |  | 8.0 36 0.31 [14-51 yds] / **11 70 0** | 1.7 1.4 12 0.10 [0-17 yds] / **0 0 0 0** |
| SF | Jordan James | RB3 | 100% |  | 1.6 7 0.06 [0-8 yds] / **3 11 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 4 0** | 1.5 1.2 10 0.08 [0-13 yds] / **0 0 0 0** |
| SF | Jordan Watkins | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 3.1 44 0.37 [17-64 yds] / **4 4 86 1** |
| SF | Brandin Cooks | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 33 0.23 [9-51 yds] / **2 2 25 0** |
| SF | Demarcus Robinson | WR3 | 75% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.2 30 0.18 [7-44 yds] / **4 3 22 0** |
| SF | Jacob Cowing | WR4 | 100% |  | 0.5 3 0.03 [0-2 yds] / **0 0 0** | 1.9 1.3 17 0.12 [0-25 yds] / **1 1 5 0** |
| SF | Brandon Aiyuk (expected, did not play) | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **did not play** | 1.1 0.8 10 0.07 [0-13 yds] / **did not play** |
| SF | George Kittle | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.6 6.4 71 0.54 [41-96 yds] / **7 4 58 0** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.10 [0-19 yds] / **1 0 0 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 4 0.04 [0-1 yds] / **0 0 0 0** |
| LV | Kirk Cousins | QB1 | 100% | 23.8 35.8 245 1.4 0.8 [198-292 yds] / **22 32 216 1 3** | 2.4 7 0.08 [0-11 yds] / **2 0 1** |  |
| LV | Ashton Jeanty | RB1 | 96% |  | 9.7 40 0.35 [18-54 yds] / **6 25 0** | 5.2 3.8 28 0.17 [11-41 yds] / **7 5 -5 0** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 7.7 33 0.25 [12-45 yds] / **6 -3 0** | 1.5 1.1 8 0.04 [0-11 yds] / **0 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.8 7 0.07 [0-9 yds] / **0 0 0** | 0.9 0.6 5 0.02 [0-6 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.4 2 0.01 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| LV | Tre Tucker | WR1 | 96% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 6.2 3.9 49 0.27 [22-69 yds] / **8 4 55 0** |
| LV | Jalen Nailor | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.7 36 0.18 [12-53 yds] / **4 2 9 0** |
| LV | Jack Bech | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.2 26 0.13 [5-40 yds] / **2 1 9 0** |
| LV | Cody White (expected, did not play) | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 1.4 0.9 10 0.05 [0-14 yds] / **did not play** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.04 [0-6 yds] / **0 0 0 0** |
| LV | Brock Bowers | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 8.5 6.0 59 0.35 [32-79 yds] / **8 7 111 1** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.7 26 0.16 [7-37 yds] / **3 3 37 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.04 [0-12 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Mac Jones (SF QB: 0 att, 3 car, 0 tgt, -3 yds)

### Week 9: TB at CHI (2026_09_TB_CHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CHI win chance | 65% | 67% | 71% | won |
| score CHI-TB | 24.4-19.5 | 27.3-22.0 | spread +6.5, total 47.5 | 27-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CHI | 36 [31-41] / **41** | 25 [21-30] / **20** | 350 [300-400] / **353.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **5.0** |
| TB | 32 [27-36] / **36** | 30 [25-34] / **28** | 306 [257-355] / **352.0** | 2.3 [1-3] / **4.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CHI | Caleb Williams | QB1 | 100% | 21.5 31.6 243 1.6 0.6 [196-289 yds] / **22 37 279 2 4** | 4.7 18 0.21 [6-28 yds] / **5 16 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 16.0 69 0.58 [41-89 yds] / **12 31 0** | 3.7 2.8 22 0.15 [6-33 yds] / **1 0 0 0** |
| CHI | Roschon Johnson | RB2 | 96% |  | 4.9 21 0.15 [4-28 yds] / **0 0 0** | 1.5 1.2 9 0.05 [0-13 yds] / **0 0 0 0** |
| CHI | Rome Odunze | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.1 56 0.38 [28-79 yds] / **7 4 60 1** |
| CHI | Kalif Raymond | WR2 | 95% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 4.0 2.6 36 0.22 [12-52 yds] / **7 4 32 0** |
| CHI | Luther Burden III | WR3 | 98% |  | 0.8 4 0.06 [0-5 yds] / **0 0 0** | 6.2 4.1 51 0.31 [23-71 yds] / **10 7 97 1** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-9 yds] / **2 1 13 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.04 [0-7 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.2 5.2 54 0.37 [29-73 yds] / **6 4 54 0** |
| CHI | Sam Roush | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 10 0.09 [0-16 yds] / **2 2 23 0** |
| CHI | Stephen Carlson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 5 0.04 [0-5 yds] / **0 0 0 0** |
| TB | Baker Mayfield | QB1 | 100% | 16.7 26.7 184 1.0 0.7 [142-224 yds] / **18 32 243 0 2** | 3.8 18 0.14 [5-26 yds] / **1 0 0** |  |
| TB | Bucky Irving | RB1 | 97% |  | 15.9 66 0.45 [39-86 yds] / **20 97 2** | 2.5 1.8 14 0.06 [1-20 yds] / **5 4 28 0** |
| TB | Kenny Gainwell | RB2 | 96% |  | 7.5 31 0.20 [10-44 yds] / **5 16 0** | 2.2 1.5 11 0.08 [0-16 yds] / **3 3 60 0** |
| TB | Sean Tucker | RB3 | 100% |  | 2.8 12 0.08 [0-16 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| TB | Emeka Egbuka | WR1 | 86% |  | 0.3 2 0.03 [0-0 yds] / **1 1 0** | 6.3 3.8 51 0.30 [25-72 yds] / **5 3 38 0** |
| TB | Chris Godwin Jr. | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **1 12 0** | 4.7 2.8 37 0.23 [15-54 yds] / **3 2 16 0** |
| TB | Ted Hurst III | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 1.9 22 0.11 [3-34 yds] / **1 0 0 0** |
| TB | Tez Johnson | WR4 | 100% |  | 0.4 2 0.01 [0-1 yds] / **0 0 0** | 1.3 0.8 10 0.05 [0-14 yds] / **5 2 76 0** |
| TB | Cade Otton | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.9 28 0.17 [10-41 yds] / **8 4 25 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 7 0.04 [0-11 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Salvon Ahmed (CHI RB: 0 att, 5 car, 0 tgt, 25 yds)

### Week 9: BUF at MIN (2026_09_BUF_MIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| MIN win chance | 35% | 42% | 38% | lost |
| score MIN-BUF | 20.7-25.6 | 21.4-23.8 | spread -3.0, total 45.5 | 6-23 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| MIN | 39 [33-43] / **33** | 23 [19-28] / **12** | 319 [269-369] / **178.0** | 3.0 [2-4] / **2.0** | 1.4 [0-2] / **3.0** |
| BUF | 36 [31-40] / **36** | 28 [23-32] / **40** | 357 [306-407] / **342.0** | 2.0 [1-3] / **4.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| MIN | Carson Wentz | QB1 | 100% | 21.0 32.8 229 1.3 0.9 [187-273 yds] / **8 25 81 0 2** | 3.3 14 0.14 [3-21 yds] / **1 0 0** |  |
| MIN | Aaron Jones | RB1 | 96% |  | 11.5 46 0.35 [23-62 yds] / **5 16 0** | 3.2 2.3 17 0.08 [5-26 yds] / **1 1 5 0** |
| MIN | Jordan Mason | RB2 | 96% |  | 8.5 35 0.27 [15-52 yds] / **6 35 0** | 1.7 1.3 10 0.05 [0-15 yds] / **3 2 7 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.9 4 0.03 [0-3 yds] / **0 0 0** | 0.7 0.5 4 0.02 [0-3 yds] / **1 1 2 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| MIN | Jordan Addison | WR1 | 96% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 7.4 4.6 60 0.34 [30-83 yds] / **3 2 28 0** |
| MIN | Justin Jefferson | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.3 5.0 64 0.35 [37-87 yds] / **11 3 58 0** |
| MIN | Tai Felton | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.1 13 0.05 [0-20 yds] / **0 0 0 0** |
| MIN | Myles Price | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-9 yds] / **4 1 6 0** |
| MIN | T.J. Hockenson | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 4.3 42 0.27 [22-57 yds] / **7 4 33 0** |
| MIN | Ben Yurosek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 11 0.05 [0-16 yds] / **0 0 0 0** |
| MIN | Gavin Bartholomew | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 11 0.07 [0-17 yds] / **0 0 0 0** |
| BUF | Josh Allen | QB1 | 100% | 20.5 30.5 231 1.5 0.6 [190-277 yds] / **21 31 234 1 1** | 7.3 32 0.46 [15-43 yds] / **6 15 0** |  |
| BUF | James Cook | RB1 | 96% |  | 16.6 73 0.53 [47-93 yds] / **31 107 1** | 3.0 2.3 18 0.12 [3-26 yds] / **1 0 0 0** |
| BUF | Ty Johnson | RB2 | 96% |  | 2.5 11 0.10 [0-14 yds] / **1 1 0** | 2.4 1.9 14 0.10 [0-22 yds] / **2 2 36 0** |
| BUF | Ray Davis | RB3 | 100% |  | 2.3 10 0.07 [0-13 yds] / **2 2 0** | 0.6 0.4 4 0.02 [0-1 yds] / **1 0 0 0** |
| BUF | Keon Coleman | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.2 45 0.32 [21-62 yds] / **6 3 17 0** |
| BUF | Khalil Shakir | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 3.8 52 0.36 [25-72 yds] / **4 4 58 0** |
| BUF | DJ Moore | WR3 | 97% |  | 0.6 3 0.03 [0-4 yds] / **1 11 0** | 5.2 3.4 42 0.22 [18-61 yds] / **5 3 25 0** |
| BUF | Greg Dortch | WR4 | 100% |  | 0.5 3 0.04 [0-2 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-4 yds] / **0 0 0 0** |
| BUF | Dawson Knox | TE1 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.0 2.1 22 0.15 [6-32 yds] / **5 4 37 0** |
| BUF | Dalton Kincaid | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.6 25 0.20 [7-37 yds] / **3 3 28 0** |

Played but not expected by the model (3+ attempts / carries / targets): Kyle Allen (BUF QB: 0 att, 3 car, 0 tgt, -2 yds), Max Brosmer (MIN QB: 7 att, 0 car, 0 tgt, 58 yds)

### Week 10: WAS at NYG (2026_10_WAS_NYG)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYG win chance | 48% | 53% | 53% | lost |
| score NYG-WAS | 21.4-22.1 | 20.7-19.8 | spread +1.5, total 40.5 | 21-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYG | 35 [30-40] / **40** | 26 [21-31] / **26** | 325 [273-375] / **400.0** | 2.6 [1-4] / **1.0** | 1.2 [0-2] / **2.0** |
| WAS | 37 [31-42] / **39** | 26 [21-31] / **30** | 332 [286-381] / **342.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYG | J.J. McCarthy | QB1 | 100% | 20.0 30.3 218 1.2 0.7 [177-260 yds] / **23 36 293 1 1** | 3.8 15 0.15 [4-23 yds] / **6 34 0** |  |
| NYG | Devin Singletary | RB1 | 96% |  | 9.0 38 0.29 [17-52 yds] / **1 3 0** | 2.4 1.8 14 0.07 [0-21 yds] / **0 0 0 0** |
| NYG | Cam Skattebo | RB2 | 97% |  | 12.5 53 0.38 [28-72 yds] / **18 78 2** | 2.3 1.7 14 0.08 [0-20 yds] / **4 3 44 0** |
| NYG | Gregory Desrosiers | RB3 | 100% |  | 1.9 8 0.06 [0-11 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.02 [0-4 yds] / **0 0 0 0** |
| NYG | Malachi Fields | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.8 38 0.22 [14-57 yds] / **4 3 62 0** |
| NYG | Malik Nabers | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.7 61 0.35 [33-83 yds] / **7 5 44 0** |
| NYG | Darnell Mooney | WR3 | 97% |  | 0.5 3 0.03 [0-1 yds] / **0 0 0** | 3.2 2.0 24 0.13 [6-36 yds] / **5 2 8 0** |
| NYG | Jalin Hyatt | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-3 yds] / **0 0 0 0** |
| NYG | Charlie Jones | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.04 [0-6 yds] / **0 0 0 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.6 46 0.28 [25-63 yds] / **11 9 127 1** |
| NYG | Chris Manhertz | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.9 8 0.05 [0-12 yds] / **0 0 0 0** |
| NYG | Theo Johnson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.07 [0-16 yds] / **3 1 8 0** |
| WAS | Jayden Daniels | QB1 | 100% | 19.8 30.3 217 1.3 0.7 [176-255 yds] / **23 33 249 3 2** | 6.3 31 0.21 [16-42 yds] / **11 28 0** |  |
| WAS | Rachaad White | RB1 | 96% |  | 11.2 47 0.41 [23-64 yds] / **11 47 0** | 3.0 2.3 17 0.10 [4-26 yds] / **2 1 5 0** |
| WAS | Austin Ekeler | RB2 | 96% |  | 8.2 35 0.30 [15-48 yds] / **9 26 0** | 1.9 1.4 11 0.08 [0-16 yds] / **4 4 26 0** |
| WAS | Robert Henry Jr. | RB3 | 100% |  | 2.4 11 0.08 [0-15 yds] / **2 4 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| WAS | Antonio Williams | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.4 45 0.27 [20-64 yds] / **2 2 42 1** |
| WAS | Stefon Diggs | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.9 3.6 48 0.26 [21-69 yds] / **10 6 83 1** |
| WAS | Treylon Burks | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.5 30 0.16 [8-45 yds] / **3 2 27 0** |
| WAS | Van Jefferson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.3 15 0.08 [0-22 yds] / **0 0 0 0** |
| WAS | Luke McCaffrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-5 yds] / **0 0 0 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.7 39 0.27 [17-55 yds] / **8 4 24 0** |
| WAS | Ben Sinnott | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 8 0.05 [0-12 yds] / **4 4 42 1** |
| WAS | John Bates | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.07 [0-14 yds] / **0 0 0 0** |

### Week 10: NE at DET (2026_10_NE_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 53% | 56% | 57% | won |
| score DET-NE | 26.6-25.5 | 27.1-24.7 | spread +2.5, total 50.5 | 35-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 39 [33-44] / **34** | 25 [20-29] / **31** | 377 [324-429] / **496.0** | 2.3 [1-3] / **2.0** | 1.2 [0-2] / **2.0** |
| NE | 40 [35-45] / **36** | 24 [19-29] / **21** | 365 [308-419] / **152.0** | 2.4 [1-3] / **5.0** | 1.3 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 23.8 35.1 270 2.0 0.7 [223-319 yds] / **20 31 303 3 2** | 2.5 6 0.07 [0-9 yds] / **1 3 0** |  |
| DET | Jahmyr Gibbs | RB1 | 96% |  | 19.1 85 0.71 [54-108 yds] / **22 153 2** | 5.5 4.2 32 0.27 [11-47 yds] / **8 7 99 0** |
| DET | Sione Vaki | RB2 | 66% |  | 4.1 20 0.18 [2-27 yds] / **6 28 0** | 1.5 1.2 9 0.08 [0-13 yds] / **1 1 17 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 1.1 5 0.04 [0-2 yds] / **2 9 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 7.1 4.5 61 0.45 [30-84 yds] / **7 4 50 0** |
| DET | Amon-Ra St. Brown | WR2 | 75% |  | 0.5 3 0.04 [0-0 yds] / **0 0 0** | 9.9 6.3 89 0.58 [52-119 yds] / **5 4 98 2** |
| DET | Isaac TeSlaa | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.4 29 0.19 [7-45 yds] / **5 2 19 1** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.04 [0-0 yds] / **0 0 0 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 6 0.04 [0-4 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 7.2 5.3 55 0.43 [29-75 yds] / **4 1 16 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.10 [0-21 yds] / **2 2 11 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.06 [0-13 yds] / **0 0 0 0** |
| NE | Drake Maye | QB1 | 100% | 22.7 33.9 259 1.7 0.7 [209-309 yds] / **3 4 48 0 0** | 4.9 23 0.23 [9-34 yds] / **1 11 0** |  |
| NE | Rhamondre Stevenson | RB1 | 67% |  | 12.1 52 0.50 [27-69 yds] / **6 4 0** | 3.9 3.0 22 0.17 [5-31 yds] / **1 1 1 0** |
| NE | Corey Kiner | RB2 | 96% |  | 9.6 42 0.34 [14-58 yds] / **10 25 0** | 0.6 0.4 4 0.03 [0-2 yds] / **0 0 0 0** |
| NE | Lan Larison | RB3 | 100% |  | 2.0 8 0.07 [0-9 yds] / **1 2 0** | 0.8 0.6 5 0.03 [0-4 yds] / **3 2 15 1** |
| NE | Reggie Gilliam | FB | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 5 0.04 [0-5 yds] / **1 1 6 0** |
| NE | A.J. Brown | WR1 | 75% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 7.5 4.8 66 0.48 [33-94 yds] / **6 2 27 0** |
| NE | DeMario Douglas | WR2 | 96% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.2 4.0 54 0.35 [25-75 yds] / **3 1 4 0** |
| NE | Mack Hollins | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.5 3.5 44 0.26 [16-62 yds] / **6 5 48 0** |
| NE | Kyle Williams | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.9 1.2 15 0.09 [0-22 yds] / **1 0 0 0** |
| NE | Efton Chism III | WR5 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 2.8 1.8 22 0.15 [0-32 yds] / **1 0 0 0** |
| NE | Eli Raridon | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.4 34 0.22 [13-49 yds] / **1 1 6 0** |
| NE | Hunter Henry | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.4 23 0.16 [4-33 yds] / **3 2 22 0** |
| NE | Cameron Latu | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Joshua Dobbs (DET QB: 1 att, 3 car, 0 tgt, 5 yds), Tommy DeVito (NE QB: 24 att, 4 car, 0 tgt, 100 yds)

### Week 10: BUF at NYJ (2026_10_BUF_NYJ)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYJ win chance | 30% | 26% | 20% | lost |
| score NYJ-BUF | 21.4-28.3 | 20.8-29.4 | spread -8.5, total 50.5 | 12-31 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYJ | 38 [33-44] / **48** | 24 [20-29] / **23** | 327 [276-380] / **376.0** | 3.0 [2-4] / **4.0** | 1.3 [0-2] / **3.0** |
| BUF | 35 [29-40] / **22** | 27 [23-32] / **29** | 384 [332-436] / **392.0** | 1.8 [1-3] / **1.0** | 1.0 [0-1] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYJ | Geno Smith | QB1 | 100% | 21.5 33.1 232 1.3 0.8 [187-278 yds] / **13 21 148 0 0** | 2.9 11 0.12 [2-18 yds] / **0 0 0** |  |
| NYJ | Braelon Allen | RB1 | 96% |  | 9.7 39 0.30 [18-53 yds] / **8 40 0** | 3.0 2.2 17 0.09 [4-24 yds] / **1 1 6 0** |
| NYJ | Breece Hall | RB2 | 96% |  | 9.6 41 0.32 [19-57 yds] / **11 41 0** | 3.2 2.3 18 0.12 [3-26 yds] / **4 4 67 0** |
| NYJ | Garrett Wilson | WR1 | 84% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.5 4.7 63 0.38 [34-86 yds] / **14 7 106 0** |
| NYJ | Omar Cooper Jr. | WR2 | 86% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.2 3.8 50 0.27 [23-71 yds] / **0 0 0 0** |
| NYJ | Adonai Mitchell | WR3 | 86% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.9 3.6 43 0.23 [18-61 yds] / **8 3 59 0** |
| NYJ | Isaiah Williams | WR4 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 1.3 0.8 9 0.04 [0-13 yds] / **7 4 24 0** |
| NYJ | Malik McClain | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.3 4 0.02 [0-0 yds] / **0 0 0 0** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 3.0 30 0.19 [10-44 yds] / **4 4 20 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.5 15 0.07 [0-23 yds] / **2 1 3 0** |
| BUF | Josh Allen | QB1 | 100% | 21.1 30.4 253 1.9 0.6 [205-300 yds] / **11 21 196 1 1** | 6.7 29 0.44 [14-41 yds] / **5 5 2** |  |
| BUF | James Cook | RB1 | 97% |  | 17.5 83 0.61 [53-106 yds] / **18 157 1** | 2.6 2.0 18 0.15 [0-26 yds] / **1 0 0 0** |
| BUF | Ty Johnson | RB2 | 96% |  | 1.8 8 0.06 [0-11 yds] / **0 0 0** | 2.4 1.9 15 0.14 [0-21 yds] / **1 1 4 0** |
| BUF | Ray Davis | RB3 | 100% |  | 1.9 9 0.05 [0-12 yds] / **3 8 0** | 0.6 0.5 4 0.02 [0-2 yds] / **0 0 0 0** |
| BUF | Keon Coleman | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.2 46 0.37 [18-66 yds] / **3 1 11 0** |
| BUF | Khalil Shakir | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **3 29 0** | 5.0 3.2 48 0.37 [20-69 yds] / **3 2 26 0** |
| BUF | DJ Moore | WR3 | 97% |  | 0.6 3 0.04 [0-3 yds] / **1 4 0** | 5.0 3.3 45 0.30 [16-65 yds] / **6 4 90 1** |
| BUF | Skyler Bell | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 12 0.07 [0-17 yds] / **0 0 0 0** |
| BUF | Greg Dortch | WR5 | 100% |  | 0.6 4 0.04 [0-3 yds] / **0 0 0** | 1.2 0.7 9 0.06 [0-13 yds] / **1 0 0 0** |
| BUF | Dawson Knox | TE1 | 98% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.4 27 0.20 [7-39 yds] / **3 1 7 0** |
| BUF | Dalton Kincaid | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.4 25 0.18 [5-38 yds] / **3 2 58 0** |

Played but not expected by the model (3+ attempts / carries / targets): Cade Klubnik (NYJ QB: 20 att, 3 car, 0 tgt, 163 yds)

### Week 10: CAR at NO (2026_10_CAR_NO)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NO win chance | 55% | 56% | 50% | lost |
| score NO-CAR | 25.0-23.5 | 25.5-23.4 | spread +1.5, total 48.5 | 17-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NO | 39 [33-43] / **43** | 25 [21-30] / **23** | 356 [304-405] / **222.0** | 2.6 [1-4] / **3.0** | 1.2 [0-2] / **2.0** |
| CAR | 39 [34-44] / **34** | 24 [20-29] / **32** | 348 [296-401] / **283.0** | 2.7 [1-4] / **3.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NO | Tyler Shough | QB1 | 100% | 22.4 33.2 249 1.6 0.7 [203-298 yds] / **25 35 187 1 1** | 5.0 20 0.29 [7-28 yds] / **6 25 0** |  |
| NO | Alvin Kamara | RB1 | 96% |  | 6.7 29 0.22 [10-41 yds] / **2 4 1** | 3.8 2.8 21 0.14 [5-30 yds] / **4 3 10 1** |
| NO | Audric Estime | RB2 | 96% |  | 9.0 38 0.27 [18-51 yds] / **7 6 0** | 1.9 1.5 11 0.08 [0-16 yds] / **1 1 5 0** |
| NO | Travis Etienne | RB3 | 100% |  | 5.9 25 0.19 [5-37 yds] / **8 14 0** | 1.9 1.5 11 0.08 [0-17 yds] / **5 3 20 0** |
| NO | Devaughn Vele | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.1 3.9 53 0.35 [25-71 yds] / **2 2 14 0** |
| NO | Chris Olave | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.5 5.4 72 0.44 [40-97 yds] / **4 3 30 0** |
| NO | Bryce Lance | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.0 24 0.15 [4-34 yds] / **0 0 0 0** |
| NO | Jordyn Tyson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.2 15 0.10 [0-22 yds] / **13 11 80 0** |
| NO | Barion Brown | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-9 yds] / **0 0 0 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 30 0.18 [11-43 yds] / **3 2 28 0** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.5 14 0.10 [0-22 yds] / **1 0 0 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.06 [0-12 yds] / **0 0 0 0** |
| CAR | Bryce Young | QB1 | 100% | 21.9 33.7 246 1.5 0.8 [201-292 yds] / **17 30 200 0 0** | 3.6 15 0.11 [5-23 yds] / **1 1 0** |  |
| CAR | Chuba Hubbard | RB1 | 96% |  | 16.7 71 0.63 [45-95 yds] / **27 92 2** | 4.3 3.2 24 0.15 [8-35 yds] / **5 5 80 0** |
| CAR | Trevor Etienne | RB2 | 97% |  | 3.0 13 0.09 [0-17 yds] / **3 1 0** | 0.7 0.5 4 0.03 [0-4 yds] / **2 2 9 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 1.8 7 0.06 [0-8 yds] / **0 0 0** | 0.2 0.1 1 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.0 5.1 69 0.43 [39-94 yds] / **7 3 35 0** |
| CAR | Jalen Coker | WR2 | 96% |  | 0.3 1 0.01 [0-0 yds] / **1 3 0** | 6.5 3.9 52 0.31 [26-72 yds] / **4 0 0 0** |
| CAR | Xavier Legette | WR3 | 85% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.1 26 0.15 [6-41 yds] / **0 0 0 0** |
| CAR | John Metchie III | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.1 13 0.07 [0-21 yds] / **1 1 4 0** |
| CAR | Brycen Tremayne | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 12 0.07 [0-17 yds] / **0 0 0 0** |
| CAR | Tommy Tremble | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.8 28 0.18 [9-41 yds] / **5 4 48 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.3 22 0.15 [4-34 yds] / **4 2 24 0** |

### Week 10: HOU at CLE (2026_10_HOU_CLE)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CLE win chance | 45% | 32% | 36% | won |
| score CLE-HOU | 21.1-23.1 | 17.6-23.5 | spread -4.5, total 40.5 | 27-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CLE | 40 [34-45] / **46** | 25 [20-29] / **22** | 319 [269-374] / **380.0** | 3.2 [2-4] / **4.0** | 1.4 [0-2] / **1.0** |
| HOU | 38 [33-43] / **42** | 23 [19-28] / **24** | 333 [279-385] / **290.0** | 2.7 [1-4] / **1.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CLE | Deshaun Watson | QB1 | 100% | 21.4 33.1 224 1.2 0.8 [179-271 yds] / **25 40 312 0 1** | 5.1 21 0.18 [8-31 yds] / **8 49 1** |  |
| CLE | Dylan Sampson | RB1 | 95% |  | 5.9 24 0.17 [8-33 yds] / **4 6 0** | 4.2 3.1 23 0.13 [8-34 yds] / **6 4 31 0** |
| CLE | Quinshon Judkins | RB2 | 95% |  | 11.6 46 0.35 [24-62 yds] / **10 38 1** | 2.7 2.0 14 0.10 [1-22 yds] / **5 3 33 0** |
| CLE | Jaleel McLaughlin | RB3 | 100% |  | 2.4 10 0.07 [0-13 yds] / **0 0 0** | 0.9 0.7 5 0.03 [0-7 yds] / **0 0 0 0** |
| CLE | Denzel Boston | WR1 | 75% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.4 57 0.31 [28-79 yds] / **2 1 16 0** |
| CLE | KC Concepcion | WR2 | 97% |  | 0.9 4 0.06 [0-6 yds] / **1 6 1** | 6.6 4.0 51 0.26 [24-71 yds] / **8 3 21 0** |
| CLE | Jerry Jeudy | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.7 31 0.14 [10-46 yds] / **4 2 74 0** |
| CLE | Tylan Wallace | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-3 yds] / **2 2 9 0** |
| CLE | Harold Fannin Jr. | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.6 4.6 44 0.26 [23-62 yds] / **9 7 91 0** |
| CLE | Blake Whiteheart | TE2 | 100% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-9 yds] / **1 0 0 0** |
| HOU | C.J. Stroud | QB1 | 100% | 21.4 32.9 237 1.4 0.8 [193-282 yds] / **20 38 211 3 1** | 4.0 15 0.13 [4-22 yds] / **3 20 0** |  |
| HOU | Woody Marks | RB1 | 96% |  | 13.4 57 0.47 [32-76 yds] / **12 50 0** | 3.3 2.5 19 0.11 [5-27 yds] / **1 1 15 0** |
| HOU | Emari Demercado | RB2 | 96% |  | 4.6 20 0.15 [4-28 yds] / **7 16 0** | 1.2 0.9 7 0.05 [0-10 yds] / **2 1 -1 0** |
| HOU | Dare Ogunbowale | RB3 | 100% |  | 1.0 4 0.03 [0-2 yds] / **1 2 0** | 0.7 0.5 4 0.03 [0-5 yds] / **1 1 13 0** |
| HOU | Nico Collins | WR1 | 96% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.8 4.2 56 0.36 [26-79 yds] / **16 9 94 1** |
| HOU | Xavier Hutchinson | WR2 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 5.8 3.6 48 0.29 [21-70 yds] / **9 4 58 1** |
| HOU | Tank Dell | WR3 | 97% |  | 0.4 2 0.02 [0-0 yds] / **1 0 0** | 4.7 2.9 35 0.18 [11-50 yds] / **4 3 21 0** |
| HOU | Kayshon Boutte | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 15 0.07 [0-22 yds] / **1 0 0 0** |
| HOU | Nikko Remigio | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.5 0.3 3 0.03 [0-0 yds] / **0 0 0 0** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.7 4.1 41 0.23 [19-57 yds] / **2 1 11 1** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 11 0.08 [0-18 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Malachi Corley (CLE WR: 0 att, 0 car, 3 tgt, 37 yds)

### Week 10: JAX at TEN (2026_10_JAX_TEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| TEN win chance | 29% | 26% | 17% | lost |
| score TEN-JAX | 19.8-26.9 | 18.9-27.6 | spread -10.5, total 45.5 | 23-40 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| TEN | 38 [33-43] / **43** | 25 [20-29] / **17** | 313 [256-370] / **327.0** | 3.3 [2-5] / **1.0** | 1.3 [0-2] / **1.0** |
| JAX | 35 [30-40] / **37** | 26 [22-31] / **36** | 374 [322-426] / **459.0** | 1.9 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| TEN | Cam Ward | QB1 | 100% | 20.4 31.9 217 1.1 0.8 [170-262 yds] / **28 39 231 2 1** | 3.8 16 0.17 [5-25 yds] / **3 39 0** |  |
| TEN | Tony Pollard | RB1 | 96% |  | 17.6 72 0.52 [46-92 yds] / **9 33 0** | 3.7 2.7 20 0.09 [6-30 yds] / **9 8 66 1** |
| TEN | Tyjae Spears | RB2 | 72% |  | 4.4 18 0.14 [2-24 yds] / **4 28 0** | 3.4 2.5 19 0.11 [6-27 yds] / **1 1 0 0** |
| TEN | Julius Chestnut (expected, did not play) | RB3 | 100% |  | 1.1 4 0.03 [0-3 yds] / **did not play** | 0.2 0.1 1 0.01 [0-0 yds] / **did not play** |
| TEN | Wan'Dale Robinson | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 7.8 4.7 59 0.33 [32-81 yds] / **4 3 10 0** |
| TEN | Elic Ayomanor | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 2.9 37 0.18 [15-53 yds] / **10 5 79 0** |
| TEN | Chimere Dike | WR3 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 5 0** | 3.9 2.4 28 0.12 [8-43 yds] / **3 2 16 0** |
| TEN | Calvin Ridley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.2 14 0.06 [0-20 yds] / **0 0 0 0** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.4 34 0.19 [15-49 yds] / **4 4 23 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 13 0.07 [0-20 yds] / **3 2 6 1** |
| JAX | Trevor Lawrence | QB1 | 100% | 21.1 30.9 255 1.8 0.6 [207-304 yds] / **25 35 352 3 1** | 4.6 17 0.23 [5-26 yds] / **4 27 0** |  |
| JAX | Bhayshul Tuten | RB1 | 97% |  | 12.9 58 0.47 [31-79 yds] / **26 88 1** | 2.2 1.7 14 0.11 [0-20 yds] / **4 3 25 0** |
| JAX | Chris Rodriguez Jr. | RB2 | 96% |  | 6.9 32 0.24 [10-47 yds] / **4 5 0** | 1.4 1.1 9 0.07 [0-12 yds] / **0 0 0 0** |
| JAX | Parker Washington | WR1 | 97% |  | 0.2 2 0.01 [0-0 yds] / **0 0 0** | 6.9 4.5 66 0.46 [32-91 yds] / **9 7 152 1** |
| JAX | Jakobi Meyers | WR2 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 0 0** | 5.5 3.5 50 0.37 [21-71 yds] / **6 3 34 0** |
| JAX | Josh Cameron | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.0 26 0.17 [5-39 yds] / **3 3 67 1** |
| JAX | Brian Thomas Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 16 0.11 [0-23 yds] / **4 3 29 0** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.2 1 0.02 [0-0 yds] / **1 3 0** | 1.3 0.8 12 0.08 [0-16 yds] / **2 2 16 0** |
| JAX | Brenton Strange | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.7 39 0.31 [16-56 yds] / **3 2 9 1** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 14 0.11 [0-21 yds] / **2 1 12 0** |

Played but not expected by the model (3+ attempts / carries / targets): Xavier Restrepo (TEN WR: 0 att, 0 car, 3 tgt, 31 yds)

### Week 10: KC at ATL (2026_10_KC_ATL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ATL win chance | 39% | 40% | 39% | lost |
| score ATL-KC | 21.8-26.3 | 22.3-26.0 | spread -3.0, total 47.5 | 13-35 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ATL | 37 [32-42] / **48** | 26 [21-30] / **20** | 329 [281-380] / **370.0** | 2.8 [2-4] / **3.0** | 1.3 [0-2] / **2.0** |
| KC | 37 [33-42] / **38** | 25 [20-30] / **27** | 367 [310-423] / **461.0** | 2.1 [1-3] / **1.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ATL | Michael Penix Jr. | QB1 | 100% | 20.6 31.7 224 1.3 0.8 [182-268 yds] / **23 43 286 0 1** | 4.4 19 0.13 [6-27 yds] / **4 29 0** |  |
| ATL | Bijan Robinson | RB1 | 96% |  | 18.2 75 0.58 [47-100 yds] / **16 71 1** | 4.9 3.6 27 0.17 [12-38 yds] / **5 4 6 0** |
| ATL | Khalil Herbert | RB2 | 96% |  | 3.5 15 0.12 [0-20 yds] / **0 0 0** | 1.7 1.3 9 0.05 [0-15 yds] / **3 2 7 0** |
| ATL | Drake London | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 8.5 5.2 68 0.39 [37-91 yds] / **12 6 109 0** |
| ATL | Jahan Dotson | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.7 2.9 39 0.24 [16-56 yds] / **6 3 63 0** |
| ATL | Olamide Zaccheaus | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.0 24 0.12 [5-36 yds] / **4 2 17 0** |
| ATL | Chris Blair | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-9 yds] / **4 1 26 0** |
| ATL | Beaux Collins | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-6 yds] / **2 0 0 0** |
| ATL | Kyle Pitts | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.7 37 0.24 [16-52 yds] / **5 4 50 0** |
| ATL | Charlie Woerner | TE2 | 100% |  | 0.5 2 0.04 [0-0 yds] / **0 0 0** | 1.4 1.0 10 0.07 [0-14 yds] / **0 0 0 0** |
| KC | Patrick Mahomes | QB1 | 100% | 21.1 31.9 250 1.6 0.7 [200-298 yds] / **22 35 348 5 0** | 8.0 37 0.25 [19-50 yds] / **2 15 0** |  |
| KC | Emmett Johnson | RB1 | 96% |  | 15.6 67 0.69 [42-87 yds] / **22 101 0** | 1.9 1.4 10 0.07 [0-16 yds] / **7 6 70 2** |
| KC | Josh Downs | WR1 | 96% |  | 0.7 4 0.06 [0-5 yds] / **0 0 0** | 6.2 4.0 54 0.35 [26-73 yds] / **5 4 53 1** |
| KC | Xavier Worthy | WR2 | 96% |  | 0.5 2 0.04 [0-1 yds] / **0 0 0** | 6.0 3.8 52 0.33 [24-72 yds] / **3 0 0 0** |
| KC | Rashee Rice | WR3 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 6.0 3.9 48 0.26 [20-69 yds] / **6 5 82 0** |
| KC | Jalen Royals | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.2 0.8 10 0.07 [0-15 yds] / **0 0 0 0** |
| KC | Travis Kelce | TE1 | 97% |  | 0.9 5 0.06 [0-6 yds] / **0 0 0** | 6.2 4.4 47 0.32 [22-66 yds] / **2 2 30 0** |
| KC | Noah Gray | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 14 0.11 [0-20 yds] / **3 1 6 0** |

Played but not expected by the model (3+ attempts / carries / targets): Cyrus Allen (KC WR: 0 att, 0 car, 4 tgt, 44 yds)

### Week 10: MIA at IND (2026_10_MIA_IND)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| IND win chance | 57% | 60% | 66% | won |
| score IND-MIA | 21.9-19.7 | 20.1-17.3 | spread +4.5, total 37.5 | 24-22 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| IND | 34 [29-39] / **25** | 27 [22-31] / **32** | 321 [272-368] / **279.0** | 2.4 [1-3] / **1.0** | 1.1 [0-2] / **2.0** |
| MIA | 32 [27-37] / **37** | 28 [23-33] / **26** | 304 [258-349] / **293.0** | 2.5 [1-4] / **3.0** | 1.1 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| IND | Daniel Jones | QB1 | 100% | 19.9 29.6 213 1.3 0.6 [171-253 yds] / **11 22 108 1 2** | 4.5 18 0.18 [6-27 yds] / **5 9 0** |  |
| IND | Jonathan Taylor | RB1 | 97% |  | 14.6 62 0.44 [36-81 yds] / **16 83 0** | 5.2 3.8 29 0.20 [11-42 yds] / **4 2 20 0** |
| IND | Seth McGowan | RB2 | 96% |  | 4.6 20 0.16 [4-29 yds] / **12 77 1** | 1.3 1.0 8 0.04 [0-11 yds] / **0 0 0 0** |
| IND | DJ Giddens | RB3 | 100% |  | 3.4 14 0.10 [0-20 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |
| IND | Laquon Treadwell | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.4 47 0.27 [19-68 yds] / **3 3 24 1** |
| IND | Ashton Dulin | WR2 | 97% |  | 0.5 3 0.03 [0-3 yds] / **0 0 0** | 2.9 1.8 25 0.13 [6-37 yds] / **2 1 30 0** |
| IND | Deion Burks | WR3 | 98% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.0 1.3 15 0.07 [0-23 yds] / **2 0 0 0** |
| IND | Nick Westbrook-Ikhine | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.5 6 0.04 [0-8 yds] / **1 0 0 0** |
| IND | Anthony Gould | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-10 yds] / **4 2 28 0** |
| IND | Tyler Warren | TE1 | 98% |  | 0.2 1 0.01 [0-0 yds] / **1 3 0** | 9.1 6.4 67 0.41 [40-86 yds] / **3 2 1 0** |
| IND | Andrew Ogletree | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.1 11 0.07 [0-17 yds] / **2 1 5 0** |
| IND | Pharaoh Brown | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **0 0 0 0** |
| MIA | Kyle McCord | QB1 | 100% | 17.6 27.6 192 1.1 0.7 [151-232 yds] / **17 32 209 0 0** | 3.6 14 0.14 [4-22 yds] / **2 4 1** |  |
| MIA | Ollie Gordon II | RB1 | 96% |  | 17.1 71 0.46 [43-92 yds] / **20 76 0** | 2.5 1.8 13 0.08 [1-20 yds] / **5 4 39 0** |
| MIA | Jaylen Wright | RB2 | 96% |  | 4.5 19 0.13 [3-27 yds] / **3 -2 0** | 0.8 0.6 4 0.02 [0-6 yds] / **2 2 17 0** |
| MIA | Kaytron Allen | RB3 | 100% |  | 2.6 12 0.08 [0-16 yds] / **1 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **1 1 -4 0** |
| MIA | DJ Herman | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 6 0.04 [0-8 yds] / **1 1 10 0** |
| MIA | Caleb Douglas | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.5 4.0 51 0.30 [26-71 yds] / **8 3 71 0** |
| MIA | Malik Washington | WR2 | 96% |  | 1.3 7 0.08 [0-10 yds] / **0 0 0** | 6.1 3.7 48 0.25 [22-67 yds] / **3 3 50 0** |
| MIA | Kevin Coleman Jr. | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.8 1.7 20 0.10 [0-32 yds] / **6 1 6 0** |
| MIA | Jalen Tolbert | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.03 [0-8 yds] / **2 2 49 1** |
| MIA | Greg Dulcich | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.1 3.5 35 0.22 [17-50 yds] / **2 0 0 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 10 0.06 [0-16 yds] / **1 1 5 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.6 5 0.04 [0-7 yds] / **0 0 0 0** |

### Week 10: MIN at GB (2026_10_MIN_GB)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| GB win chance | 70% | 56% | 57% | lost |
| score GB-MIN | 26.0-18.8 | 22.3-20.1 | spread +2.5, total 42.5 | 10-30 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| GB | 40 [35-44] / **37** | 23 [18-28] / **17** | 358 [308-410] / **220.0** | 2.7 [1-4] / **8.0** | 1.2 [0-2] / **3.0** |
| MIN | 39 [34-44] / **36** | 23 [18-27] / **30** | 303 [256-351] / **313.0** | 3.5 [2-5] / **3.0** | 1.4 [1-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| GB | Jordan Love | QB1 | 100% | 22.9 34.7 262 1.7 0.7 [216-310 yds] / **17 27 220 1 1** | 3.7 11 0.10 [1-18 yds] / **1 0 0** |  |
| GB | MarShawn Lloyd | RB1 | 96% |  | 9.1 38 0.36 [15-54 yds] / **4 13 0** | 1.9 1.4 11 0.07 [0-16 yds] / **3 3 26 0** |
| GB | Chris Brooks | RB2 | 66% |  | 5.1 22 0.20 [6-30 yds] / **2 1 0** | 1.5 1.2 8 0.07 [0-12 yds] / **1 1 2 0** |
| GB | Kaleb Johnson | RB3 | 100% |  | 5.4 23 0.21 [6-34 yds] / **10 42 0** | 0.6 0.4 3 0.03 [0-2 yds] / **0 0 0 0** |
| GB | Matthew Golden | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 9.5 6.0 78 0.50 [45-105 yds] / **9 5 70 0** |
| GB | Christian Watson | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.5 4.7 63 0.43 [33-86 yds] / **5 3 37 0** |
| GB | Savion Williams | WR3 | 97% |  | 1.8 9 0.14 [0-14 yds] / **0 0 0** | 3.4 2.2 26 0.17 [5-39 yds] / **2 2 27 0** |
| GB | Bo Melton | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.3 0.8 10 0.05 [0-12 yds] / **0 0 0 0** |
| GB | Tucker Kraft | TE1 | 99% |  | 0.6 3 0.04 [0-3 yds] / **0 0 0** | 6.2 4.4 44 0.31 [22-62 yds] / **4 1 19 0** |
| GB | Mark Redman | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 9 0.06 [0-14 yds] / **1 1 5 0** |
| GB | Jonnu Smith | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.5 1.1 10 0.07 [0-15 yds] / **0 0 0 0** |
| MIN | Kirk Cousins | QB1 | 100% | 21.1 33.7 223 1.1 0.9 [177-266 yds] / **21 31 207 2 1** | 2.9 9 0.11 [0-14 yds] / **3 11 0** |  |
| MIN | Jordan Mason | RB1 | 96% |  | 9.6 39 0.27 [19-53 yds] / **16 59 0** | 3.1 2.3 17 0.08 [4-24 yds] / **1 0 0 0** |
| MIN | Aaron Jones | RB2 | 96% |  | 10.1 40 0.25 [19-54 yds] / **11 47 1** | 4.5 3.2 23 0.11 [9-34 yds] / **1 1 8 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 1.1 4 0.03 [0-3 yds] / **0 0 0** | 1.0 0.7 5 0.02 [0-8 yds] / **0 0 0 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.02 [0-4 yds] / **1 0 0 0** |
| MIN | Justin Jefferson | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 13.3 7.9 99 0.53 [65-125 yds] / **13 9 74 0** |
| MIN | Myles Price | WR2 | 96% |  | 0.2 1 0.02 [0-0 yds] / **1 12 0** | 4.6 2.8 35 0.18 [14-52 yds] / **4 4 49 1** |
| MIN | Tai Felton | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.5 1.6 18 0.07 [0-28 yds] / **5 3 33 0** |
| MIN | Ben Yurosek | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.1 21 0.11 [6-32 yds] / **1 1 7 0** |
| MIN | Gavin Bartholomew | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.6 15 0.09 [0-23 yds] / **4 3 36 1** |

Played but not expected by the model (3+ attempts / carries / targets): J. Michael Sturdivant (GB WR: 0 att, 0 car, 4 tgt, 37 yds)

### Week 10: LA at ARI (2026_10_LA_ARI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| ARI win chance | 31% | 23% | 19% | lost |
| score ARI-LA | 20.2-26.0 | 14.7-24.1 | spread -10.0, total 38.5 | 6-34 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| ARI | 40 [34-44] / **24** | 25 [20-29] / **11** | 316 [263-368] / **123.0** | 3.3 [2-4] / **5.0** | 1.3 [0-2] / **2.0** |
| LA | 37 [32-42] / **28** | 24 [20-28] / **44** | 361 [309-412] / **438.0** | 2.1 [1-3] / **2.0** | 1.0 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| ARI | Carson Beck | QB1 | 100% | 21.9 33.2 222 1.2 0.8 [181-264 yds] / **11 18 108 0 2** | 3.9 16 0.17 [5-24 yds] / **1 1 0** |  |
| ARI | Tyler Allgeier | RB1 | 95% |  | 13.5 55 0.39 [31-72 yds] / **5 14 0** | 3.9 2.8 21 0.14 [8-30 yds] / **1 0 0 0** |
| ARI | Bam Knight | RB2 | 96% |  | 7.1 29 0.21 [10-40 yds] / **5 19 0** | 2.6 1.9 14 0.08 [1-22 yds] / **2 0 0 0** |
| ARI | Evan Hull (expected, did not play) | RB3 | 100% |  | 1.5 6 0.05 [0-6 yds] / **did not play** | 0.5 0.3 2 0.01 [0-0 yds] / **did not play** |
| ARI | Simi Fehoko | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.0 26 0.14 [7-37 yds] / **2 1 21 0** |
| ARI | Reggie Virgil | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.5 33 0.16 [11-51 yds] / **0 0 0 0** |
| ARI | Devin Duvernay | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 1.8 21 0.09 [3-32 yds] / **3 2 35 0** |
| ARI | Harrison Wallace III | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-7 yds] / **1 1 9 0** |
| ARI | Trey McBride | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 10.9 7.6 76 0.44 [49-100 yds] / **5 5 37 0** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.7 1.8 17 0.08 [0-26 yds] / **0 0 0 0** |
| LA | Matthew Stafford | QB1 | 100% | 23.7 33.8 260 1.8 0.6 [214-305 yds] / **18 26 249 3 1** | 3.0 7 0.09 [0-12 yds] / **2 -2 0** |  |
| LA | Kyren Williams | RB1 | 96% |  | 12.4 54 0.49 [30-70 yds] / **12 23 0** | 5.4 4.1 34 0.24 [14-50 yds] / **5 2 9 0** |
| LA | Blake Corum | RB2 | 97% |  | 8.2 37 0.29 [14-53 yds] / **17 100 1** | 2.6 1.9 16 0.11 [0-25 yds] / **4 3 19 0** |
| LA | Ronnie Rivers | RB3 | 100% |  | 2.2 10 0.08 [0-13 yds] / **15 81 0** | 0.5 0.4 3 0.02 [0-0 yds] / **0 0 0 0** |
| LA | Konata Mumpfield | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.8 40 0.26 [14-58 yds] / **4 3 81 0** |
| LA | Tutu Atwell | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.6 37 0.25 [11-54 yds] / **2 1 31 0** |
| LA | Xavier Smith | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.3 30 0.20 [7-45 yds] / **2 2 40 1** |
| LA | CJ Daniels | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-7 yds] / **2 1 22 0** |
| LA | Brennan Presley | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 9 0.06 [0-11 yds] / **0 0 0 0** |
| LA | Tyler Higbee | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.1 4.4 47 0.36 [23-65 yds] / **4 3 17 1** |
| LA | Colby Parkinson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.7 26 0.19 [8-39 yds] / **2 2 11 0** |

### Week 10: SEA at LV (2026_10_SEA_LV)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LV win chance | 40% | 33% | 28% | lost |
| score LV-SEA | 19.7-22.6 | 16.9-23.1 | spread -6.5, total 40.5 | 13-21 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LV | 39 [33-45] / **39** | 24 [19-28] / **24** | 303 [245-355] / **163.0** | 3.4 [2-5] / **6.0** | 1.2 [0-2] / **0.0** |
| SEA | 35 [30-39] / **22** | 26 [21-31] / **32** | 331 [279-381] / **385.0** | 2.4 [1-3] / **3.0** | 1.1 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LV | Fernando Mendoza | QB1 | 100% | 21.4 33.4 216 1.1 0.7 [172-259 yds] / **17 29 143 0 0** | 3.7 14 0.15 [4-21 yds] / **6 22 1** |  |
| LV | Ashton Jeanty | RB1 | 95% |  | 10.6 43 0.31 [21-59 yds] / **9 18 0** | 5.0 3.6 27 0.15 [11-39 yds] / **4 4 46 0** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 8.5 34 0.22 [14-46 yds] / **8 23 0** | 1.2 0.8 7 0.03 [0-9 yds] / **1 1 4 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.6 7 0.04 [0-7 yds] / **0 0 0** | 0.6 0.5 3 0.02 [0-4 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.5 2 0.01 [0-0 yds] / **0 0 0** | 0.3 0.2 1 0.01 [0-0 yds] / **2 2 6 0** |
| LV | Tre Tucker | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.1 3.7 46 0.23 [22-64 yds] / **2 1 9 0** |
| LV | Jalen Nailor | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.4 2.7 33 0.17 [13-46 yds] / **4 1 -1 0** |
| LV | Jack Bech | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 1.7 19 0.09 [0-29 yds] / **7 2 10 0** |
| LV | Cody White | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.7 9 0.04 [0-14 yds] / **1 1 22 0** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.02 [0-5 yds] / **0 0 0 0** |
| LV | Brock Bowers | TE1 | 98% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 8.1 5.5 53 0.28 [30-71 yds] / **2 2 18 0** |
| LV | Michael Mayer | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 2 0** | 3.4 2.3 21 0.12 [5-32 yds] / **3 2 16 0** |
| LV | Ian Thomas | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.03 [0-8 yds] / **1 1 13 0** |
| SEA | Drew Lock | QB1 | 100% | 20.2 30.9 225 1.3 0.7 [182-266 yds] / **14 17 240 2 0** | 3.2 10 0.10 [0-16 yds] / **6 20 0** |  |
| SEA | Zach Charbonnet | RB1 | 96% |  | 11.6 49 0.38 [25-68 yds] / **20 94 0** | 2.6 1.9 15 0.11 [1-23 yds] / **0 0 0 0** |
| SEA | Jadarian Price | RB2 | 96% |  | 9.2 39 0.27 [15-55 yds] / **9 36 1** | 2.7 2.0 15 0.11 [2-23 yds] / **1 1 8 0** |
| SEA | George Holani (expected, did not play) | RB3 | 100% |  | 2.7 11 0.08 [0-16 yds] / **did not play** | 0.9 0.7 5 0.03 [0-7 yds] / **did not play** |
| SEA | Brady Russell | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **0 0 0 0** |
| SEA | Jaxon Smith-Njigba | WR1 | 96% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 9.0 5.6 75 0.44 [46-103 yds] / **10 8 171 1** |
| SEA | Cooper Kupp | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.4 32 0.18 [10-46 yds] / **1 1 34 1** |
| SEA | Tory Horton | WR3 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.1 25 0.13 [5-38 yds] / **0 0 0 0** |
| SEA | Rashid Shaheed | WR4 | 100% |  | 0.5 3 0.03 [0-2 yds] / **0 0 0** | 2.1 1.3 16 0.08 [0-24 yds] / **2 1 8 0** |
| SEA | Irvin Charles | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.2 3 0.02 [0-0 yds] / **0 0 0 0** |
| SEA | AJ Barner | TE1 | 98% |  | 0.8 4 0.05 [0-6 yds] / **0 0 0** | 4.6 3.2 33 0.21 [14-47 yds] / **3 3 19 0** |
| SEA | Eric Saubert | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 7 0.04 [0-10 yds] / **0 0 0 0** |
| SEA | Nick Kallerup | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 7 0.04 [0-10 yds] / **0 0 0 0** |

### Week 10: SF at DAL (2026_10_SF_DAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DAL win chance | 42% | 39% | 36% | lost |
| score DAL-SF | 27.5-28.9 | 26.1-29.7 | spread -3.5, total 55.5 | 40-46 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DAL | 40 [34-45] / **54** | 25 [20-30] / **23** | 388 [330-446] / **440.0** | 2.5 [1-4] / **1.0** | 1.3 [0-2] / **2.0** |
| SF | 39 [33-43] / **35** | 26 [21-31] / **29** | 398 [345-451] / **584.0** | 1.9 [1-3] / **5.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DAL | Dak Prescott | QB1 | 100% | 23.0 34.5 277 1.9 0.8 [226-327 yds] / **30 51 343 5 1** | 3.8 15 0.12 [4-21 yds] / **4 7 0** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 19.9 87 0.83 [55-112 yds] / **16 63 0** | 3.5 2.7 21 0.16 [5-31 yds] / **1 1 4 0** |
| DAL | Hunter Luepke | FB | 100% |  | 0.7 3 0.03 [0-0 yds] / **1 9 0** | 0.5 0.4 3 0.03 [0-0 yds] / **1 1 6 0** |
| DAL | CeeDee Lamb | WR1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 11.7 7.5 104 0.77 [66-135 yds] / **13 7 72 1** |
| DAL | Ryan Flournoy | WR2 | 97% |  | 0.3 2 0.03 [0-0 yds] / **0 0 0** | 5.7 3.6 51 0.37 [23-71 yds] / **7 6 71 1** |
| DAL | George Pickens | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.6 55 0.30 [26-76 yds] / **18 11 145 3** |
| DAL | Camden Brown | WR4 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.05 [0-11 yds] / **0 0 0 0** |
| DAL | KaVontae Turpin | WR5 | 100% |  | 1.0 6 0.07 [0-6 yds] / **1 9 0** | 1.4 0.9 11 0.06 [0-15 yds] / **3 1 10 0** |
| DAL | Brevyn Spann-Ford | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.7 28 0.21 [10-41 yds] / **3 1 26 0** |
| DAL | James Mitchell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.06 [0-10 yds] / **0 0 0 0** |
| DAL | Luke Schoonmaker | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-9 yds] / **2 1 12 0** |
| SF | Brock Purdy | QB1 | 100% | 22.9 33.2 273 2.1 0.7 [223-326 yds] / **22 28 389 3 0** | 5.1 22 0.21 [9-33 yds] / **2 21 0** |  |
| SF | Christian McCaffrey | RB1 | 96% |  | 11.6 53 0.46 [29-71 yds] / **13 62 1** | 5.2 4.0 34 0.28 [12-48 yds] / **4 4 161 2** |
| SF | Kaelon Black | RB2 | 96% |  | 7.1 33 0.30 [12-45 yds] / **11 53 1** | 1.3 1.0 9 0.07 [0-12 yds] / **2 2 13 0** |
| SF | Jordan James | RB3 | 100% |  | 1.5 7 0.07 [0-8 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.2 1 0.00 [0-0 yds] / **0 0 0** | 1.0 0.8 7 0.05 [0-9 yds] / **0 0 0 0** |
| SF | Jordan Watkins | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 2.8 42 0.31 [16-60 yds] / **3 2 49 0** |
| SF | Deebo Samuel Sr. | WR2 | 97% |  | 1.6 9 0.12 [0-13 yds] / **3 78 1** | 4.8 3.1 45 0.36 [15-65 yds] / **3 3 31 1** |
| SF | Keenan Allen | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.0 3.8 53 0.38 [22-74 yds] / **7 5 61 0** |
| SF | Demarcus Robinson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.3 18 0.12 [0-25 yds] / **0 0 0 0** |
| SF | Jacob Cowing | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 1.7 1.1 14 0.10 [0-21 yds] / **0 0 0 0** |
| SF | George Kittle | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.2 5.3 58 0.44 [31-80 yds] / **9 6 74 0** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.9 9 0.07 [0-14 yds] / **0 0 0 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 4 0.03 [0-0 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Israel Abanikanda (DAL RB: 0 att, 2 car, 1 tgt, 10 yds)

### Week 10: PIT at CIN (2026_10_PIT_CIN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CIN win chance | 66% | 65% | 66% | won |
| score CIN-PIT | 27.2-21.8 | 27.7-22.8 | spread +4.5, total 49.5 | 38-18 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CIN | 40 [34-45] / **44** | 20 [16-24] / **20** | 372 [317-428] / **484.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| PIT | 37 [32-41] / **36** | 25 [20-29] / **22** | 330 [279-378] / **223.0** | 2.7 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CIN | Joe Burrow | QB1 | 100% | 24.4 35.4 287 2.0 0.7 [241-338 yds] / **35 44 409 4 0** | 3.4 10 0.16 [0-16 yds] / **1 8 0** |  |
| CIN | Chase Brown | RB1 | 96% |  | 11.0 48 0.44 [26-66 yds] / **10 44 0** | 5.0 3.9 31 0.22 [11-44 yds] / **9 8 39 2** |
| CIN | Samaje Perine | RB2 | 95% |  | 5.6 25 0.23 [7-35 yds] / **6 14 1** | 1.6 1.2 10 0.08 [0-14 yds] / **4 4 25 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.5 6 0.05 [0-7 yds] / **3 12 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Ja'Marr Chase | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 9.6 6.2 87 0.64 [53-115 yds] / **14 11 231 0** |
| CIN | Tee Higgins | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 5.0 69 0.50 [38-94 yds] / **6 5 66 0** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.4 2.2 28 0.17 [7-43 yds] / **2 2 20 1** |
| CIN | Colbie Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.05 [0-9 yds] / **0 0 0 0** |
| CIN | Mitchell Tinsley | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 15 0.10 [0-22 yds] / **0 0 0 0** |
| CIN | Mike Gesicki | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.9 31 0.20 [10-46 yds] / **2 1 9 0** |
| CIN | Drew Sample | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.5 14 0.11 [0-22 yds] / **3 3 15 1** |
| PIT | Aaron Rodgers | QB1 | 100% | 20.8 32.2 230 1.4 0.8 [186-277 yds] / **15 29 143 2 0** | 2.6 9 0.07 [0-14 yds] / **2 -1 0** |  |
| PIT | Jaylen Warren | RB1 | 96% |  | 13.1 55 0.41 [29-72 yds] / **7 15 0** | 3.8 2.8 22 0.13 [8-32 yds] / **6 5 26 0** |
| PIT | Rico Dowdle | RB2 | 96% |  | 8.4 35 0.27 [15-49 yds] / **5 26 0** | 3.1 2.3 18 0.12 [4-26 yds] / **2 2 8 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | DK Metcalf | WR1 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 8.0 4.9 67 0.39 [35-92 yds] / **6 2 54 1** |
| PIT | Germie Bernard | WR2 | 96% |  | 0.1 1 0.01 [0-0 yds] / **1 10 0** | 6.5 4.0 55 0.30 [28-76 yds] / **3 0 0 0** |
| PIT | Brandon Smith | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.7 1.6 20 0.11 [0-29 yds] / **3 2 15 0** |
| PIT | Ben Skowronek | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-5 yds] / **1 1 0 0** |
| PIT | Kaden Wetjen | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.9 29 0.18 [11-42 yds] / **3 1 5 0** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 3.0 2.1 20 0.16 [3-32 yds] / **3 2 35 1** |
| PIT | Robert Tonyan | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 4 0.03 [0-4 yds] / **1 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Mason Rudolph (PIT QB: 3 att, 1 car, 0 tgt, 11 yds), Lew Nichols III (PIT RB: 0 att, 6 car, 1 tgt, 45 yds)

### Week 10: LAC at BAL (2026_10_LAC_BAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BAL win chance | 64% | 65% | 66% | lost |
| score BAL-LAC | 22.8-18.6 | 22.6-18.1 | spread +4.5, total 39.5 | 20-23 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BAL | 33 [28-37] / **50** | 28 [24-33] / **15** | 332 [287-383] / **347.0** | 2.2 [1-3] / **2.0** | 1.1 [0-2] / **2.0** |
| LAC | 34 [29-39] / **27** | 28 [23-33] / **34** | 294 [243-341] / **287.0** | 2.7 [1-4] / **2.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BAL | Jacoby Brissett | QB1 | 100% | 19.2 28.8 215 1.3 0.6 [172-260 yds] / **33 49 340 0 1** | 4.9 18 0.23 [6-25 yds] / **2 2 0** |  |
| BAL | Derrick Henry | RB1 | 95% |  | 17.4 74 0.52 [47-97 yds] / **10 10 2** | 1.8 1.3 10 0.07 [0-16 yds] / **5 5 10 0** |
| BAL | Justice Hill | RB2 | 96% |  | 5.0 22 0.16 [4-29 yds] / **3 4 0** | 3.3 2.5 19 0.14 [5-28 yds] / **7 5 34 0** |
| BAL | Rasheen Ali (expected, did not play) | RB3 | 100% |  | 1.7 8 0.04 [0-8 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| BAL | Zay Flowers | WR1 | 96% |  | 0.9 5 0.05 [0-6 yds] / **0 0 0** | 7.4 4.7 63 0.37 [34-88 yds] / **7 6 74 0** |
| BAL | Rashod Bateman | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.3 32 0.19 [10-47 yds] / **5 3 42 0** |
| BAL | Ja'Kobi Lane | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.4 2.2 27 0.16 [6-40 yds] / **11 3 61 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-11 yds] / **0 0 0 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.05 [0-7 yds] / **0 0 0 0** |
| BAL | Mark Andrews | TE1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 4.2 3.0 31 0.22 [11-44 yds] / **8 8 82 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.07 [0-17 yds] / **0 0 0 0** |
| LAC | Justin Herbert | QB1 | 100% | 18.0 28.2 185 1.0 0.7 [145-226 yds] / **12 18 129 0 0** | 4.6 21 0.17 [8-31 yds] / **7 51 1** |  |
| LAC | Omarion Hampton | RB1 | 96% |  | 12.2 50 0.34 [27-67 yds] / **22 105 1** | 1.9 1.3 10 0.05 [0-15 yds] / **2 1 0 0** |
| LAC | Kimani Vidal | RB2 | 96% |  | 7.0 28 0.17 [9-39 yds] / **2 0 0** | 2.4 1.8 13 0.06 [0-20 yds] / **2 2 14 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 4.0 16 0.10 [0-23 yds] / **3 4 0** | 1.5 1.1 8 0.04 [0-12 yds] / **1 0 0 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.6 0.5 3 0.02 [0-3 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 96% |  | 0.4 2 0.02 [0-0 yds] / **0 0 0** | 4.7 2.9 37 0.21 [15-55 yds] / **1 1 6 0** |
| LAC | Tre Harris | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 2.8 36 0.19 [13-53 yds] / **5 5 86 0** |
| LAC | Theo Wease Jr. | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.5 1.5 17 0.07 [0-26 yds] / **1 0 0 0** |
| LAC | KeAndre Lambert-Smith | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.3 14 0.06 [0-23 yds] / **0 0 0 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-3 yds] / **0 0 0 0** |
| LAC | Charlie Kolar | TE1 | 99% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.7 2.5 25 0.13 [9-35 yds] / **3 2 16 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 15 0.08 [0-22 yds] / **1 1 7 0** |
| LAC | David Njoku | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 14 0.09 [0-21 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Josh Cuevas (BAL TE: 0 att, 0 car, 3 tgt, 37 yds)

### Week 11: IND at HOU (2026_11_IND_HOU)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| HOU win chance | 69% | 81% | 85% | won |
| score HOU-IND | 25.5-18.8 | 28.0-16.5 | spread +12.5, total 44.5 | 26-3 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| HOU | 37 [32-41] / **31** | 23 [19-28] / **36** | 355 [301-409] / **355.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| IND | 36 [31-41] / **32** | 27 [22-32] / **17** | 301 [250-352] / **167.0** | 3.1 [2-4] / **2.0** | 1.2 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| HOU | C.J. Stroud | QB1 | 100% | 21.9 32.7 257 1.7 0.7 [211-306 yds] / **21 27 194 3 1** | 4.7 16 0.15 [5-23 yds] / **6 27 0** |  |
| HOU | David Montgomery | RB1 | 96% |  | 11.5 48 0.42 [27-66 yds] / **26 107 0** | 1.9 1.4 11 0.07 [0-16 yds] / **4 3 17 0** |
| HOU | Emari Demercado | RB2 | 96% |  | 6.4 28 0.25 [10-40 yds] / **5 33 0** | 1.6 1.2 9 0.06 [0-14 yds] / **2 2 -4 0** |
| HOU | Nico Collins | WR1 | 96% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 8.6 5.6 78 0.52 [44-104 yds] / **5 3 58 1** |
| HOU | Xavier Hutchinson | WR2 | 96% |  | 0.4 2 0.02 [0-1 yds] / **0 0 0** | 6.8 4.3 58 0.39 [30-81 yds] / **3 2 13 0** |
| HOU | Kayshon Boutte | WR3 | 95% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 28 0.20 [6-42 yds] / **2 2 40 1** |
| HOU | Tank Dell | WR4 | 100% |  | 0.6 3 0.05 [0-5 yds] / **0 0 0** | 2.6 1.7 22 0.14 [0-32 yds] / **4 3 27 0** |
| HOU | Nikko Remigio | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.03 [0-0 yds] / **0 0 0 0** |
| HOU | Dalton Schultz | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.4 4.0 40 0.26 [18-57 yds] / **1 1 11 0** |
| HOU | Foster Moreau | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.3 13 0.11 [0-18 yds] / **1 1 8 0** |
| IND | Daniel Jones | QB1 | 100% | 18.8 30.1 195 0.9 0.7 [151-237 yds] / **12 27 144 0 1** | 4.2 19 0.16 [7-28 yds] / **1 3 0** |  |
| IND | Jonathan Taylor | RB1 | 97% |  | 14.5 59 0.38 [33-77 yds] / **11 21 0** | 4.8 3.5 27 0.12 [11-39 yds] / **5 4 6 0** |
| IND | Seth McGowan | RB2 | 96% |  | 5.8 24 0.15 [6-34 yds] / **3 7 0** | 1.2 0.9 7 0.04 [0-10 yds] / **1 1 1 0** |
| IND | DJ Giddens | RB3 | 100% |  | 3.1 12 0.08 [0-17 yds] / **1 5 0** | 0.4 0.3 2 0.01 [0-0 yds] / **1 1 11 0** |
| IND | Laquon Treadwell | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.0 39 0.19 [16-56 yds] / **1 0 0 0** |
| IND | Deion Burks | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 2.7 1.6 20 0.12 [0-30 yds] / **3 0 0 0** |
| IND | Anthony Gould | WR3 | 85% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 1.8 20 0.09 [3-30 yds] / **3 2 48 0** |
| IND | Ashton Dulin | WR4 | 100% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 1.4 0.8 10 0.05 [0-15 yds] / **4 2 30 0** |
| IND | Tyler Warren | TE1 | 98% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 8.0 5.4 54 0.26 [31-72 yds] / **5 1 22 0** |
| IND | Andrew Ogletree | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 10 0.04 [0-15 yds] / **0 0 0 0** |
| IND | Pharaoh Brown | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 7 0.03 [0-10 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Quez Watkins (IND WR: 0 att, 0 car, 3 tgt, 26 yds), Anthony Richardson (IND QB: 2 att, 1 car, 0 tgt, 2 yds), Marlin Klein (HOU TE: 0 att, 0 car, 4 tgt, 24 yds)

### Week 11: ARI at KC (2026_11_ARI_KC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| KC win chance | 80% | 89% | 90% | won |
| score KC-ARI | 30.0-19.5 | 28.9-12.9 | spread +15.5, total 40.5 | 34-7 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| KC | 38 [33-43] / **40** | 25 [20-29] / **29** | 401 [348-451] / **437.0** | 1.9 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| ARI | 40 [35-45] / **36** | 26 [21-31] / **21** | 318 [264-371] / **205.0** | 3.2 [2-4] / **3.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| KC | Patrick Mahomes | QB1 | 100% | 23.2 33.3 284 2.2 0.6 [240-335 yds] / **27 39 324 3 0** | 5.5 21 0.19 [9-31 yds] / **0 0 0** |  |
| KC | Emmett Johnson | RB1 | 94% |  | 13.2 60 0.61 [33-81 yds] / **23 105 1** | 3.3 2.6 21 0.17 [4-29 yds] / **4 4 38 0** |
| KC | Nate Carter | RB2 | 96% |  | 4.7 21 0.20 [5-30 yds] / **1 3 0** | 0.5 0.4 4 0.03 [0-1 yds] / **0 0 0 0** |
| KC | Jaydn Ott | RB3 | 100% |  | 2.7 12 0.12 [0-17 yds] / **5 12 0** | 0.2 0.2 1 0.02 [0-0 yds] / **0 0 0 0** |
| KC | Ben VanSumeren | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.1 0.1 1 0.00 [0-0 yds] / **0 0 0 0** |
| KC | Xavier Worthy | WR1 | 96% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 6.4 4.3 61 0.50 [30-85 yds] / **4 2 38 1** |
| KC | Rashee Rice | WR2 | 97% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 6.6 4.4 63 0.47 [31-90 yds] / **6 6 53 0** |
| KC | Josh Downs | WR3 | 96% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 5.6 3.7 48 0.34 [21-68 yds] / **5 4 59 0** |
| KC | Cyrus Allen | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 12 0.08 [0-17 yds] / **4 2 41 0** |
| KC | Noah Gray | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.5 28 0.23 [8-40 yds] / **5 3 21 0** |
| KC | Travis Kelce | TE2 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 4.0 2.9 30 0.26 [9-44 yds] / **7 6 74 2** |
| KC | Jake Briningstool | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 10 0.08 [0-14 yds] / **0 0 0 0** |
| ARI | Josh Johnson | QB1 | 100% | 20.8 32.5 210 1.1 0.8 [164-255 yds] / **18 31 155 1 0** | 4.8 26 0.18 [12-37 yds] / **2 5 0** |  |
| ARI | Tyler Allgeier | RB1 | 96% |  | 13.1 53 0.40 [28-72 yds] / **7 23 0** | 3.2 2.3 17 0.08 [5-25 yds] / **0 0 0 0** |
| ARI | Bam Knight | RB2 | 96% |  | 7.9 33 0.25 [13-47 yds] / **7 35 0** | 2.6 1.9 14 0.07 [1-22 yds] / **1 1 10 0** |
| ARI | Evan Hull (expected, did not play) | RB3 | 100% |  | 1.2 5 0.03 [0-4 yds] / **did not play** | 0.4 0.3 2 0.01 [0-0 yds] / **did not play** |
| ARI | Simi Fehoko | WR1 | 96% |  | 0.1 0 0.01 [0-0 yds] / **3 7 0** | 3.8 2.3 29 0.13 [9-42 yds] / **5 1 2 1** |
| ARI | Reggie Virgil | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.2 28 0.14 [8-43 yds] / **0 0 0 0** |
| ARI | Devin Duvernay | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 1.9 21 0.09 [4-32 yds] / **0 0 0 0** |
| ARI | Zay Jones | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **1 1 0** | 1.4 0.8 10 0.04 [0-14 yds] / **2 1 17 0** |
| ARI | Harrison Wallace III | WR5 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.8 8 0.04 [0-11 yds] / **7 4 57 0** |
| ARI | Trey McBride | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **1 4 0** | 9.4 6.4 63 0.37 [36-84 yds] / **14 9 54 0** |
| ARI | Elijah Higgins | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.3 1.6 15 0.08 [0-22 yds] / **1 1 4 0** |

Played but not expected by the model (3+ attempts / carries / targets): Justin Fields (KC QB: 1 att, 2 car, 0 tgt, -2 yds)

### Week 11: BAL at CAR (2026_11_BAL_CAR)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CAR win chance | 57% | 61% | 56% | won |
| score CAR-BAL | 24.0-22.5 | 24.4-21.0 | spread +2.5, total 44.5 | 35-33 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CAR | 37 [32-43] / **33** | 25 [20-30] / **33** | 345 [295-398] / **380.0** | 2.5 [1-4] / **3.0** | 1.2 [0-2] / **1.0** |
| BAL | 36 [31-41] / **39** | 26 [21-31] / **22** | 336 [284-387] / **421.0** | 2.5 [1-4] / **2.0** | 1.2 [0-2] / **3.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CAR | Bryce Young | QB1 | 100% | 21.7 32.5 241 1.6 0.7 [197-283 yds] / **22 30 254 2 1** | 3.8 14 0.11 [3-21 yds] / **2 -2 0** |  |
| CAR | Chuba Hubbard | RB1 | 96% |  | 17.3 74 0.65 [46-97 yds] / **27 120 2** | 4.5 3.4 26 0.17 [9-39 yds] / **0 0 0 0** |
| CAR | Trevor Etienne | RB2 | 96% |  | 2.9 13 0.10 [0-16 yds] / **6 29 0** | 1.0 0.8 6 0.04 [0-9 yds] / **1 1 7 0** |
| CAR | Anthony Tyus III | RB3 | 100% |  | 1.7 8 0.07 [0-8 yds] / **0 0 0** | 0.2 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CAR | Tetairoa McMillan | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.9 5.0 66 0.45 [37-92 yds] / **9 6 71 1** |
| CAR | Jalen Coker | WR2 | 96% |  | 0.5 3 0.03 [0-1 yds] / **0 0 0** | 6.1 3.8 52 0.32 [25-74 yds] / **7 4 47 0** |
| CAR | John Metchie III | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.0 2.0 24 0.14 [3-35 yds] / **3 1 19 0** |
| CAR | Brycen Tremayne | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 9 0.05 [0-12 yds] / **1 1 6 0** |
| CAR | Xavier Legette (expected, did not play) | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 1.8 1.2 14 0.09 [0-21 yds] / **did not play** |
| CAR | Tommy Tremble | TE1 | 73% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.2 3.0 31 0.20 [11-44 yds] / **1 1 18 0** |
| CAR | Darren Waller | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.3 21 0.14 [4-31 yds] / **3 3 42 0** |
| BAL | Jacoby Brissett | QB1 | 100% | 20.7 31.8 227 1.3 0.7 [182-274 yds] / **24 37 276 1 1** | 4.4 18 0.20 [6-25 yds] / **2 7 0** |  |
| BAL | Derrick Henry | RB1 | 97% |  | 16.0 70 0.51 [42-90 yds] / **13 94 1** | 2.3 1.7 13 0.07 [0-19 yds] / **5 4 17 0** |
| BAL | Justice Hill | RB2 | 96% |  | 4.8 20 0.13 [4-29 yds] / **6 69 1** | 3.8 2.8 21 0.13 [7-31 yds] / **5 4 27 0** |
| BAL | Rasheen Ali (expected, did not play) | RB3 | 100% |  | 1.6 7 0.05 [0-7 yds] / **did not play** | 0.3 0.2 2 0.01 [0-0 yds] / **did not play** |
| BAL | Zay Flowers | WR1 | 98% |  | 0.6 3 0.04 [0-4 yds] / **1 -13 0** | 7.2 4.6 62 0.39 [34-83 yds] / **11 8 97 0** |
| BAL | Rashod Bateman | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.1 2.5 33 0.17 [12-47 yds] / **6 2 67 1** |
| BAL | Ja'Kobi Lane | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.0 36 0.20 [12-51 yds] / **0 0 0 0** |
| BAL | Devontez Walker | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 7 0.04 [0-8 yds] / **1 1 34 0** |
| BAL | LaJohntay Wester | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 7 0.04 [0-7 yds] / **0 0 0 0** |
| BAL | Mark Andrews | TE1 | 99% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.7 3.3 34 0.22 [15-47 yds] / **3 2 14 0** |
| BAL | Matthew Hibner | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 1.0 10 0.06 [0-15 yds] / **2 2 12 0** |

Played but not expected by the model (3+ attempts / carries / targets): Mitchell Evans (CAR TE: 0 att, 0 car, 5 tgt, 44 yds), Josh Cuevas (BAL TE: 0 att, 0 car, 3 tgt, 8 yds)

### Week 11: MIA at BUF (2026_11_MIA_BUF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| BUF win chance | 85% | 89% | 91% | won |
| score BUF-MIA | 30.4-17.7 | 30.7-15.0 | spread +16.5, total 45.5 | 26-9 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| BUF | 33 [28-37] / **49** | 29 [24-34] / **26** | 392 [337-442] / **406.0** | 1.5 [0-2] / **3.0** | 0.9 [0-1] / **2.0** |
| MIA | 35 [30-40] / **37** | 26 [21-31] / **20** | 295 [244-345] / **185.0** | 3.2 [2-4] / **2.0** | 1.4 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| BUF | Josh Allen | QB1 | 100% | 20.2 28.5 249 2.0 0.5 [203-295 yds] / **27 45 304 1 2** | 7.3 30 0.52 [15-41 yds] / **0 0 0** |  |
| BUF | James Cook | RB1 | 96% |  | 18.1 87 0.69 [57-112 yds] / **22 89 1** | 2.7 2.1 18 0.14 [2-28 yds] / **2 2 3 0** |
| BUF | Ty Johnson | RB2 | 97% |  | 1.8 8 0.07 [0-10 yds] / **1 2 0** | 2.3 1.8 15 0.14 [0-23 yds] / **8 7 55 0** |
| BUF | Ray Davis | RB3 | 100% |  | 2.2 11 0.08 [0-14 yds] / **1 3 0** | 0.5 0.4 4 0.03 [0-2 yds] / **2 1 6 0** |
| BUF | Khalil Shakir | WR1 | 96% |  | 0.5 3 0.04 [0-3 yds] / **2 2 0** | 5.6 3.8 57 0.45 [27-80 yds] / **9 5 101 0** |
| BUF | DJ Moore | WR2 | 96% |  | 0.8 5 0.04 [0-7 yds] / **0 0 0** | 5.5 3.6 54 0.42 [24-75 yds] / **10 8 91 1** |
| BUF | Keon Coleman | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.1 42 0.33 [14-59 yds] / **4 2 17 0** |
| BUF | Tyrell Shavers | WR4 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 15 0.10 [0-22 yds] / **2 0 0 0** |
| BUF | Greg Dortch | WR5 | 100% |  | 0.3 2 0.03 [0-0 yds] / **0 0 0** | 1.1 0.7 10 0.08 [0-13 yds] / **0 0 0 0** |
| BUF | Dawson Knox | TE1 | 98% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 3.7 2.8 31 0.26 [10-43 yds] / **3 2 31 0** |
| BUF | Jackson Hawes | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 1.0 11 0.09 [0-16 yds] / **0 0 0 0** |
| BUF | Keleki Latu | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.7 7 0.06 [0-10 yds] / **4 1 30 0** |
| MIA | Kyle McCord | QB1 | 100% | 18.0 29.5 193 0.9 0.8 [150-238 yds] / **12 33 102 0 1** | 3.1 13 0.17 [3-20 yds] / **2 9 0** |  |
| MIA | Ollie Gordon II | RB1 | 95% |  | 17.0 69 0.43 [43-90 yds] / **11 69 0** | 2.8 2.0 14 0.06 [3-22 yds] / **3 2 -2 0** |
| MIA | Jaylen Wright | RB2 | 95% |  | 4.2 17 0.11 [3-23 yds] / **5 10 0** | 1.0 0.7 5 0.02 [0-8 yds] / **0 0 0 0** |
| MIA | Kaytron Allen | RB3 | 100% |  | 1.9 8 0.04 [0-9 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| MIA | DJ Herman | FB | 100% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 5 0.03 [0-7 yds] / **1 1 7 0** |
| MIA | Malik Washington | WR1 | 96% |  | 0.9 5 0.05 [0-6 yds] / **2 11 0** | 5.6 3.3 43 0.21 [18-61 yds] / **6 3 30 0** |
| MIA | Caleb Douglas | WR2 | 96% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 6.5 3.8 49 0.23 [24-66 yds] / **10 2 30 0** |
| MIA | Chris Bell | WR3 | 96% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 4.0 2.4 27 0.12 [7-41 yds] / **4 1 8 0** |
| MIA | Kevin Coleman Jr. | WR4 | 100% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 2.0 1.2 14 0.05 [0-20 yds] / **1 0 0 0** |
| MIA | Jalen Tolbert | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-12 yds] / **1 1 17 0** |
| MIA | Greg Dulcich | TE1 | 99% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.6 3.1 30 0.18 [12-44 yds] / **7 2 12 0** |
| MIA | Will Kacmarek | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.3 0.9 9 0.05 [0-13 yds] / **0 0 0 0** |
| MIA | Seydou Traore | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-7 yds] / **0 0 0 0** |

### Week 11: NO at CHI (2026_11_NO_CHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| CHI win chance | 67% | 80% | 84% | won |
| score CHI-NO | 26.7-21.0 | 28.6-18.5 | spread +11.5, total 47.5 | 21-13 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| CHI | 39 [33-43] / **27** | 26 [22-31] / **31** | 370 [316-419] / **313.0** | 2.3 [1-3] / **2.0** | 1.1 [0-2] / **2.0** |
| NO | 40 [35-45] / **51** | 22 [18-26] / **22** | 323 [267-375] / **307.0** | 3.1 [2-4] / **6.0** | 1.4 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| CHI | Caleb Williams | QB1 | 100% | 22.7 33.2 255 1.8 0.7 [207-304 yds] / **15 23 181 2 1** | 4.7 18 0.20 [6-27 yds] / **4 11 0** |  |
| CHI | D'Andre Swift | RB1 | 96% |  | 10.9 46 0.40 [24-64 yds] / **13 51 0** | 3.2 2.4 19 0.15 [4-29 yds] / **2 2 8 1** |
| CHI | Kyle Monangai | RB2 | 96% |  | 7.2 33 0.26 [13-47 yds] / **8 18 0** | 1.8 1.4 11 0.09 [0-15 yds] / **1 0 0 0** |
| CHI | Rome Odunze | WR1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.0 55 0.37 [27-76 yds] / **4 4 45 0** |
| CHI | Kalif Raymond | WR2 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.4 2.8 38 0.25 [14-55 yds] / **4 1 14 0** |
| CHI | Luther Burden III | WR3 | 96% |  | 0.4 2 0.02 [0-2 yds] / **1 3 0** | 6.4 4.2 53 0.37 [25-74 yds] / **3 2 10 0** |
| CHI | Zavion Thomas | WR4 | 100% |  | 0.1 0 0.01 [0-0 yds] / **1 30 0** | 1.0 0.7 8 0.06 [0-10 yds] / **3 2 56 0** |
| CHI | Jahdae Walker | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 8 0.06 [0-9 yds] / **0 0 0 0** |
| CHI | Colston Loveland | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.9 5.1 53 0.38 [28-72 yds] / **3 3 29 1** |
| CHI | Sam Roush | TE2 | 100% |  | 0.0 -0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 11 0.08 [0-17 yds] / **1 1 19 0** |
| CHI | Stephen Carlson | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.04 [0-8 yds] / **0 0 0 0** |
| NO | Tyler Shough | QB1 | 100% | 21.9 34.2 234 1.3 0.8 [186-279 yds] / **25 42 222 1 1** | 4.5 19 0.23 [7-28 yds] / **3 34 0** |  |
| NO | Travis Etienne | RB1 | 95% |  | 10.2 44 0.31 [22-59 yds] / **14 76 0** | 3.1 2.3 17 0.12 [4-24 yds] / **1 0 0 0** |
| NO | Alvin Kamara | RB2 | 96% |  | 6.3 26 0.15 [9-37 yds] / **1 1 0** | 3.6 2.6 20 0.12 [5-29 yds] / **2 1 1 1** |
| NO | CJ Donaldson | RB3 | 100% |  | 2.3 10 0.08 [0-14 yds] / **1 5 0** | 0.7 0.5 4 0.03 [0-4 yds] / **4 4 12 0** |
| NO | Chris Olave | WR1 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.0 4.9 63 0.35 [33-84 yds] / **15 9 102 0** |
| NO | Devaughn Vele | WR2 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.2 41 0.22 [16-60 yds] / **7 7 76 0** |
| NO | Jordyn Tyson | WR3 | 98% |  | 0.1 0 0.01 [0-0 yds] / **1 4 0** | 6.6 4.0 46 0.22 [24-64 yds] / **2 1 6 0** |
| NO | Bryce Lance | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.4 0.9 10 0.06 [0-14 yds] / **1 0 0 0** |
| NO | Barion Brown | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **2 0 0** | 0.9 0.5 6 0.03 [0-6 yds] / **0 0 0 0** |
| NO | Juwan Johnson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.0 2.8 28 0.17 [10-39 yds] / **1 0 0 0** |
| NO | Noah Fant | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.2 10 0.07 [0-15 yds] / **5 2 19 0** |
| NO | Oscar Delp | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.6 6 0.04 [0-8 yds] / **1 1 6 0** |

Played but not expected by the model (3+ attempts / carries / targets): Salvon Ahmed (CHI RB: 0 att, 6 car, 0 tgt, 33 yds)

### Week 11: PIT at PHI (2026_11_PIT_PHI)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| PHI win chance | 50% | 39% | 36% | won |
| score PHI-PIT | 21.7-21.3 | 17.0-20.8 | spread -3.5, total 37.5 | 19-16 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| PHI | 37 [32-42] / **24** | 27 [22-32] / **24** | 321 [270-372] / **217.0** | 2.9 [1-4] / **3.0** | 1.3 [0-2] / **0.0** |
| PIT | 35 [30-40] / **52** | 25 [20-30] / **20** | 315 [262-363] / **255.0** | 2.6 [1-4] / **5.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| PHI | Joe Milton III | QB1 | 100% | 19.6 31.0 214 1.2 0.8 [170-257 yds] / **11 21 141 0 0** | 6.7 31 0.26 [15-42 yds] / **5 7 0** |  |
| PHI | Saquon Barkley | RB1 | 95% |  | 15.3 61 0.49 [35-83 yds] / **17 75 1** | 1.7 1.2 9 0.05 [0-14 yds] / **0 0 0 0** |
| PHI | Will Shipley | RB2 | 35% |  | 5.4 23 0.16 [4-33 yds] / **4 9 0** | 1.5 1.1 8 0.05 [0-12 yds] / **0 0 0 0** |
| PHI | Jaydon Blue | RB3 | 100% |  | 3.5 14 0.11 [0-18 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| PHI | Makai Lemon | WR1 | 96% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.9 3.6 46 0.30 [21-67 yds] / **3 1 3 0** |
| PHI | Darius Cooper | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.7 34 0.19 [12-49 yds] / **5 4 59 0** |
| PHI | DeVonta Smith | WR3 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 7.1 4.3 50 0.24 [24-70 yds] / **12 5 41 0** |
| PHI | Marquise Brown (expected, did not play) | WR4 | 100% |  | 0.5 2 0.02 [0-0 yds] / **did not play** | 1.3 0.8 9 0.05 [0-13 yds] / **did not play** |
| PHI | Dallas Goedert | TE1 | 98% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 4.9 3.4 33 0.21 [14-48 yds] / **1 1 38 0** |
| PHI | Eli Stowers (expected, did not play) | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 1.0 0.7 6 0.04 [0-10 yds] / **did not play** |
| PIT | Aaron Rodgers | QB1 | 100% | 20.0 31.1 218 1.3 0.7 [174-259 yds] / **30 44 227 1 0** | 2.9 8 0.07 [0-13 yds] / **5 29 0** |  |
| PIT | Jaylen Warren | RB1 | 95% |  | 12.5 53 0.39 [27-71 yds] / **9 28 0** | 3.9 2.9 22 0.13 [8-32 yds] / **3 2 1 0** |
| PIT | Rico Dowdle | RB2 | 96% |  | 7.9 33 0.24 [12-46 yds] / **5 15 0** | 3.0 2.2 17 0.12 [3-27 yds] / **5 4 19 0** |
| PIT | Riley Nowakowski | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 2 0.01 [0-0 yds] / **0 0 0 0** |
| PIT | Germie Bernard | WR1 | 97% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 6.0 3.7 48 0.28 [22-68 yds] / **10 6 40 0** |
| PIT | DK Metcalf | WR2 | 98% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 7.2 4.3 57 0.31 [29-78 yds] / **4 1 2 0** |
| PIT | Roman Wilson | WR3 | 85% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.0 25 0.15 [6-37 yds] / **6 3 43 0** |
| PIT | Ben Skowronek | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-5 yds] / **0 0 0 0** |
| PIT | Darnell Washington | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.7 2.6 27 0.18 [9-38 yds] / **3 3 22 0** |
| PIT | Pat Freiermuth | TE2 | 100% |  | 0.3 2 0.03 [0-0 yds] / **1 1 0** | 2.7 1.9 18 0.10 [1-28 yds] / **5 5 39 0** |
| PIT | Robert Tonyan (expected, did not play) | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.7 0.5 5 0.04 [0-6 yds] / **did not play** |

Played but not expected by the model (3+ attempts / carries / targets): Will Shipley (PHI RB: 0 att, 4 car, 0 tgt, 9 yds), Max Hurleman (PIT WR: 0 att, 0 car, 7 tgt, 61 yds)

### Week 11: TB at DET (2026_11_TB_DET)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DET win chance | 66% | 61% | 66% | won |
| score DET-TB | 24.8-20.3 | 26.9-23.3 | spread +3.5, total 48.5 | 31-21 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DET | 36 [31-41] / **30** | 24 [20-29] / **27** | 351 [299-400] / **388.0** | 2.3 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| TB | 32 [27-37] / **42** | 30 [25-35] / **28** | 311 [265-359] / **274.0** | 2.3 [1-3] / **4.0** | 1.2 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DET | Jared Goff | QB1 | 100% | 21.9 32.3 251 1.7 0.7 [205-300 yds] / **20 28 279 2 0** | 2.8 6 0.09 [0-10 yds] / **5 12 0** |  |
| DET | Jahmyr Gibbs | RB1 | 96% |  | 18.5 80 0.73 [49-104 yds] / **23 98 2** | 5.0 3.7 30 0.21 [11-44 yds] / **5 4 20 0** |
| DET | Sione Vaki | RB2 | 63% |  | 4.2 18 0.14 [2-26 yds] / **1 -1 0** | 1.3 1.0 7 0.05 [0-10 yds] / **1 1 7 0** |
| DET | Jacob Saylors | RB3 | 100% |  | 1.5 6 0.05 [0-5 yds] / **0 0 0** | 0.2 0.2 1 0.01 [0-0 yds] / **0 0 0 0** |
| DET | Jameson Williams | WR1 | 97% |  | 0.3 2 0.01 [0-0 yds] / **0 0 0** | 6.1 3.9 53 0.36 [25-74 yds] / **4 4 93 1** |
| DET | Amon-Ra St. Brown | WR2 | 95% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 8.2 5.3 75 0.49 [41-101 yds] / **6 5 37 1** |
| DET | Isaac TeSlaa | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.6 2.3 29 0.19 [6-43 yds] / **3 0 0 0** |
| DET | Tay Martin | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 5 0.02 [0-0 yds] / **0 0 0 0** |
| DET | DeAndre Carter | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 6 0.03 [0-4 yds] / **0 0 0 0** |
| DET | Sam LaPorta | TE1 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 5.9 4.3 45 0.33 [23-62 yds] / **6 3 62 0** |
| DET | Brock Wright | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.08 [0-18 yds] / **2 2 42 0** |
| DET | Tyler Conklin | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 8 0.07 [0-12 yds] / **1 1 18 0** |
| TB | Baker Mayfield | QB1 | 100% | 17.1 27.1 185 1.0 0.7 [142-228 yds] / **20 33 187 2 0** | 3.6 17 0.14 [5-25 yds] / **6 36 0** |  |
| TB | Bucky Irving | RB1 | 95% |  | 16.5 70 0.49 [42-93 yds] / **18 68 1** | 3.1 2.3 17 0.09 [3-25 yds] / **4 3 32 0** |
| TB | Kenny Gainwell | RB2 | 97% |  | 7.4 30 0.21 [10-43 yds] / **4 16 0** | 2.3 1.7 13 0.07 [0-19 yds] / **5 4 43 0** |
| TB | Sean Tucker (expected, did not play) | RB3 | 100% |  | 2.7 12 0.07 [0-15 yds] / **did not play** | 0.2 0.1 1 0.01 [0-0 yds] / **did not play** |
| TB | Chris Godwin Jr. | WR1 | 97% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 4.9 3.0 40 0.23 [16-58 yds] / **3 3 13 0** |
| TB | Emeka Egbuka | WR2 | 98% |  | 0.5 2 0.03 [0-2 yds] / **0 0 0** | 6.2 3.7 48 0.26 [22-69 yds] / **5 2 18 0** |
| TB | Tez Johnson | WR3 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 2.9 1.7 21 0.10 [0-31 yds] / **3 2 17 0** |
| TB | Ted Hurst III | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.5 0.9 10 0.05 [0-13 yds] / **7 5 56 2** |
| TB | Kameron Johnson | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.02 [0-2 yds] / **0 0 0 0** |
| TB | Cade Otton | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.7 3.2 32 0.18 [13-45 yds] / **3 1 8 0** |
| TB | Payne Durham | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 6 0.04 [0-10 yds] / **0 0 0 0** |

### Week 11: TEN at DAL (2026_11_TEN_DAL)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DAL win chance | 73% | 73% | 75% | won |
| score DAL-TEN | 30.9-23.1 | 30.6-22.8 | spread +7.5, total 55.5 | 51-30 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DAL | 38 [33-42] / **36** | 26 [22-31] / **29** | 411 [355-463] / **481.0** | 2.0 [1-3] / **0.0** | 1.1 [0-2] / **0.0** |
| TEN | 40 [35-45] / **35** | 26 [21-30] / **28** | 348 [294-401] / **346.0** | 3.0 [2-4] / **5.0** | 1.4 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DAL | Dak Prescott | QB1 | 100% | 22.8 33.5 289 2.2 0.7 [242-344 yds] / **28 33 325 4 0** | 4.3 15 0.15 [4-22 yds] / **4 9 1** |  |
| DAL | Javonte Williams | RB1 | 96% |  | 21.1 95 0.91 [62-122 yds] / **18 67 1** | 3.1 2.3 19 0.16 [2-28 yds] / **3 3 24 1** |
| DAL | Hunter Luepke | FB | 100% |  | 0.7 4 0.03 [0-0 yds] / **0 0 0** | 0.5 0.4 4 0.03 [0-0 yds] / **0 0 0 0** |
| DAL | CeeDee Lamb | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 10.9 7.2 103 0.83 [64-135 yds] / **12 11 132 1** |
| DAL | Ryan Flournoy | WR2 | 96% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 5.5 3.6 50 0.35 [21-71 yds] / **1 1 11 0** |
| DAL | George Pickens | WR3 | 97% |  | 0.1 0 0.01 [0-0 yds] / **1 6 0** | 8.1 5.3 70 0.51 [35-98 yds] / **10 7 102 1** |
| DAL | KaVontae Turpin | WR4 | 100% |  | 1.5 8 0.11 [0-8 yds] / **2 41 1** | 1.1 0.7 10 0.07 [0-13 yds] / **1 0 0 0** |
| DAL | Camden Brown | WR5 | 100% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 1.0 0.7 9 0.07 [0-10 yds] / **0 0 0 0** |
| DAL | Brevyn Spann-Ford | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.5 26 0.20 [7-39 yds] / **2 2 5 1** |
| DAL | Luke Schoonmaker | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 8 0.06 [0-10 yds] / **1 1 6 0** |
| DAL | James Mitchell | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.05 [0-8 yds] / **2 2 40 0** |
| TEN | Cam Ward | QB1 | 100% | 21.5 33.7 240 1.4 0.9 [195-288 yds] / **21 30 248 2 0** | 4.2 19 0.21 [6-29 yds] / **2 3 1** |  |
| TEN | Tony Pollard | RB1 | 97% |  | 19.8 81 0.61 [53-103 yds] / **21 110 0** | 4.6 3.4 25 0.15 [10-36 yds] / **1 0 0 0** |
| TEN | Julius Chestnut | RB2 | 97% |  | 1.5 6 0.06 [0-6 yds] / **0 0 0** | 0.2 0.2 1 0.00 [0-0 yds] / **0 0 0 0** |
| TEN | Carnell Tate | WR1 | 86% |  | 0.1 0 0.01 [0-0 yds] / **0 0 0** | 8.7 5.4 72 0.44 [42-96 yds] / **5 2 58 1** |
| TEN | Elic Ayomanor | WR2 | 96% |  | 0.1 1 0.00 [0-0 yds] / **0 0 0** | 6.5 4.0 52 0.30 [21-73 yds] / **3 3 27 0** |
| TEN | Chimere Dike | WR3 | 96% |  | 0.7 4 0.05 [0-0 yds] / **1 4 0** | 4.3 2.6 32 0.15 [10-47 yds] / **7 6 69 0** |
| TEN | Calvin Ridley | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.1 12 0.07 [0-17 yds] / **6 5 68 1** |
| TEN | Xavier Restrepo | WR5 | 100% |  | 0.1 1 0.01 [0-0 yds] / **0 0 0** | 1.8 1.1 13 0.07 [0-19 yds] / **1 1 5 0** |
| TEN | Gunnar Helm | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.2 3.6 36 0.24 [15-50 yds] / **3 2 14 0** |
| TEN | Daniel Bellinger | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.6 15 0.10 [0-24 yds] / **1 1 5 0** |

Played but not expected by the model (3+ attempts / carries / targets): Michael Carter (TEN RB: 0 att, 4 car, 1 tgt, 11 yds), Jashaun Corbin (DAL RB: 0 att, 5 car, 1 tgt, 37 yds)

### Week 11: NYJ at LAC (2026_11_NYJ_LAC)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| LAC win chance | 59% | 58% | 62% | lost |
| score LAC-NYJ | 21.6-18.9 | 23.5-20.8 | spread +3.0, total 43.5 | 24-27 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| LAC | 34 [28-38] / **32** | 29 [24-34] / **30** | 316 [268-368] / **261.0** | 2.4 [1-3] / **6.0** | 1.0 [0-2] / **0.0** |
| NYJ | 36 [31-41] / **23** | 25 [20-30] / **37** | 301 [250-349] / **341.0** | 3.0 [2-4] / **1.0** | 1.3 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| LAC | Justin Herbert | QB1 | 100% | 18.9 28.6 198 1.2 0.6 [155-238 yds] / **15 21 131 2 0** | 5.3 23 0.19 [9-32 yds] / **8 32 1** |  |
| LAC | Omarion Hampton | RB1 | 96% |  | 14.9 63 0.49 [35-84 yds] / **14 89 0** | 2.2 1.7 13 0.10 [0-19 yds] / **1 1 4 0** |
| LAC | Kimani Vidal | RB2 | 97% |  | 6.0 24 0.18 [7-34 yds] / **7 36 0** | 2.6 1.9 14 0.08 [0-21 yds] / **2 2 18 0** |
| LAC | Keaton Mitchell | RB3 | 100% |  | 3.6 16 0.12 [0-22 yds] / **0 0 0** | 1.6 1.2 9 0.04 [0-13 yds] / **1 1 6 0** |
| LAC | Scott Matlock | FB | 100% |  | 0.3 1 0.01 [0-0 yds] / **0 0 0** | 0.7 0.5 4 0.03 [0-4 yds] / **0 0 0 0** |
| LAC | Quentin Johnston | WR1 | 97% |  | 0.3 2 0.02 [0-0 yds] / **1 1 0** | 4.5 2.8 37 0.23 [14-53 yds] / **2 1 9 0** |
| LAC | Tre Harris | WR2 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 5.4 3.3 44 0.24 [19-61 yds] / **2 2 28 0** |
| LAC | Ladd McConkey | WR3 | 78% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.9 2.4 28 0.15 [6-44 yds] / **8 5 37 2** |
| LAC | Theo Wease Jr. | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.04 [0-12 yds] / **0 0 0 0** |
| LAC | Derius Davis | WR5 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.6 6 0.02 [0-8 yds] / **0 0 0 0** |
| LAC | Charlie Kolar | TE1 | 74% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.9 2.8 28 0.15 [11-42 yds] / **1 1 8 0** |
| LAC | Oronde Gadsden II | TE2 | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 15 0.10 [0-22 yds] / **0 0 0 0** |
| LAC | David Njoku | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.2 1.5 14 0.09 [0-22 yds] / **4 2 21 0** |
| NYJ | Geno Smith | QB1 | 100% | 19.6 30.9 208 1.0 0.8 [166-250 yds] / **17 21 176 3 0** | 3.1 11 0.10 [2-17 yds] / **1 4 0** |  |
| NYJ | Braelon Allen | RB1 | 97% |  | 9.5 38 0.24 [18-53 yds] / **16 75 0** | 2.6 1.9 14 0.08 [2-21 yds] / **1 1 9 0** |
| NYJ | Breece Hall | RB2 | 96% |  | 9.9 40 0.27 [19-55 yds] / **20 86 0** | 3.1 2.3 17 0.09 [4-25 yds] / **3 3 14 1** |
| NYJ | Garrett Wilson | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 8.3 5.0 66 0.29 [36-90 yds] / **5 3 39 0** |
| NYJ | Adonai Mitchell | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 3.7 48 0.23 [23-66 yds] / **3 2 30 0** |
| NYJ | Tim Patrick | WR3 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.4 17 0.08 [0-26 yds] / **1 1 5 0** |
| NYJ | Malik McClain (expected, did not play) | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **did not play** | 0.2 0.1 2 0.01 [0-0 yds] / **did not play** |
| NYJ | Mason Taylor | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 3.0 29 0.14 [11-42 yds] / **2 2 25 0** |
| NYJ | Kenyon Sadiq | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.0 1.4 13 0.07 [0-20 yds] / **3 3 30 0** |

### Week 11: JAX at NYG (2026_11_JAX_NYG)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| NYG win chance | 41% | 28% | 31% | won |
| score NYG-JAX | 21.8-24.9 | 19.0-26.3 | spread -6.0, total 45.5 | 23-18 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| NYG | 38 [32-42] / **43** | 24 [19-29] / **22** | 328 [280-378] / **243.0** | 2.7 [1-4] / **1.0** | 1.2 [0-2] / **1.0** |
| JAX | 35 [30-40] / **50** | 25 [20-30] / **17** | 355 [303-407] / **355.0** | 2.0 [1-3] / **3.0** | 1.0 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| NYG | J.J. McCarthy | QB1 | 100% | 21.4 32.4 233 1.4 0.7 [188-276 yds] / **18 38 173 1 0** | 3.8 15 0.16 [5-22 yds] / **7 33 0** |  |
| NYG | Cam Skattebo | RB1 | 95% |  | 14.4 60 0.47 [35-79 yds] / **14 34 0** | 2.9 2.1 16 0.11 [3-24 yds] / **7 3 14 0** |
| NYG | Devin Singletary | RB2 | 97% |  | 6.7 28 0.20 [9-40 yds] / **1 5 0** | 1.9 1.4 11 0.07 [0-16 yds] / **1 1 5 0** |
| NYG | Patrick Ricard | FB | 100% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.5 3 0.02 [0-4 yds] / **0 0 0 0** |
| NYG | Malachi Fields | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.0 3.1 41 0.24 [17-56 yds] / **5 2 25 0** |
| NYG | Malik Nabers | WR2 | 97% |  | 0.0 0 0.01 [0-0 yds] / **0 0 0** | 7.8 4.8 64 0.35 [33-87 yds] / **12 7 55 1** |
| NYG | Darnell Mooney | WR3 | 97% |  | 0.4 2 0.03 [0-0 yds] / **0 0 0** | 3.7 2.3 27 0.13 [7-42 yds] / **5 0 0 0** |
| NYG | Jalin Hyatt | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.7 0.4 5 0.03 [0-3 yds] / **2 1 4 0** |
| NYG | Xavier Gipson | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.03 [0-4 yds] / **1 1 6 0** |
| NYG | Isaiah Likely | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 5.4 54 0.37 [31-73 yds] / **3 1 35 0** |
| NYG | Theo Johnson | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 12 0.08 [0-19 yds] / **1 1 15 0** |
| NYG | Chris Manhertz | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 7 0.05 [0-11 yds] / **1 1 14 0** |
| JAX | Trevor Lawrence | QB1 | 100% | 20.8 30.8 242 1.7 0.6 [195-288 yds] / **25 47 301 1 2** | 4.3 17 0.19 [5-25 yds] / **3 7 0** |  |
| JAX | Bhayshul Tuten | RB1 | 96% |  | 13.6 61 0.50 [35-80 yds] / **10 33 0** | 2.6 2.0 16 0.10 [2-24 yds] / **3 3 20 0** |
| JAX | Chris Rodriguez Jr. | RB2 | 96% |  | 5.3 24 0.18 [6-34 yds] / **4 28 0** | 0.9 0.7 6 0.04 [0-7 yds] / **1 1 13 0** |
| JAX | Jakobi Meyers | WR1 | 98% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 5.8 3.8 53 0.36 [25-73 yds] / **10 4 85 0** |
| JAX | Parker Washington | WR2 | 97% |  | 0.2 1 0.02 [0-0 yds] / **0 0 0** | 7.1 4.5 63 0.41 [32-86 yds] / **17 8 103 0** |
| JAX | Brian Thomas Jr. | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.1 27 0.17 [6-40 yds] / **3 1 18 1** |
| JAX | Josh Cameron | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.6 1.0 13 0.11 [0-19 yds] / **7 3 44 0** |
| JAX | Travis Hunter | WR5 | 100% |  | 0.4 2 0.01 [0-0 yds] / **1 9 0** | 1.2 0.7 9 0.06 [0-12 yds] / **1 1 3 0** |
| JAX | Brenton Strange | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.8 3.4 36 0.25 [15-50 yds] / **3 3 16 0** |
| JAX | Nate Boerkircher | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.8 1.3 13 0.10 [0-19 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Jameis Winston (NYG QB: 1 att, 3 car, 0 tgt, 5 yds)

### Week 11: LV at DEN (2026_11_LV_DEN)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| DEN win chance | 74% | 80% | 83% | won |
| score DEN-LV | 25.7-17.6 | 26.3-15.5 | spread +11.5, total 41.5 | 38-24 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| DEN | 36 [31-40] / **37** | 25 [21-30] / **32** | 357 [303-406] / **353.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **1.0** |
| LV | 39 [33-43] / **44** | 25 [20-29] / **24** | 293 [241-342] / **370.0** | 3.3 [2-5] / **5.0** | 1.4 [0-2] / **1.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| DEN | Bo Nix | QB1 | 100% | 21.7 31.8 246 1.6 0.6 [203-290 yds] / **19 35 225 1 1** | 5.1 18 0.23 [5-26 yds] / **6 5 0** |  |
| DEN | Jonah Coleman | RB1 | 95% |  | 12.1 53 0.45 [29-72 yds] / **24 111 3** | 4.1 3.2 26 0.17 [8-38 yds] / **5 4 18 0** |
| DEN | J.K. Dobbins | RB2 | 96% |  | 8.7 38 0.32 [14-54 yds] / **1 0 0** | 1.4 1.1 9 0.06 [0-13 yds] / **0 0 0 0** |
| DEN | Adam Prentice | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **1 3 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| DEN | Courtland Sutton | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.0 4.4 61 0.42 [33-84 yds] / **2 0 0 0** |
| DEN | Pat Bryant | WR2 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 4.3 2.7 38 0.22 [14-53 yds] / **4 3 32 0** |
| DEN | Troy Franklin | WR3 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 27 0.15 [6-40 yds] / **2 0 0 0** |
| DEN | Jaylen Waddle | WR4 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.1 2.0 25 0.15 [2-39 yds] / **6 3 61 0** |
| DEN | Marvin Mims Jr. | WR5 | 100% |  | 0.8 5 0.05 [0-6 yds] / **1 11 0** | 1.9 1.2 15 0.10 [0-23 yds] / **2 1 36 0** |
| DEN | Adam Trautman | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.9 2.1 22 0.17 [6-33 yds] / **1 1 1 1** |
| DEN | Evan Engram | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.2 2.3 22 0.16 [5-33 yds] / **8 6 74 0** |
| DEN | Nate Adkins | TE3 | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 1.7 1.2 12 0.07 [0-19 yds] / **2 1 3 0** |
| LV | Fernando Mendoza | QB1 | 100% | 19.7 31.7 200 0.9 0.9 [158-243 yds] / **18 37 267 3 1** | 4.5 21 0.17 [9-31 yds] / **4 22 0** |  |
| LV | Ashton Jeanty | RB1 | 97% |  | 10.7 43 0.30 [22-58 yds] / **11 79 0** | 5.6 4.0 29 0.14 [12-41 yds] / **8 5 90 1** |
| LV | Mike Washington Jr. | RB2 | 96% |  | 8.1 31 0.20 [13-44 yds] / **9 42 0** | 1.2 0.9 6 0.03 [0-10 yds] / **0 0 0 0** |
| LV | Dylan Laube | RB3 | 100% |  | 1.5 6 0.04 [0-6 yds] / **0 0 0** | 0.8 0.5 4 0.01 [0-5 yds] / **0 0 0 0** |
| LV | Connor Heyward | FB | 100% |  | 0.4 1 0.01 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **0 0 0 0** |
| LV | Tre Tucker | WR1 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 6.4 3.9 48 0.23 [23-67 yds] / **10 2 50 0** |
| LV | Jalen Nailor | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.3 3.1 39 0.18 [16-56 yds] / **5 1 16 0** |
| LV | Jack Bech | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.5 2.7 30 0.10 [10-43 yds] / **9 8 88 1** |
| LV | Cody White | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.7 8 0.04 [0-11 yds] / **0 0 0 0** |
| LV | Dareke Young | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 6 0.01 [0-6 yds] / **0 0 0 0** |
| LV | Michael Mayer | TE1 | 99% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 5.4 3.6 34 0.19 [17-48 yds] / **4 1 4 0** |
| LV | Ian Thomas | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.0 0.7 6 0.04 [0-9 yds] / **1 1 19 1** |
| LV | Carter Runyon | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.5 0.4 3 0.01 [0-0 yds] / **0 0 0 0** |

### Week 11: MIN at SF (2026_11_MIN_SF)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| SF win chance | 66% | 63% | 64% | won |
| score SF-MIN | 25.9-20.1 | 23.9-19.5 | spread +4.5, total 44.5 | 35-10 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| SF | 37 [32-42] / **28** | 26 [22-31] / **22** | 360 [312-410] / **344.0** | 2.2 [1-3] / **1.0** | 1.1 [0-2] / **0.0** |
| MIN | 40 [35-45] / **44** | 22 [17-26] / **21** | 315 [259-367] / **324.0** | 3.3 [2-4] / **1.0** | 1.3 [0-2] / **2.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| SF | Brock Purdy | QB1 | 100% | 21.7 31.9 243 1.6 0.6 [201-289 yds] / **21 26 255 3 0** | 5.3 21 0.19 [8-31 yds] / **0 0 0** |  |
| SF | Christian McCaffrey | RB1 | 97% |  | 12.1 53 0.46 [28-73 yds] / **12 49 1** | 4.9 3.7 30 0.21 [12-42 yds] / **3 2 13 0** |
| SF | Kaelon Black | RB2 | 96% |  | 7.0 31 0.24 [13-43 yds] / **6 8 0** | 1.3 1.0 8 0.06 [0-11 yds] / **1 1 7 0** |
| SF | Jordan James | RB3 | 100% |  | 1.6 7 0.07 [0-8 yds] / **2 7 0** | 0.3 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| SF | Kyle Juszczyk | FB | 100% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 0.9 0.7 5 0.04 [0-7 yds] / **2 2 13 0** |
| SF | Deebo Samuel Sr. | WR1 | 96% |  | 1.6 8 0.12 [0-13 yds] / **2 27 0** | 4.4 2.8 39 0.29 [16-55 yds] / **4 3 20 0** |
| SF | Jordan Watkins | WR2 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.8 2.4 33 0.19 [9-49 yds] / **1 1 19 0** |
| SF | Mike Evans | WR3 | 77% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.6 3.6 45 0.29 [18-65 yds] / **7 6 109 1** |
| SF | Keenan Allen | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.4 2.2 28 0.17 [4-44 yds] / **4 3 38 0** |
| SF | Jacob Cowing | WR5 | 100% |  | 0.3 2 0.02 [0-0 yds] / **0 0 0** | 1.4 0.9 11 0.07 [0-16 yds] / **0 0 0 0** |
| SF | George Kittle | TE1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.4 5.3 56 0.37 [30-77 yds] / **3 3 34 2** |
| SF | Luke Farrell | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.07 [0-11 yds] / **1 1 7 0** |
| SF | Brayden Willis | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.4 0.3 3 0.02 [0-0 yds] / **0 0 0 0** |
| MIN | Kirk Cousins | QB1 | 100% | 22.2 34.6 235 1.2 0.9 [190-280 yds] / **26 38 235 0 1** | 2.8 9 0.12 [0-15 yds] / **1 0 0** |  |
| MIN | Jordan Mason | RB1 | 96% |  | 10.0 41 0.31 [20-57 yds] / **11 38 0** | 2.1 1.5 12 0.05 [0-17 yds] / **1 1 -1 0** |
| MIN | Aaron Jones | RB2 | 96% |  | 9.1 37 0.29 [17-49 yds] / **8 30 1** | 2.9 2.1 15 0.07 [3-22 yds] / **1 1 13 0** |
| MIN | DeeJay Dallas | RB3 | 100% |  | 0.7 3 0.03 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **1 1 10 0** |
| MIN | Max Bredeson | FB | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.6 0.4 3 0.02 [0-2 yds] / **0 0 0 0** |
| MIN | Justin Jefferson | WR1 | 97% |  | 0.1 1 0.01 [0-0 yds] / **1 1 0** | 9.9 6.1 77 0.43 [47-101 yds] / **9 7 86 0** |
| MIN | Jauan Jennings | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.5 2.1 27 0.13 [8-40 yds] / **6 3 20 0** |
| MIN | Tai Felton | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.3 2.0 22 0.10 [4-34 yds] / **12 6 42 0** |
| MIN | Myles Price | WR4 | 100% |  | 0.3 1 0.02 [0-0 yds] / **0 0 0** | 2.0 1.2 15 0.07 [0-21 yds] / **2 2 26 0** |
| MIN | Jeshaun Jones | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 0.8 0.5 5 0.03 [0-5 yds] / **1 1 8 0** |
| MIN | T.J. Hockenson | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.7 4.7 45 0.26 [24-62 yds] / **7 6 55 0** |
| MIN | Gavin Bartholomew | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.4 1.7 15 0.09 [0-24 yds] / **3 1 5 0** |
| MIN | Ben Yurosek | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 11 0.06 [0-16 yds] / **0 0 0 0** |

Played but not expected by the model (3+ attempts / carries / targets): Carson Wentz (MIN QB: 5 att, 0 car, 0 tgt, 29 yds), Mac Jones (SF QB: 1 att, 3 car, 0 tgt, 4 yds)

### Week 11: CIN at WAS (2026_11_CIN_WAS)

| | unanchored model | anchored model | sportsbook (no-vig) | real |
|---|---:|---:|---:|---:|
| WAS win chance | 44% | 31% | 28% | won |
| score WAS-CIN | 26.1-28.1 | 24.7-30.7 | spread -6.0, total 54.5 | 22-20 |

Team totals (unanchored model mean [25-75%] vs real):

| team | dropbacks | rush att (designed + scrambles, no kneels) | total yds | sacks | turnovers |
|---|---|---|---|---|---|
| WAS | 41 [35-46] / **40** | 26 [22-31] / **26** | 374 [321-429] / **428.0** | 2.5 [1-3] / **3.0** | 1.2 [0-2] / **0.0** |
| CIN | 41 [36-46] / **43** | 20 [15-24] / **13** | 382 [325-431] / **313.0** | 2.2 [1-3] / **3.0** | 1.1 [0-2] / **0.0** |

Players (unanchored model mean [25-75%] vs **real**; passing C/A yds TD INT, rushing att yds TD, receiving tgt rec yds TD):

| team | player | slot | P(active) | passing | rushing | receiving |
|---|---|---|---:|---|---|---|
| WAS | Jayden Daniels | QB1 | 100% | 22.3 33.2 253 1.7 0.8 [208-298 yds] / **23 35 289 0 0** | 6.4 33 0.33 [17-46 yds] / **6 55 0** |  |
| WAS | Rachaad White | RB1 | 37% |  | 8.5 37 0.31 [16-53 yds] / **0 0 0** | 3.1 2.4 20 0.14 [5-28 yds] / **0 0 0 0** |
| WAS | Austin Ekeler | RB2 | 95% |  | 8.7 37 0.30 [13-53 yds] / **7 41 0** | 2.5 1.8 14 0.12 [0-22 yds] / **3 2 3 0** |
| WAS | Jacory Croskey-Merritt | RB3 | 100% |  | 9.2 40 0.33 [13-57 yds] / **13 54 1** | 1.1 0.8 7 0.04 [0-9 yds] / **3 2 23 0** |
| WAS | Antonio Williams | WR1 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 5.7 3.6 49 0.35 [22-68 yds] / **11 9 122 0** |
| WAS | Stefon Diggs | WR2 | 96% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 6.9 4.3 59 0.36 [30-82 yds] / **6 4 45 0** |
| WAS | Treylon Burks | WR3 | 97% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 4.3 2.7 35 0.21 [12-52 yds] / **3 2 30 0** |
| WAS | Van Jefferson | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.1 1.4 17 0.10 [0-25 yds] / **1 0 0 0** |
| WAS | Luke McCaffrey | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.7 8 0.05 [0-10 yds] / **0 0 0 0** |
| WAS | Chig Okonkwo | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 6.3 4.5 46 0.38 [24-64 yds] / **5 4 66 0** |
| WAS | Ben Sinnott | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.9 1.3 13 0.10 [0-19 yds] / **0 0 0 0** |
| CIN | Joe Burrow | QB1 | 100% | 24.9 36.7 296 2.2 0.7 [245-348 yds] / **28 40 300 2 0** | 3.2 11 0.17 [1-16 yds] / **2 -1 0** |  |
| CIN | Chase Brown | RB1 | 95% |  | 10.6 47 0.44 [24-65 yds] / **6 6 0** | 5.8 4.5 36 0.26 [14-51 yds] / **8 5 30 0** |
| CIN | Samaje Perine | RB2 | 96% |  | 5.7 25 0.22 [6-36 yds] / **6 26 0** | 1.9 1.5 12 0.08 [0-16 yds] / **4 4 71 0** |
| CIN | Tahj Brooks | RB3 | 100% |  | 1.5 7 0.06 [0-8 yds] / **0 0 0** | 0.2 0.2 2 0.01 [0-0 yds] / **0 0 0 0** |
| CIN | Ja'Marr Chase | WR1 | 97% |  | 0.1 0 0.00 [0-0 yds] / **0 0 0** | 10.4 6.7 95 0.72 [56-126 yds] / **9 5 31 0** |
| CIN | Tee Higgins | WR2 | 96% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 7.6 4.9 69 0.53 [36-95 yds] / **3 2 43 1** |
| CIN | Dohnte Meyers | WR3 | 97% |  | 0.2 1 0.01 [0-0 yds] / **0 0 0** | 3.2 2.1 27 0.21 [5-39 yds] / **2 1 2 0** |
| CIN | Colbie Young | WR4 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.2 0.8 10 0.08 [0-12 yds] / **2 1 4 1** |
| CIN | Mitchell Tinsley | WR5 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.7 1.1 14 0.08 [0-19 yds] / **0 0 0 0** |
| CIN | Drew Sample | TE1 | 98% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 3.1 2.2 24 0.18 [6-34 yds] / **1 1 9 0** |
| CIN | Mike Gesicki | TE2 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 2.6 1.9 20 0.14 [0-29 yds] / **6 5 77 0** |
| CIN | Jack Endries | TE3 | 100% |  | 0.0 0 0.00 [0-0 yds] / **0 0 0** | 1.1 0.8 8 0.08 [0-10 yds] / **5 4 33 0** |

