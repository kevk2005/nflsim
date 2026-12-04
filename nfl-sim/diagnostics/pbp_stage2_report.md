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

---

# Addendum: fixes after your review (Dec 2026)

Commits on `pbp-engine-stage2`, one change each: `934cbd3` (fix 1), `4be2b47` (fit window), `6c17a67` (2a),
`c6533a7` (2b and 2c, together in one commit), `c34676b` (2d), `87951d8` (market anchor), `d8dd9d6` (final
backtest and key-number check). 32 engine tests pass.

## 1. The 2025 holdout totals

The cause was not the 2025 kickoff tables. 2022 participation data has no pressure value on any sack or
scramble, so the 2025 holdout config (fit on 2022-24) learned a sack rate of 4.6% (real 6.5%). Fewer sacks
meant longer drives and more points. Seasons where under half of sacks carry a pressure value are now left out
of the pressure and dropback fits, and logged in `[data_notes]`. My first version also dropped 2022 throws by
mistake; that was corrected before the commit.

The total bias on the 2025 holdout fell from +2.7 to +1.2 points. The rest comes from pace: 2025 games had
fewer drives than any earlier season (points per drive sim 2.11, real 2.18, so the bias is not in drive
quality). No pre-2025 data can predict that. A walk-forward in-season league pace adjustment would address it;
it's in the backlog, not done.

## 2. Option A

All team terms are fitted on 2019-2024 plays only (`team_fit.py`, `DATA_BEFORE = 2025-03-01`; a test enforces
it). Seasons used per term: pass terms and run yards 2022-24 (charting data starts in 2022), pressure and
dropback 2023-24, play calling, 4th down and pace 2019-24. All development checks use 2022-24 games under the
2025 holdout config (`diagnostics/stage2_dev.py`). The holdout was looked at once, at the end.

| Per unit of matchup, 2022-24 dev games | Before (2019-24 refit, no other change) | After | Real (SE) |
|---|---:|---:|---:|
| Points per unit of run matchup | 21.3 | 25.0 | 31.5 (7.3) |
| Pass yards per attempt per unit of run matchup (b) | 1.9 | 3.4 | 5.1 (1.4) |
| Dropbacks per unit of pass matchup (c) | +6.8 | +12.9 | +10.0 (3.1) |
| Dropbacks per unit of run matchup (c) | −25.7 | −41.8 | −47.4 (6.5) |
| Home margin (points) | 0.99 | 1.79 | 2.19 |
| Margin slope, corrected for sim noise (market 1.05 on these games) | 1.23 | 1.17 | — |

- **(a) Yardage tilts:** each table (run, air yards, YAC) gets a shift plus a stretch, fitted so mean gains
  and big-play rates (runs 10+, air 20+, YAC 10+) respond to ratings like real ones. Fitted by matching moments
  exactly, with standard errors stored in the config.
- **(b), (c):** pass type (play action, screen, RPO) and the pass/run call now take both matchups and home as
  features. Every link is within about 1.4 SE of real.
- **(d) Home field:** home defenses foul 10% less (log-ratio 0.100, SE 0.023) and home offenses 4% less
  (0.039, SE 0.020). The engine applies these to pre-snap, live-ball and DPI rates. Returns showed no home
  effect in yards (punts +0.3/game, SE 0.6; kickoffs +1.2, SE 1.3), so no return term was added. Nothing else
  forces home field.
- **Still short:** margins respond about 84% as much as real ones to the run-matchup gap (35.0 vs 47.4, SE
  10.6) and the pass-matchup gap (31.5 vs 37.6, SE 4.5).

## 3. The holdout backtest (2025 + 2026 to date, 464 games, 1000 sims, run once)

Market anchor: each team's offense efficiency is shifted (same EPA/play on its pass and run ratings) until the
sim's mean points equal (total ± spread) / 2. Average shift 0.036 EPA/play (0.029 with the regular starters,
0.048 in QB-change games); mean remaining error 0.6 points per team.

| All 464 games | Brier | Log loss | Margin MAE | Margin slope | Total MAE | Mean total − line |
|---|---:|---:|---:|---:|---:|---:|
| New engine, before these fixes | 0.2258 | 0.6428 | 10.11 | 1.35 | 11.04 | +2.67 |
| New engine, anchor off | 0.2264 | 0.6439 | 10.12 | 1.26 | 10.90 | +1.94 |
| New engine, anchor on | 0.2114 | 0.6101 | 9.55 | 1.15 | 10.40 | +0.04 |
| Old engine | 0.2163 | 0.6214 | 9.85 | 1.09 | 10.79 | +1.10 |
| Market | 0.2107 | 0.6079 | 9.53 | 1.17 | 10.44 | 0 |

| Split | Games | New, anchor off | New, anchor on | Old | Market | Slope off / on / market |
|---|---:|---:|---:|---:|---:|---|
| Regular starters (Brier) | 288 | 0.2222 | 0.2125 | 0.2137 | 0.2118 | 1.32 / 1.11 / 1.14 |
| QB-change games (Brier) | 176 | 0.2334 | 0.2095 | 0.2207 | 0.2090 | 1.19 / 1.21 / 1.21 |
| 2025 (Brier) | 285 | 0.2283 | 0.2117 | 0.2206 | 0.2109 | 1.21 / 1.16 / 1.16 |
| 2026 to date (Brier) | 179 | 0.2234 | 0.2109 | 0.2096 | 0.2104 | 1.39 / 1.15 / 1.19 |

What this says:
- **Slope:** 1.35 → 1.26, toward the market's 1.17 but not there. On 2025 it's 1.21 (market 1.16); 2026 to
  date is noisier (179 games).
- **Brier without the anchor did not improve** (0.2258 → 0.2264, well within noise for 464 games). The fixes
  made the engine's response to ratings more realistic, but the ratings themselves carry less information than
  the market's. The biggest gap is still the QB-change games (0.2334 vs 0.2090).
- **With the anchor on, the engine matches the market** (0.2114 vs 0.2107) and beats the old engine (0.2163).
  It's no better than the market, because it is built from the market's own spread and total. What it adds is
  everything the market doesn't price directly (player lines, game script, distributions) on top of correct
  means.
- **Totals:** bias +2.67 → +1.94 overall; +2.43 on 2025 (the pace residual in section 1), +1.18 on 2026.

## 4. Key numbers and late-game decisions (2022-24 dev games, 816 games × 30 sims)

| Final margin | 1 | 2 | 3 | 4 | 6 | 7 | 8 | 10 | 14 | 17 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Real | 5.3% | 5.0% | **14.7%** | 5.2% | **7.9%** | 7.5% | 4.7% | 4.8% | **4.7%** | 3.8% |
| Sim | 5.1% | 4.1% | **10.3%** | 5.7% | **5.9%** | 7.5% | 3.8% | 5.7% | **3.9%** | 4.2% |

7 is right; 3 is short by 4.4 points (about a third), and 6 and 14 are a little short.

Where the missing 3s come from (score state with 5:00 left in Q4):

| State at 5:00 | Share real / sim | Ends at 3, real / sim | Ends at 7, real / sim |
|---|---:|---:|---:|
| Tied | 5.3% / 4.5% | 63% / 38% | 12% / 30% |
| 1-3 points | 16.9% / 16.7% | 37% / 23% | 2% / 6% |
| 4-8 points | 28.5% / 26.7% | 13% / 12% | 15% / 14% |

The game states are right going into the last 5 minutes; how close games finish is wrong. Close games end on
a touchdown when real ones end on a field goal: fewer FGs after the last snap (2.3% of games vs 5.2%) and fewer
overtimes (4.2% vs 6.0%).

The cause is clear:

| 4th down in FG range (inside the opp 40), Q4 last 2:00 | Real kicks | Sim kicks | Sim goes for it |
|---|---:|---:|---:|
| Down 1-3 | 98% (57 plays) | 51% | 49% |
| Tied | 93% (28 plays) | 86% | 11% |

The 4th-down model (Stage 1) has no feature for "a field goal ties or takes the lead late", so trailing
teams in field-goal range go for it half the time. That pushes those games to 7-point or larger finishes,
or a loss on downs. It's a Stage 1 situational gap rather than a Stage 2 one, so I have not changed it. The
fix is small: a late-game feature (or a rule) for "a FG ties or wins with under ~2:00 left", fitted on
2019-24 like everything else. Then rerun this check and the backtest. Spikes stay in the backlog as asked.

## Decisions for you

1. Fix the late-game 4th-down decision (above), then rerun the key-number check? Recommended: yes, as Stage 2
   fix 3, before Stage 3.
2. The 2025 pace residual (+1.2 total): add a walk-forward in-season pace adjustment now, or leave it in the
   backlog?
3. Remaining compression (slope 1.26 vs 1.17, mostly the regular-starter games: 1.32 vs 1.14): accept for now
   and move on, or look further?

---

# Addendum 2: your decisions of Dec 4

Commits: `9b80d42` (fix 3), `9b5f265` (kickoff clock bug), `4a50a43` (league pace). 35 engine tests pass. Nothing
below was checked on the 2025-26 holdout after the final backtest above: it's treated as spent.

## Fix 3: late-game field-goal value in the 4th-down decision

On real 2019-24 4th downs inside the opp 40 in Q4, Stage 1's kick model was wrong in three states, not just the
one we discussed:

| Q4, last 2:00, inside the opp 40 | Real kick (2019-24) | Stage 1 model (same plays) | Sim after fix 3 (2022-24 games) |
|---|---:|---:|---:|
| Down 1-3 (FG ties or takes the lead) | 98% | 61% | 91% |
| Tied | 88% | 82% | 99% |
| Down 4-8 (FG doesn't catch up) | 0% | 43% | 0% |
| Up 1-3 (FG extends the lead) | 65% | 44% | 70% |

The new term is one general feature set: what a made FG does to the score (ties or leads / still behind /
extends the lead) × time left (last 2:00, 5:00 to 2:00). It's fitted as an offset on 2019-24 and applies in
every game, with or without ratings.

**It did not fix the key numbers.** 3-point finishes are 10.3% vs 14.7% real (before: 10.3%), and tied games at
5:00 still end at 7 in 31% of sims vs 12% real (end at 3: 39% vs 63%). The game states with 5:00 left match
real; what's wrong is how close late drives are played. The sim reaches "4th down in FG range, down 1-3, last
2:00" in 3% of games vs 7% real: real teams in a tie or one-score game run the clock and settle for the field
goal, and sim teams keep scoring touchdowns. Overtime is also short (4.6% vs 6.0%). Details are in the backlog;
fixing this means looking at late-drive play calling and clock, which is a Stage 1 situational task.

## Item 2: does the anchor hit the total by cutting plays or points per drive?

By cutting points per drive. 2025 regular season (272 games), anchor shifts from the backtest:

| Per game | Real | Anchor off | Anchor on |
|---|---:|---:|---:|
| Plays | 122.5 | 126.9 | 126.9 |
| Drives | 21.1 | 22.5 | 22.8 |
| Points per drive | 2.18 | 2.10 | 1.96 |

So plays were 3.6% too high with the anchor on, and player volume would have been inflated. Two causes,
both fixed:

1. **A bug in the 2025 holdout config:** its kickoff clock table was empty (n = 0), so every kickoff took 0
   seconds. Its kickoff tables come from 2025 kickoffs (`--kickoff-before`), but the clock-duration fit only
   saw the main training plays (before 2025-09-01). Fixed in `fit.py`; the config was rebuilt and only that
   table changed. The main and 2026 configs were fine. A test now checks that every clock table in every config
   has data. On 2022-24 games: plays 127.9 → 126.2 per game (real 125.5), drives 22.7 → 22.4 (21.9). This bug
   was also part of the 2025 total bias I attributed only to pace in the first addendum.
2. **The 2025 league slowdown:** team pace ratings are relative to the league's trailing mean, so a league-wide
   change never reached the engine. 2025 running-clock runoffs were slower than the tables (pace score +0.11;
   2019-24 between −0.03 and +0.08). The walk-forward league pace level now adds this season's league tempo
   before each game, shrunk toward half of last season's (K = 4,000 snaps, about 3.5 weeks; tuned on 2020-24). In
   2025 it rises from 0.01 in week 1 to 0.09 by the end. The runoff term was refitted with it (coefficient 0.98).

Expected effect on 2025, not measured: the kickoff fix is worth about 1.7 plays per game on 2022-24, and the pace
level about 1.4 more by late 2025 (+0.6 s per running-clock snap × ~70 snaps). Together that's roughly 3 of the
4.4 extra plays. I haven't rerun 2025 to confirm, since the holdout is spent.

## Item 3

Slope gap accepted. QB-change games are now the top Stage 3 item in `docs/stage_plan.md`.
