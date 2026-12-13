# Overnight report, 2026-12-13
Plan: `docs/overnight_plan_2026-12-13.md`, with every rule written at 10:10 UTC before any run.

Site drive model, branch `site-qb-rush`. Everything is report-only:
- nothing deployed, no server or crontab changes, no odds API calls, no odds data in git;
- 2026 never used to choose;
- 2024-25 decides and 2022-23 confirms;
- independent Mode, 1,000 sims, QB exits off.

## Summary
- **Passed: P1, the per-game passing shock (existing option, sd 0.4), on 2024-25 and 2022-23.**
  - QB pass-attempt coverage 0.73 -> 0.79 and passing-yards coverage 0.75 -> 0.78 (2024-25). Calibration slopes
    of QB passing props 0.83-0.90 -> 0.94-0.96.
  - No QB group's passing bias moved by more than 0.1 attempt or 1.2 yards.
  - Game totals are unchanged: MAE 11.02 -> 11.08 (change +0.05, SE 0.05; 114 games from 2024-25).
  - **Side effect:** skill-player ranges, already too wide, widen a little more (receptions coverage 0.90 ->
    0.91, RB carries 0.86 -> 0.89). This matches why the shock was switched off originally (README, Milestone
    2.7).
  - It barely changes the cards: QB1 share of week-14 cards 56% -> 52% (independent Mode).
- **Failed: R1b,** the per-QB scramble ratio with a same-window league rate.
  - It fixes scrambles almost exactly:
    - pocket gap +0.69 -> -0.07 a game;
    - mobile -0.88 -> +0.17;
    - 2022-23: +0.57 -> +0.06 and -1.28 -> +0.10.
  - Rushing yards: pocket +7.7 -> +2.2, mobile -8.2 -> +2.2 (2024-25).
  - But it fails three rules:
    - **pocket QBs' passing** gets worse on both sets, because the scrambles it removes become pass attempts:
      attempts +0.5 -> +1.3, completions +0.4 -> +1.2, passing yards +0.7 -> +6.3 (2024-25);
    - pocket rushing yards on 2022-23: +8.3 -> +4.7, the rule needed ≤ +4.2;
    - middle QBs' rushing yards on 2022-23: -0.1 -> +2.0.
  - 2026 report-only: R1b would beat today's model on Brier in every QB market (closing lines, section 5).
- **Failed: P2,** a per-team fixed pass-share tilt: middle QBs' passing bias worsens (attempts +0.4 -> +1.2) and
  passing-yards coverage doesn't improve.
- **Skipped: R2b.** It required R1b to pass.
- **Cards:**
  - Ranking by gap ÷ a per-market error factor changes nothing: the factors are 0.99-1.03 for every market,
    because on the model's own walk-forward lines every market looks about equally well calibrated.
  - The 2-QB-card cap cuts QB1 cards from 66% to 33% of today's cards (111 -> 55 of 168).
  - Both are built as options, off by default.
- **Realism:** after P1, no prop market meets all three checks (table below). The next biggest problem is QB
  rushing: pocket QBs' rushing yards +7.7 a game (13 SE). The fix nearly passed; its plan is in section 6.
- **Stop:** the queue is done. Failed variants tonight, in order: R1b fail, P1 pass, P2 fail. No run of 3 failures.
- **Compute: about 1 h 35 min in total (the small items are estimates), 1 h 08 min of it the two backtests:**
  - run A 33.4 min (10:02:48-10:36:11 UTC; R1b + baselines, 4 workers);
  - run B 34.1 min (10:36:53-11:10:59; P1 + P2);
  - game-total check 7.5 min;
  - week-14 repricing about 3 min;
  - evaluations about 12 min;
  - tests about 7 min.
  - Estimates were 30 min per run; actual 33-34 min. The free-memory floor held (6.4 GB or more free).

## 1. R1b (FAIL)
#### R1b2426 vs base2426

| set | check | QB type | baseline gap (SE) | candidate gap | rule | pass |
|---|---|---|---|---|---|---|
| 2024-25 | scrambles | pocket | +0.69 (0.07) | -0.07 | |c| <= 0.5|b| | yes |
| 2024-25 | scrambles | mobile | -0.88 (0.12) | +0.17 | |c| <= 0.5|b| | yes |
| 2024-25 | scrambles | middle | -0.42 (0.10) | -0.15 | |c| <= |b| + 1 SE | yes |
| 2024-25 | rushing yards | pocket | +7.70 (0.60) | +2.20 | |c| <= 0.5|b| | yes |
| 2024-25 | rushing yards | mobile | -8.24 (1.47) | +2.22 | |c| <= 0.5|b| | yes |
| 2024-25 | rushing yards | middle | -2.25 (1.04) | +0.52 | |c| <= |b| + 1 SE | yes |
| 2024-25 | pass attempts | pocket | +0.52 (0.42) | +1.27 | |c| <= |b| + 1 SE | **no** |
| 2024-25 | pass attempts | middle | +0.44 (0.45) | +0.17 | |c| <= |b| + 1 SE | yes |
| 2024-25 | pass attempts | mobile | +3.78 (0.49) | +2.73 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | pocket | +0.41 (0.29) | +1.18 | |c| <= |b| + 1 SE | **no** |
| 2024-25 | completions | middle | +0.43 (0.31) | +0.28 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | mobile | +2.93 (0.35) | +2.21 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | pocket | +0.74 (3.65) | +6.31 | |c| <= |b| + 1 SE | **no** |
| 2024-25 | passing yards | middle | +1.95 (3.77) | +0.02 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | mobile | +22.80 (4.38) | +14.82 | |c| <= |b| + 1 SE | yes |
| 2024-25 | coverage pass att | pocket | +0.72 (0.02) | +0.71 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2024-25 | coverage pass att | middle | +0.75 (0.02) | +0.76 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2024-25 | coverage pass att | mobile | +0.73 (0.03) | +0.76 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2024-25 | coverage pass yds | pocket | +0.75 (0.02) | +0.73 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2024-25 | coverage pass yds | middle | +0.75 (0.02) | +0.77 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2024-25 | coverage pass yds | mobile | +0.75 (0.03) | +0.75 | |c-.8| <= |b-.8| + 1 SE | yes |

**Verdict R1b2426: FAIL** (failed checks: 3)

#### R1b2223 vs base2223

| set | check | QB type | baseline gap (SE) | candidate gap | rule | pass |
|---|---|---|---|---|---|---|
| 2022-23 | scrambles | pocket | +0.57 (0.06) | +0.06 | |c| <= 0.5|b| | yes |
| 2022-23 | scrambles | mobile | -1.28 (0.14) | +0.10 | |c| <= 0.5|b| | yes |
| 2022-23 | scrambles | middle | -0.29 (0.10) | -0.09 | |c| <= |b| + 1 SE | yes |
| 2022-23 | rushing yards | pocket | +8.33 (0.53) | +4.72 | |c| <= 0.5|b| | **no** |
| 2022-23 | rushing yards | mobile | -15.20 (2.20) | -1.60 | |c| <= 0.5|b| | yes |
| 2022-23 | rushing yards | middle | -0.11 (1.03) | +2.02 | |c| <= |b| + 1 SE | **no** |
| 2022-23 | pass attempts | pocket | +0.68 (0.39) | +1.19 | |c| <= |b| + 1 SE | **no** |
| 2022-23 | pass attempts | middle | -0.38 (0.49) | -0.58 | |c| <= |b| + 1 SE | yes |
| 2022-23 | pass attempts | mobile | +3.49 (0.61) | +2.11 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | pocket | +0.62 (0.28) | +1.14 | |c| <= |b| + 1 SE | **no** |
| 2022-23 | completions | middle | -0.30 (0.37) | -0.40 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | mobile | +2.66 (0.44) | +1.74 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | pocket | +3.58 (3.20) | +7.34 | |c| <= |b| + 1 SE | **no** |
| 2022-23 | passing yards | middle | -2.99 (4.32) | -4.43 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | mobile | +30.40 (5.17) | +20.25 | |c| <= |b| + 1 SE | yes |
| 2022-23 | coverage pass att | pocket | +0.73 (0.02) | +0.73 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2022-23 | coverage pass att | middle | +0.77 (0.02) | +0.74 | |c-.8| <= |b-.8| + 1 SE | **no** |
| 2022-23 | coverage pass att | mobile | +0.71 (0.03) | +0.74 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2022-23 | coverage pass yds | pocket | +0.76 (0.02) | +0.77 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2022-23 | coverage pass yds | middle | +0.76 (0.02) | +0.76 | |c-.8| <= |b-.8| + 1 SE | yes |
| 2022-23 | coverage pass yds | mobile | +0.71 (0.03) | +0.74 | |c-.8| <= |b-.8| + 1 SE | yes |

**Verdict R1b2223: FAIL** (failed checks: 6)

## 2. R2b: skipped (needs R1b to pass)

## 3. Passing on top of the baseline (no rushing change adopted)
**P1: PASS on both sets.**

#### runB/P1_2426 vs runA/base2426

| set | check | QB type | baseline | candidate | rule | pass |
|---|---|---|---|---|---|---|
| 2024-25 | coverage pass att | all | 0.730 | 0.792 | toward 0.80 | yes |
| 2024-25 | coverage pass yds | all | 0.746 | 0.781 | toward 0.80 | yes |
| 2024-25 | pass attempts | pocket | +0.52 (0.42) | +0.55 | |c| <= |b| + 1 SE | yes |
| 2024-25 | pass attempts | middle | +0.44 (0.45) | +0.48 | |c| <= |b| + 1 SE | yes |
| 2024-25 | pass attempts | mobile | +3.78 (0.49) | +3.81 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | pocket | +0.41 (0.29) | +0.42 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | middle | +0.43 (0.31) | +0.44 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | mobile | +2.93 (0.35) | +2.91 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | pocket | +0.74 (3.65) | +1.62 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | middle | +1.95 (3.77) | +3.14 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | mobile | +22.80 (4.38) | +23.67 | |c| <= |b| + 1 SE | yes |

**Verdict runB/P1_2426: PASS**

#### runB/P1_2223 vs runA/base2223

| set | check | QB type | baseline | candidate | rule | pass |
|---|---|---|---|---|---|---|
| 2022-23 | coverage pass att | all | 0.736 | 0.799 | toward 0.80 | yes |
| 2022-23 | coverage pass yds | all | 0.746 | 0.785 | toward 0.80 | yes |
| 2022-23 | pass attempts | pocket | +0.68 (0.39) | +0.65 | |c| <= |b| + 1 SE | yes |
| 2022-23 | pass attempts | middle | -0.38 (0.49) | -0.38 | |c| <= |b| + 1 SE | yes |
| 2022-23 | pass attempts | mobile | +3.49 (0.61) | +3.44 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | pocket | +0.62 (0.28) | +0.59 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | middle | -0.30 (0.37) | -0.31 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | mobile | +2.66 (0.44) | +2.63 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | pocket | +3.58 (3.20) | +3.86 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | middle | -2.99 (4.32) | -2.50 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | mobile | +30.40 (5.17) | +30.71 | |c| <= |b| + 1 SE | yes |

**Verdict runB/P1_2223: PASS**

**P2: FAIL.**

#### runB/P2_2426 vs runA/base2426

| set | check | QB type | baseline | candidate | rule | pass |
|---|---|---|---|---|---|---|
| 2024-25 | coverage pass att | all | 0.730 | 0.743 | toward 0.80 | yes |
| 2024-25 | coverage pass yds | all | 0.746 | 0.741 | toward 0.80 | **no** |
| 2024-25 | pass attempts | pocket | +0.52 (0.42) | +0.45 | |c| <= |b| + 1 SE | yes |
| 2024-25 | pass attempts | middle | +0.44 (0.45) | +1.17 | |c| <= |b| + 1 SE | **no** |
| 2024-25 | pass attempts | mobile | +3.78 (0.49) | +3.16 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | pocket | +0.41 (0.29) | +0.38 | |c| <= |b| + 1 SE | yes |
| 2024-25 | completions | middle | +0.43 (0.31) | +0.89 | |c| <= |b| + 1 SE | **no** |
| 2024-25 | completions | mobile | +2.93 (0.35) | +2.53 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | pocket | +0.74 (3.65) | +0.28 | |c| <= |b| + 1 SE | yes |
| 2024-25 | passing yards | middle | +1.95 (3.77) | +6.76 | |c| <= |b| + 1 SE | **no** |
| 2024-25 | passing yards | mobile | +22.80 (4.38) | +18.57 | |c| <= |b| + 1 SE | yes |

**Verdict runB/P2_2426: FAIL**

#### runB/P2_2223 vs runA/base2223

| set | check | QB type | baseline | candidate | rule | pass |
|---|---|---|---|---|---|---|
| 2022-23 | coverage pass att | all | 0.736 | 0.746 | toward 0.80 | yes |
| 2022-23 | coverage pass yds | all | 0.746 | 0.744 | toward 0.80 | **no** |
| 2022-23 | pass attempts | pocket | +0.68 (0.39) | +0.48 | |c| <= |b| + 1 SE | yes |
| 2022-23 | pass attempts | middle | -0.38 (0.49) | +0.23 | |c| <= |b| + 1 SE | yes |
| 2022-23 | pass attempts | mobile | +3.49 (0.61) | +2.93 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | pocket | +0.62 (0.28) | +0.48 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | middle | -0.30 (0.37) | +0.07 | |c| <= |b| + 1 SE | yes |
| 2022-23 | completions | mobile | +2.66 (0.44) | +2.33 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | pocket | +3.58 (3.20) | +2.19 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | middle | -2.99 (4.32) | +1.31 | |c| <= |b| + 1 SE | yes |
| 2022-23 | passing yards | mobile | +30.40 (5.17) | +27.42 | |c| <= |b| + 1 SE | yes |

**Verdict runB/P2_2223: FAIL**

## 4. Cards: options (off by default; `NFLSIM_CARD_RANK` = gap | uncertainty | qb_cap)
Week-14 cards (today's eligible rows at 08:23 UTC, both v1 Modes, today's model):

| ranking | cards | QB1 cards (share) | QB rushing | mean gap QB cards (pts) | mean gap other cards | largest mean gap by market (pts) |
|---|---:|---|---:|---:|---:|---|
| gap | 168 | 111 (66%) | 40 | 22.2 | 19.4 | QB rushing yards 28.8, RB1 rush attempts 24.6, RB1 rushing yards 23.4, QB rush attempts 22.3 |
| uncertainty | 168 | 111 (66%) | 40 | 22.2 | 19.4 | QB rushing yards 28.8, RB1 rush attempts 24.1, RB1 rushing yards 23.4, QB rush attempts 22.3 |
| qb_cap | 168 | 55 (33%) | 31 | 25.6 | 15.8 | QB rushing yards 28.8, QB rush attempts 27.4, RB1 rush attempts 23.6, QB completions 23.0 |

- **Uncertainty factors** u (2024-25, starters):
  - QB: completions 1.005, pass attempts 1.006, passing TDs 1.023, passing yards 1.026, rushing yards 0.993;
  - others: receiving yards 1.002, receptions 0.999, rush attempts 0.997, rushing yards 1.012.
  - They can't move the ranking. The model is roughly calibrated on its own lines; its errors show up against
    the book's lines, which we only have for 2026.
- **QB cap:** QB cards drop to a third. The other cards are the next-largest gaps, which are mostly RB1 rushing
  (RB1 rush attempts 23.6 pts on average).
- **Criterion 4, today's model:** the mean card gap is 22 pts for QB cards vs 19 for others (ratio 1.15, under
  1.5×), but QB props are 66% of cards.
- **Under P1** (independent Mode, local data from Dec 8): QB1 52% vs 56% at baseline; mean gap 29.7 vs 22.6 for
  others.

## 5. Realism audit (2024-25, starters, independent Mode): baseline -> P1
Checks:
1. calibration slope 0.8-1.2 and no probability bin off by more than 2 SE;
2. p10-p90 coverage 0.77-0.83;
3. worst group bias within 1 SE, or half the baseline.

Lines are the walk-forward median and fixed lines (`prop_wf_props_noexits`).

#### Realism audit: runB/P1_2426 (before: runA/base2426), 2024-25, starters, independent Mode

| market | slot(s) | n (lines) | calibration slope (SE) | worst bin (SE units) | p10-p90 coverage | worst group bias (SE) | passes 1 / 2 / 3 |
|---|---|---:|---|---|---|---|---|
| completions | QB1 | 3186 | 0.83 (0.05) → 0.94 (0.06) | 5.0 → 4.7 | 0.73 → 0.79 | mobile +3.14 (8.6 SE) → mobile +3.13 (8.6 SE) | no / yes / no |
| pass_attempts | QB1 | 4248 | 0.83 (0.04) → 0.94 (0.04) | 5.0 → 4.1 | 0.72 → 0.78 | mobile +4.11 (7.8 SE) → mobile +4.13 (7.9 SE) | no / yes / no |
| passing_tds | QB1 | 4248 | 0.92 (0.03) → 0.94 (0.03) | 2.6 → 2.0 | 0.93 → 0.93 | mobile +0.10 (1.3 SE) → mobile +0.11 (1.5 SE) | yes / no / no |
| passing_yards | QB1 | 4248 | 0.90 (0.03) → 0.96 (0.04) | 4.2 → 3.7 | 0.73 → 0.77 | mobile +25.27 (5.5 SE) → mobile +26.11 (5.7 SE) | no / no / no |
| receiving_yards | RB1,TE1,WR1,WR2 | 19740 | 1.05 (0.01) → 1.06 (0.01) | 4.2 → 4.9 | 0.84 → 0.85 | WR1 -5.05 (3.5 SE) → WR1 -4.81 (3.3 SE) | no / no / no |
| receptions | RB1,TE1,WR1,WR2 | 16450 | 1.02 (0.01) → 1.03 (0.01) | 4.1 → 4.8 | 0.90 → 0.91 | TE1 -0.24 (3.3 SE) → TE1 -0.24 (3.2 SE) | no / no / no |
| rush_attempts | RB1 | 5135 | 1.02 (0.02) → 1.05 (0.02) | 4.3 → 5.9 | 0.86 → 0.89 | RB1 -0.83 (4.6 SE) → RB1 -0.81 (4.5 SE) | no / no / no |
| rushing_yards | QB1,RB1 | 12534 | 1.02 (0.01) → 1.04 (0.01) | 5.4 → 5.2 | 0.80 → 0.82 | pocket +7.72 (12.9 SE) → pocket +7.75 (13.0 SE) | no / yes / no |

Reading it:
- QB passing goes from failing every check to passing coverage, with calibration slopes inside 0.8-1.2. Its
  worst bins are still 3.7-4.7 SE off, and mobile QBs' passing bias (+4.1 attempts, +26 yards a game, about 8 SE)
  is untouched.
- Skill markets have the opposite problem: ranges too wide (coverage 0.84-0.91), plus slot biases (RB1 carries
  -0.8, WR1 receiving yards -5, TE1 receptions -0.24).
- Every market has a probability bin more than 2 SE off. With 4,000-20,000 lines per market, 2 SE is a strict
  bar.

**2026 closing lines (report only, never used to choose):**

#### 2026 closing lines (report only): base2426

| market | slot(s) | n | Brier model / market | model's side hit rate (SE) vs break-even |
|---|---|---:|---|---|
| completions | QB1 | 235 | 0.270 / 0.248 | 0.515 (0.033) vs 0.498 |
| pass_att | QB1 | 235 | 0.273 / 0.250 | 0.515 (0.033) vs 0.499 |
| pass_yards | QB1 | 235 | 0.263 / 0.250 | 0.523 (0.033) vs 0.500 |
| rec_yards | RB1,TE1,WR1,WR2 | 812 | 0.259 / 0.250 | 0.531 (0.018) vs 0.500 |
| receptions | RB1,TE1,WR1,WR2 | 812 | 0.256 / 0.245 | 0.546 (0.017) vs 0.499 |
| rush_att | QB1,RB1 | 360 | 0.275 / 0.250 | 0.489 (0.026) vs 0.503 |
| rush_yards | QB1,RB1,WR1,WR2 | 486 | 0.279 / 0.249 | 0.490 (0.023) vs 0.499 |

#### 2026 closing lines (report only): runB/P1_2426

| market | slot(s) | n | Brier model / market | model's side hit rate (SE) vs break-even |
|---|---|---:|---|---|
| completions | QB1 | 235 | 0.268 / 0.248 | 0.502 (0.033) vs 0.498 |
| pass_att | QB1 | 235 | 0.269 / 0.250 | 0.481 (0.033) vs 0.499 |
| pass_yards | QB1 | 235 | 0.260 / 0.250 | 0.519 (0.033) vs 0.500 |
| rec_yards | RB1,TE1,WR1,WR2 | 812 | 0.258 / 0.250 | 0.542 (0.017) vs 0.500 |
| receptions | RB1,TE1,WR1,WR2 | 812 | 0.257 / 0.245 | 0.548 (0.017) vs 0.499 |
| rush_att | QB1,RB1 | 360 | 0.275 / 0.250 | 0.486 (0.026) vs 0.501 |
| rush_yards | QB1,RB1,WR1,WR2 | 486 | 0.276 / 0.249 | 0.498 (0.023) vs 0.499 |

#### 2026 closing lines (report only): R1b2426

| market | slot(s) | n | Brier model / market | model's side hit rate (SE) vs break-even |
|---|---|---:|---|---|
| completions | QB1 | 235 | 0.256 / 0.248 | 0.545 (0.033) vs 0.499 |
| pass_att | QB1 | 235 | 0.265 / 0.250 | 0.498 (0.033) vs 0.500 |
| pass_yards | QB1 | 235 | 0.257 / 0.250 | 0.536 (0.033) vs 0.500 |
| rec_yards | RB1,TE1,WR1,WR2 | 812 | 0.258 / 0.250 | 0.527 (0.018) vs 0.500 |
| receptions | RB1,TE1,WR1,WR2 | 812 | 0.253 / 0.245 | 0.548 (0.017) vs 0.498 |
| rush_att | QB1,RB1 | 360 | 0.265 / 0.250 | 0.514 (0.026) vs 0.504 |
| rush_yards | QB1,RB1,WR1,WR2 | 486 | 0.263 / 0.249 | 0.496 (0.023) vs 0.499 |

- The market beats the model on Brier in every market under every version.
- R1b comes closest in QB markets (QB rushing attempts / yards 0.265 / 0.263 vs 0.275 / 0.279 for today's model).
- Side-picking beats break-even by more than 2 SE only in skill-player markets:
  - receptions 0.546-0.548 vs 0.499 (about 2.8 SE) in all three versions;
  - receiving yards 0.542 vs 0.500 (2.5 SE) under P1 (baseline 0.531, 1.7 SE).
  - QB markets: nothing beyond 1.5 SE.

## 6. Next biggest problem: QB rushing (pocket QBs +7.7 rushing yards a game, 13 SE), plan only (not built)
R1b showed that per-QB scrambles fix the rushing side. It failed because a removed scramble becomes a completed
or incomplete **pass attempt**. Real pocket QBs who don't scramble mostly throw the ball away, take a sack or
check down at about their usual completion rate. They don't add completions with the scramble's yards.

- **R1c:** R1b, but a dropped scramble becomes a dropback outcome drawn from the same game's template dropbacks
  that weren't scrambles:
  - a pass (attempt, completion and yards from a template pass) or a sack, in their template proportions;
  - drive yards are unchanged by construction only for sacks, so pass yards come from the drawn template;
  - no fitted constant.
- **R1d (alternative):** R1c, plus R2b's sneak prior for QBs with < 1.5 designed carries a game, which addresses
  the remaining pocket designed-run yards (+2.6 a game).
- **Rules:** the same as R1b's, (a)-(d), on 2024-25 and confirmed on 2022-23. Written now, before any run.
- **Second problem,** for the plan after that: skill-player ranges too wide (coverage 0.84-0.91). The likely
  source is the per-game share dispersion (`alpha_car` 11.35 and `alpha_tgt` 63.5, set on 2023 alone).
  Re-measure by slot before any change.

## 7. Ready to deploy (needs your GO; nothing executed)
**P1 on the site** (both Modes; the page shows "Per-game passing shock: ON").
- Code: `site-qb-rush` at 4406088 = live 441f950 plus option code, all off by default. Tests: 155 pass. The only
  deploy-time change is `config/site.toml` `[sim] pass_shock = 0.4`.
- **Steps** (as kevin on the VPS; outside 10:45-11:30 daily, Tue/Wed 09:45-13:00, Sat 13:45-16:00):
  1. Locally:
     - commit `pass_shock = 0.4` on site-qb-rush;
     - tag it `site-p1-2026-12-14`;
     - push.
  2. `cd ~/nflsim-site && git fetch origin --tags && git checkout site-p1-2026-12-14`
  3. `cd nfl-sim && PYTHONPATH=src .venv/bin/python -m nflsim.site_precompute --plan` (check), then `--force`.
     This re-simulates the slate in about the usual job time (memory floor 1.5 GB applies).
  4. Container: no rebuild needed for P1, because the page only reads results. Rebuild only if you also want a
     card option (root: `/root/nflsim` checkout of the same tag, set `NFLSIM_CARD_RANK=qb_cap` in the compose
     environment, `docker compose up -d --build`).
  5. Add a line to `docs/card_hypothesis_2026.md`'s model change log: date, time, tag, both Modes.
- **Rollback:** `cd ~/nflsim-site && git checkout 441f950 && cd nfl-sim && PYTHONPATH=src .venv/bin/python -m
  nflsim.site_precompute --force`. For the container if rebuilt: root checkout of 441f950, `docker compose up -d
  --build`.
- **Note:** the daily refresh on the new code also writes `data/processed/qb_rush_games.parquet` (about 5 s;
  only read when a qb_rush option is on).
- **My recommendation:**
  - P1 fixes QB passing ranges and passed its rules, but it widens skill ranges slightly and barely changes the
    card mix.
  - If the goal is fewer misleading QB cards this week, the card cap does that directly.
  - Both are your call.

## Skipped and why
- **R2b:** gated on R1b.
- **market_anchored Mode:** not tested tonight. It shares the player layer, and diagnosis differences were within
  0.1 rush attempts. Its effect would need a check before deploying P1 to both Modes.
- **Receivers' targets** (the knock-on of extra or fewer passes): not measured separately. Skill markets are
  covered in the audit.
- **No deploy, no server step, no root step.**

Scripts: `diagnostics/qb_rushing/overnight/` (aggregates only). Card option code and the site-job config:
`site-qb-rush` 7bfec52 and 4406088.
