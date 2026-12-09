# Questionable-player model Q1 / Q2 (report only; plan docs/questionable_model_plan.md)

## Summary
- **Q1 is chosen under the plan's rule.** On 2025, Q2 (adds injury type) scores slightly better than Q1 but not by
  1 SE (Brier -0.0017, SE 0.0036).
- **Q1 vs today's `[q_active]`:** a small gain on 2025 and 2026, not significant. Both are far better than treating
  Questionable as "plays" (2025 Brier 0.218 vs 0.323).
- **Questionable players who do play get less work** than unlisted players, each relative to their own usual
  (ratio to the last 6 active games; 2022-25, 959 player-games):
  - snap share 0.94x vs 1.08x (difference -0.14, SE 0.02);
  - targets 0.97x vs 1.19x (-0.22, SE 0.04);
  - carries 0.78x vs 1.05x (-0.27, SE 0.06).
  - 2026 to date (135) shows it only for snaps (-0.08, SE 0.06).
  - The sim gives them their full share today. That's a candidate for a separate usage-multiplier plan judged under
    the rule; nothing is built.
- About 22% of Questionable players who "played" had fewer than 10 offensive snaps in 2025 (label caveat from the
  plan).
- Nothing is wired in; no config changed.

**Adoption rule (set in the plan): Q2 replaces Q1 only if its 2025 Brier is lower by more than 1 SE.** 2025: Q2 - Q1 Brier = -0.0017 (SE 0.0036), so **Q1**. Report only: nothing is wired in.

Walk-forward: season s fit on s-3 .. s-1 with 2021 dropped (the plan's suggested default, following availability; affects the 2024 split). Q2's penalty by leave-one-season-out on the fit seasons: 2023 lambda 10, 2024 lambda 3, 2025 lambda 3, 2026 lambda 3.

## Scores (player-weeks; SEs bootstrap over team-weeks, 300)

| season | model | n | played | mean P | Brier (SE) | log loss (SE) |
|---|---|---:|---:|---:|---|---|
| 2023 | Questionable = plays | 474 | 0.654 | 1.000 | 0.3460 (0.0199) | 1.5999 (0.0913) |
| 2023 | [q_active] (fit 2019-22) | 474 | 0.654 | 0.696 | 0.2224 (0.0091) | 0.6383 (0.0208) |
| 2023 | Q1 | 474 | 0.654 | 0.694 | 0.2238 (0.0090) | 0.6420 (0.0204) |
| 2023 | Q2 | 474 | 0.654 | 0.692 | 0.2191 (0.0087) | 0.6309 (0.0198) |
| 2024 | Questionable = plays | 398 | 0.646 | 1.000 | 0.3543 (0.0230) | 1.6380 (0.1059) |
| 2024 | [q_active] (fit 2019-22) | 398 | 0.646 | 0.702 | 0.2319 (0.0115) | 0.6594 (0.0261) |
| 2024 | Q1 | 398 | 0.646 | 0.684 | 0.2283 (0.0095) | 0.6497 (0.0206) |
| 2024 | Q2 | 398 | 0.646 | 0.690 | 0.2250 (0.0105) | 0.6422 (0.0233) |
| 2025 (primary) | Questionable = plays | 344 | 0.677 | 1.000 | 0.3227 (0.0275) | 1.4928 (0.1262) |
| 2025 (primary) | [q_active] (fit 2019-22) | 344 | 0.677 | 0.708 | 0.2223 (0.0121) | 0.6408 (0.0274) |
| 2025 (primary) | Q1 | 344 | 0.677 | 0.677 | 0.2179 (0.0100) | 0.6281 (0.0213) |
| 2025 (primary) | Q2 | 344 | 0.677 | 0.683 | 0.2162 (0.0107) | 0.6245 (0.0238) |
| 2026 (final look) | Questionable = plays | 253 | 0.597 | 1.000 | 0.4032 (0.0308) | 1.8626 (0.1414) |
| 2026 (final look) | [q_active] (fit 2019-22) | 253 | 0.597 | 0.706 | 0.2534 (0.0147) | 0.7072 (0.0332) |
| 2026 (final look) | Q1 | 253 | 0.597 | 0.661 | 0.2402 (0.0104) | 0.6738 (0.0219) |
| 2026 (final look) | Q2 | 253 | 0.597 | 0.666 | 0.2375 (0.0112) | 0.6681 (0.0243) |

Log loss uses P clipped at 0.99, so "Questionable = plays" scores log(100) on every miss.

## 2025 calibration by final practice status

| status | n | played | [q_active] | Q1 | Q2 |
|---|---:|---:|---:|---:|---:|
| dnp | 41 | 0.537 | 0.473 | 0.528 | 0.508 |
| limited | 211 | 0.687 | 0.719 | 0.683 | 0.690 |
| full | 83 | 0.711 | 0.800 | 0.730 | 0.748 |
| none | 9 | 0.778 | 0.697 | 0.698 | 0.709 |

## 2025 calibration by decile of Q2

| decile | n | mean Q2 | played | mean Q1 |
|---|---:|---:|---:|---:|
| 1 | 32 | 0.449 | 0.469 | 0.542 |
| 2 | 27 | 0.599 | 0.667 | 0.658 |
| 3 | 39 | 0.646 | 0.641 | 0.684 |
| 4 | 35 | 0.660 | 0.714 | 0.632 |
| 5 | 33 | 0.682 | 0.788 | 0.659 |
| 6 | 37 | 0.707 | 0.649 | 0.711 |
| 7 | 26 | 0.718 | 0.654 | 0.708 |
| 8 | 45 | 0.729 | 0.667 | 0.697 |
| 9 | 34 | 0.763 | 0.765 | 0.735 |
| 10 | 36 | 0.832 | 0.750 | 0.724 |

## Label check: "played" with fewer than 10 offensive snaps (2025)

- dnp: 22 played, 22.7% with fewer than 10 offensive snaps
- limited: 145 played, 22.1% with fewer than 10 offensive snaps
- full: 59 played, 22.0% with fewer than 10 offensive snaps
- Injury text in "other" (unmatched, incl. blank): 0.4% of rows on average across the test seasons.

## Usage when a Questionable player plays (report only; decides nothing)

Ratio = this game / the player's prior active average (last 6 active regular-season games, at least 3, same or previous season). Control = WR / RB / TE player-games not on the report that week (same position group for the position rows; all groups otherwise). Simplification vs the plan: the control is by position group, not the same slot. SE bootstrap over team-weeks (Questionable side).

| seasons | group | n Questionable (played) | snap share ratio Q / control (diff, SE) | targets ratio (diff, SE) | carries ratio (diff, SE) |
|---|---|---:|---|---|---|
| 2022-25 | all | 959 | 0.94 / 1.08 (-0.14, 0.02) | 0.97 / 1.19 (-0.22, 0.04) | 0.78 / 1.05 (-0.27, 0.06) |
| 2022-25 | practice dnp | 110 | 0.97 / 1.08 (-0.11, 0.05) | 0.94 / 1.19 (-0.25, 0.08) | 0.98 / 1.05 (-0.07, 0.24) |
| 2022-25 | practice limited | 603 | 0.92 / 1.08 (-0.16, 0.02) | 0.98 / 1.19 (-0.22, 0.04) | 0.72 / 1.05 (-0.33, 0.07) |
| 2022-25 | practice full | 223 | 0.96 / 1.08 (-0.12, 0.05) | 0.98 / 1.19 (-0.21, 0.08) | 0.91 / 1.05 (-0.14, 0.14) |
| 2022-25 | position RB | 247 | 0.95 / 1.08 (-0.12, 0.04) | 1.08 / 1.22 (-0.14, 0.09) | 0.95 / 1.17 (-0.22, 0.07) |
| 2022-25 | position WR | 507 | 0.94 / 1.08 (-0.15, 0.02) | 0.92 / 1.15 (-0.24, 0.04) | 0.65 / 0.94 (-0.29, 0.11) |
| 2022-25 | position TE | 205 | 0.92 / 1.08 (-0.17, 0.03) | 0.99 / 1.23 (-0.24, 0.09) | 0.45 / 0.55 (-0.10, 0.27) |
| 2022-25 | hamstring | 106 | 0.78 / 1.08 (-0.30, 0.04) | 0.79 / 1.19 (-0.40, 0.07) | 0.89 / 1.05 (-0.17, 0.22) |
| 2022-25 | not hamstring | 853 | 0.96 / 1.08 (-0.12, 0.02) | 0.99 / 1.19 (-0.20, 0.04) | 0.77 / 1.05 (-0.28, 0.06) |
| 2026 to date | all | 135 | 1.01 / 1.09 (-0.08, 0.06) | 1.27 / 1.21 (+0.06, 0.15) | 1.08 / 1.01 (+0.07, 0.21) |
| 2026 to date | practice dnp | 18 | 0.97 / 1.09 (-0.12, 0.12) | 1.16 / 1.21 (-0.05, 0.28) | 1.40 / 1.01 (+0.39, 0.57) |
| 2026 to date | practice limited | 76 | 0.95 / 1.09 (-0.14, 0.06) | 1.02 / 1.21 (-0.19, 0.10) | 0.88 / 1.01 (-0.13, 0.22) |
| 2026 to date | practice full | 40 | 1.13 / 1.09 (+0.04, 0.14) | 1.81 / 1.21 (+0.60, 0.56) | 1.38 / 1.01 (+0.37, 0.42) |
| 2026 to date | position RB | 39 | 0.90 / 1.09 (-0.19, 0.07) | 0.91 / 1.26 (-0.35, 0.20) | 0.95 / 1.16 (-0.21, 0.19) |
| 2026 to date | position WR | 67 | 1.04 / 1.10 (-0.07, 0.09) | 1.55 / 1.25 (+0.30, 0.29) | 1.69 / 0.85 (+0.84, 0.50) |
| 2026 to date | position TE | 29 | 1.07 / 1.06 (+0.01, 0.12) | 1.08 / 1.11 (-0.03, 0.27) | 0.00 / 0.71 (-0.71, 0.00) |
| 2026 to date | hamstring | 10 | 1.01 / 1.09 (-0.07, 0.32) | 1.47 / 1.21 (+0.26, 0.36) | 0.73 / 1.01 (-0.27, 0.42) |
| 2026 to date | not hamstring | 125 | 1.00 / 1.09 (-0.08, 0.05) | 1.25 / 1.21 (+0.04, 0.16) | 1.12 / 1.01 (+0.11, 0.21) |
