# Stage 1 engine: overfitting check

Investigation only. The live config (`config/pbp_engine.toml`) and the engine code were not changed. Nothing is committed.

## Bottom line

**I found no meaningful overfitting.** Ten checks trip the "passes in-sample, fails held-out by more than the real drift" flag. None of them has the overfitting pattern: a fit that is good on its own years and bad on new ones. In every case the 2023–24 fit already missed 2023–24 itself in the same direction, by about the same amount. Then 2025 moved away from the sim. These are existing sim biases that the 2025 shift made bigger. They are not noise the fit learned.

At the cell level, I fitted every thin cell on 2023–24 and scored it on 2025, against simpler versions: more borrowing, the parent cell only, or dropping thin columns. The detailed cells predicted 2025 better almost everywhere. The exceptions are small: a kneel table, a few out-of-bounds cells, some blowout and two-minute on-field cells, and fumble-return yards. Simplifying them would change very little.

**My recommendation:** no fix is needed for overfitting. Fixes 1–3 below are optional housekeeping. The flagged checks are calibration and data-source problems, and they belong on the existing Stage 2 list.

## How it was run

- **Held-out fit:**
  - Same code and settings as the live fit, run on 2023–24 only (as of 2025-08-01). Written to `diagnostics/overfit/pbp_engine_2023_24.toml`: 544 games, 94,673 plays.
  - The live config was not overwritten.
  - Both fits were simulated for 20,000 games each with the same seed.
- **The three numbers per check:**
  - **in-sample:** full-fit sim vs real 2023–25.
  - **held-out:** 2023–24-fit sim vs real 2025.
  - **real drift:** real 2025 vs real 2023–24.
  - These satisfy *held-out error = (2023–24 fit vs 2023–24 real) − drift* exactly. So a check can only be "overfit" if the 2023–24 fit matches its own years much better than it matches 2025.
- **2025 noise:** a bootstrap of 2025 games (100 resamples).
- **Verdicts:**
  - **OK:** held-out is within the standing tolerance or within 2 SE.
  - **League change:** held-out misses by no more than |drift| + 2 SE.
  - **Likely overfit:** held-out misses by more than |drift| + 2 SE.
  - Rows without a standing tolerance (marked * or used for information only) are judged against drift + 2 SE.
- **Kickoff checks are left out** (touchback rate, return TDs, onside rate). The 2025 kickoff rule change makes 2023–24 useless there.
  - 2023–24 has no new-rule kickoffs, so the held-out config's kickoff tables and kickoff clock time had to come from 2025. Without that the sim would have had zero-second kickoffs.
  - This is a small, known leak and touches only kickoffs.
- **Related note on the live config:** its kickoff and onside tables include the 2026 games played before today's as-of date. That is legal under walk-forward, but the "in-sample" window for those tables is 2025–26, not 2023–25.
- **Data-source drift (not league change):**
  - Depth slots for 2025+ come from the snap-based depth chart; 2023–24 uses the published chart. Example: RB1's real on-field share is 54% in 2023–24 vs 62% in 2025. Some usage "drift" is this switch.
  - The real screen share drops 18% in 2025. That looks like an FTN charting change.

## Summary of verdicts

| Area | Checks | OK | League change | Likely overfit | Flagged (passes in-sample, fails held-out beyond drift) |
|---|---:|---:|---:|---:|---:|
| Core table (kickoffs excluded) | 70 | 46 | 15 | 9 | 5 |
| Situational (margin × clock) | 85 | 83 | 0 | 2 | 2 |
| Pass attempts by final margin | 21 | 21 | 0 | 0 | 0 |
| Pass volume | 7 | 6 | 1 | 0 | 0 |
| End of half | 23 | 20 | 0 | 3 | 0 |
| QB exits | 14 | 14 | 0 | 0 | 0 |
| Depth-slot usage | 238 | 210 | 24 | 4 | 3 |

The "likely overfit" rows that are not flagged were already failing in-sample (spikes, late timeouts, 3rd-down conversion, goal-line WR2, tie rate, shot outcomes). These are the structural misses listed in the Stage 1 report. The held-out fit misses them by about the same amount.

## The flagged checks

| Check | In-sample | 2023–24 fit vs 2023–24 | Held-out | Real drift | What it is |
|---|---:|---:|---:|---:|---|
| Drives per team | +2.3% | +2.4% | +6.4% | −3.7% | Existing pace bias. Real 2025 drives got longer, so there were fewer drives. League change on top of a bias. |
| Pressure rate | +3.7% | +3.8% | +5.2% | −1.3% | Existing bias; real pressure fell a little. |
| Screen share | +6.1% | +6.2% | +28.8% | −17.6% | Real 2025 screens fell 18%. Most likely an FTN charting change. |
| FG attempts per team | +4.1% | +6.2% | +6.1% | 0.0% | The bias is in both fits. The 2023–24 fit is 2 points worse on its own years. That is mild instability, not overfitting: it misses its own years just as badly. |
| Snaps in last 2 min of Q2/Q4 | +9.8% | +8.7% | +10.8% | −1.9% | Existing end-of-half bias. The cells behind it held up out of sample (see below). Same family as the open spike and timeout miss. |
| Pace, down 17+, Q4 5:00–2:01 | −2.2 s | −2.1 s | −4.2 s | +2.1 s | The sim snaps a bit fast in blowouts; 2025 got slower. |
| Pace, up 17+, Q4 5:00–2:01 | −3.5 s | −3.6 s | −5.7 s | +2.1 s | Same. |
| Goal-line WR3 on field | +5.9 pts | +6.1 pts | +14.9 pts | −8.8 pts | Known miss: six-lineman personnel isn't modeled. 2025 drift is partly the depth-chart source switch. |
| 3rd/4th-down RB1 carry share | −5.1 pts | −6.6 pts | −6.9 pts | +0.3 pts | Existing bias in both fits. |
| Two-minute RB1 carry share | −5.2 pts | −5.1 pts | −11.5 pts | +6.4 pts | Existing bias plus the 2025 depth-chart source switch. |

In every row the second and third columns are about the same. The fit isn't doing better on the years it saw. So "fails held-out by more than drift" here means the sim was already off in the direction opposite to how 2025 moved, not that it learned noise.

## Per-check table: core

(Relative checks are in %. Absolute checks are in the check's own units. "—" = no tolerance or no SE.)

| Area | Check | In-sample | Held-out | Real drift | 2025 noise (1 SE) | Verdict |
|---|---|---:|---:|---:|---:|---|
| Scoring | Points per team | +2.0% | -0.3% | +3.0% | 1.6% | OK |
| Scoring | SD of game total* | -6.6% | -7.6% | +2.7% | 3.9% | OK |
| Scoring | SD of margin* | -4.3% | -2.8% | -1.9% | 4.2% | OK |
| Scoring | Overtime rate | -11.9% | -20.9% | -3.4% | 23.8% | OK |
| Scoring | Tie rate | +275.4% | -15.7% | — | 99.2% | likely overfit |
| Volume and pace | Offensive plays per team | +0.9% | +2.9% | -2.2% | 0.4% | OK |
| Volume and pace | Dropbacks per team | +1.3% | +4.4% | -3.3% | 0.9% | league change |
| Volume and pace | Pass attempts per team | +1.1% | +4.5% | -3.5% | 1.1% | league change |
| Volume and pace | Rush attempts per team | +0.4% | +0.5% | -0.4% | 0.9% | OK |
| Volume and pace | Dropback share of plays | +0.5% | +1.5% | -1.0% | 0.7% | OK |
| Volume and pace | Drives per team | +2.3% | +6.4% | -3.7% | 0.9% | likely overfit **FLAG** |
| Volume and pace | First downs per team | +2.3% | +2.9% | -0.8% | 1.0% | OK |
| Passing | Completion % | +1.4% | +2.3% | -0.8% | 0.7% | league change |
| Passing | Yards per attempt | +1.3% | +1.8% | -0.8% | 1.1% | OK |
| Passing | Average depth of target | +0.8% | -0.0% | +1.2% | 1.2% | OK |
| Passing | Passing yards per team | +2.5% | +6.4% | -4.2% | 1.4% | league change |
| Passing | Sack rate (per dropback) | -0.2% | +1.5% | -2.3% | 3.0% | OK |
| Passing | Scramble rate (per dropback) | +3.8% | -4.2% | +7.4% | 4.0% | OK |
| Passing | INT rate (per attempt) | +4.4% | +10.3% | -3.6% | 4.9% | league change |
| Passing | Completions of 20+ (per attempt) | +3.5% | +3.9% | -0.3% | 2.6% | OK |
| Passing | Completions of 40+ (per attempt) | -5.0% | -1.0% | -7.0% | 6.7% | OK |
| Passing | Pressure rate | +3.7% | +5.2% | -1.3% | 1.6% | likely overfit **FLAG** |
| Passing | Blitz rate (FTN, 1+ blitzer) | +4.2% | -0.7% | +5.0% | 1.5% | OK |
| Passing | Screen share of dropbacks | +6.1% | +28.8% | -17.6% | 2.6% | likely overfit **FLAG** |
| Passing | Play-action share (not screen/RPO) | +1.8% | -10.7% | +15.1% | 1.6% | league change |
| Rushing | Yards per carry | +0.5% | -0.3% | +1.1% | 1.1% | OK |
| Rushing | Rushing yards per team | +0.9% | +0.2% | +0.6% | 1.4% | OK |
| Rushing | Runs of 10+ | +1.2% | +5.1% | -3.4% | 2.4% | OK |
| Rushing | Runs of 20+ | +0.1% | +7.0% | -3.3% | 5.3% | OK |
| Turnovers | INTs per team | +5.6% | +15.3% | -7.0% | 4.9% | league change |
| Turnovers | Fumbles per play | -0.3% | +15.4% | -13.5% | 5.0% | league change |
| Turnovers | Fumbles lost per team | -2.5% | +13.0% | -12.9% | 6.9% | OK |
| Downs and decisions | 3rd-down conversion | -4.0% | -5.2% | +0.9% | 1.4% | likely overfit (fails in-sample) |
| Downs and decisions | 4th-down go rate | -0.1% | -14.1% | +17.5% | 3.0% | league change |
| Downs and decisions | 4th-down decisions per team | -3.7% | -0.3% | -3.8% | 1.3% | OK |
| Downs and decisions | Punts per team | -0.6% | +9.0% | -10.3% | 2.5% | league change |
| Downs and decisions | FG attempts per team | +4.1% | +6.1% | +0.0% | 3.0% | likely overfit **FLAG** |
| Downs and decisions | FG % | +0.5% | -0.3% | +0.7% | 1.0% | OK |
| Downs and decisions | XP % | -0.1% | +0.1% | -0.1% | 0.7% | OK |
| Downs and decisions | Two-point tries per game | -7.5% | -12.3% | -2.3% | 10.3% | OK |
| Downs and decisions | Two-point success | -0.4% | +3.3% | -3.4% | 8.1% | OK |
| Drive outcomes (share of drives) | TD | -1.1% | -7.9% | +7.8% | 2.8% | league change |
| Drive outcomes (share of drives) | FG | +2.3% | -0.5% | +4.7% | 3.1% | OK |
| Drive outcomes (share of drives) | Punt | -2.2% | +3.4% | -7.2% | 2.1% | OK |
| Drive outcomes (share of drives) | Turnover | +0.8% | +8.7% | -6.0% | 4.2% | OK |
| Drive outcomes (share of drives) | Downs | +4.5% | -6.4% | +13.9% | 5.6% | OK |
| Drive outcomes (share of drives) | End of half | +7.2% | +6.2% | +0.2% | 1.9% | OK |
| Drive outcomes (share of drives) | Missed FG | +0.0% | +3.7% | -1.0% | 6.5% | OK |
| Drive outcomes (share of drives) | Safety | +16.4% | +58.9% | -22.1% | 27.8% | league change |
| Drive outcomes (share of drives) | Opp TD | -23.6% | -27.5% | +7.1% | 13.2% | OK |
| Drive outcomes (share of drives) | Average drive start (own yard line) | +3.4% | +0.9% | +4.1% | 0.7% | OK |
| Penalties | Accepted scrimmage penalties per team | -2.8% | -2.3% | -0.8% | 2.2% | OK |
| Penalties | Penalty yards per team | -7.6% | -6.1% | -2.1% | 2.6% | OK |
| Penalties | Pre-snap penalties per team | +0.7% | +0.3% | +0.3% | 3.1% | OK |
| Penalties | DPI per team | -5.4% | -3.8% | -3.1% | 6.8% | OK |
| Penalties | DPI yards per team | -14.0% | -9.0% | -7.0% | 8.1% | OK |
| Clock and game management | Timeouts per team (all; info) | -11.2% | -12.0% | +1.3% | 1.6% | likely overfit |
| Clock and game management | Timeouts per team that precede another snap | -4.5% | -5.1% | +0.9% | 1.7% | OK |
| Clock and game management | Kneels per team | +5.8% | +2.1% | +4.0% | 4.8% | OK |
| Clock and game management | Spikes per team | -40.7% | -47.7% | +14.5% | 11.7% | likely overfit (fails in-sample) |
| Clock and game management | Snaps in last 2 min of Q2/Q4 per team | +9.8% | +10.8% | -1.9% | 1.3% | likely overfit **FLAG** |
| Clock and game management | Snaps in last 2 min of Q2 per team | +7.0% | +9.4% | -2.6% | 1.3% | OK |
| Rare flows | Strip sacks (fumbles per sack) | +4.2% | +22.2% | -15.3% | 8.5% | league change |
| Rare flows | Pick-six per INT | -5.3% | +3.0% | -14.6% | 20.6% | OK |
| Rare flows | Pick-sixes per game | -0.0% | +18.8% | -20.5% | 19.6% | OK |
| Rare flows | Safeties per game | +20.4% | +70.6% | -25.0% | 28.0% | league change |
| Rare flows | Fumble-return TDs per game | -2.6% | -8.6% | +9.1% | 22.1% | OK |
| Rare flows | Punt-return TDs per game | -4.9% | -58.8% | +100.0% | 24.4% | league change |
| Rare flows | Punt block rate | +0.3% | -9.3% | +11.5% | 32.2% | OK |
| Rare flows | FG block rate | +3.8% | -23.1% | +31.4% | 18.0% | OK |
## Per-check table: every other check that is not OK

The full table of all 458 checks, OK rows included, is in `diagnostics/overfit/checks_full.csv`.

| Area | Check | In-sample | Held-out | Real drift | 2025 noise (1 SE) | Verdict |
|---|---|---:|---:|---:|---:|---|
| pace (s) | down 17+ | Q4 5:00-2:01 | -2.19 | -4.21 | +2.15 | 0.982 | likely overfit **FLAG** |
| pace (s) | up 17+ | Q4 5:00-2:01 | -3.47 | -5.7 | +2.1 | 1.7 | likely overfit **FLAG** |
| pass att by final margin | won by 17+ | +3.2% | +8.7% | -4.9% | 2.7% | league change |
| shot air yards | one play left, in range | +36.2% | +70.3% | -26.8% | 20.8% | likely overfit |
| shot throws / game | one play left, outside range | -70.2% | -62.5% | -23.9% | 16.4% | likely overfit |
| shot throws / game | no TO 7-20 s, in range | -61.1% | -58.7% | -7.7% | 11.7% | likely overfit |
| on | all | RB1 | +0.00885 | -0.0616 | +0.0729 | 0.00833 | league change |
| on | all | WR5 | -0.0183 | +0.111 | -0.134 | 0.00889 | league change |
| on | early downs | RB1 | +0.00631 | -0.083 | +0.0931 | 0.00885 | league change |
| on | early downs | RB3 | -0.0169 | +0.0638 | -0.0853 | 0.00598 | league change |
| on | early downs | WR1 | +0.0162 | -0.0667 | +0.0793 | 0.00996 | league change |
| on | early downs | WR3 | +0.0162 | +0.075 | -0.0612 | 0.0109 | league change |
| on | early downs | WR5 | -0.0174 | +0.106 | -0.127 | 0.00924 | league change |
| on | 3rd/4th down | WR1 | +0.00454 | -0.078 | +0.0819 | 0.00965 | league change |
| on | 3rd/4th down | WR5 | -0.0255 | +0.108 | -0.138 | 0.0113 | league change |
| on | 3rd/4th down | TE1 | +0.0339 | -0.0696 | +0.103 | 0.0131 | league change |
| on | goal line / short yardage | WR2 | +0.0739 | +0.16 | -0.0943 | 0.0185 | likely overfit (fails in-sample) |
| on | goal line / short yardage | WR3 | +0.0591 | +0.149 | -0.0879 | 0.0138 | likely overfit **FLAG** |
| on | goal line / short yardage | WR5 | +0.000484 | +0.0839 | -0.0865 | 0.0142 | league change |
| on | goal line / short yardage | TE2 | -0.0102 | -0.116 | +0.106 | 0.016 | league change |
| on | red zone | WR5 | -0.0218 | +0.129 | -0.161 | 0.0109 | league change |
| on | two-minute drill | RB1 | +0.00285 | -0.0752 | +0.0799 | 0.02 | league change |
| on | two-minute drill | WR5 | -0.0175 | +0.13 | -0.152 | 0.0131 | league change |
| on | two-minute drill | TE1 | +0.0197 | -0.106 | +0.124 | 0.0145 | league change |
| on | blowout | WR5 | +0.00377 | +0.136 | -0.137 | 0.0246 | league change |
| carries | all | RB1 | -0.00944 | -0.0768 | +0.0679 | 0.0083 | league change |
| carries | early downs | RB1 | -0.0102 | -0.0959 | +0.0874 | 0.00932 | league change |
| carries | early downs | RB3 | -0.00895 | +0.0607 | -0.073 | 0.00618 | league change |
| carries | 3rd/4th down | RB1 | -0.0509 | -0.0686 | +0.00302 | 0.0268 | likely overfit **FLAG** |
| carries | red zone | RB1 | -0.0297 | -0.0733 | +0.0447 | 0.0151 | league change |
| carries | two-minute drill | RB1 | -0.0516 | -0.115 | +0.0636 | 0.0248 | likely overfit **FLAG** |
| carries | two-minute drill | RB3 | +0.0249 | +0.0854 | -0.0809 | 0.0112 | league change |
| targets | 3rd/4th down | WR1 | +0.00035 | -0.0656 | +0.0664 | 0.00741 | league change |
| targets | goal line / short yardage | WR1 | -0.00336 | -0.0728 | +0.069 | 0.0289 | league change |
## Cell inventory (live config, fitted on 2023–25)

| Family | Fitted cells | Cells with < 300 own real rows | Relying on a broader cell |
|---|---:|---:|---:|
| Logistic models (12 models: run/pass call, 4th down, personnel, coverage, pressure, dropback, throw, run type, FG) | 1,633 coefficients (420 on/off columns) | 23 on/off columns with 1–299 rows; 11 with 0 rows | 0 (regularization shrinks thin columns toward 0) |
| Quantile tables (yards, clock runoff, returns, durations) | 901 cells | 755 | 626 use their parent cell's distribution |
| Smoothed rates (timeouts, OOB, kneel/spike, go-for-two, punts, onside, return TDs) | 501 cells | 345 (42 empty) | 103 where the broader rate carries ≥ 25% of the weight, plus the 42 empty ones |
| Target and carrier weights by situation | 294 weights | — | 14 weights in situations that fall back to the all-situation weights |
| On-field slot weights by situation | 54 situation cells (228 weights) | — | 15 cells use the all-situation weights |
| QB exit hazards (rest, benching, injury) | 20 cells | all 20 (median 2 exits per cell, max 32) | 0 |
| End-of-half kick / spike / play choice | 24 cells (824 real situations) | all 24 | smoothed toward the all-timeout pattern |
| Shot results and other scalars | ~12 | all | — |

- **Settings (hand-set, not fitted):** one minimum-sample and one smoothing strength per table, and one regularization strength per logistic model. That is about 60 knobs. None is tuned per cell.
- **Size:** counting every stored quantile value, the config holds about 101,000 numbers. Almost all are the 109-point quantile grids, so the cell count above is the meaningful measure.

### The 10 thinnest cells that matter most for points or props

| # | Cell | Real sample (2023–25) | Affects |
|---:|---|---:|---|
| 1 | QB rest exits (12 cells: margin × time) | 0–8 exits per cell; 20 total | Backup-QB snaps, starter yardage in blowouts |
| 2 | QB benching hazard (4 cells) | 1, 5, 14, 21 exits | Starter props in bad games |
| 3 | Run/pass call when leading late on 1st down: "Q4 last 2 min, up 17+" / "up 9–16" columns | 12 and 32 plays | Late rushing attempts, clock |
| 4 | Go-for-two after a TD, Q4, trailing 15–16 | 9–21 tries per cell | Points, final margins |
| 5 | Throw result on 4th-and-1 passes | 197 throws | Drive conversion, points |
| 6 | End-of-half clock use after a play (12 cells) | 30–288 plays per cell | Last-snap scoring chances |
| 7 | Desperation-shot air yards (6 cells) | 122–206 throws | End-of-half points |
| 8 | Shot completion by field position (4 cells) | 43–266 throws | End-of-half points |
| 9 | QB-sneak yards, ball at own 21–50, 1–2 to go | ~290 runs | Short-yardage conversion |
| 10 | Two-minute and blowout on-field weights (RB1, TE2, WR2/WR3) | a few hundred snaps per team-situation | Snap counts, receiving props |

## Do the thin cells hold up on 2025? (cell-level held-out test)

Each thin cell was fitted on 2023–24 and scored on 2025 rows that fall in those same cells. It was compared with simpler versions fitted on the same 2023–24 data.

Scores:
- run/pass and other choices: log-loss
- yardage and clock tables: quantile loss
- slot weights: likelihood
- on-field shares: squared error

**Positive "2025 gain" means the simpler version predicts 2025 better.** That is the overfitting signal.

| Family | Simpler version tested | 2025 gain from simplifying | Result |
|---|---|---:|---|
| Run/pass call: 19 thin columns | Drop them | −0.1% | Keep |
| Run/pass call: late-game urgency columns | Drop all 56 | −2.6% | Keep: they hold up well out of sample |
| Pass type / man coverage / run type: thin columns | Drop them | −12% / −6% / −66% | Keep |
| Blitz, single-high, pressure, dropback, throw: thin columns | Drop them | −0.5% to +0.5% | Makes no difference |
| Air yards (90 thin cells) | 4× the minimum sample / one pooled table | −0.37 / −0.54 yd loss | Keep |
| YAC, run yards, OOB clock runoff, shot air yards | More borrowing / pooled | worse in every case | Keep |
| Clock runoff (79 thin cells) | More borrowing / pooled | worse | Keep |
| End-of-half clock use (12 cells) | Drop the timeout split / pooled | worse (0.066 → 0.087 / 0.095) | Keep |
| Go-for-two (81 thin cells) | 4× smoothing / overall rate | −0.04 / −0.12 per try | Keep |
| Onside, spike, in-drive timeouts, fresh-possession timeouts | 4× smoothing / overall rate | worse or ±0.1% | Keep |
| QB exits: rest, benching, injury | One pooled hazard | worse in all three | Keep |
| End-of-half kick / spike / play choice; shot completion by range | Pooled | worse | Keep |
| **Kneel (3 thin cells)** | 4× smoothing | **+3.4%** (but −3.6% in-sample) | Mild overfit |
| **Out of bounds (11 thin cells)** | Use the broader rate | **+1.3%** (−2.4% in-sample) | Mild overfit |
| **Fumble-return yards (10 cells)** | Pooled | **+2.0%** (−1.3% in-sample) | Mild overfit, little impact |
| Return-TD rates (fumble 10, INT 5 cells) | 4× smoothing | +0.5% | Noise-level |
| **On-field: blowout WR2, WR3, TE1; two-minute RB1; red-zone TE2** | All-situation weights | squared error down 45–90%, but the errors are tiny (0.002–0.014) | Mild overfit, partly the 2025 depth-chart switch |
| Carrier weights in blowouts | All-situation weights | +5% on those carries | Mild, tiny |
| All other situation-specific target, carrier and on-field weights | All-situation weights | worse | Keep |

Measurement note: the end-of-half clock table first looked 59% worse than pooled. That was an artifact of my scoring. The table stores "the half ran out" as a 9, and I was scoring that as real clock use. With ran-out capped at the end of the half, the detailed table is the best version both in-sample and on 2025.

## Proposed fixes (none applied)

None of the flagged checks is caused by overfitting, so none of these fixes would close them. The only items with an overfitting signature are the mild ones above. All proposals simplify the model; none adds a setting.

| # | Fix | Expected in-sample effect | Expected held-out (2025) effect |
|---:|---|---|---|
| 1 | **Kneel table:** raise the smoothing strength from 10 to 40 (borrow more from the overall kneel rate). | Its 3 thin cells fit their own data 3.6% worse. Kneel count and end-of-half checks move by under 1%. | 3.4% better on those cells. Aggregate checks move by under 1%. Spikes and kneels already miss in-sample for structural reasons, and this won't fix that. |
| 2 | **Out-of-bounds rate:** cells with < 300 plays (scrambles, 21+ yard gains in hurry-up) use the broader rate for that play type and gain. | 2.4% worse on those cells. They are under 1% of plays, so the clock checks move by a few tenths of a second at most. | 1.3% better on those cells. Same small effect on the clock checks. |
| 3 | **On-field weights:** blowout (WR2, WR3, TE1), two-minute (RB1) and red-zone (TE2) use the all-situation weights. That drops 5 situation cells. | Those slot shares move toward the all-situation shares, by about 1–5 points. Some of these usage checks pass in-sample today and would move toward the tolerance edge. | Better on 2025 for those cells. But part of the 2025 gain is the depth-chart source switch, so I'd wait until 2025+ data is used on both sides before deciding. |
| — | Fumble-return yards pooled; carrier weights in blowouts pooled | Negligible either way | Negligible either way |

**Not recommended**, because the held-out test says these would make things worse:
- dropping thin logistic columns or the urgency columns
- more borrowing in the yardage or clock tables
- pooling the QB exit hazards
- heavier smoothing on go-for-two, onside or timeouts

**The flagged checks themselves** (drives and pace, snaps in the last 2 minutes, FG attempts, pressure, screens, RB1 carries, goal-line WR3) are existing calibration and data-source issues. They belong with the open misses already in `docs/backlog.md` and `docs/stage_plan.md`. Simplifying cells won't fix them.

## Files

All new files are in `diagnostics/overfit/`. They are uncommitted.

| File | Contents |
|---|---|
| `fit_heldout.py`, `pbp_engine_2023_24.toml` | The held-out fit |
| `compare.py`, `results.parquet` | Real and simulated metrics, with bootstraps |
| `analyze.py`, `checks_full.csv` | Verdicts for all 458 checks |
| `cells.py`, `cap_*.pkl` | Recorded fits of every cell (2023–25, 2023–24, 2025) |
| `evaluate.py`, `custom_eval.py`, `cells_eval.parquet`, `custom_eval.parquet` | Cell-level held-out tests |
| `inventory.py` | Cell inventory |
