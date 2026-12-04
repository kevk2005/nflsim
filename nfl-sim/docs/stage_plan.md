# Play-by-play engine: stage plan additions

Additions agreed on 2026-12-03 at the end of Stage 1. They add to the "Build stages" section of
`docs/engine_design.md`; they don't replace it.

## Stage 2 checklist (team strength)

Besides the design doc's market and backtest checks:

1. **Spread of outcomes.** With team strength added, check how wide results are, not just averages:
   - team pass attempts SD: 6.5 sim vs 7.8 real in Stage 1
   - SD of margin and of total
   - blowout rate (final margin 21+)
   - one-score game rate (8 or less)
2. **QB exits once blowouts are realistic:**
   - exit rate per team-game by margin at the time of exit (close, one score, two scores, 17+)
   - exit rate by quarter
   - share of exits in close games: 21% sim vs 15% real in Stage 1, because identical teams rarely blow each other out
   - backup-QB pass share
3. **Leading-team pace in the Q4 last 2:00.** Up 1-8, real offenses snap again within 8 s 82% of the time vs 65% in the sim. The average gap is inside tolerance, but check it again once team tendencies exist.
4. **End-of-half timeouts and spikes** (backlog item 3). Sim teams keep timeouts too long; fix this with team clock tendencies.
5. **Market and old engine.** Win probability, margin and total vs the no-vig market (moneyline, spread, total) on recent slates, and vs the old engine on the same games.

6. **Current-rule targets for kickoff-dependent checks** (agreed 2026-12-03). Check points per team, drives per
   team, drive start and the kickoff stats against 2025+ seasons only (current kickoff rules), with tolerances
   widened for the smaller sample. The other checks stay on the last 3 seasons. Reason: the Stage 1 "offense lean"
   (+0.8 points per game vs 2023-25) was the kickoff-rule era mix; vs 2025 alone points match (23.0 vs 23.0).
7. **Volume vs 2025+.** Also check plays, dropbacks and rush attempts per team against 2025+, since volume drives
   props. In Stage 1 the sim has more drives than 2025 (10.87 vs 10.48 per team) and fewer points per drive, which
   offset each other.
8. **Weight recent seasons more for stats that drift year to year** (pace / time between snaps, plays per game):
   real 2025 is about 0.5 s per snap slower than 2023. Fit these with recency weights instead of an equal 3-season mix.

## Stage 3 additions (player ratings)

**Top priority (user decision 2026-12-04): QB-change games.** On the Stage 2 holdout (2025 + 2026 to date) they
are the largest gap to the market: Brier 0.2334 vs 0.2090 in the 176 games where a starting QB differs from the
team's recent starter, against 0.2222 vs 0.2118 with the regular starters. The team ratings carry the old QB's
passing; the new starter's own rating (and the drop-off to a backup) has to come in through player ratings.
Item 0 (snap-based depth slots) stays the data prerequisite.

**Market anchor in QB-change games (user note 2026-12-04).** The Stage 2 anchor moves a team's pass and run
offense EPA by the same amount. That's fine for team totals, but in QB-change games it's probably wrong for
props: the market's move is mostly about the passer, so the anchor should mostly shift the pass side, which
changes the pass/run mix, passing yards and rushing volume. In Stage 3, the new starter's QB rating sets the
pass/run split of the anchor shift. For example, the shift goes on the pass offense in proportion to the
QB-rating gap vs the team's recent starters, with the rest spread equally. Check it on prop calibration
(QB passing yards, RB carries) in QB-change games against regular games.

**Stage 3 item 1 plan (approved by the user 2026-12-04, with their changes).** Branch `stage3-qb`; nothing
touches pbp-forward-v1 or the VPS jobs.
- QB rating: opponent-adjusted EPA per dropback (passes, sacks, scrambles) minus the league mean, same unit
  as the team's `off_pass`; recency in the QB's own dropbacks, season carry, garbage-time weight; follows the
  QB across teams; walk-forward. Shrunk toward a prior by draft round (1, 2-3, 4-7, undrafted) and years in
  the league; missing draft data gets the overall backup prior.
- In a QB-change game the team's pass offense moves by lambda x (starter rating - regular starter rating).
- Anchor split: pass gets 2w x d, run 2(1-w) x d, w = 0.5 + 0.5 min(1, |gap| / g0) when the market's shift
  has the gap's sign, else 0.5. Regular games: w = 0.5, byte-identical to Stage 2 (tested).
- **Validation: fit 2019-22, check 2023-24** (no overlap). Every result is reported in-sample (2019-22) and
  out-of-sample (2023-24). Stage 2's team-rating settings were tuned on 2019-24, so they are in-sample on
  2023-24 for both the Stage 2 and the Stage 3 runs; the comparison between them is still like for like.
- Every fitted setting is listed with its fit date; where a simpler version is within one SE of the full
  one, the simpler one is used. Simpler versions tried: one prior for all backups (no draft groups),
  lambda = 1, the team ratings' garbage weight, a binary split (all of d to pass in QB-change games).
- Checks (QB-change games, with regular-starter games as a control for every prop check): win-probability
  Brier with the anchor off (Stage 2 / Stage 3 / market) and the error on the game's pass EPA; the anchor
  shift's pass/run split (sim pass rate, team passing yards, RB carries vs actual); the starting QB's
  attempts, completions, yards, TDs and interceptions (bias, 10-90 coverage, CRPS). Props vs actual stats
  only: there are no historical market prop lines.
- **Live starter (design only; pbp-forward-v1 stays as it is).** The backtest takes the starter from the
  play-by-play; the live Tuesday run can't. Tuesday: the starter is QB1 on the latest snap-based depth chart
  unless the player is on IR / reserve, ruled out, or was Out last week with no practice news; then the next
  QB. Tuesday comes before the first injury report (Wednesday), so a QB who is Questionable later in the week
  is handled by the rerun rule. Starter change after Tuesday: when Friday's final injury report or Sunday's
  inactives (or a team announcement) name a different starter, the game is rerun with the same frozen
  engine and saved as a separate, timestamped update file (`weekNN_games_update.csv`, the game rows only;
  the Tuesday files are never overwritten). Both are graded and reported apart: the Tuesday file stays the
  primary forward-test record. A QB listed Questionable on Friday: mix the sims by his probability of
  playing (the old engine's availability fit), starter vs backup, in the update file.

0. **First task, before any usage ratings: rebuild depth-chart slots from snap counts for every season.**
   2023-24 slots currently come from published pregame depth charts, while 2025+ come from the snap-based
   chart. Use snap-based slots for all seasons, then refit usage, on-field and carrier weights. The overfitting
   check's held fix 3 (blowout, two-minute and red-zone on-field cells) gets redone here. See `docs/backlog.md`,
   "Data quality".
   Snap counts (`data/raw/snap_counts`) are keyed by PFR player ids: map them to gsis ids with the nflverse
   player table and report every player that doesn't match.
1. **Non-QB in-game injuries**, built on the fix-3 exit structure in `pbp_engine/exits.py`:
   - exposure snaps
   - involvement types per position: RB carries and catches, WR/TE catches and hits after the catch
   - cause rules
   - separate hazards for rest, injury and benching

   Like QBs, injuries should be rare in close games and only rest should rise in blowouts; don't raise close-game rates to hit a target.
2. **Team-specific depth usage from real player data**, replacing league-average slot weights:
   - each team's RB committee split
   - WR3 vs TE2 usage
   - gadget QB2 packages (real QB2s get 3.5% of goal-line carries)
   - games where the depth chart's QB2 starts
   - fullback use

## Required before Stage 4

- **FTN charting audit.** Check every FTN field the fitter uses (screen, play action, RPO, throwaway, QB sneak,
  blitzers, pass rushers) for season-to-season definition breaks, e.g. the 18% drop in screen share in 2025.
  Restrict or recalibrate any field whose definition moved. See `docs/backlog.md`, "Data quality".
