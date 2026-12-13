# QB rushing fix, R1 / R2: test results (user 2026-12-13; plan `docs/qb_rush_fix_plan.md`)

Built on site branch `site-qb-rush` (an option, off by default; nothing deployed, nothing changed on the site).
Tested walk-forward on 2024-25 (decides) with 2026 weeks 1-13 shown (not used), independent Mode, 1,000 sims, QB
exits off. Baseline rerun on the same site code and seeds (the diagnosis run had used the main checkout).

## Summary
- **Neither variant passes the rules fixed in the plan, so neither is chosen.** As planned, I stopped there: no
  2026 closing-line look and no passing re-measure yet.
- **R1 fixes pocket QBs but overshoots everyone else:**
  - pocket scrambles +0.68 -> +0.22 a game (model minus real);
  - middle -0.42 -> +0.41;
  - mobile -0.88 -> +0.90.
  - Rushing yards follow: pocket +7.7 -> +4.5, mobile -8.4 -> +9.3.
- **Why: the per-QB ratio's denominator is wrong, not the idea.**
  - The "league rate" is pooled over every season since 2016. Scramble rates have risen steadily: 3.3% of
    dropbacks in 2016, 4.3% in 2020, 5.0% in 2023, 5.4-5.5% in 2024-25.
  - Each QB's own rate comes from this season and last, so nearly every QB looks above "league": the average
    ratio is 1.25 on 2024-25. But the templates already give the right league-wide average (1.91 vs 1.94 real
    scrambles a game).
  - So R1 adds about 25% scrambles across the board on top of the correct per-QB tilt.
  - The v2.2 engine absorbed the same thing with a fitted constant (`engine_offset`); the site option doesn't
    have one.
- **R2's sneak prior does what it should for pocket QBs, but overcorrects mobile QBs.**
  - Pocket designed-run yards: gap +2.55 -> +1.16.
  - Middle: +2.33 -> +0.43.
  - Mobile: -0.50 -> -3.01 (worse by more than 1 SE), so R2 fails its own rule too.
- **Passing knock-on (R1):**
  - Mobile QBs' pass-attempt bias halves (+3.7 -> +1.9 a game; passing yards +21.5 -> +8.1).
  - Pocket QBs' bias grows (attempts +0.5 -> +1.0, completions +0.4 -> +0.9), because dropped scrambles become
    passes.
  - Coverage is unchanged (0.72-0.76 everywhere).
  - Game lines are unchanged by construction (identical team scores).

## Proposed next step (needs your GO; not run)
**R1b = R1 with the ratio's denominator corrected.**
- The QB's rate is divided by the league rate over the same window his own rate uses (this season and last,
  games before the cutoff), not all seasons since 2016.
- No fitted constant. The rate estimator is unchanged (v2.2's K = 50, halflife 32).
- Rough estimate, not a measurement: scaling R1's scrambles by the 2024-25 ratio of the two denominators (about
  0.8) puts pocket / middle / mobile near 1.15 / 2.2 / 2.95 vs real 1.22 / 2.32 / 2.79.
- **Caveat:** this change was found by looking at the 2024-25 decision set. It's a definitional correction, not a
  tuned number, but 2026 then becomes the only untouched check.
- R2's sneak prior would be retested on top only for pocket / middle QBs (QBs with few designed runs). Its mobile
  overcorrection says the prior should not replace a mobile QB's own profile at k_bins 30.
- Runtime: one variant on the reused baseline is about 15 min (estimate).

## Runtime
- 3 variants x 3 workers in parallel, independent Mode only: 23 min (1,402 s for the slowest worker).
- An earlier start with both Modes was stopped after 2 minutes when its pace pointed to about 29 min. The 23 min
  is over the 15 min I estimated at the relaunch; noted.

## Full results: baseline vs R1 vs R2 (independent Mode, 2024-25 decides; 2026 weeks 1-13 shown, not used)

### 2024-25: QB rushing per game, model (base / R1 / R2) vs real

| QB type | QB-games | scrambles | real | rush att | real | rush yds | real | median rush yds | real |
|---|---:|---|---:|---|---:|---|---:|---|---:|
| pocket | 449 | 1.91 / 1.44 / 1.44 | 1.22 | 3.47 / 3.00 / 2.94 | 2.47 | 17.02 / 13.83 / 12.44 | 9.37 | 13.0 / 9.5 / 9.0 | 5.0 |
| middle | 314 | 1.91 / 2.74 / 2.74 | 2.32 | 4.00 / 4.81 / 4.73 | 4.20 | 19.10 / 27.05 / 25.21 | 21.32 | 15.0 / 22.5 / 21.0 | 17.5 |
| mobile | 234 | 1.90 / 3.69 / 3.69 | 2.79 | 5.59 / 7.36 / 7.26 | 6.74 | 25.66 / 43.32 / 40.82 | 34.02 | 21.0 / 37.0 / 35.0 | 31.0 |

### 2024-25: rushing components, model (base / R1 / R2) vs real

| QB type | scramble yds | real | designed runs | real | designed yds | real | kneels | real |
|---|---|---:|---|---:|---|---:|---|---:|
| pocket | 14.00 / 10.81 / 10.81 | 9.00 | 1.00 / 1.01 / 0.95 | 0.64 | 3.62 / 3.61 / 2.22 | 1.06 | 0.55 / 0.55 / 0.55 | 0.60 |
| middle | 14.06 / 22.08 / 22.08 | 18.75 | 1.53 / 1.52 / 1.44 | 1.21 | 5.64 / 5.58 / 3.74 | 3.31 | 0.56 / 0.56 / 0.56 | 0.66 |
| mobile | 14.14 / 31.81 / 31.81 | 22.11 | 3.07 / 3.05 / 2.95 | 3.21 | 12.18 / 12.17 / 9.68 | 12.69 | 0.62 / 0.62 / 0.62 | 0.74 |

### 2024-25: P(over), model (base / R1 / R2) vs real (SE)

| QB type | yds > 0.5 | yds > 1.5 | yds > 9.5 | yds > 19.5 | att > 1.5 | att > 2.5 | att > 4.5 |
|---|---|---|---|---|---|---|---|
| pocket | 0.88 / 0.78 / 0.78 vs 0.67 (0.02) | 0.85 / 0.75 / 0.74 vs 0.63 (0.02) | 0.61 / 0.49 / 0.46 vs 0.35 (0.02) | 0.35 / 0.27 / 0.24 vs 0.18 (0.02) | 0.78 / 0.69 / 0.69 vs 0.63 (0.02) | 0.59 / 0.50 / 0.49 vs 0.43 (0.02) | 0.27 / 0.22 / 0.21 vs 0.13 (0.02) |
| middle | 0.90 / 0.94 / 0.94 vs 0.90 (0.02) | 0.88 / 0.93 / 0.93 vs 0.88 (0.02) | 0.65 / 0.78 / 0.76 vs 0.69 (0.03) | 0.39 / 0.56 / 0.53 vs 0.46 (0.03) | 0.83 / 0.90 / 0.90 vs 0.88 (0.02) | 0.66 / 0.77 / 0.77 vs 0.73 (0.03) | 0.34 / 0.47 / 0.46 vs 0.38 (0.03) |
| mobile | 0.94 / 0.98 / 0.98 vs 0.98 (0.01) | 0.92 / 0.98 / 0.98 vs 0.97 (0.01) | 0.75 / 0.91 / 0.90 vs 0.85 (0.02) | 0.53 / 0.78 / 0.76 vs 0.70 (0.03) | 0.91 / 0.97 / 0.97 vs 0.97 (0.01) | 0.80 / 0.92 / 0.92 vs 0.92 (0.02) | 0.54 / 0.74 / 0.74 vs 0.73 (0.03) |

### 2024-25: passing knock-on, model (base / R1 / R2) vs real; p10-p90 coverage (0.80 = right)

| QB type | pass att | real | completions | real | pass yds | real | coverage pass att | coverage pass yds | coverage rush yds |
|---|---|---:|---|---:|---|---:|---|---|---|
| pocket | 32.84 / 33.30 / 33.30 | 32.35 | 21.48 / 21.98 / 21.98 | 21.07 | 231.98 / 235.44 / 235.44 | 231.2 | 0.72 / 0.72 / 0.72 | 0.74 / 0.73 / 0.73 | 0.82 / 0.83 / 0.81 |
| middle | 32.77 / 31.94 / 31.94 | 32.37 | 21.47 / 20.92 / 20.92 | 21.05 | 231.86 / 225.89 / 225.89 | 230.0 | 0.76 / 0.76 / 0.76 | 0.76 / 0.75 / 0.75 | 0.79 / 0.81 / 0.79 |
| mobile | 32.65 / 30.87 / 30.87 | 28.94 | 21.71 / 20.50 / 20.50 | 18.87 | 239.39 / 225.96 / 225.96 | 217.9 | 0.73 / 0.75 / 0.75 | 0.75 / 0.75 / 0.75 | 0.78 / 0.79 / 0.78 |
| all | 32.79 / 32.32 / 32.32 | 31.48 | 21.51 / 21.27 / 21.27 | 20.46 | 233.01 / 229.55 / 229.55 | 225.7 | 0.73 / 0.73 / 0.73 | 0.75 / 0.74 / 0.74 | 0.80 / 0.81 / 0.79 |

### 2026 wk 1-13: QB rushing per game, model (base / R1 / R2) vs real

| QB type | QB-games | scrambles | real | rush att | real | rush yds | real | median rush yds | real |
|---|---:|---|---:|---|---:|---|---:|---|---:|
| pocket | 165 | 1.97 / 1.50 / 1.50 | 1.14 | 3.62 / 3.14 / 3.08 | 2.58 | 18.00 / 14.51 / 13.28 | 8.32 | 14.0 / 11.0 / 10.0 | 5.0 |
| middle | 104 | 1.97 / 2.79 / 2.79 | 1.96 | 4.03 / 4.82 / 4.75 | 3.84 | 19.28 / 27.20 / 25.75 | 18.08 | 15.0 / 23.0 / 22.0 | 12.5 |
| mobile | 67 | 1.97 / 3.81 / 3.81 | 2.69 | 4.78 / 6.61 / 6.50 | 5.34 | 21.94 / 39.70 / 37.71 | 26.88 | 17.5 / 34.0 / 32.0 | 23.0 |

### 2026 wk 1-13: rushing components, model (base / R1 / R2) vs real

| QB type | scramble yds | real | designed runs | real | designed yds | real | kneels | real |
|---|---|---:|---|---:|---|---:|---|---:|
| pocket | 14.81 / 11.41 / 11.41 | 7.55 | 1.09 / 1.08 / 1.02 | 0.78 | 3.78 / 3.70 / 2.47 | 1.51 | 0.55 / 0.55 / 0.55 | 0.66 |
| middle | 14.78 / 22.81 / 22.81 | 15.72 | 1.49 / 1.47 / 1.39 | 1.25 | 5.11 / 5.01 / 3.55 | 3.07 | 0.57 / 0.57 / 0.57 | 0.62 |
| mobile | 14.67 / 32.56 / 32.56 | 22.84 | 2.23 / 2.22 / 2.11 | 1.99 | 7.90 / 7.77 / 5.78 | 4.79 | 0.58 / 0.58 / 0.58 | 0.67 |

### 2026 wk 1-13: P(over), model (base / R1 / R2) vs real (SE)

| QB type | yds > 0.5 | yds > 1.5 | yds > 9.5 | yds > 19.5 | att > 1.5 | att > 2.5 | att > 4.5 |
|---|---|---|---|---|---|---|---|
| pocket | 0.89 / 0.80 / 0.79 vs 0.70 (0.04) | 0.86 / 0.77 / 0.76 vs 0.64 (0.04) | 0.63 / 0.51 / 0.48 vs 0.35 (0.04) | 0.37 / 0.28 / 0.26 vs 0.15 (0.03) | 0.80 / 0.71 / 0.71 vs 0.67 (0.04) | 0.62 / 0.52 / 0.52 vs 0.45 (0.04) | 0.29 / 0.23 / 0.23 vs 0.16 (0.03) |
| middle | 0.90 / 0.94 / 0.94 vs 0.91 (0.03) | 0.88 / 0.93 / 0.93 vs 0.88 (0.03) | 0.66 / 0.77 / 0.76 vs 0.58 (0.05) | 0.40 / 0.55 / 0.53 vs 0.38 (0.05) | 0.84 / 0.90 / 0.90 vs 0.88 (0.03) | 0.67 / 0.77 / 0.77 vs 0.64 (0.05) | 0.35 / 0.48 / 0.47 vs 0.37 (0.05) |
| mobile | 0.92 / 0.98 / 0.98 vs 0.99 (0.01) | 0.91 / 0.97 / 0.97 vs 0.97 (0.02) | 0.71 / 0.89 / 0.88 vs 0.76 (0.05) | 0.46 / 0.74 / 0.72 vs 0.55 (0.06) | 0.88 / 0.96 / 0.96 vs 0.93 (0.03) | 0.74 / 0.90 / 0.90 vs 0.82 (0.05) | 0.45 / 0.69 / 0.69 vs 0.57 (0.06) |

### 2026 wk 1-13: passing knock-on, model (base / R1 / R2) vs real; p10-p90 coverage (0.80 = right)

| QB type | pass att | real | completions | real | pass yds | real | coverage pass att | coverage pass yds | coverage rush yds |
|---|---|---:|---|---:|---|---:|---|---|---|
| pocket | 32.17 / 32.64 / 32.64 | 33.60 | 20.95 / 21.44 / 21.44 | 21.71 | 227.35 / 230.93 / 230.93 | 239.5 | 0.72 / 0.72 / 0.72 | 0.75 / 0.73 / 0.73 | 0.82 / 0.85 / 0.84 |
| middle | 32.08 / 31.27 / 31.27 | 31.50 | 20.93 / 20.39 / 20.39 | 20.27 | 227.21 / 221.28 / 221.28 | 235.4 | 0.72 / 0.72 / 0.72 | 0.74 / 0.75 / 0.75 | 0.86 / 0.81 / 0.80 |
| mobile | 32.11 / 30.27 / 30.27 | 30.63 | 20.86 / 19.63 / 19.63 | 19.45 | 225.13 / 211.84 / 211.84 | 217.6 | 0.79 / 0.84 / 0.84 | 0.76 / 0.76 / 0.76 | 0.78 / 0.76 / 0.73 |
| all | 32.14 / 31.74 / 31.74 | 32.25 | 20.91 / 20.73 / 20.73 | 20.66 | 226.33 / 223.53 / 223.53 | 231.5 | 0.73 / 0.74 / 0.74 | 0.75 / 0.74 / 0.74 | 0.82 / 0.82 / 0.81 |

### Decision checks (2024-25, rules fixed in the plan)

| check | QB type | base gap (model − real) | R1 gap | R2 gap |
|---|---|---|---|---|
| scrambles | pocket | +0.68 (0.07) | +0.22 (0.06) | +0.22 (0.06) |
| scrambles | middle | -0.42 (0.10) | +0.41 (0.09) | +0.41 (0.09) |
| scrambles | mobile | -0.88 (0.12) | +0.90 (0.12) | +0.90 (0.12) |
| rushing yards | pocket | +7.65 (0.61) | +4.46 (0.55) | +3.07 (0.55) |
| rushing yards | middle | -2.22 (1.04) | +5.74 (1.00) | +3.90 (1.00) |
| rushing yards | mobile | -8.36 (1.47) | +9.30 (1.48) | +6.81 (1.49) |
| rush attempts | pocket | +1.00 (0.09) | +0.54 (0.09) | +0.48 (0.09) |
| rush attempts | middle | -0.20 (0.14) | +0.62 (0.14) | +0.54 (0.14) |
| rush attempts | mobile | -1.14 (0.20) | +0.63 (0.20) | +0.53 (0.20) |
| designed-run yards | pocket | +2.55 (0.16) | +2.55 (0.16) | +1.16 (0.14) |
| designed-run yards | middle | +2.33 (0.43) | +2.27 (0.43) | +0.43 (0.42) |
| designed-run yards | mobile | -0.50 (0.92) | -0.52 (0.92) | -3.01 (0.92) |
| pass attempts | pocket | +0.48 (0.42) | +0.95 (0.42) | +0.95 (0.42) |
| pass attempts | middle | +0.40 (0.45) | -0.42 (0.45) | -0.42 (0.45) |
| pass attempts | mobile | +3.71 (0.50) | +1.93 (0.50) | +1.93 (0.50) |
| completions | pocket | +0.40 (0.29) | +0.90 (0.29) | +0.90 (0.29) |
| completions | middle | +0.42 (0.31) | -0.13 (0.31) | -0.13 (0.31) |
| completions | mobile | +2.85 (0.35) | +1.63 (0.35) | +1.63 (0.35) |
| passing yards | pocket | +0.76 (3.67) | +4.21 (3.65) | +4.21 (3.65) |
| passing yards | middle | +1.88 (3.79) | -4.08 (3.77) | -4.08 (3.77) |
| passing yards | mobile | +21.48 (4.40) | +8.05 (4.41) | +8.05 (4.41) |

Scramble ratio m (2024-25 QB-games): pocket median 0.77, middle median 1.39, mobile median 1.89

