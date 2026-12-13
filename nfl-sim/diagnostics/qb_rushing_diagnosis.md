# Why QB props dominate the site's Biggest gaps cards (report only, 2026-12-13)

Nothing changed, deployed or tuned. Model: the site's v1 drive model (`nflsim.pipeline`, deployed 441f950).
Backtest: walk-forward, 2024-25 and 2026 weeks 1-13, 1,000 sims per game, both site Modes, QB early exits off
(the site's setting). Closing lines: the 2026 backfill (weeks 1-7, 4-9 min before kickoff) and the week-13 final
pulls; read after the blind lock (`pbp-blind-2026-w01-13`, Dec 6). The per-card list with prices is kept out of
git (scratchpad).

**Correction (2026-12-13, later):** the backtest here imported the main checkout's `nflsim` (stage3-qb code and
data), not the site worktree's. The Windows path list `src:...` was ignored. The player layer (`players.py`) is
byte-identical in both, and a spot check of one game gives 6.63 vs 6.67 QB rush attempts (home score 29.30 vs
29.31), so the findings stand. The R1/R2 test (`diagnostics/qb_rush_fix.md`) reruns the baseline on the site code.

## Summary
- **The premise needs one correction.** Today's 111 QB1 cards (v1 Modes) are mostly *passing* markets: 69 passing
  (completions 27, attempts 21, yards 21, TDs 2) and 40 rushing (yards 28, attempts 12). 25 of the 28 starters have
  at least one card. Both groups have the same root: QB gaps are 12-19 points on average on the larger-gap side,
  vs 2-8 points for WR / TE / RB markets, all priced near 50%.
- **Cause 1, QB rushing (explains the 40 rushing cards and their direction): the model gives every QB
  league-average scrambles.**
  - Each simulated drive copies a real drive from any team in the last 3 seasons, and every scramble and kneel in
    it is credited to the starter. Every QB gets about 1.9 scrambles a game (model SD across QBs: 0.08).
  - Real (2024-25): pocket QBs 1.22, mobile QBs 2.79.
  - So pocket QBs are over-predicted: 17.0 vs 9.3 rushing yds, P(yds > 0.5) 0.88 vs 0.67, P(yds > 9.5) 0.61 vs 0.35.
    Mobile QBs are under-predicted: 25.7 vs 34.0 yds, P(yds > 19.5) 0.53 vs 0.70.
  - Today's rushing cards follow this exactly: pocket QBs 16 overs, 0 unders; mobile QBs 0 overs, 16 unders.
  - A smaller part: pocket QBs' designed-run yards (3.6 vs 1.1 a game; their real designed runs are mostly short
    sneaks).
  - **Kneels are not the problem:** model 0.55 a game at -0.6 yds vs real 0.60 at -0.7.
  - **Sacks are counted as rushes on neither side:** official carries = designed runs + scrambles + kneels in 100%
    of 2,502 QB-games; the model's rush tally leaves sacks out.
- **Cause 2, QB passing (explains the 69 passing cards): the passing distributions are too narrow and their
  per-QB means carry little information.**
  - The model's SD of pass attempts is 7.0 vs a real error of 8.4. Only 74% of passing-yard results land in the
    model's 10th-90th percentile band, where 80% should.
  - The per-QB means barely differ: about 32-33 pass attempts for every QB type, SD across QB-games 0.6
    attempts. Slope of real attempts on the model's 0.73 (SE 0.44).
  - So small mean differences from the line become 65-75% probabilities, on both sides. The model also misreads
    the QB type: mobile QBs get passing overs (9 of 9 today), since their real scrambles replace passes the model
    still counts.
- **The model is wrong where it disagrees with the market.**
  - Against closing lines (106 games, 2026), the market's Brier score beats the model's in every QB market and
    QB type. For QB rushing, the real over rate is flat at 0.32-0.47 whether the model says 14% or 86%.
  - The model's side hits 0.40-0.60 against a 0.47-0.52 break-even, with no reliable edge.
  - Pocket QBs' rushing yards over 1.5: the model says 67%, the market 50%, and the real rate is 37% (SE 6).
- **Not a cause: line pricing or how the gap is measured.**
  - None of today's QB cards is one-sided or priced at -200 or worse; the median price is about -113.
  - The no-vig method is standard multiplicative. On a -300/+220 pair it gives the longshot 29.4% vs 27.4% by a power
    de-vig, about 2 points.
  - One-sided offers keep the vig, which makes the over side's book % larger, so it shrinks over-side gaps.
  - All markets sit near 50% on the book, so percentage points compare like with like.
- **The v2.2 Mode shows much less of it:** 23 QB cards of 84. Its engine has a per-QB scramble rate. Its QB gaps
  (7-12 points) are no bigger than its RB / WR gaps (9-16 points), which is a separate width issue.

## 1. Which model produces these cards
- **independent and market_anchored:** `nflsim.pipeline.simulate_game` -> `simulator.simulate` (drive model) ->
  `players.simulate_players` (player layer).
- **QB rush attempts** = template scrambles + template kneels (always the expected starter) + designed runs. The
  designed runs are template run plays given to a carrier in proportion to `car_share x P(yards bin | player) x TD
  ratio`. Rushing yards = those plays' template yards, rescaled to the simulated field position. Sacks are a
  separate play kind, never rushes.
- **Parameters and fit windows** (all walk-forward, data before the game date):
  - templates: league drives of the last 3 seasons, halves 1-2, matched on (outcome, game state, field-position
    bucket);
  - drive model: last 4 seasons, season weight 0.7^k;
  - QB designed-run share: his last 24 games, recency half-life 6 games, shrunk to his role's prior with 60 team
    carries;
  - yard bins: shrunk with 30 carries.
  - There is no QB-specific scramble or kneel parameter.
- market_anchored only shifts team offense strength to match the spread and total. QB rushing barely moves (backtest means
  within 0.1 rush attempts and 0.8 rushing yards of independent's).
- **v2.2 Mode:** the stored v2.2 forward runs (play-by-play Stage 3 engine with a per-QB scramble rate,
  `[qb_scramble]`).

## 2. Anatomy of today's QB cards (aggregates; per-card list with each book's line and price kept out of git)
All cards at 08:24 UTC, every game not yet started (14 games).

| Modes | market | line size | side | cards | model % | no-vig book % | gap (pts) | median price | one-sided | price -200 or worse |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| v1 Modes | completions | - | over | 17 | 70 | 51 | +19 | -118 | 0 | 0 |
| v1 Modes | completions | - | under | 10 | 68 | 49 | +20 | -107 | 0 | 0 |
| v1 Modes | pass attempts | - | over | 7 | 73 | 50 | +22 | -117 | 0 | 0 |
| v1 Modes | pass attempts | - | under | 14 | 69 | 50 | +19 | -111 | 0 | 0 |
| v1 Modes | passing tds | - | over | 2 | 59 | 38 | +21 | +148 | 0 | 0 |
| v1 Modes | passing yards | - | over | 11 | 68 | 50 | +18 | -113 | 0 | 0 |
| v1 Modes | passing yards | - | under | 10 | 70 | 50 | +20 | -113 | 0 | 0 |
| v1 Modes | rush attempts | larger | over | 1 | 60 | 46 | +14 | +106 | 0 | 0 |
| v1 Modes | rush attempts | larger | under | 11 | 73 | 50 | +23 | +100 | 0 | 0 |
| v1 Modes | rushing yards | 0.5 | over | 4 | 87 | 51 | +36 | -118 | 0 | 0 |
| v1 Modes | rushing yards | 1.5 | over | 2 | 82 | 50 | +32 | -113 | 0 | 0 |
| v1 Modes | rushing yards | larger | over | 14 | 78 | 50 | +27 | -114 | 0 | 0 |
| v1 Modes | rushing yards | larger | under | 8 | 77 | 50 | +27 | -112 | 0 | 0 |
| v2.2 | completions | - | over | 7 | 69 | 50 | +19 | -114 | 0 | 0 |
| v2.2 | completions | - | under | 1 | 68 | 52 | +16 | -125 | 0 | 0 |
| v2.2 | pass attempts | - | over | 1 | 71 | 50 | +21 | -112 | 0 | 0 |
| v2.2 | pass attempts | - | under | 2 | 68 | 49 | +19 | +100 and -125 | 0 | 0 |
| v2.2 | passing yards | - | over | 1 | 65 | 50 | +15 | -113 | 0 | 0 |
| v2.2 | passing yards | - | under | 1 | 59 | 47 | +12 | +100 | 0 | 0 |
| v2.2 | rush attempts | larger | over | 3 | 67 | 51 | +16 | -112 | 0 | 0 |
| v2.2 | rush attempts | larger | under | 1 | 77 | 54 | +23 | -137 | 0 | 0 |
| v2.2 | rushing yards | 0.5 | over | 1 | 82 | 54 | +28 | -134 | 0 | 0 |
| v2.2 | rushing yards | 1.5 | over | 1 | 78 | 50 | +28 | -113 | 0 | 0 |
| v2.2 | rushing yards | larger | over | 3 | 68 | 50 | +18 | -113 | 0 | 0 |
| v2.2 | rushing yards | larger | under | 1 | 73 | 50 | +23 | -114 | 0 | 0 |

## 3. Is the model wrong about QB rushing?
QB type = the QB's previous 10 games' non-kneel rushes per game (walk-forward). Real counts come from nflverse
play-by-play; "of which ydstogo<=1" counts designed runs on 1 yard to go (mostly sneaks).

### 3a. QB1 rushing, model vs actual (independent Mode; QBs who started, 10+ pass attempts)

| set | QB type | QB-games | rush att mean model / real | median model / real | rush yds mean model / real | median model / real |
|---|---|---:|---|---|---|---|
| 2024-25 | pocket (<2.5) | 450 | 3.47 / 2.46 | 3.00 / 2.00 | 17.01 / 9.34 | 13.00 / 5.00 |
| 2024-25 | middle (2.5-4.5) | 314 | 4.00 / 4.20 | 3.00 / 4.00 | 19.08 / 21.32 | 15.00 / 17.50 |
| 2024-25 | mobile (4.5+) | 234 | 5.60 / 6.74 | 5.00 / 6.00 | 25.74 / 34.02 | 21.00 / 31.00 |
| 2024-25 | no history | 48 | 3.77 / 3.90 | 3.00 / 3.00 | 18.43 / 17.90 | 14.00 / 10.00 |
| 2026 wk 1-13 | pocket (<2.5) | 165 | 3.62 / 2.58 | 3.00 / 2.00 | 17.99 / 8.32 | 14.00 / 5.00 |
| 2026 wk 1-13 | middle (2.5-4.5) | 104 | 4.04 / 3.84 | 4.00 / 3.00 | 19.34 / 18.08 | 15.00 / 12.50 |
| 2026 wk 1-13 | mobile (4.5+) | 67 | 4.79 / 5.34 | 4.00 / 5.00 | 21.91 / 26.88 | 17.00 / 23.00 |
| 2026 wk 1-13 | no history | 12 | 3.38 / 4.25 | 3.00 / 4.00 | 17.63 / 19.50 | 14.00 / 17.50 |

### 3b. P(over) at common lines: model average vs real frequency (SE)

| set | QB type | n | yds > 0.5 | yds > 1.5 | yds > 9.5 | yds > 19.5 | att > 1.5 | att > 2.5 | att > 4.5 |
|---|---|---:|---|---|---|---|---|---|---|
| 2024-25 | pocket (<2.5) | 450 | 0.88 vs 0.67 (0.02) | 0.85 vs 0.63 (0.02) | 0.61 vs 0.35 (0.02) | 0.35 vs 0.18 (0.02) | 0.78 vs 0.64 (0.02) | 0.59 vs 0.43 (0.02) | 0.27 vs 0.13 (0.02) |
| 2024-25 | middle (2.5-4.5) | 314 | 0.90 vs 0.90 (0.02) | 0.88 vs 0.88 (0.02) | 0.65 vs 0.69 (0.03) | 0.39 vs 0.46 (0.03) | 0.83 vs 0.88 (0.02) | 0.66 vs 0.73 (0.03) | 0.35 vs 0.38 (0.03) |
| 2024-25 | mobile (4.5+) | 234 | 0.94 vs 0.98 (0.01) | 0.92 vs 0.97 (0.01) | 0.75 vs 0.85 (0.02) | 0.53 vs 0.70 (0.03) | 0.91 vs 0.97 (0.01) | 0.80 vs 0.92 (0.02) | 0.54 vs 0.73 (0.03) |
| 2024-25 | no history | 48 | 0.90 vs 0.81 (0.06) | 0.87 vs 0.77 (0.06) | 0.64 vs 0.50 (0.07) | 0.38 vs 0.35 (0.07) | 0.80 vs 0.73 (0.06) | 0.63 vs 0.52 (0.07) | 0.31 vs 0.35 (0.07) |
| 2026 wk 1-13 | pocket (<2.5) | 165 | 0.89 vs 0.70 (0.04) | 0.86 vs 0.64 (0.04) | 0.63 vs 0.35 (0.04) | 0.37 vs 0.15 (0.03) | 0.80 vs 0.67 (0.04) | 0.62 vs 0.45 (0.04) | 0.29 vs 0.16 (0.03) |
| 2026 wk 1-13 | middle (2.5-4.5) | 104 | 0.90 vs 0.91 (0.03) | 0.88 vs 0.88 (0.03) | 0.66 vs 0.58 (0.05) | 0.40 vs 0.38 (0.05) | 0.84 vs 0.88 (0.03) | 0.67 vs 0.64 (0.05) | 0.35 vs 0.37 (0.05) |
| 2026 wk 1-13 | mobile (4.5+) | 67 | 0.92 vs 0.99 (0.01) | 0.90 vs 0.97 (0.02) | 0.70 vs 0.76 (0.05) | 0.46 vs 0.55 (0.06) | 0.88 vs 0.93 (0.03) | 0.74 vs 0.82 (0.05) | 0.45 vs 0.57 (0.06) |
| 2026 wk 1-13 | no history | 12 | 0.89 vs 1.00 (0.00) | 0.87 vs 0.92 (0.08) | 0.63 vs 0.75 (0.13) | 0.36 vs 0.50 (0.15) | 0.78 vs 0.83 (0.11) | 0.59 vs 0.67 (0.14) | 0.26 vs 0.42 (0.15) |

### 3c. Where QB rushes come from: model vs real per QB-game (attempts; yards)

| set | QB type | n | scrambles | kneels | designed (incl. sneaks) | of which ydstogo<=1 (real) | scramble yds | kneel yds | designed yds |
|---|---|---:|---|---|---|---|---|---|---|
| 2024-25 | pocket (<2.5) | 450 | 1.91 / 1.22 | 0.55 / 0.60 | 1.01 / 0.64 | 0.32 | 13.99 / 8.98 | -0.59 / -0.70 | 3.61 / 1.06 |
| 2024-25 | middle (2.5-4.5) | 314 | 1.91 / 2.32 | 0.56 / 0.66 | 1.53 / 1.21 | 0.53 | 14.05 / 18.75 | -0.60 / -0.74 | 5.62 / 3.31 |
| 2024-25 | mobile (4.5+) | 234 | 1.90 / 2.79 | 0.62 / 0.74 | 3.07 / 3.21 | 1.05 | 14.14 / 22.11 | -0.66 / -0.81 | 12.26 / 12.69 |
| 2024-25 | no history | 48 | 1.90 / 2.02 | 0.44 / 0.62 | 1.43 / 1.25 | 0.46 | 13.67 / 14.52 | -0.47 / -0.77 | 5.24 / 4.15 |
| 2026 wk 1-13 | pocket (<2.5) | 165 | 1.97 / 1.14 | 0.55 / 0.66 | 1.10 / 0.78 | 0.49 | 14.82 / 7.55 | -0.60 / -0.74 | 3.77 / 1.51 |
| 2026 wk 1-13 | middle (2.5-4.5) | 104 | 1.97 / 1.96 | 0.57 / 0.62 | 1.50 / 1.25 | 0.60 | 14.76 / 15.72 | -0.61 / -0.71 | 5.19 / 3.07 |
| 2026 wk 1-13 | mobile (4.5+) | 67 | 1.97 / 2.69 | 0.58 / 0.67 | 2.24 / 1.99 | 0.81 | 14.67 / 22.84 | -0.63 / -0.75 | 7.87 / 4.79 |
| 2026 wk 1-13 | no history | 12 | 1.94 / 2.75 | 0.37 / 0.50 | 1.07 / 1.00 | 0.25 | 14.15 / 17.50 | -0.41 / -0.58 | 3.89 / 2.58 |

### 3d. Does the model's per-QB number track reality? (slope of real on model across QB-games, 2024-25; 1 = tracks, 0 = no information)

| component | SD of model mean across QB-games | slope (SE) |
|---|---:|---|
| rush attempts | 1.13 | 1.37 (0.07) |
| rushing yards | 4.57 | 1.95 (0.12) |
| scrambles | 0.08 | -0.38 (0.65) |
| designed runs | 1.10 | 0.99 (0.04) |
| kneels | 0.17 | 0.57 (0.18) |
| pass attempts | 0.60 | 0.73 (0.44) |
| completions | 0.50 | 1.25 (0.37) |
| passing yards | 13.05 | 1.18 (0.17) |

## 4. Calibration where it matters for betting
### 4. Calibration vs closing lines (2026: backfill weeks 1-7 closing, week-13 final; 106 games)

| Mode | market | QB type | n | model P(over) | market P(over) | real over rate (SE) | Brier model / market | the model's side: hit rate (SE) vs market break-even |
|---|---|---|---:|---:|---:|---|---|---|
| independent | passing (att / cmp / yds) | pocket (<2.5) | 288 | 0.45 | 0.50 | 0.58 (0.03) | 0.276 / 0.249 | 0.48 (0.03) vs 0.50 |
| independent | passing (att / cmp / yds) | middle (2.5-4.5) | 183 | 0.54 | 0.50 | 0.52 (0.04) | 0.252 / 0.250 | 0.60 (0.04) vs 0.50 |
| independent | passing (att / cmp / yds) | mobile (4.5+) | 135 | 0.55 | 0.50 | 0.47 (0.04) | 0.271 / 0.246 | 0.51 (0.04) vs 0.50 |
| independent | passing (att / cmp / yds) | no history | 9 | 0.75 | 0.50 | 0.56 (0.18) | 0.302 / 0.251 | 0.56 (0.18) vs 0.50 |
| independent | rush att | pocket (<2.5) | 23 | 0.58 | 0.50 | 0.30 (0.10) | 0.300 / 0.251 | 0.43 (0.11) vs 0.52 |
| independent | rush att | middle (2.5-4.5) | 45 | 0.37 | 0.49 | 0.40 (0.07) | 0.267 / 0.259 | 0.51 (0.08) vs 0.51 |
| independent | rush att | mobile (4.5+) | 40 | 0.32 | 0.50 | 0.50 (0.08) | 0.302 / 0.242 | 0.45 (0.08) vs 0.50 |
| independent | rush yds <= 1.5 | pocket (<2.5) | 28 | 0.87 | 0.47 | 0.50 (0.10) | 0.384 / 0.249 | 0.50 (0.10) vs 0.47 |
| independent | rush yds > 1.5 | pocket (<2.5) | 67 | 0.67 | 0.50 | 0.37 (0.06) | 0.322 / 0.249 | 0.40 (0.06) vs 0.50 |
| independent | rush yds > 1.5 | middle (2.5-4.5) | 61 | 0.43 | 0.50 | 0.48 (0.06) | 0.256 / 0.249 | 0.51 (0.06) vs 0.50 |
| independent | rush yds > 1.5 | mobile (4.5+) | 45 | 0.34 | 0.50 | 0.36 (0.07) | 0.259 / 0.251 | 0.60 (0.07) vs 0.50 |
| market_anchored | passing (att / cmp / yds) | pocket (<2.5) | 288 | 0.44 | 0.50 | 0.58 (0.03) | 0.275 / 0.249 | 0.45 (0.03) vs 0.50 |
| market_anchored | passing (att / cmp / yds) | middle (2.5-4.5) | 183 | 0.53 | 0.50 | 0.52 (0.04) | 0.251 / 0.250 | 0.55 (0.04) vs 0.50 |
| market_anchored | passing (att / cmp / yds) | mobile (4.5+) | 135 | 0.55 | 0.50 | 0.47 (0.04) | 0.268 / 0.246 | 0.46 (0.04) vs 0.50 |
| market_anchored | passing (att / cmp / yds) | no history | 9 | 0.71 | 0.50 | 0.56 (0.18) | 0.279 / 0.251 | 0.56 (0.18) vs 0.50 |
| market_anchored | rush att | pocket (<2.5) | 23 | 0.58 | 0.50 | 0.30 (0.10) | 0.305 / 0.251 | 0.39 (0.10) vs 0.52 |
| market_anchored | rush att | middle (2.5-4.5) | 45 | 0.38 | 0.49 | 0.40 (0.07) | 0.265 / 0.259 | 0.53 (0.08) vs 0.51 |
| market_anchored | rush att | mobile (4.5+) | 40 | 0.31 | 0.50 | 0.50 (0.08) | 0.305 / 0.242 | 0.50 (0.08) vs 0.50 |
| market_anchored | rush yds <= 1.5 | pocket (<2.5) | 28 | 0.87 | 0.47 | 0.50 (0.10) | 0.385 / 0.249 | 0.50 (0.10) vs 0.47 |
| market_anchored | rush yds > 1.5 | pocket (<2.5) | 67 | 0.68 | 0.50 | 0.37 (0.06) | 0.320 / 0.249 | 0.40 (0.06) vs 0.50 |
| market_anchored | rush yds > 1.5 | middle (2.5-4.5) | 61 | 0.43 | 0.50 | 0.48 (0.06) | 0.255 / 0.249 | 0.51 (0.06) vs 0.50 |
| market_anchored | rush yds > 1.5 | mobile (4.5+) | 45 | 0.34 | 0.50 | 0.36 (0.07) | 0.260 / 0.251 | 0.56 (0.07) vs 0.50 |

#### 4b. By the model's probability bin (independent Mode, QB rushing markets)

| model P(over) bin | n | model | market | real (SE) |
|---|---:|---:|---:|---|
| 0.0-0.2 | 22 | 0.14 | 0.49 | 0.32 (0.10) |
| 0.2-0.4 | 99 | 0.30 | 0.50 | 0.47 (0.05) |
| 0.4-0.6 | 88 | 0.49 | 0.50 | 0.38 (0.05) |
| 0.6-0.8 | 72 | 0.69 | 0.51 | 0.40 (0.06) |
| 0.8-1.0 | 34 | 0.86 | 0.47 | 0.47 (0.09) |

## 5. Is part of it how the cards are built?
- **No-vig:** `site_odds.add_fair`: per book, multiplicative de-vig of the two sides at the same line; the median
  over books. Correct as standard practice.
  - On lopsided pairs it favors the longshot slightly: -300/+220 gives 0.706 / 0.294, a power de-vig
    0.726 / 0.274, so about 2 points.
  - One-sided offers use the vig-in probability: a higher book % for the offered side, a smaller gap.
  - Neither can produce 20-36 point gaps.
- **Gap size by market** (all eligible rows today, the larger-gap side per selection, v1 Modes):
  - QB1 rushing yards 0.19, completions 0.14, rush attempts 0.14, pass attempts 0.13, passing yards 0.12;
  - RB1 rush attempts 0.08; WR1 0.06-0.07; TE1 0.03-0.04; game totals 0.04.
  - Book % averages 0.49-0.50 in every one of these markets, so the measure isn't what's inflating QB gaps.

### 6. QB passing, model vs actual (independent Mode)

| set | QB-games | pass att model / real | completions model / real | passing yds model / real | model SD vs real SD of pass att | PIT coverage p10-p90 pass yds |
|---|---:|---|---|---|---|---|
| 2024-25 | 1046 | 32.79 / 31.48 | 21.51 / 20.46 | 232.98 / 225.70 | 7.02 vs 8.42 | 0.74 (0.80 = right) |
| 2026 wk 1-13 | 348 | 32.14 / 32.25 | 20.91 / 20.66 | 226.38 / 231.46 | 6.89 vs 8.32 | 0.74 (0.80 = right) |

## 7. Conclusion: causes ranked by how much of the card flood they explain
1. **QB passing: too-narrow distributions and weak per-QB means (~60% of QB cards: 69 of 111).** Fixes:
   - (a) Widen QB volume. The site has an off-by-default per-game passing shock (`pass_shock`); test turning it on
     and/or a QB-level dropback-rate term.
   - (b) Make team pass volume team-specific (the model's attempts mean is about 32-33 for everyone), or
     anchor it to the market, not just margin and total.
   - Test both on this backtest (2024-25: p10-p90 coverage, bias and slope of attempts / completions / yards by QB
     type), then the props scoreboard against 2026 closing lines (Brier vs market, final look).
2. **QB rushing: league-average scrambles for every QB (~35%: 40 of 111; direction fully explained).** Plus
   pocket QBs' designed-run yards. Fixes:
   - (a) A per-QB scramble rate: keep or drop each template scramble with probability = the QB's walk-forward
     scramble rate (shrunk) / the league rate, turning dropped ones into dropbacks. This is the v2.2 engine's
     approach.
   - (b) A QB-only yard profile for designed runs (sneak-heavy prior from QB carries, not all carriers).
   - Test both on this backtest: scrambles / yards by QB type and P(over) at 0.5 / 1.5 / 9.5 / 19.5, then the
     closing-line calibration (section 4).
3. **Card construction (amplifier, not a cause).** Pricing and gap measurement don't create the QB gaps, but the
   cards show whatever the model disagrees most about. Fixes:
   - (a) Mark QB props as low reliability, as anytime TD is, until 1-2 pass.
   - (b) Rank cards by a probability shrunk toward the market with a weight fit on past closing lines.
   - Test both on the 2026 closing-line set: card hit rate and ROI by market, before / after.
4. **Kneels, sacks, line pricing: ruled out** (sections 3c, 5).

Note for the pre-registered card test: it includes QB1 prop cards. Section 4 suggests they won't beat break-even.
That's a finding, not a reason to change the registered test.

QB types (walk-forward, previous 10 games' non-kneel rushes per game): {('2024-25', 'pocket (<2.5)'): 450, ('2024-25', 'middle (2.5-4.5)'): 314, ('2024-25', 'mobile (4.5+)'): 234, ('2024-25', 'no history'): 48, ('2026 wk 1-13', 'pocket (<2.5)'): 165, ('2026 wk 1-13', 'middle (2.5-4.5)'): 104, ('2026 wk 1-13', 'mobile (4.5+)'): 67, ('2026 wk 1-13', 'no history'): 12}

Runtime: backtest 4 workers about 12 min (711 s for the slowest worker); analysis about 2 min. Scripts:
`diagnostics/qb_rushing/` (no odds data).
