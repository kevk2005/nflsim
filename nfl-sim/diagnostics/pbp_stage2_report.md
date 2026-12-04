# Play-by-play engine, Stage 2 report (team strength)

Branch `pbp-engine-stage2`. Full check output: `diagnostics/pbp_stage2.md` (+ `.json`). Trace of a real
matchup: `diagnostics/pbp_stage2_trace.txt`. Step 4-5 working notes: `diagnostics/pbp_stage2_notes.md`.
Rerun: `python -m nflsim.pbp_engine.stage2` (about 15 minutes).

## Summary

- **The engine is still realistic once team strength is added.** Every real 2023-25 game was simulated 25
  times with both teams' pregame ratings. All Stage 1 checks still pass except spikes (a known Stage 1 gap,
  backlog item 3). 2025+ volume, points, drives, drive start and kickoff checks all pass.
- **The spread of outcomes is close.** Margin SD, total SD, blowouts and OT all pass. Two checks miss:
  - **One-score games:** 48.5% vs 54.4% real. The shortfall is almost all at a margin of exactly 3 (10.6% vs
    14.2%), with extra 10-11 point finishes instead. That looks like end-game scoring decisions (Stage 1
    behaviour), not team strength.
  - **SD of team pass attempts:** 6.7 vs 7.8 real.
- **On predictions the new engine is behind the old engine and the market.** 2025 + 2026-to-date holdout,
  464 games, nflverse closing lines on all of them:

  | | Brier | Log loss | Margin MAE | Corr. with real margin |
  |---|---:|---:|---:|---:|
  | New engine | 0.2258 | 0.643 | 10.11 | 0.393 |
  | Old engine | 0.2163 | 0.621 | 9.85 | 0.447 |
  | Market | 0.2107 | 0.608 | 9.53 | 0.500 |

  There are two reasons, and I measured both:
  1. **Team ratings alone don't carry enough information.** The best linear combination of the ratings,
     fitted in-sample on the holdout games, only reaches 0.403 correlation with real margins. The engine
     gets 0.393, so it passes on almost all of what the ratings know. Most of the gap is in **QB-change
     games**: 0.33 new vs 0.43 old vs 0.51 market. With the regular starters it's 0.44 vs 0.47 vs 0.50.
     The old engine has QB-level information; Stage 2 by design doesn't (QB ratings are Stage 3).
  2. **Predicted margins are too compressed.** The real margin moves 1.35 points per predicted point, vs
     1.09 for the old engine. The engine passes on about 80-95% of the pass-matchup effect but only about
     half of the run-matchup effect on points. The home edge is also about half the real one (below).
- **Decisions for you** are at the end: whether to fix the scale in Stage 2 or move on to Stage 3, and the
  spike/timeout gap.

## What was built (one commit per step)

| Step | Commit | What |
|---|---|---|
| 1 | 3d0fd13 | Walk-forward team ratings: pass/run x offense/defense, in EPA per play, opponent-adjusted, built with the shared rating code (`ratings/engine.py`). |
| 2 | 7466499 | Rating terms in the engine (pressure, sack/scramble/throwaway, incompletion/INT, air yards, YAC, run yards). Zero ratings give Stage 1 byte for byte (tested). |
| 3 | 89605d5 | Team tendencies: pass rate over expected, 4th-down aggressiveness and pace, reset on head-coach changes (mid-season too). |
| 4 | 7fe62b7 | Team timeout habits: they don't persist (skill 0.1-1.6%), so nothing was added. |
| 5 | fa729f0 | Recency-weighted time-between-snaps tables (r = 0.4). |
| 6 | this commit | Checks, backtest, real-matchup trace, holdout configs, and the cross-term fix below. |

**Where team strength comes from.** Each team-game's EPA per dropback and per designed run is compared with
the league mean over the trailing 380 days, then adjusted for the opponent using the opponent's *pregame*
rating (3 passes). It's then smoothed with a recency halflife, a carry-over between seasons and shrinkage.
All settings were tuned on 2019-2024 only:

| | K offense / defense | Halflife (games) | Season carry | Skill (2019-24) |
|---|---|---:|---:|---:|
| Pass | 150 / 450 | 14 | 0.45 | 8.8% |
| Run | 200 / 450 | 14 | 0.30 | 4.4% |

The old engine's ratings were not reused (your change 5). They are all-play EPA, with no pass/run split on
defense, no opponent adjustment for the run, and backup-QB plays included, so the units don't match.

**Tendencies** are measured against the Stage 1 models and reset on coach changes:

| Tendency | Skill | Kept after a head-coach change |
|---|---:|---:|
| Pass rate over expected | 21% | 15% |
| 4th-down aggressiveness | 4% | 30% |
| Pace | 31% | 15% |

**How it enters the engine.** Each model keeps the Stage 1 prediction fixed and adds rating terms fitted
on top of it. Yes/no and category models get a log-odds term. Yardage tables get a quantile tilt, so the
whole distribution moves and keeps its shape.

**Fix made in step 6 (case 1).** At first each model only saw its own matchup: pass plays saw the pass
matchup, runs the run matchup. The transmission check showed real run ratings also predict passing
(sacks, INTs) and vice versa. Pass-play models now see [pass matchup, run matchup, home] and run yards see
[run, pass, home]. Effect in the quick backtest: Brier 0.2286 → 0.2240, margin correlation with the market
0.795 → 0.811.

**Walk-forward.** Every rating and tendency for a game uses only games before its date. Tests cover:
- truncating the data at 2025-11-02 leaves earlier ratings unchanged
- games after the cut use only data before it
- every rating's last game comes before its game date
- changing one game's plays doesn't move its own pregame rating
- QB flags look back only
- tendencies: truncation and coach-reset tests

All 149 tests pass.

## Your six changes

1. **Market data.** All team-level market comparisons use nflverse schedules (moneyline turned into a
   no-vig win probability, spread_line, total_line). Coverage: all 464 holdout games have all three. No
   odds were bought. Player props are left for Stage 3.
2. **Holdout.** 2025 is predicted by a config fit on 2022-24 (`config/holdout/pbp_engine_2025.toml`), and
   2026 to date by a config fit on 2023-25 (`pbp_engine_2026.toml`). Ratings and tendencies are
   walk-forward per game. **Exception: kickoff tables use 2025 games in both holdout configs**, because the
   rules didn't exist before (`--kickoff-before 2026-03-01`).
   - Side effect: the 2025 holdout predicts totals 2.7 points too high (48.7 vs 46.0 real; market 44.9).
     The likely cause is 2025 kickoff field position combined with 2022-24 drive models. I haven't verified
     that. The main config (fit on 2023-25) matches 2025+ points exactly (23.0 vs 23.0).
3. **QB changes.** A game is flagged when a team's starter (first QB with 5+ dropbacks) isn't its regular
   starter (whoever started the last 3 games, else the most starts in the last 8). 176 of 464 holdout
   games are flagged; a sustained change becomes the new regular after 3 starts.
   - Rating protection: relief dropbacks are left out of the pass-offense rating, and backup-started games
     count 0.75 (tuned) on offense and for the opposing defense.
   - Accuracy, reported separately:

     | Games | Brier new / old / market | Corr. with real margin, new / old / market |
     |---|---|---|
     | QB change | 0.233 / 0.221 / 0.209 | 0.33 / 0.43 / 0.51 |
     | Regular starters | 0.221 / 0.214 / 0.212 | 0.44 / 0.47 / 0.50 |
4. **Tendency resets.** Pass rate over expected, 4th downs and pace reset on head-coach changes, including
   mid-season, using nflverse coach data. Clock (timeout) habits were tested and don't persist, so there is
   no team term for them.
5. **Old ratings.** Not reused (see above).
6. **Home field.** Fitted per play on 2023-25, home is about zero in every model (all within about 2 SE;
   e.g. sack/scramble/throwaway +0.004/+0.022/-0.045 log-odds). Points per team-game in 2023-25:
   - real home edge 2.2 points; sim 1.2
   - holdout home margin: real +1.6, market +1.6, old engine +1.9, new engine +1.1

   So the sim's home edge is about half the real one. Real home field mostly works through things these
   play models don't see yet (penalties, kick returns, clock), so I haven't tried to force it.

## Stage 2 checklist

| Item | Result |
|---|---|
| Spread of outcomes (2023-25 / 2025+) | SD margin 14.3/14.3 and 13.9/14.2 ✓; SD total 13.6/13.0 ✓; avg winning margin ✓; OT 5.3%/4.2% ✓; ties 0.4% vs 0.1% (info) |
| Blowout rate (21+) | 17.6% vs 16.0% ✓ (2025+: 18.0% vs 15.6% ✓) |
| One-score rate (≤8) | **54.4% vs 48.5% ✗**: the gap is at margin 3 (14.2% vs 10.6%); 10-11 point finishes 5.3% real vs 8.5% sim |
| QB exit recheck | all 0.096 real vs 0.093 sim per team-game; injuries, rests, benchings and quarters all close; close-game share 15% vs 21% |
| Volume vs 2025+ | plays, dropbacks, pass/rush attempts and first downs within 2% ✓ |
| Points / drives / drive start / kickoff vs 2025+ | 23.0 vs 23.0, 10.7 vs 11.0, 30.7 vs 30.9, touchback 19.2% vs 17.9% ✓ |
| Market and old-engine comparison | see summary; full tables in `pbp_stage2.md` |
| Calibration slope | margin 1.35 (old 1.09, market 1.17); total 1.03 |
| Leading team's pace, Q4 last 2:00, up 1-8 | snaps within 8 s: 82% real vs 65% sim; unchanged from Stage 1, pace tendencies don't fix it |
| RB3 blowout recheck | 23% vs 30% carries (unchanged, backlog) |
| SD of team pass attempts | **7.8 vs 6.7 ✗**. Dropbacks respond to the run matchup at about 40% of the real rate (-16 vs -38 per EPA), so team identity (run-first vs pass-first by talent) is under-expressed |

**How much team strength the engine passes on** (team-game regressions, real vs sim on the same games):

| | Pass matchup: real / sim | Run matchup: real / sim |
|---|---|---|
| Points | 32.3 / 29.5 | 36.9 / 17.6 |
| Yards per attempt | 6.17 / 5.19 | 4.39 / 0.43 |
| Completion % | 0.27 / 0.27 | — |
| Sack rate | — | -0.10 / -0.11 |
| INT rate | — | -0.04 / -0.04 |
| Yards per carry | — | 6.1 / 4.7 |
| Dropbacks | 4.1 / 0.8 | -38 / -16 |

Rates (completion, sacks, INTs) carry over fully. Two things fall short:
- Yardage gains, because the quantile tilt is fitted on normal scores. Mean gains then move less than the
  real mean gains, since much of the real effect is in the tails (big plays).
- The run matchup's link to passing yards. That link is visible at the game level, but the play-level fit
  doesn't pick it up.

## Trace

`diagnostics/pbp_stage2_trace.txt`: a sim of 2026_11_MIA_BUF (market BUF -16.5).
- The header lists both teams' walk-forward ratings and tendencies. BUF: pass offense +0.12 EPA, pace
  -0.14 (faster). MIA: pass offense -0.03, pass rate over expected -0.35.
- Every snap prints the matchup it used, e.g. `team_run: matchup -0.031 EPA/play (off -0.033, def +0.002), home -1`.
- To replay it: `python -m nflsim.pbp_engine.trace --game-id 2026_11_MIA_BUF --as-of 2026-11-22 --seed 3`.
- The opening kick is returned to the 1. I checked: real 2025+ kickoffs start inside the opponent's 10
  0.09% of the time (one also at the 1), and the sim does 0.07%.

## Other changes in step 6

- `stage2.py`: checks and backtest. Real matchups are simulated in batches with per-sim ratings.
- `engine.py`: ratings can be given per sim, shape (n, 2, 8) (tested).
- `fit.py`: `--kickoff-before` option. Kickoff and onside data are loaded one season at a time with only
  the needed columns (memory).
- `validate.py`: real targets for any set of seasons.
- `data.py`: the FTN loader reads only the columns it uses. The 2026 file has a timestamp column with a
  different time-zone label, which broke loading the 2025+2026 data together (case-1 fix).
- `trace.py`: `--game-id` option to trace a real matchup.

## Decisions for you

1. **Fix the compression in Stage 2, or move to Stage 3?**
   - Option A, a fix within Stage 2: fit the yardage tilts so they match how real *mean* gains respond to
     the ratings (not normal scores), and add the missing run-matchup → pass-yards link. I'd expect this
     to bring the margin slope from 1.35 toward about 1.1 and the home edge closer. It can't close most of
     the gap to the old engine, which is QB information.
   - Option B: accept Stage 2 as is and start Stage 3 (players and QB ratings), where most of the gap is.
     I'd recommend doing A first: it's one contained change, and Stage 3 builds on these same terms.
2. **Spikes / late timeouts** (backlog item 3, still 0.08 vs 0.13). Team habits don't explain it (step 4),
   so it needs a league-level end-of-half fix. Fix it now, or leave it in the backlog?
3. **Margin of exactly 3 under-produced** (one-score check). Added to the backlog. I suggest looking at it
   with the end-of-half work, since it's probably late-game FG/tie decisions.

Not rechecked here: OT drive length (backlog item; the OT rate itself passes).
