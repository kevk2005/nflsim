# v1 grader: game lines mix snapshots (plan only, report only; user 2026-12-09)

Nothing here is changed on the server. The v1 grader (`forward_grade.grade_games`, frozen v1 checkout `92135e8`)
is a live file.

## What matters
- **Cause: how rows are selected for grading, not when the odds job pulls.**
  - The odds job pulls on time: every week-13 game has exactly one close and one final snapshot from its own pull,
    before kickoff.
  - But each game-line call goes to `/v4/sports/.../odds`, which returns **every listed game**. That includes games
    already in progress, and next week's games.
  - Every returned game is stored under the label of the call that fetched it (`early`, `close` or `final`).
  - `grade_games` then takes the median spread / total / win probability over **all** rows with that label for the
    game.
- **Size of the effect is small but real.**
  - Week 13 close lines: the spread changes in 2 of 13 games (up to 1 point) and the total in 3 (up to 0.5).
  - Week 13 final lines: 3 games / 4 games.
  - Week 14 so far: the "close" and "final" rows for its 15 games all come from **week 13's** pulls (days early);
    none from its own pulls yet.
- **Which outputs are affected:** only v1's game-level columns (`close_spread_home`, `close_total`, `close_mkt_wp`,
  `brier_mkt`, and the early columns).
  - Props are not affected: prop pulls are made per game, and 0 prop rows were pulled after kickoff.
  - The v2.x graders call only `grade_props`, so they aren't affected either. (My Dec 9 status said they share this
    function; that was wrong.)
- **Step A (forward scoreboard) needs no redo.** It reads only `market_props`. Re-run on the same data, its tables
  are identical. It now drops any prop row pulled at or after kickoff before grading, and reports the count (0 for
  weeks 13-14), so the post-Monday CLV run can't use in-game rows.

## Snapshot origins (game x label x pull time; from the copied `market_lines.parquet`, Dec 8)
| week | label | game's own pull | other game, within 3 h before kickoff | other game, more than 3 h early | in-game (pulled after kickoff) |
|---|---|---:|---:|---:|---:|
| 13 | close | 13 | 0 | 9 | 11 |
| 13 | final | 13 | 9 | 17 | 15 |
| 14 | close | 0 | 0 | 44 | 0 |
| 14 | final | 0 | 0 | 58 | 0 |

Rows: week 13 has 468 close and 536 final rows pulled after kickoff. Week 14's early label also mixes the Dec 4
pull (week 13's early, which returned week-14 games too) with its own Dec 8 pull; the spread differs in 1 of 15 games.

Week-13 games whose graded lines change (median of all rows vs the game's own last pre-kickoff snapshot):

| game | label | spread old -> fixed | total old -> fixed |
|---|---|---|---|
| CAR_MIN | close and final | -7.0 -> -6.5 | 44.5 = |
| DAL_SEA | close and final | -7.0 -> -6.0 | 51.5 -> 51.0 |
| HOU_PIT | close | 2.0 = | 36.5 -> 36.0 |
| JAX_CHI | close | -3.0 = | 42.75 -> 42.5 |
| PHI_ARI | final | 4.0 = | 38.0 -> 38.5 |
| SF_NYG | final | 7.0 = | 48.0 -> 47.5 |
| WAS_TEN | final | 3.5 -> 4.0 | 42.0 -> 41.5 |

## The fix (proposed, not built)
For each game and label, use only the line snapshot taken in **that game's own prop pull of the same label**: line
`pulled_at` within 5 min of the game's prop `pulled_at`. Prop pulls are made per game for early, close and final, so
there is always a match when the pull happened.
- **Fallback** if a game has no prop pull of that label (a failed prop call): the latest snapshot of that label taken
  before kickoff and within the label's window (close: 3 h before kickoff; final: 30 min; early: the week's Tuesday
  pull). The output gets a `lines_source` column saying which rule was used.
- Never use a row with `pulled_at >= commence_time`.
- Odds job: unchanged. The extra games in each `/odds` response are free (the cost is markets x regions), and keeping
  them costs nothing. Optionally the job could tag rows with the game the call was made for. Not needed for the fix.

## How to deploy it (needs Kevin's GO)
`forward_grade.py` is in the frozen v1 checkout (`~/nflsim` at `92135e8`), but not in v1's model freeze fingerprint
(to be checked on the tag before building). Options:
1. **Grade-only patch** (recommended): a new v1 tag = `92135e8` + this grader change + a test on the week-13 rows.
   Switch `~/nflsim` with a git-archive checkout, rollback script and crontab untouched. The model files are
   unchanged, so the forward record stays continuous.
2. **Leave v1 as is and regrade offline:** the scoreboard recomputes v1's game-line grades with the fixed selection;
   v1's own weekly file keeps the old numbers, with a note.

Either way: regrade week 13 (and 14 once graded) and report old vs new.

## Effort (estimate)
About 1 h to build and test option 1 on the PC, plus a server switch outside the blocked windows (about 15 min).

## Built (user GO 2026-12-09: PC only, report only, no server switch)
- Branch `v1-grader-lines`, tag **`pbp-forward-v1-grade1` = `3cb4d57`** = `92135e8` + the grader change + a test. Local
  only: not pushed, not deployed. Engine and config unchanged; `forward.frozen_ok()` passes (tag pbp-forward-v1).
- New: `forward_grade.own_lines`. Each game uses the snapshot from its own prop pull of the same label (within 5 min);
  otherwise the label's latest pre-kickoff snapshot inside the window (close 3 h, early any); never a post-kickoff row.
  Output gains `early_lines_source` / `close_lines_source`.
- **Week 13 regrade** (copied odds, Dec 8): all 13 games use their own pull, for both early and close.
  - Close lines change in the games listed above (CAR_MIN, DAL_SEA spread; HOU_PIT, JAX_CHI, DAL_SEA total).
  - **Second effect found:** the old moneyline step keeps a book only if it has exactly 2 rows. With several
    snapshots per label, 6 of 13 games (BUF_NE, CAR_MIN, HOU_PIT, MIA_DEN, PHI_ARI, DAL_SEA) had **no** market win
    probability, so v1's market Brier covered only 7 games.
  - After the fix, 13 games: market Brier 0.228 vs the sim's 0.226. On the old 7 games: sim 0.207, market 0.2067
    old / 0.2065 new.
  - Mean |close spread - margin| 9.39 -> 9.50; |close total - total| 11.02 -> 10.92.
- Deploying it is a separate GO: a git-archive switch of `~/nflsim` to the tag, outside the blocked windows, with a
  rollback script. The forward_weekly cron line stays the same.
