# QB1 passing yards: v1 -> v2 -> v2.1 ladder (report only)

One change added per step (cumulative). Remeasure holdout runs, screen mode (200 sims per game), **unanchored** (no anchor shift, as the weeks 7-11 game report), same walk-forward ratings and corrected player set as the backtests. 2025: holdout config fit on 2022-24; 2026: holdout config fit on 2023-25 (data before 2026-09-01). Bias = sim mean - actual per QB1 team-game.

## 2025 (fit 2022-24)

Real per QB1 game: attempts 31.19, completions 20.03, yards 220.0, yards per completion 10.99.

| step | change added | QB1 games | attempts bias | completions bias | completion % bias | yards per completion bias | passing yards bias | change in yards bias |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lad0 | v1 (forward v1: v1 engine, Stage 2 QB handling) | 567 | +0.40 | +0.75 | +0.0155 | +0.003 | +8.26 |  |
| v1 | + Stage 3 QB term (off_pass shift for QB changes) | 567 | +0.24 | +0.57 | +0.0132 | -0.035 | +5.53 | -2.73 |
| plain0 | + Stage 3 touch shares (walk-forward carry / target shares, snap slots), uncalibrated | 567 | +0.24 | +0.65 | +0.0159 | -0.186 | +3.34 | -2.20 |
| lad3_noyac | + share calibration, goal-line usage (split: YAC shift still off) | 567 | +0.23 | +0.63 | +0.0156 | -0.157 | +3.73 | +0.40 |
| lad3 | + slot YAC shift (= lad3: calibration + YAC shift + goal line) | 567 | +0.20 | +0.63 | +0.0161 | +0.158 | +10.18 | +6.45 |
| lad4 | + per-QB scramble model | 567 | +0.53 | +0.82 | +0.0153 | +0.166 | +12.52 | +2.34 |
| plain | + run-yards matchup shrink (= v2 model) | 567 | +0.58 | +0.87 | +0.0155 | +0.173 | +13.12 | +0.61 |
| plain_av | + availability (surprise inactives, exits, redistribution; full-availability calibration) | 567 | +0.57 | +0.86 | +0.0158 | +0.169 | +13.03 | -0.09 |
| plain_av_dir | + per-game share variation | 567 | +0.54 | +0.85 | +0.0157 | +0.161 | +12.65 | -0.38 |
| plain_av_dir_pm | + pass / run mix shift (= v2.1) | 567 | +0.56 | +0.86 | +0.0158 | +0.164 | +12.87 | +0.21 |

## 2026 weeks 7-11

Real per QB1 game: attempts 31.01, completions 19.85, yards 226.4, yards per completion 11.41.

| step | change added | QB1 games | attempts bias | completions bias | completion % bias | yards per completion bias | passing yards bias | change in yards bias |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| lad0 | v1 (forward v1: v1 engine, Stage 2 QB handling) | 140 | +0.90 | +1.11 | +0.0168 | -0.438 | +3.51 |  |
| v1 | + Stage 3 QB term (off_pass shift for QB changes) | 140 | +0.78 | +0.96 | +0.0146 | -0.454 | +1.54 | -1.98 |
| plain0 | + Stage 3 touch shares (walk-forward carry / target shares, snap slots), uncalibrated | 140 | +0.67 | +1.04 | +0.0193 | -0.658 | -1.88 | -3.42 |
| lad3_noyac | + share calibration, goal-line usage (split: YAC shift still off) | 140 | +0.75 | +1.09 | +0.0191 | -0.624 | -0.64 | +1.24 |
| lad3 | + slot YAC shift (= lad3: calibration + YAC shift + goal line) | 140 | +0.80 | +1.09 | +0.0183 | -0.308 | +5.99 | +6.63 |
| lad4 | + per-QB scramble model | 140 | +1.15 | +1.33 | +0.0183 | -0.323 | +8.28 | +2.30 |
| plain | + run-yards matchup shrink (= v2 model) | 140 | +1.05 | +1.25 | +0.0181 | -0.329 | +7.36 | -0.92 |
| plain_av | + availability (surprise inactives, exits, redistribution; full-availability calibration) | 140 | +1.06 | +1.26 | +0.0182 | -0.334 | +7.34 | -0.02 |
| plain_av_dir | + per-game share variation | 140 | +1.15 | +1.33 | +0.0185 | -0.317 | +8.45 | +1.10 |
| plain_av_dir_pm | + pass / run mix shift (= v2.1) | 140 | +1.10 | +1.33 | +0.0193 | -0.334 | +8.09 | -0.36 |

Runtime: ladder 15.4 min (2026 5.5, 2025 9.9; estimate 18), validation 1.2 min, YAC split 2.2 min

## Findings (report only; nothing fixed)

**1. The main cause is the slot YAC shift.**
- It adds +6.5 yds per QB1 game in 2025 and +6.6 in 2026 weeks 7-11.
- The split: `lad3_noyac` (share calibration and goal-line usage only) changes yards by just +0.4 / +1.2. Turning on
  the YAC shift adds the rest.
- The yards come through **yards per completion**: +0.31 / +0.32 at that step, while attempts and completions are
  unchanged.
- The shift adds 0.0-0.73 yards to the YAC of every completion, by target slot (`[ypt_calibration]`, fit on 2019-22,
  "completion rates unchanged").
- The live v2 / v2.1 configs use `[ypt_calibration_live]` (fit on 2019-24): [0.76, 0.75, 0.35, 0.50, 0, 0.24]. Those
  values are larger, so the live effect is probably larger than measured here.

**2. Second cause: the per-QB scramble model.**
- It adds +2.3 yds in both seasons, through attempts: +0.33 / +0.35.
- It lowers QB1 rush attempts, scrambles included (2025 4.58 to 4.25, real 3.81; 2026 4.53 to 4.18, real 3.28).
- Fewer scrambles mean more dropbacks end in a throw. This step is a correct fix that has a side effect on passing
  volume; QB rushes are still over.

**3. Other steps.**
- The Stage 3 QB term and the touch shares each lower passing yards: -2.7 / -2.0 and -2.2 / -3.4.
- The run-yards shrink, availability, per-game share variation and pass / run mix each move it by about 1 yard or
  less.
- v2.2's further +1.1 on the blind scoreboard (8.1 to 9.2) is outside this ladder: its shared factor and catch-up
  completions.

**Why v1 looked good in 2026: offsetting errors.**
- Every version over-predicts completions: +0.6 to +1.3 per game, completion rate +1.3 to +1.9 points. This is the
  same excess the v2.3 catch-rate work found.
- In v1 that was hidden in 2026 by yards per completion that were too low (-0.44). The 2026 bias is roughly
  1.11 x 11.41 - 21.0 x 0.44 = +3.5.
- The YAC shift fixes yards per completion (2026: -0.62 to -0.31), which exposes the completion excess as passing
  yards.
- In 2025, v1's yards per completion were already right (+0.003), so v1 was already +8.3 there. The YAC shift then
  overshoots (+0.16 yards per completion) and v2.1 reaches +12.9.
- The QB1 passing-yards gap between v1 and v2.1 is therefore mainly the YAC shift. The underlying error is too many
  completions, which every version has.
