# Stage 3: TD fix (2026-12-05)

Approved: per-QB goal-line carry share, TE/RB red-zone target multipliers; judged by the anytime-TD calibration
tables; a post-hoc layer only if the model fix does not get there.

## Model fix (stage3/goal_line.py, [goal_line_usage], fit 2019-22)

- Designed runs at the opponent's 10 or closer, starter in: QB1 gets the starter's walk-forward share of team
  inside-10 designed carries, shrunk toward the league starter rate (K = 20 carries, no recency decay, last season
  x 0.5; chosen one-SE by binomial log-likelihood, leave one season out). Gain over the league rate per starter
  game: +0.065 (2019-22), +0.090 (SE 0.015) on 2023-24. League rate 0.079 (2019), 0.096 (2023).
- Other carry slots there: multipliers RB1 1.000, RB2 0.917, rest 0.931, scaled to 1 - q.
- Targets at the 20 or closer, multipliers (relative to WR1): WR2 0.975, WR3+ 0.956, TE1 1.249, TE2+ 1.357,
  RB 1.058. RBs come out slightly up, not down as proposed: the data says so.

Screen re-measure, plain without -> with the goal-line fix (4 min 41 s). Brier per team-game:

| slot | 2019-22 | 2023-24 |
|---|---|---|
| RB1 | 0.2272 -> 0.2271 | 0.2379 -> 0.2382 |
| RB2 | 0.1459 -> 0.1451 | 0.1305 -> 0.1294 |
| WR1 | 0.2057 -> 0.2050 | 0.2061 -> 0.2064 |
| TE1 | 0.1550 -> 0.1533 | 0.1583 -> 0.1558 |

TE1 receiving TD VR 1.39 -> 1.21 (control 2019-22). Team points move by at most 0.08; pass yards by under 0.2.
RB1 still over-predicted on 2019-22 (bins 0.2-0.3: 0.26 vs 0.16; 0.6+: 0.63 vs 0.51), RB2 over at 0.2-0.4.

Why: the engine scores about 9% too many rushing TDs per team-game (150 control games 2019-22: 1.00 vs 0.92) and
22% too many field goals (1.74 vs 1.42), with passing TDs slightly low (1.61 vs 1.66): frozen v1 red-zone play
(backlog), not usage.

## Post-hoc layer (stage3/td_calib.py, [td_calibration]): RB2 only

P' = logistic(a + b logit(P)), fit 2019-22, checked 2023-24:
- RB2: a -0.347, b 0.935. Mean P 2023-24 0.203 -> 0.165 (actual 0.164); Brier 0.1294 -> 0.1284 (diff -0.0010,
  SE 0.0014). Adopted.
- RB1: a -0.178, b 1.073 fits 2019-22 (mean 0.424 -> 0.379 = actual) but worsens 2023-24 (Brier +0.0031,
  SE 0.0018): RB1s scored more in 2023-24 (0.42 vs 0.38) and the uncalibrated sim (0.415) was right. Not adopted.
