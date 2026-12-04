# Rating system — Phase 1 report (QB accuracy) + coverage-split check

Date: 2026-12-03. Tuning seasons 2019–2023, holdout 2024–2025, 2026 reported separately.
Nothing is switched on: `config/ratings.toml` has `qb_accuracy = false`.

## What was built
- `src/nflsim/ratings/engine.py`: the shared engine. Layers: recency by games played, team-change reset,
  change detection (symmetric or decline-only), age shift, shrinkage `w = n_eff / (n_eff + K)`.
  Every layer is a config switch.
- `src/nflsim/ratings/qb_accuracy.py`: inputs (complete − cp per attempt, garbage time ×0.25, optional
  opponent adjustment), the draft-group prior, the delta-method age curve, the evaluator, the precomputed
  as-of table and the sim lookup.
- `src/nflsim/ratings/play_extras.py`: per-play cp, air yards and YAC lined up with the drive templates
  (370,779 rows, verified).
- Option B redraw: `players.redraw_completions` re-draws each targeted pass's completion with
  log-odds = logit(cp) + rating shift. The redraw is coupled to the template play, so a shift of 0
  changes nothing.
  - Interceptions and TD plays are kept.
  - New completions get air yards + a YAC draw at that depth.
  - Drive yards are rescaled as before.
- Switches: `Ratings` / `config/ratings.toml`, `simulate_game(..., ratings=)`, `fix_backtest.py --ratings`.
- New data, downloaded only when named so the daily refresh is unchanged:
  - participation 2016–25 (2026 not published);
  - NGS 2016–26;
  - PFR advanced 2018–26;
  - FTN 2022–26;
  - pbp 2010–15 for aging;
  - players table.
- Tests: `tests/test_ratings.py` (12, including the 140-attempt / K = 400 → 25.9% example and two
  future-leak tests). Full suite: 135 passed.

## Variant table (rating level: log loss of every pass attempt's completion)
Gain = baseline log loss − variant log loss, ×1000 per attempt (higher is better). Baseline (a) = league
completion given cp, which is what the sim's borrowed plays give on average.
Baseline log loss: tuning 0.56723, holdout 0.56056.

| Variant | Settings fit on tuning | Tuning gain | Holdout gain | 2026 gain |
|---|---|---|---|---|
| a. Current sim | — | 0 | 0 | 0 |
| b. Shrinkage only (opp-adjusted) | K=100 | +0.82 | +1.10 | +1.01 |
| b'. Shrinkage only, no opponent adjustment | K=100 | +0.82 | +1.15 | +0.98 |
| c. + recency | K=100, half-life 34 games | +0.86 | +1.22 | +1.10 |
| d. + decline-only change detection | z>2.5, strength 1.0 | +0.86 | +1.22 | +1.09 |
| e. + symmetric change detection | z>1.5, strength 1.0 | +0.89 | +1.25 | +1.00 |
| f. + age curve | — | +0.91 | +1.34 | +1.07 |
| + team-change reset | carry 1.0 (no reset) won | +0.91 | +1.34 | +1.07 |
| g. Chosen core (f, no opponent adjustment) | K=100, hl 34, symmetric, age | +0.91 | **+1.40** | +1.02 |
| g + blend (cpoe .80 / PFR bad throws .07 / FTN catchable .14) | — | +0.92 | +1.37 | +1.07 |

h (scheme splits) waits for Phase 5.

Half-life scan (best K for each):

| Half-life | 4 | 8 | 17 | 34 | 51 | none |
|---|---|---|---|---|---|---|
| Best K | 25 | 50 | 50 | 100 | 100 | 100 |
| Tuning gain | .68 | .80 | .85 | .86 | .85 | .82 |
| Holdout gain | 1.16 | 1.27 | 1.31 | 1.22 | 1.19 | 1.10 |

QB-games with 15+ attempts, holdout (n = 1,126):
- predicted vs actual completion-over-expected correlation: 0.28;
- completions RMSE: 2.56 → 2.48.

## Fitted settings in plain language
- **K = 100 attempts.** A QB's own record gets 50% trust at 100 attempts, 83% at 500, and 94% after a full
  season.
  - Accuracy stabilizes much faster than the spec expected.
  - Part of the reason: the fitted log-odds scale is 0.86 (< 1), which adds back a little shrinkage at use time.
- **Half-life 34 games played (about two seasons).** A game from two seasons ago counts half. Byes,
  injuries and offseasons don't age the data.
- **Change detection: symmetric.** It beats decline-only (+1.25 vs +1.22 holdout). If the last 8 games
  differ from the earlier ones by more than 1.5 standard errors, older games are discounted. At z = 2.5,
  for example, they keep 37% of their weight.
- **Team change:** no reset. Accuracy moves with the QB; carrying 75/50/25% of old games was worse.
- **Opponent adjustment:** off. It tied on tuning (+0.909 both ways) and was slightly worse on holdout.
- **Blend:** PFR bad throws and FTN catchable rate add +0.03 on holdout. That's not worth the extra data
  dependency, so the blend is off.
- **Priors (rookie first-season completion over expected), by draft group:**

  | Group | Prior |
  |---|---|
  | Round 1 | −1.9 pts |
  | Rounds 2–3 | −2.2 pts |
  | Rounds 4–7 | −5.9 pts |
  | Undrafted | −2.3 pts |

- **Age curve** (delta method, pairs 2010–2023 with 200+ attempts in both seasons, garbage time
  excluded; smoothed change per year, completion-over-expected points):

  | Age | 21 | 22 | 23 | 24 | 25–29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Change/yr | +.7 | +.9 | +.6 | +.3 | −.1 to +.3 | −.2 | 0 | −.65 | −.15 | −.35 | +.05 | −.4 | −.6 | −1.3 | −1.0 |

  Compared with your analysis:
  - It rises through 24 and is flat at 28–30, which matches.
  - It declines from 32 rather than 31, and more gently on average (about −0.4/yr for 32–37, vs
    your −0.6 to −0.7). My sample is smaller: I fit on 2010–2023 only, to keep the holdout clean
    (about 300 pairs, 5–30 per age), and I smooth over 3 ages.
  - One curve is used for all QBs, as you specified.

## Sim-level backtest (749 games, 2,000 sims, same seeds; proxy lines)
| Variant | Holdout Brier / log loss | 2026 Brier / log loss | QB completions corr (holdout) |
|---|---|---|---|
| base | 0.1805 / 0.5263 | 0.1796 / 0.5263 | 0.119 |
| base + QB accuracy | 0.1805 / 0.5263 | 0.1796 / 0.5261 | 0.125 |
| comboA | 0.1784 / 0.5207 | 0.1781 / 0.5218 | 0.232 |
| comboA + QB accuracy | 0.1785 / 0.5205 | 0.1781 / 0.5218 | 0.222 |

Paired change in log loss (×1e-3, negative = better; SE clustered by game):

| | Completions | Pass yards | Receptions | Rec yards |
|---|---|---|---|---|
| base → +QB acc, holdout | +1.6 ± 3.0 | +0.3 ± 2.0 | −0.1 ± 0.3 | −0.2 ± 0.2 |
| base → +QB acc, 2026 | +0.4 ± 4.2 | −1.8 ± 3.0 | −0.2 ± 0.4 | −0.5 ± 0.4 |
| comboA → +QB acc, holdout | **+4.0 ± 2.0** | +1.0 ± 1.5 | +0.5 ± 0.4 | +0.2 ± 0.3 |
| comboA → +QB acc, 2026 | +1.5 ± 3.2 | −1.4 ± 2.4 | +0.3 ± 0.6 | −0.5 ± 0.5 |

Pinball loss (quantile loss over p5–p95, a CRPS proxy), holdout:
- pass yards: 17.40 → 17.37;
- completions: 1.442 → 1.445.

**Gate: fail. QB accuracy stays off.**
- Every sim-level change is within noise, except completions with comboA, which got worse by 2 SE on holdout.
- The rating is real at the play level. But the rating's shift explains actual completion residuals with a
  slope of 0.74 (it overshoots).
- Likely cause: double counting. The drive model already uses the QB's EPA rating, so good QBs already get
  more successful drives, and the completions those drives contain.
- Fixing this means fitting the sim-level scale (or removing the overlap with the drive model's QB term) on
  tuning-season sim runs. That costs about 30 minutes of compute.

## Spot checks (rating before the season vs that season's actual completion over expected, pts)
| QB | Season | Note | Before | Trust | Actual |
|---|---|---|---|---|---|
| Shedeur Sanders | 2025 | rookie, 5th round | −5.9 | 0 | −5.0 |
| Shedeur Sanders | 2026 | 2nd year (33 att so far) | −5.3 | .60 | −6.3 |
| Caleb Williams | 2024 | #1 pick | −1.9 | 0 | −0.1 |
| Jayden Daniels | 2024 | #2 pick | −1.9 | 0 | +3.3 |
| Drake Maye | 2025 | 2nd year | +2.8 | .68 | +8.0 |
| Aaron Rodgers | 2024 | age 40 | +0.3 | .92 | −2.6 |
| Aaron Rodgers | 2025 | age 41, NYJ→PIT | −0.5 | .93 | −0.4 |
| Matthew Stafford | 2025 | age 37 | −1.4 | .93 | +0.7 |
| Joe Flacco | 2025 | age 40 | −3.0 | .91 | −2.8 |
| Sam Darnold | 2024 | CAR/SF→MIN | −0.4 | .88 | +3.2 |
| Sam Darnold | 2025 | MIN→SEA | +1.9 | .90 | +4.7 |
| Kirk Cousins | 2024 | MIN→ATL | +2.1 | .93 | +1.0 |
| Russell Wilson | 2024 | DEN→PIT | +2.6 | .92 | +5.1 |
| Geno Smith | 2025 | SEA→LV | +3.9 | .85 | +0.7 |

Mean absolute error over all 18 checks: rating 2.2 pts, league-average baseline 2.7 pts.
- Misses cluster on breakout seasons (Daniels, Maye, Darnold) and team changes.
- WR-whose-QB-changed and RB-whose-starter-got-hurt checks belong to Phases 2 and 3, since they're usage ratings.

## Sanity flags (this week's slate, model vs book no-vig gap > 20 pts)
| Model | Flagged markets |
|---|---|
| base | 23 |
| base + QB accuracy | 21 |
| comboA | 17 |
| comboA + QB accuracy | 16 |

Burrow, comboA + QB accuracy: completions under 47.6% vs book 47.2% (comboA alone: 56.8%).

## Runtime
- 2.47 → 2.51 s per game at 2,000 sims (+2%).
- The rating table builds in about 10 s.
- At sim time a rating is a table lookup.

## Coverage-split persistence (your item 3)
Each player-season's split difference was correlated with the same player's next season, plus an
odd/even-week split-half check. A random "placebo" split shows what pure noise gives.

| Split | Who / metric | Year-to-year r (95% CI) | Placebo |
|---|---|---|---|
| Man vs zone | QB EPA / cpoe | −0.02 / −0.06 (CIs span 0) | −0.04 / 0.00 |
| Single- vs two-high | QB EPA / cpoe | +0.02 / +0.03 | |
| Cover 3 vs other | QB EPA / cpoe | −0.07 / −0.01 | |
| Blitz vs not (FTN 2022+) | QB EPA / cpoe | +0.01 / +0.11 (−.11 to .31) | |
| Play action | QB EPA / cpoe | −0.01 / +0.13 | |
| Pressure vs not | QB EPA | **+0.43 (.32–.52)**, split-half reliability .60 | |
| Man vs zone | receiver yds/target / cpoe | +0.11 (.04–.18) / +0.08 | +0.03 / +0.05 |
| Cover 3 / single-high / blitz | receiver efficiency | −0.06 to +0.08 | |
| Man vs zone | receiver **target share** | +0.54 raw; +0.25 after removing position | +0.03 |
| Single- vs two-high | receiver target share | +0.44 raw; +0.19 after position | |
| Blitz | receiver target share | +0.28 raw; +0.07 after position | |

Within-position target share vs man/zone, year to year: WR 0.16, TE 0.29, RB 0.44.

Conclusions:
1. **Efficiency vs coverage is noise.** A QB or receiver who "does well against Cover 3" one year doesn't
   carry it into the next. These splits stay off.
2. **Pressure handling persists strongly.** It belongs with the pressure / OL units (Phase 4), as the spec
   says, not with coverage.
3. **Who gets targeted against man vs zone persists**, even within position, and most clearly for TEs and
   RBs. That's the one coverage split worth building for 2026. It needs each defense's 2026 man/zone rate,
   which nflverse hasn't published. Options:
   - estimate it from 2025 when the defensive play-caller is unchanged;
   - wait until 2026 participation data appears.

## Not done yet
**Play-caller list:** not built. Nothing in Phase 1 uses it. It's first needed for the usage resets in
Phase 2 and the tendencies in Phase 4. 2026 midseason changes will need a web check.

## Follow-up: the "double counting" fix (same day)
Two ways to put the rating into the sim were compared on tuning-season sim runs (2022–23, 569 games,
same seeds):
- **additive** (original): add the rating on top of the borrowed drives.
- **target** (new, `sim_mode = "target"`): measure the completion-over-expected the borrowed drives already
  give this QB, and add only the gap to his rating. This removes any double count with the drive model by
  construction.

| 2022–23 vs baseline | Additive | Target |
|---|---|---|
| Completions log loss (×1e-3) | **−5.2 ± 2.4** | +2.0 ± 3.0 |
| Pass yards | −2.5 ± 2.2 | +3.5 ± 2.3 |
| Receptions / rec yards | −0.3 / −0.2 | −0.1 / +0.3 |
| QB completions corr (base 0.189) | **0.243** | 0.194 |
| Slope of actual miss on the shift (1 = right size) | 2.48 | 0.66 |

Target mode is worse: removing the "double count" removes real signal. Additive is better on tuning.

Slope by season (additive; 1 = right size, < 1 = too big, > 1 = too small):

| Season | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| Slope (± SE) | 3.5 ± .6 | 1.5 ± .6 | 1.3 ± .6 | 0.35 ± .46 | 0.8 ± .8 |

Pooled over all five: about 1.4 ± 0.26. **There is no evidence of double counting.** The holdout's 0.74
came mostly from 2025, and each season is too noisy to pin down (one QB's completions swing about ±4.5 a
game, while the rating moves them about ±0.5).

Conclusion:
- The double-counting explanation was wrong, and `sim_mode = "target"` stays available but unused.
- The additive rating's prop effect is real but small: it helps on 2022–23 and is flat-to-slightly-worse on
  2024–25.
- With comboA on the holdout it was worse (+4.0 ± 2.0 on completions), and comboA was never tested on the
  tuning seasons.
- **Gate status: still not passed.** It stays off.
