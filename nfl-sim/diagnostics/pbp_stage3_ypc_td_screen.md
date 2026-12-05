# Stage 3: run-yards shrink, K1 retest, TD diagnosis, scramble team totals (2026-12-05)

Screen re-measure (200 sims per game, common seeds, cached screen anchors; final mode will re-solve anchors
with usage). Runtimes: scramble A/B 16.5 min (estimate 9 min: over the 1.5x limit, sims ran about twice as slow
per job as earlier runs); team-level ypc check 2.7 min; run-shrink re-measure 4.8 min; data-level checks under
1 min each.

## Scramble change: team totals (bias sim - actual | VR)

Variants on the same games and seeds: no scramble model / per-QB shift only / current (shift + engine offset +
yards shifts).

| group | seasons | stat | none | per-QB only | current |
|---|---|---|---|---|---|
| control | 2019-22 | pass attempts | -1.67 / 1.64 | -1.90 / 1.62 | -1.27 / 1.55 |
| control | 2019-22 | sacks | +0.09 / 1.06 | +0.05 / 1.10 | +0.14 / 1.06 |
| control | 2019-22 | pass yards | -8.1 / 1.39 | -9.7 / 1.39 | -4.8 / 1.34 |
| control | 2019-22 | points | +0.03 / 1.04 | +0.06 / 1.05 | +0.08 / 1.02 |
| control | 2023-24 | pass attempts | +0.89 / 1.54 | +0.48 / 1.54 | +1.15 / 1.54 |
| control | 2023-24 | sacks | +0.19 / 1.25 | +0.15 / 1.30 | +0.22 / 1.26 |
| control | 2023-24 | pass yards | +7.0 / 1.28 | +4.3 / 1.28 | +8.8 / 1.27 |
| control | 2023-24 | points | +0.61 / 0.98 | +0.67 / 1.00 | +0.62 / 1.00 |
| QB-change | 2019-22 | pass attempts | -1.45 / 1.81 | -1.62 / 1.78 | -0.98 / 1.72 |
| QB-change | 2019-22 | sacks | +0.14 / 1.12 | +0.12 / 1.16 | +0.20 / 1.12 |
| QB-change | 2019-22 | pass yards | -6.0 / 1.37 | -7.2 / 1.35 | -2.5 / 1.33 |
| QB-change | 2019-22 | points | +0.88 / 0.93 | +0.85 / 0.95 | +0.89 / 0.93 |
| QB-change | 2023-24 | pass attempts | -0.40 / 1.35 | -0.69 / 1.36 | -0.04 / 1.32 |
| QB-change | 2023-24 | sacks | +0.19 / 1.10 | +0.15 / 1.15 | +0.24 / 1.12 |
| QB-change | 2023-24 | pass yards | -0.1 / 1.25 | -2.2 / 1.25 | +2.5 / 1.24 |
| QB-change | 2023-24 | points | -0.42 / 1.02 | -0.46 / 1.02 | -0.43 / 1.02 |

Points move by at most 0.06 with VR unchanged; dropbacks within 0.1. Fewer scrambles turn into more pass
attempts (+0.4 to +0.6) and slightly more sacks (+0.05 to +0.08): pass yards +2 to +4 vs no scramble model.

## Run-yards matchup shrink

Team-level check (274 control games 2019-22, 100 sims, matchup term on vs off): the run matchup (offense run +
opponent run defense) is 80% of the sim's variance in team designed-run ypc across team-games (SD 0.44 vs 0.20
without it). Actual ypc on the matchup part: slope 0.21 (SE 0.19); on the rest (game script): 0.96 (SE 0.29).
Fix: engine3 `run_k` scales the run matchup feature in the run-yards term; k = 0.21 ([run_ypc_shrink]).

Before (k = 1) -> after (k = 0.21): bias | VR | calibration slope | CRPS per team-game

| group | seasons | stat | before | after |
|---|---|---|---|---|
| control | 2019-22 | RB1 rush yds | +0.21 / 1.65 / 0.77 / 21.10 | -0.48 / 1.65 / 0.87 / 20.83 |
| control | 2019-22 | RB2 rush yds | -0.30 / 2.05 / 1.09 / 13.66 | -0.57 / 2.05 / 1.15 / 13.59 |
| control | 2019-22 | team points | +0.08 / 1.02 / 0.85 / 5.39 | -0.01 / 1.01 / 0.98 / 5.37 |
| control | 2023-24 | RB1 rush yds | -6.39 / 1.64 / 0.84 / 21.09 | -5.39 / 1.61 / 0.92 / 20.95 |
| control | 2023-24 | RB2 rush yds | +0.28 / 1.95 / 0.76 / 12.25 | +0.83 / 1.95 / 0.76 / 12.29 |
| control | 2023-24 | team points | +0.62 / 1.00 / 0.84 / 5.12 | +0.79 / 0.99 / 0.90 / 5.18 |
| QB-change | 2019-22 | RB1 rush yds | +1.42 / 1.46 / 0.91 / 19.37 | +1.14 / 1.45 / 1.05 / 19.23 |
| QB-change | 2019-22 | team points | +0.89 / 0.93 / 0.90 / 4.95 | +0.85 / 0.93 / 1.02 / 4.96 |
| QB-change | 2023-24 | RB1 rush yds | -3.28 / 1.53 / 0.86 / 19.77 | -1.49 / 1.51 / 0.88 / 19.85 |
| QB-change | 2023-24 | team points | -0.43 / 1.02 / 1.04 / 5.09 | -0.24 / 1.01 / 1.14 / 5.10 |

Team plays and pass yards change by under 1. Points bias within 0.2 of before, VR unchanged.

## Carry K1 retest (data level: calibrated share x actual team carries; slope of actual on it)

| K1 | RB1 2019-22 | RB2 2019-22 | RB1 2023-24 | RB2 2023-24 |
|---:|---:|---:|---:|---:|
| 10 | 0.90 | 0.99 | 0.85 | 0.87 |
| 20 (current) | 0.93 | 1.03 | 0.87 | 0.91 |
| 40 | 0.96 | 1.08 | 0.89 | 0.95 |
| 80 | 0.99 | 1.14 | 0.91 | 1.00 |

Raising K1 trades RB1 for RB2 on 2019-22 (and grows the class biases): K1 = 20 kept. The sim-level RB slopes
sit below these because the sim's team designed-run counts are too spread (slope 0.78-0.85): the pass/run mix
item.

## Anytime TD after the shrink (2019-22, both groups; predicted vs actual by bin)

- RB1: 0.2-0.3: 0.26 vs 0.18 (n 120); 0.4-0.5: 0.45 vs 0.39 (n 476); 0.6+: 0.64 vs 0.55 (n 62). Brier 0.2289 -> 0.2272.
- RB2: 0.2-0.3: 0.25 vs 0.17 (n 463); 0.3-0.4: 0.34 vs 0.25 (n 246). Brier 0.1460 -> 0.1459.
- WR1 close; TE1 under (0.0-0.1: 0.07 vs 0.11; 0.2-0.3: 0.23 vs 0.28).

Still too high for RBs. Diagnosis:
- Team scoring is fine: points bias about 0, QB pass TDs sim/actual 0.98.
- Sim/actual TDs by slot, 2019-22: RB1 rush 1.13, RB2 rush 1.31, RB1/RB2 rec 1.18, TE1 rec 0.79 (2023-24: 0.80),
  WR1-3 rec 1.02-1.05.
- Carries inside the 10 (real, 2019-22): QB1 9.97% vs 5.0% of all designed carries, scoring on 43% of them;
  RB1 51.5% vs 52.7%; RB2 21.6% vs 23.9%. The plain model uses one share everywhere, so the sim hands the QB's
  goal-line carries (and TDs) to the RBs.
- Rush TD per carry, 2019-22: sim RB1 0.0345 vs real 0.0310, sim RB2 0.0346 vs real 0.0268.

Proposed fix (model, not post-hoc): slot-class multipliers inside the 10 for carries (QB1, RB1, RB2, other) and
red-zone targets (TE1, RBs, WRs), applied to the plain shares and renormalized, fit on 2019-22 touch data,
judged by the anytime-TD calibration tables and Brier (2019-22), checked 2023-24. A post-hoc TD calibration
layer only if this does not get there.

## QB-change 2019-22 receiving slopes (quick check)

WR1 targets slope by season: 0.43 (2019), 0.52 (2020), 0.71 (2021), 0.91 (2022), 0.92, 0.93. Zero-target games
(inactive WR1) do not explain it (slopes without them 0.53 / 0.58 / 0.66 / 0.89). Nothing obvious; not pursued.

## Live-only YAC refit (2019-24, [ypt_calibration_live])

| fit | WR1 | WR2 | WR3+ | TE1 | RB |
|---|---:|---:|---:|---:|---:|
| backtest config (2019-22, Dec 4 sims) | 0.51 | 0.73 | 0.02 | 0.46 | 0.21 |
| 2019-22 on post-fix sims | 0.58 | 0.76 | 0.15 | 0.37 | 0.21 |
| 2019-24 (live) | 0.76 | 0.75 | 0.35 | 0.50 | 0.24 |
| 2023-24 alone | 1.12 | 0.73 | 0.76 | 0.74 | 0.30 |
