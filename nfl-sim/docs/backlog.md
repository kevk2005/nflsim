# Play-by-play engine backlog

Problems written down during Stage 1 and not fixed. Each says where it was seen and what a fix would need.
Items 1-4 were requested on 2026-12-03; items 5 onward were found while doing fixes 2-4.

## Current state and priorities (updated 2026-12-06)
**Live (server, nothing changed since 2026-12-06 16:01 UTC):**
- Forward v2 (tag `pbp-v2-avail2`) and v2.1 (`pbp-v2.1-avail2`), with the reserve-list / inactive roster fix.
- Forward v2.2 (`pbp-forward-v2.2.1`).
- Cron times: v2 Tue/Wed 11:35, Sat 14:00; v2.1 Tue/Wed 12:00, Sat 15:00; v2.2 Tue/Wed 12:30, Sat 15:30 UTC.
  Saturday runs condition a Questionable player's own props on his playing (checked 2026-12-06).
- Odds pull every 15 min. Results go to the private results repo.
- The website (root Docker, main d65c6a1) is untouched and does not read the forward outputs.

**In progress:**
- Phase A walk-forward splits (`docs/joint_completion_yac_plan.md`) under props rule v2.4 (`docs/era_decision.md`).
  v2.4 tagged and locked 2026-12-06 (gaps resolved: shared fixed constants = live v2.2 values). Building the 2025, 2024
  and 2026 splits; stop before Phase B for the user's OK.
- Item F: game-day inactives probe (stops 2026-12-08 01:36 UTC), then the analysis in the 2026-12-06 daily report.

**Next 5, in order:**
1. Done 2026-12-07: v2.4 tagged and locked; 2024 and 2025 splits built (manifests pass). **2026 final-look split
   deferred** (user 2026-12-07) on the 2024 data-cap bug below. Next: Phase A step 0.
2. Joint fix Phase B: J1, J2 (J2 = J1 with recency-weighted fit seasons), judged under v2.4, plus the props scoreboard.
3. Questionable model Q1 / Q2 and the usage-when-playing measurement (`docs/questionable_model_plan.md`).
4. Teammate over-credit when a slot player is out (moved here 2026-12-06; entry under "Found during Stage 3" below).
5. Player-specific receiving skill P1 / P2 (`docs/player_specific_plan.md`, approved 2026-12-06).

Entries marked **[Resolved]** or **[Superseded]** below are kept as history.

**Stage 3 fitters cap their data at 2024 (found 2026-12-07 building the 2026 split; deferred by the user).**
- In a walk-forward split whose fit seasons include 2025 (the 2026 split, F = 2023-25), several fitters still use
  hard-coded 2024 limits:
  - `usage.other_rates(last=2024)` (the crash: `KeyError: 2025` in `goal_line --write`);
  - `usage` calibrate: games 2019-24, availability exits 2017-24;
  - `usage` snap-share history `season <= 2024`;
  - `share_noise`: games 2019-24, exits 2019-24;
  - `goal_line`: rows 2019-24;
  - `walk_c`: QB-change rows 2016-24;
  - `slots`: on-field fit 2019-24 (to check).
- Most would not crash: they would leave 2025 out while their sections claim F = 2023-25, and the manifest only checks
  labels. The 2024 / 2025 splits are unaffected (F ends at 2023 / 2024, inside every cap).
- **Proposed fix:** in a split, every fitter's data limit = the split's last fit season (default 2024 unchanged, so
  live / backtest paths stay bit-identical); tests that the 2026 split's fitters see 2025 rows and that the defaults
  are unchanged; then rebuild the 2026 split from scratch (the 2026 engine config is fine). About 1 h code + 45 min
  compute.
- The manifest's data-coverage check (added 2026-12-07) is meant to catch this class of bug.

**Data-coverage check result, 2024 / 2025 splits (2026-12-07): both REFUSED on `[qb_c_walk]` only; Phase A step 0 /
Phase B not started (user: stop if either fails).**
- `walk_c.main` selects its fit rows with a hard-coded `(se >= 2019) & (se <= 2022)`, so in every split the section
  labelled F was computed on 2019-22 rows. All 11 other recorded sections (plus YAC and catch-up from their F screens)
  contain exactly F (availability F minus 2021).
- Its fitted value is not actually chosen on those rows (half-life 1 is fixed a priori, `PICK = 1`), but **`walk_c
  --write` writes `enabled = true`**, while the default config has `enabled = false` (the walk-forward c was rejected
  2026-12-04). So in both splits the test path (baseline and candidates alike) uses the walk-forward backup-QB c on
  QB-change games, unlike v2.2 + V1. And `walk_c.rows()` stops at 2024, so it applies to 2024 test-season QB-change
  games only; 2025 falls back to the constant c.
- Options for the user: keep `enabled = false` in the splits (as the default) and label / skip the section; or fix
  the window and decide whether the walk-forward c belongs in the test path.

**Slot YAC shift is quantized by whole-yard rounding (found 2026-12-07 diagnosing Phase B; report only, nothing
changed).** engine3 `_ShiftQ` adds the shift to the YAC quantile draw before `np.rint`. YAC quantiles are whole yards
with flat stretches, so about 80% of draws are exact integers and the response to the shift is a staircase: on the 2025
split's YAC table a shift of 0.45 adds +0.10 yards per draw, 0.50 adds +0.39-0.47, 0.55 adds +0.90, 0.65 +0.92, 1.10
+1.02, 1.50 +1.53-1.61 (same for WR1 / WR2 / TE1 / RB). The ypt_fit / joint_v24 fits assume a 1:1 response, so a value
near 0.5 lands on either side of the step: Phase B 2025 TE 0.654 -> 0.465 moved TE yards per reception by -0.82
(check run), 2024 TE 0.299 -> 0.595 by +0.80. More rounds would keep jumping across the step (oscillation, not slow
convergence). Same quantization applies to the live and split [ypt_calibration] values (e.g. 2024 split 0.28 / 0.38 /
0.21 act as about +0.06; 2025 split 0.60 / 0.64 / 0.72 as about +0.92). Fix options (user's call): draw unrounded, add
the shift, then round (randomized rounding), or apply +1 yard with probability = fractional part.

**v2 kept on the unfixed share history as a deliberate CONTROL (user 2026-12-07).** v2.1 and v2.2 switch to the
active-games fix (pbp-v2.1-active, pbp-forward-v2.2.2; tags after Wednesday 2026-12-09's grading, dry run on Tuesday's
data, switch with rollback scripts before Saturday 2026-12-12). v2 stays on pbp-v2-avail2 (snap history capped at 2024,
zero-touch 2025-26 active games missing) on purpose, so each week's graded results compare fixed vs unfixed:
especially star-under leans (RB1 / WR1 / TE1 unders) and backup-over leans. Do not "fix" v2 without the user's call.

**RB1 carry share still low after the active-games fix (user 2026-12-07; find the cause later).** On 2026 weeks
10-12 the uncapped history gives RB1 carry share 0.526 vs actual 0.602 (capped 0.495), so the fix closes only about
a third of the gap. Not investigated yet.

**Fixed 2026-12-07 (d44f50b on stage3-qb; forward branches active-v2 / active-v2.1 / active-v2.2 pending approval):** **Live forward v2 / v2.1 / v2.2: touch-share history caps 2025+ active games (found 2026-12-07, read-only, nothing
changed).** `usage.Data` takes snap rows `season <= 2024` (added 2026-12-04 when every run was 2019-24). Touches from
2025-26 are in, but a 2025-26 player-game counts as active only if the player touched the ball; about 24-26% of
RB / WR / TE active games (the zero-touch ones) are missing from the history. On 2026 weeks 10-12 (43 games, live
calibration) the uncapped history gives RB1 carry share 0.526 vs 0.495 capped (actual 0.602), WR1 target share
0.199 vs 0.187 (actual 0.203), TE1 0.139 vs 0.132 (actual 0.132); squared error equal or slightly lower uncapped. Also
affects the 2025-26 holdout / blind runs and the 2025 split's test season (baseline and candidates alike). Fix = a
new forward tag (never in place). Other capped fitters do not reach the live path: share calibration / share noise
live sections are labelled 2019-24 and use 2019-24; the goal-line and slot caps are in fit / report functions only;
`[qb_c_live]` uses 2023-25 rows (118 / 122 / 121 team-games).

## Requested

1. **Trace display: yards gained.** The trace prints the raw yardage draw, not the yards actually gained. For example, a 30-yard draw from the opponent's 12 should print 12 and TD. Print the gain capped at the goal line and keep the raw draw as a detail.
2. **Personal foul on a sack: during vs after the play.**
   - During the play (roughing the passer, facemask): the sack is erased and the 15 yards are walked off from the line of scrimmage.
   - After the play: the sack stands and the 15 are added on top.
   - Split the two using the real rates from nflverse penalty text and timing.
3. **Spikes and late timeouts.**
   - Spikes per team: 0.08 sim vs 0.13 real. All timeouts per team: 3.27 vs 3.69 (about 11% low); the ones that precede another snap are 4.5% low.
   - Root cause: sim offenses reach the last seconds of a half with a timeout left more often than real ones. The same gap shows up as:
     - fewer "no timeout, 7-20 s" shot throws: 0.13 vs 0.33 per game in field-goal range
     - more timeouts after short completions with under 10 s left: 42% vs 30%
     - "time ran out with a timeout still left": 0.023 vs 0.012 per game
   - Also on the Stage 2 checklist.
4. **Not modeled:**
   - weather
   - RPO as its own play type (hand-off side)
   - fake punt / fake FG outcomes (they happen at the real rate, but play out as ordinary 4th-down plays)
   - penalties on kicks and returns
   - double and offsetting penalties

## Found during fixes 2-4

5. **6-OL (jumbo) personnel.**
   - About 22% of real goal-line snaps have a 6th offensive lineman, so only 4 skill players are on the field (4.78 on average at the goal line). The sim always uses 5.
   - That puts WR1/WR2 on the field 8 points too often at the goal line (65%/63% vs 57%/55%).
   - Needs a personnel group with 4 skill players. It touches the personnel, pass-type and run-type models.
6. **RB3 carries in blowouts:** 23% sim vs 30% real. RB3's on-field share is close (25% vs 28%); RB1 and RB2 take slightly more of the carries when all three are on the field. Revisit after Stage 2 makes blowouts more common.
7. **Backup-QB carries:** 0.49% sim vs 1.93% real.
   - About half the real figure is games where the depth chart's QB2 started.
   - Most of the rest is gadget QB2 use (3.5% of real goal-line carries).
   - Needs team-specific players (Stage 3 plan).
8. **3rd-down conversion** sits right at its 4% tolerance (38.0% vs 39.6%). Look at 3rd & short run success and 3rd & long completion depth if it drifts further.
9. **Leading team passing after a kneel** (seen in seed 7, sim 14).
   - Up 2 with 18 s left at the opponent's 35, the offense kneels, then throws an incomplete pass on the next snap. It then runs and punts with about 1 second left.
   - Real teams would kneel again.
   - Check the kneel continuation rule when the defense still has timeouts.
10. **`designed_runs` team stat is never filled in** (always 0). Nothing reads it yet; fill it in or remove it.
11. **Defensive timeout after a run with 1:57 left** (close-game trace): about 24 s ran before the timeout. The pre-timeout runoff is fitted, but for a defense that wants the ball back it looks long. Check the real pre-timeout runoff for defenses that need the clock.

## Data quality (requested 2026-12-03; needed before Stage 3)

- **Depth-chart source differs by season.**
  - 2023-24 slots come from the published pregame depth charts. 2025+ slots come from the snap-based chart (players.py switches source at 2025).
  - Effect: slot definitions shift between seasons. Example: RB1's real on-field share is 54% in 2023-24 and 62% in 2025. Part of the measured 2025 usage "drift" in the overfitting check is this switch, not league change.
  - Fix: build one slot definition for every season (e.g. the snap-based chart for 2023-24 too, or a published-chart rank kept consistent for 2025+). Then refit usage and on-field weights, and redo overfitting fix 3 (blowout, two-minute and red-zone on-field cells).
- **FTN charting definitions that may have shifted in 2025.**
  - Screen share of dropbacks is 18% lower in real 2025 than in 2023-24 (FTN `is_screen_pass`), with no matching change in other pass data. This looks like a charting change.
  - Audit every FTN field the fitter uses for a season-to-season break: `is_screen_pass`, `is_play_action`, `is_rpo`, `is_throw_away`, `is_qb_sneak`, `n_blitzers`, `n_pass_rushers`.
  - Compare each season's rate, and its relation to non-FTN fields (e.g. screens vs air yards <= 0 and YAC share), to flag the fields whose definitions moved. Then decide per field: restrict to consistent seasons, or recalibrate.

## Found during the offense-lean and tie checks (2026-12-03)

- **3rd-down distance mix:** the sim reaches 3rd-and-1 less often than real (1.11 vs 1.53 per team) and 3rd-and-10+ more often (2.57 vs 2.36). Conversion by distance matches. Look at how 1st/2nd-down gains land relative to the line to gain (run-yard draws near "1 short").
- **Overtime runs long:** 2.87 drives per OT game vs 2.30 real (2025+ rule, 27 games); the full 10:00 is used in 19% vs 11%. The tie rate still matches (0.47% vs 0.44%). Recheck in Stage 2, with team strength and OT 4th-down aggressiveness.
- **Snapless end-of-half drives:** 0.20 per team vs 0.08 real (a late Q2 score, then the kickoff runs out the half). Part of backlog item 3 (end-of-half clock). It also inflates the drives check by about 1%.
- **Rule-era targets:** points, drives and drive start are compared with a 2023-25 mix of kickoff rules. Decide in Stage 2 whether to compare these with 2025+ only.

## Found during the Stage 2 checks (2026-12-03)

- **Too few 3-point finishes:** final margin of exactly 3 in 10.6% of sim games vs 14.2% real (2023-25 real matchups), with extra 10-11 point finishes (8.5% vs 5.3%). This is most of the one-score miss (48.5% vs 54.4%).
  - *Update 2026-12-04:* not the 4th-down call. Stage 2 fix 3 made late 4th-down kick rates match real, and 3s stayed at 10.3% vs 14.7% (2022-24, `diagnostics/stage2_margin3.py`). Score states with 5:00 left match real; close games then end on a touchdown instead of a field goal: tied at 5:00 ends at 7 in 31% sim vs 12% real, and ends at 3 in 39% vs 63%. The sim also reaches 4th down in FG range late while down 1-3 in 3% of games vs 7% real. Look at how close late drives are played (run/clock play when a FG wins, kicking on an earlier down, settling inside the 20) and overtime (4.6% vs 6.0%; OT ends at 3 in 38% vs 57%).
  - *Update 2026-12-04, end-game package:* the timeout-order fix, close-game play calling (FG-range run/pass now matches real) and the leader-clock changes did not move it: 3s 10.4% vs 14.7%, tied at 5:00 -> ends at 7 27.6% vs 11.6%, OT 4.7% vs 6.0%, ties 0.60% vs 0.25%. Drive results, real vs sim, for drives starting in Q4 with 5:00 or less, tied: TD 5% vs 10%, FG 26% vs 17.5%, clock ran out 21% vs 27%. Down 1-3: missed FG 10% vs 4%, clock ran out 13% vs 24%. Yards per play in those drives: 5.1 real vs 4.0 sim (tied), 5.3 vs 4.4 (down 1-3), while two-minute-drill plays overall match real (5.5 vs 5.6). The next suspect is the leader's late drives (TD vs kneel/punt) and how the trailing team gets the ball back. Real samples are small: 43 tied-at-5:00 games in 2022-24.
- **Leading team's pace, Q4 last 2:00 (up 1-8):** next snap within 8 s 60.8% sim vs 82.2% real after end-game package 2 (d8dbb13; was 55.7% after the timeout-order fix). Defense uses a timeout it has 80% vs 91%; when it has one, snap within 8 s 70% vs 97.5%. What's left: (a) snap-to-timeout gap after a run, median 7 s sim vs 5 s real. The run duration table comes from late out-of-bounds (wide) runs, mean 6.3 s. A shorter in-bounds duration helped (+1.4 points) but added 1.6 plays per game, because the runoff fit clips negative runoffs at 0 and pace was tuned with that. Fixing it needs the clip and the pace refit together. (b) when the defense has no timeout, sim leaders still snap within 8 s 26% vs 8% (incompletions and out of bounds). (c) defenses reach the last 2:00 with 1.46 timeouts vs 1.64.
- ~~**2025 holdout totals run high**~~ (resolved 2026-12-03/04): 2022 participation data (Stage 2 fix 1), the 2025 holdout config's empty kickoff clock table (kickoffs took 0 s, commit 9b5f265), and the 2025 league tempo slowdown (walk-forward league pace level, 4a50a43).
- ~~**`fit.prepare_season(2026)` crashes**~~ (fixed 2026-12-04): an empty participation frame now keeps its columns. 2026 plays have no personnel or coverage data until nflverse posts the file.

## Found during the Stage 3 QB checks (2026-12-04)

- **Regular-starter passing yards run low in 2019-22:** the starting QB's passing yards in regular-starter games
  (the Stage 3 control, anchor on, 2019-22) average 12.0 yards below actual (attempts -1.9, completions -0.9);
  in 2023-24 the gap is -2.4. Stage 2 behavior, unchanged by Stage 3. Check yards per completion by season
  (era of the fitted yardage tables vs 2019-22) and whether the anchor's equal pass/run shift pulls passing
  volume down when the market total is high. See `diagnostics/pbp_stage3_qb_v1.md`, prop tables.
  Update (usage item, 2026-12-04): with walk-forward touch shares the gap grows to -15.0 (2019-22 control) because
  RBs get a more realistic share of targets (20.3% vs 19.8% real; v1 18.4%) at about 5.6 yards per target, so
  the low yards per target show more. See `diagnostics/pbp_stage3_usage_report.md`.
- **player_games.offense_pct is null on 5.7% of 2019 rows** (old snap-count mapping); Stage 3 uses raw PFR snap
  counts via players.pfr_id instead. Rebuild the mapping if offense_pct is used elsewhere.
- **Backup-QB drop-off drifts over time:** in QB-change games the starter's pass efficiency vs the team's pregame
  rating was -0.059 EPA per dropback in 2019-22 and -0.024 in 2023-24. The Stage 3 constant c (refit on 2019-24
  pooled, -0.037) predicts -0.046 and -0.049, fitting neither period. Revisit with 2025-26 data: a time trend,
  recency-weighted c, or a cause (backup quality, scheme) instead of a constant.

- (2026-12-05, Stage 3 TD fix) Frozen v1 red-zone play: per team-game the engine scores ~9% too many rushing TDs
  (1.00 vs 0.92) and ~22% too many field goals (1.74 vs 1.42), passing TDs slightly low (1.61 vs 1.66); 150 control
  games 2019-22. Points are unbiased (anchored). Drives the RB1 anytime-TD over-prediction on 2019-22.

## Forward v2.1 candidates (user 2026-12-05; not now, each a new tag run separately)
- Engine rushing-TD excess: 1.00 vs 0.92 rushing TDs per team-game (2019-22 control), frozen v1 red-zone play.
- RB1 anytime-TD over-prediction on 2019-22 (bins 0.2-0.5 and 0.6+ beyond 1 SE; 2023-24 fine).
- TE1 slight under-prediction (2023-24 bins below 0.2: +1.7 and +1.9 SE).
- RB2 top bin after the post-hoc calibration under-predicted (0.3-0.4: +1.5 SE 2019-22, +1.8 SE 2023-24).

- (2026-12-05) WR1 targets calibration slope 0.80 (2019-22) under plain_av: target K1 retest (diagnostics/pbp_stage3_k1_retest.md) keeps K1 = 80 (higher K1 fixes the WR1 slope but hurts CRPS for the other target stats). A WR1-specific prior or shrink could be tried later.
- (2026-12-05) Touch-share history (usage.Data) still counts injury-exit games; item 1c only took them out of the snap history.
- **[Priority 4 since 2026-12-06]** (2026-12-05) Proportional redistribution over-credits the main teammate when a slot player is out (RB2 0.56 vs 0.51 actual when RB1 is out; replacement was worse): RB2 rush_att bias +0.45 / +0.50, TE1 targets +0.36, WR2 rec_yds +1.1 / +3.5 in the screen. A partial chain rule could be tested on known-out games.
- (2026-12-05) After items 1 + 2 some share VRs are slightly below 1 (0.81-0.93, RB2 carry share 2023-24 0.81): mildly wide.
- (2026-12-05) One-score games about 9% under real (47.7% vs 52.5%) on the screen samples in every Stage 3 variant including plain (Stage 2 tolerance 8%); OT rate -22% (tolerance 35%). Pre-existing; check on the full Stage 2 pools.
- **Game spread with engine3 anchors (final mode, 2026-12-05, `diagnostics/pbp_stage3_final_v21.md`):** with anchors re-solved under engine3 + usage (as v2 and v2.1 run live), margin SD is +7.5% over real on 2019-22 (tolerance 6%; 2019-24 +5.7%), blowouts +17% (2019-22, tolerance 15%) and one-score games -11% (2019-24). Plain and v2.1 are the same (items 1-3 don't cause it); the screen runs, on v1-engine anchors, had margin SD +5% and one-score -9%. Check whether the engine3 anchor shifts are more spread than v1's (the shift per team adds to both pass and run) and whether this ties to the one-score miss above.
  - *Diagnosis 2026-12-05 (`diagnostics/pbp_stage3_spread_diag.md`, src/nflsim/pbp_stage3/spread_diag.py):* no Stage 3 change causes it. The Stage 2 engine alone, on its own final anchors, already has margin SD +7.3% / blowouts +17% / one-score -11% on 2019-22 (2023-24: +0.6% / -3.5% / -10%; Stage 2 was checked on 2023-25 matchups). Each Stage 3 step (QB term, usage, share calibration + YAC + goal line, scramble, run-yards shrink, anchor re-solve) moves within-game margin SD by at most 0.15 points (13.40-13.59). Mechanism: sim mean margins follow the line (slope 1.01); the within-game margin noise is 13.5 vs a real residual of 12.4 (2019-22) / 13.0 (2023-24), while total noise is about right, because the two teams' points have covariance -6 to -8 in a sim game vs +4.7 / -1.1 real. The engine has no shared game-level factor and its scoring is constant across eras, real 2019-22 games were tighter. The rushing-TD excess (+5 to +9% at every step, offset by passing TDs -3 to -10% and field goals +7%) does not track it. v2.2 proposal in the report to the user (shared per-sim game draw + game-script check), not started.
  - *Shared game factor screen 2026-12-05 (`diagnostics/pbp_stage3_shared_factor.md`):* a per-sim common shift z ~ N(0, gs) on both offenses raises the score covariance (-5.5 -> -2.0 at gs 0.055 on 2019-22) and total noise (12.73 -> 13.30, real 13.17) but leaves margin noise unchanged (13.6 vs real 12.4-13.0). The covariance target (+3.5 on 2019-22, +2.5 pooled 2019-25) needs gs about 0.088, which overshoots total noise; gs about 0.05 matches total noise. QB1-vs-QB1 passing-yards correlation 0.045 -> 0.072 (real 0.112, 2019-22); team points vs own QB1/RB1/WR1/TE1 yards already match real within 0.03 and move little. Not adopted yet (needs the user's OK; v2.2 only).
- **Scoring mix (2026-12-05, `diagnostics/pbp_stage3_redzone.md`):** inside the 20 the sim is close to real (TDs 1.02 / 1.00, rushing TDs 1.08 / 0.99, trips 1.02 / 1.01 on 2019-22 / 2023-24); designed-run plays there are over-called 1.04-1.16 for non-QBs and 0.6 for QBs (1-5 and 11-20). The total excess comes from outside the 20: rushing TDs from 21+ yards 0.18 vs 0.11 per team-game, passing TDs from 21+ 0.35 vs 0.45 (2019-22; 2023-24 0.17 vs 0.10 and 0.28 vs 0.44), field goals made from 21+ 0.82 vs 0.71. Points stay right through the anchor, so long runs score too often and long passes too rarely. Already in the Stage 2 engine (B0 ladder step).
- **QB designed runs inside the 20 (2026-12-05, `diagnostics/pbp_stage3_redzone.md`):** the sim calls QB designed runs (sneaks, goal-line QB runs) at x0.6 of real at 1-5 and 11-20 yards to go (6-10 is fine), giving those plays to non-QB runners (x1.04-1.16). TD totals inside the 20 still match.
- **v2.2 long-play fix, first version not adopted (2026-12-05, `diagnostics/pbp_stage3_longplay_fit.md`, `diagnostics/pbp_stage3_v22_eval.md`):** air-yards shift per zone (+2.15 / +1.86 / +0.76 yards inside the 20 / 21-40 / 41-60), run compression 0.85 above 10 yards for runs 21-40 out, end-zone completion term +0.27 (backtest, remeasure LP[3]; live LP[4]). Hits its targets on 2019-22 (passing TDs from 21+ 0.384 -> 0.441, real 0.445; 2023-24 gap 40% closed) and with re-solved anchors moves the TD mix toward real (rushing +8% -> +3%, passing -5% -> -2%, FG +8% -> +6.5%), but fails the props rule: catch rates -1 to -2 points for WR1-3/TE1, receptions down, RB1 rushing yards -1.5, and margins widen (margin SD +7.5% -> +9.4%, blowouts +17% -> +21%, 2019-22). The shift moves every throw in a zone; next version: shift the deep tail only.
- **Score-state catch-up (2026-12-05, `diagnostics/pbp_stage3_catchup.md`):** from the end of Q3 to the final, real games with a 9+ margin tighten (mean |margin| change -1.2 / -1.7 for 9-16 / 17+, 2019-22) while sim games widen (+0.2 / +0.7); close games widen more in the sim too (+4.5 vs +3.5 at 0-3). Main cells: leaders in the last 5:00 keep scoring (lead 9-16: 1.72 vs 1.25 points per drive, FG rate 0.16 vs 0.05; lead 17+: 1.75 vs 0.80; plays per drive 4.0 vs 2.1-2.7, real leaders kneel / run out) and leaders up 17+ in Q4 before 5:00 (2.24 vs 1.72); trailing offenses late score less (down 9-16 last 5:00: 1.72 vs 2.18, TD rate 0.155 vs 0.209; down 17+ Q4: TD 0.215 vs 0.299). TD rates are low and FG rates high in almost every cell (the red-zone item).
- **Long-run TD share 2025-26 (2026-12-05):** the rise holds within distance-to-goal buckets (+1.3 / +1.9 / +1.5 SE at 21-40 / 41-60 / 61-80 yards out; reweighted to the 2019-24 mix 0.24 vs 0.186; mean drive start unchanged, 53.0 vs 53.5 yards), so it is not field position from the kickoff rule.
- **v2.2 catch-up candidate (2026-12-05, not adopted yet; `diagnostics/pbp_stage3_cu_eval.md`, remeasure CU[8]):** clock rule (kneel when the trailing team can't get the scores it needs: time after the kneels <= (scores needed - 1) x 35 s), 4th-down go +0.7 logit for offenses down 9-16 in Q4 before 5:00 (go rate 0.347 -> 0.445, real 0.466), completion +0.25 logit for offenses down 9+ in Q4 (fit to yards per drive), leader run residual 0 (no effect). With the shared factor 0.047, 2019-22: margin SD +7.8% -> -0.2%, blowouts +18% -> -2%, one-score -11% -> -5%, within-game covariance -3.4 -> +3.8 (real +4.7). 2023-24 overshoots (blowouts -16%). The props rule as coded flags most props: paired SEs are near zero, changes are small (slopes +-0.02, WR yards bias up to +0.6, QB +2.2 on 2023-24). Still open: leading 1-8 in the last 5:00 scores 1.43-1.50 points per drive vs real 0.89-1.28.
- **Catch-up tally fix (2026-12-05):** the first catch-up report counted a sim drive as a TD only when the scoring play started inside the 20 (understating sim TD rates per cell) and left out kneel-only drives; both fixed, report regenerated.
- **v2.2 catch-up refit (2026-12-05, `diagnostics/pbp_stage3_cu_eval.md`, `diagnostics/stage3/cu_grid/`):** CU[8] overshot 2023-24 (completion boost fit on 2019-22 only). Grid weighted to 2023-24 (logged, shared factor 0.047): candidate CU[12] = 20 s per score, completion +0.10, go +0.7, leader run residual 0.5 (it does set leaders' pass share up 9+: 0.18 -> 0.12, real 0.11-0.14; it never applied to 1-8 leads by design). 200 sims: margin SD +7.8% -> +3.7% (2019-22), +2.5% -> -1.4% (2023-24); blowouts +18% -> +7%, +0% -> -9% (real 2023-24 blowout rate SE is about 9% relative). New props rule (bias > 1 yard, slope > 0.03): no yardage prop fails; WR1 / WR2 / TE1 catch-rate slopes move 0.03-0.05 on 2023-24 (bootstrap SE 0.05-0.06).
- **Leading 1-8 in the last 5:00 (open):** 1.47-1.54 points per drive vs real 0.89-1.28; sim leaders go for it on 4th down at 0.15-0.16 vs 0.09 real and run 3.0 plays per drive vs 2.4. Pass share is right (0.25 vs 0.23-0.25).
- **Red zone after the TD-count fix (2026-12-05):** no TD gap (TD per drive 0.226 vs 0.219 and 0.206 vs 0.208; TD per red-zone trip 0.555 vs 0.566 and 0.538 vs 0.555). The FG excess (0.159 vs 0.146-0.151 per drive) is not in the red zone (FG per trip 0.276 vs 0.296); it comes from drives stalling at 21-40. Red-zone trips ending in neither score are 1.26-1.36x real.
- **[Superseded 2026-12-06 by the priorities at the top]** **Queue (user 2026-12-05):** drives per team-game ~0.4 short (10.57 vs 10.97, 10.70 vs 11.06), ahead of the teammate over-credit.
- **Adopted (user 2026-12-05):** catch-up CU[12] -> config [catch_up]; props rule = bias further from zero by > 1 yard (receptions 0.1, catch rate 0.01) or slope worse by > 0.03 and > 1 bootstrap SE (CU[12] passes all). 2a (red-zone end-zone throws) dropped. Order: drive shortfall, one 4th-down decision audit (go / FG / punt by field position, score, time: the lead 1-8 cell, the 21-40 FG excess and the trailing-team term together), then long-play (b) tail-only air shift and (c) no live run compression, then teammate over-credit.
- **Drives vs 2025+ (2026-12-05):** real 2025+ 10.68 per team-game (2025 10.52, 2026 10.91; 2019-24 10.92, season SD 0.17); v2.2 sim 10.59 / 10.72. Within tolerance, no drive fix (the 0.4 gap was against 2019-24, older kickoff rules).
- **4th-down audit (2026-12-05, `diagnostics/pbp_stage3_fourth_audit.md`):** 160 cells (zone x to go x score x time), 92 with real n >= 40, 27 flagged > 2 SE. Sim goes for it more (1.46 vs 1.33 per team-game), mostly 4th-and-3+ at 41-60 when ahead or in Q3 (real ~0) and long 4th downs inside the 20 when ahead; less on 4th-and-short at midfield trailing in H1 (0.53 vs 0.77). The 21-40 FG excess is not a decision gap: FG share of 4th-and-3+ at 21-40 is equal (0.73 vs 0.73); the sim reaches more 4th-and-3+ at 21-60 (2.78 vs 2.49 per team-game) and fewer 4th-and-short in its own half (0.30 vs 0.43): a 3rd-down / drive progression issue.
- **4th-down model needs a score x time x distance interaction (user 2026-12-05)** so the patch table (config [fourth_down_patch], 27 cells) can be removed; refit the fourth_down coefficients with those interactions, then drop the table.
- **[Resolved: v2.2 shipped as `pbp-forward-v2.2` / `-v2.2.1`]** **Plan (user 2026-12-05):** v2.2 = shared factor + CU[12] + 4th-down table (if it passes pre-holdout) + catch-rate fix; then one 2025-26 holdout check (report only; long-run TD targets used 2025-26 at half weight, so long-play / yardage results there are not fully out of sample), then freeze v2.2. After the freeze, everything (third-down / drive progression, long-play (b) and (c), teammate over-credit, drive-clock fix if still needed) goes to v2.3, judged on 2026 games played after the v2.2 freeze, not on 2025-26 again.
- **4th-down patch result (2026-12-05, `diagnostics/pbp_stage3_f4p_eval.md`):** 27 cells / 33 shifts (26 go, 7 FG), 4 at the +-1.5 cap; flagged cells 27 -> 5, go 1.46 -> 1.41 per team-game (real 1.33). Margins and key numbers unchanged (|margin| = 3: 0.103 vs real 0.147 / 0.105 vs 0.123, so late go-for-its are not the 3-point shortfall). One prop fails the rule: WR3 catch-rate slope 2019-22 0.79 -> 0.65 (SE 0.09). Held out of v2.2 until re-judged with the catch-rate fix.
- **Catch rate (2026-12-05):** the engine has no player-level completion term (completion = slot group, air yards, pressure, coverage, team / QB terms; engine3 only picks the target). Slopes 2019-24 (v2.2 run, 200 sims): WR1 1.04, WR2 0.70, WR3 0.61, TE1 0.26, RB1 0.38, RB2 -0.29 (SE ~0.2); the sim spreads every slot's mean catch rate equally (SD 0.027-0.032) through the team / QB completion term, real catch rates respond to it strongly for WR1 and little for TE / RB. Within-slot volume splits show no significant volume effect (SE 0.25-0.3). RB catch rate biased low (0.734 vs 0.770-0.780).
- **v2.2 decisions (user 2026-12-05):** 4th-down patch table dropped from v2.2 (fixed decisions 27 -> 5 off cells, but not margins / key numbers / props; 4 cells at the cap point to the base model); CU[12]'s +0.7 trailing go term stays. Props rule amended for multiple checks: a screen hit (bias > 1 yard / 0.1 rec / 0.01 catch rate, slope > 0.03) fails only if worse by > 2 SE, or in both eras, or with a plausible mechanism. Re-judged: the patch's WR3 catch-rate slope (2019-22, 1.6 SE, one era) no longer fails; its WR2 catch-rate slope is minor in both eras (0.64 -> 0.61, 0.85 -> 0.77) and would fail.

- **Catch-rate fix (2026-12-05, `diagnostics/pbp_stage3_cr{1,2,3}_eval.md`):** v2.2 takes cr2 = slot-group completion intercepts (config [catch_rate]). RB catch-rate bias -0.03 to -0.06 -> -0.02 to +0.01; RB receptions bias 2019-22 -0.07 / -0.05 -> +0.03 / +0.02, 2023-24 -0.02 / +0.05 -> +0.09 / +0.10 (within 0.1). Scaling (cr1 / cr3) fails: QB1 passing-yards slope 1.11 -> 1.19 / 1.17 on 2019-22 (> 2 SE, mechanism: smaller QB spread on TE / RB targets). Catch-rate slopes (TE1 / RB / WR2-3 below 1) are not fixed by intercepts: v2.3 player catch-skill term. Same-game QB1 vs slot correlations unchanged by any variant (sim below real residual correlations for every slot, e.g. WR1 receptions 0.28 vs 0.36, RB2 0.07 vs 0.15).

- **[Superseded 2026-12-06 by walk-forward props rule v2.x, `props_rule_v2.py`; v1 kept as history]** **Props rule, final (user 2026-12-05; no further changes for v2.2 / v2.3; `src/nflsim/pbp_stage3/props_rule.py`, `diagnostics/pbp_stage3_props_rule.md`):** screen = bias further from zero by > 1 yard (0.1 receptions, 0.01 catch rate) or slope further from 1 by > 0.03 on pooled 2019-24; a screen hit fails if worse by > 2 SE pooled, or > 1 SE in each era, or with a plausible mechanism. Re-judged: CU[12] pass (no screen hits), 4th-down table pass (was: WR2 catch-rate fail; stays dropped by decision), cr1 / cr3 fail (QB1 passing-yards slope, > 2 SE + mechanism), cr2 pass (was: TE1 catch-rate fail under the both-eras reading).

## [Superseded by "v2.3 order" below] v2.3 (after the v2.2 freeze; judged on 2026 games played after the freeze; order set by the user 2026-12-05)
1. **Same-game correlation, measurement first:** real QB-vs-slot correlations from residuals against a pregame expectation that does not share the sim's errors (e.g. market-implied team totals), then compare with the sim's within-game correlations by slot (v2.2: sim below real for every slot, e.g. WR1 receptions 0.28 vs 0.36, RB2 0.07 vs 0.15, measured on sim residuals). If the sim is still too weak, propose a fix.
2. **Joint refit: slot-group scaling of the team / QB completion term with the overall QB term strength** (cr1 failed because WR targets did not pick up the QB effect the scaling removed), together with the player catch-skill term.
3. **3-point shortfall:** |final margin| = 3 in 0.103 vs 0.147 (2019-22), 0.105 vs 0.123 (2023-24); late go-for-its ruled out; too many 7-point finals (2019-22, 0.083 vs 0.067) and 10-point finals (2023-24, 0.055 vs 0.036): late scoring around 7-point leads, then OT outcomes and last-possession FGs.
4. 4th-down score x time x distance interaction model (replacing the dropped patch table), third downs / drive progression (21-40 FG excess), long-play (b) tail-only air shift and (c) no live run compression, teammate over-credit, drive-clock fix if still needed.

## v2.2 holdout (2025 + 2026 through week 13, 465 games; 2026-12-05; report only, `diagnostics/pbp_stage3_holdout.md`)
- Margins: v2.2 better than v2.1 (margin SD +3% vs +7% of real, total SD -2% vs -5%, one-score -9% vs -12%); blowouts -10%, OT -30% (2026 alone -40%, outside the 35% tolerance, both versions).
- 3-point finals 0.106 vs real 0.166 (bigger gap than pre-holdout); 6 and 10 too common (v2.3 item 3).
- **QB1 passing yards: bias +5.7 (v2.1) -> +7.3 (v2.2), slope 1.02 -> 1.08: fails the final props rule (> 2 SE pooled; mechanism: cr2's WR intercept +0.04 raises completions, holdout WR catch rates already over in v2.1).** Same direction pre-holdout on 2023-24 (+0.8 -> +3.6).
- Level shift in 2025-26, both versions: team targets +1.6 per team-game, RB1 rush attempts -2.4, RB1 rushing yards -11 to -12 (2023-24: -4.4) -> the sim passes too much vs 2025-26.
- RB2 receptions (user flag, +0.10 on 2023-24): holdout +0.15 (v2.1) -> +0.20 (v2.2), over the 0.1 limit; from targets (RB2 +0.3 per game) more than catch rate (RB2 catch rate still -0.027). RB1 receptions improved -0.28 -> -0.19. WR1 receptions -0.33, WR3 +0.28 (targets -0.65 / +0.36): slot target split, both versions.
- **v2.2 = shared factor 0.047 + CU[12] (user 2026-12-05, option 3; cr2 and the catch-rate fix -> v2.3).** Candidate checked once on the holdout (`diagnostics/pbp_stage3_holdout_plain_av_dir_pm_gs4_cu12_rs.md`): no failure under the final props rule (one minor screen hit, WR1 catch-rate slope, not significant). Margins as with cr2 (margin SD +3% vs v2.1 +7%, total SD -2%, one-score -10%, blowouts -11%, OT -31%); QB1 passing yards +5.7 -> +6.2; RB2 receptions +0.15 -> +0.16 (over the 0.1 limit in both versions).
- **Drift check (2026-12-05), sim - real by season 2019-26 (pre-holdout runs + holdout v2.1):** league pass rate within 0.01 every season, plays within 0.3 (no run/pass-mix or pace drift). Drifting: targets per pass attempt (targets bias 0.0 / -0.5 / -0.9 2019-21 -> +1.0 / +1.8 / +1.9 / +1.5 2023-26 while pass attempts stay within 1: more untargeted attempts in real games) and RB1 carry share (RB1 carries -0.3 to -0.8 through 2024, -2.0 / -2.7 in 2025-26 with team designed runs near right). QB1 passing yards: no trend (-11.6 to +8.3 by season).

## v2.3 order (user 2026-12-05, replaces the order above)
1. Same-game correlation: measurement first (real residuals vs market-implied team totals), then a fix if the sim is still too weak.
2. Run/pass era drift if the live refit does not fix it (per the drift check: targets per attempt and RB1 carry share, not the league mix), plus the WR1 / WR3 target split (holdout WR1 -0.65 / WR3 +0.36 targets per game).
3. 3-point shortfall (holdout: 0.105 vs 0.166).
4. Joint refit: slot-group scaling with the overall QB term strength, player catch skill, catch-rate intercepts (cr2 moved here).
5. Overtime frequency (holdout -31%, 2026 alone -40%).
6. Then: 4th-down interaction model, third downs, long-play (b) / (c), teammate over-credit, drive-clock fix if needed.
- **V1 target counting fix (2026-12-06):** fails the props rule on WR2 catch rate only. The user exempted it as a bug fix: every bettable stat is bit-identical, and only the target tally changes. See `docs/props_rule_exemptions.md` (E1). The rule itself stays frozen. The props-rule baseline is now v2.2 + V1. Not deployed.
- **v2.3 step 2 catch-rate fix: TRIED AND FAILED, STOPPED (user 2026-12-06; no next step planned; rule unchanged).** Tried: C1 = slot-group completion intercepts refit under correct target counting; C2 = throwaway-rate shift + the same intercepts (the original cr2 values were not retried: they were fit on leak-deflated catch rates). Both FAIL the frozen props rule on 2019-24. QB1 passing yards bias goes from -2.2 to -6.9 / -6.0 (> 2 SE), and WR1 receiving yards are worse by > 1 SE in each era. Walk-forward 2026 weeks 1-13 (values fit on 2025) improves: WR catch rate +0.032 -> +0.005, QB1 passing yards +2.4 -> -0.1. **Era disagreement:** in-sample 2019-24 the sim already under-predicts QB1 passing yards (-2.2), while every forward sample over-predicts (2025 +8.7, 2026 +2.4, backtest weeks 7-11 +9.2). Lowering completions on WR / TE targets fixes catch rate and forward passing yards, but worsens passing yards on 2019-24. The rule judges on 2019-24, so no completion-level fix can pass while the eras disagree. C2's throwaway shift matched untargeted throws but barely moved catch rate (a removed throwaway becomes an ordinary throw). Engine option `ta` and the [catch_rate_v23] values stay in the code / config, off by default, unused. `docs/v23_catch_rate_plan.md` Result.
- **QB rushes still too high (2026-12-06, QB-yards ladder):** QB1 rush attempts, scrambles included, per game: sim 4.2 vs real 3.3 (2026) / 3.8 (2025), even after the per-QB scramble model (which cuts about 0.33; lad3 4.5 -> lad4 4.2). Each scramble the model removes becomes a throw (+0.33 pass attempts, +2.3 QB1 passing yards). Not fixed; `diagnostics/pbp_qb_yards_ladder.md`.
- **QB1 passing yards / completions / YAC (2026-12-06):** the slot YAC shift is the main v1 -> v2.1 passing-yards increase (+6.5 / +6.6). Completions are over in every forward sample. The era analysis is in `docs/era_decision.md` Part 2. A joint fix (completions + YAC refit) is planned only after the user's era decision.
- Minor (reporting): `diagnostics/pbp_v23_untargeted_eval.md`'s slot-bias table is labelled "holdout 2025-26", but 2026 rows have no participation data (played = none), so it is 2025 only (n = 564). Catch-rate and team tables are unaffected. Step 2's report uses all slot rows for 2026 and labels it.


## Blind 2026 test (2026-12-06, report only)
- Minor (found after the lock, predictions not re-run): blind.py's team summary read the engine's `designed_runs`
  column, which the engine leaves at 0, so the locked games files' "plays" / "designed_runs" are wrong. The game
  report uses rush attempts (scrambles and kneels included) instead. Fix in blind.py before any later blind run.
- Props report: 1,218 closing player-markets had no locked prediction (player in a shared overflow slot or not in
  the depth chart) and 553 had no player id match; these are excluded, not priced.
- **Availability input bug (fixed for the blind v2 lock, 2026-12-06):** 2025+ roles come from depth-chart snapshots
  that keep reserve-list (IR / PUP / suspended) players; the injury report never lists them, so only Out / Doubtful
  was filtered. 2026 weeks 1-13: 395 projected player-games should have been ruled out (241 IR, 86 game-day inactive,
  20 PUP, 15 Out / Doubtful in week 13 because roles.parquet predates the week-13 final reports). Fix:
  stage3/roster_status.py (2026 only, data join only). **Still affected:** the 2025-26 holdout check (2025 has no
  weekly roster file on disk), and any live forward run that reads processed/roles.parquet for 2025+ games (forward
  v2 / v2.1 on the server; not inspected). **[Live part resolved 2026-12-06: avail2 tags.]** Game-day inactives were never used in 2019-24 either (absorbed by the
  fitted surprise-inactive rate), so using them in 2026 is slightly more information than the backtests had.
- Run/pass mix, weeks 7-11: like-for-like pass rate (dropbacks / (dropbacks + designed runs)) sim 0.614 vs real 0.593;
  2026 weeks 1-13 0.613 vs 0.599; 2026 season v2.1 +0.012, 2025 +0.008 (the earlier "within 0.01" rounded 2026 down).
- **Holdout re-checked with corrected availability (2026-12-06, report only):** 2025 had the same reserve-list gap
  (2,487 role rows dropped: 1,539 reserve, 834 inactive). Option 3 (v2.2 = gs4 + CU[12]) still has no failure; cr2
  still fails (QB1 pass yds +6.10 -> +7.32 vs v2.1). The RB2 receptions flag disappears (+0.157 -> +0.006); RB1 rush
  yds -11.3 -> -7.4; WR1 rec yds -4.5 -> +0.4. diagnostics/pbp_stage3_holdout*_avfix.md.
- **[Resolved 2026-12-06 16:01 UTC: avail2 tags live]** **Live forward v2 / v2.1 (server, inspected 2026-12-06, nothing changed):** both read processed/roles.parquet via
  players.build_roles, so they carry the same ghosts: 96 for week 13's unplayed games (11 in RB1-2 / WR1-3 / TE1),
  99 for week 14. No v2 / v2.1 prediction has been written yet; first runs today (v2 14:00, v2.1 15:00 UTC).
- Receiving, weeks 7-11 v2: targets per attempt still too high (model 0.43 untargeted attempts per team-game vs real
  1.19); team pass attempts +1.5, receiving yards +11.7 per team-game.
- **Forward jobs `--dry-run` (minor, user 2026-12-06):** the dry run skips the data refresh / fresh fetch, so on Saturdays
  its injury-final check reads the stale local file and posts a false "Saturday skipped" Discord alert (happened once,
  2026-12-06 09:04 UTC). Fix in a later tag: --dry-run fetches fresh rosters + injuries exactly like the real run
  (live_avail.prepare into a scratch data dir) and never alerts.
- **Live avail rule, Tuesday runs (open, 2026-12-06):** statuses carried forward to a week without published roster rows
  are every non-ACT status except INA (8 of 107 week-14 exclusions are DEV / CUT, all rank-9 fringe players); the user
  wants reserve lists only. 10 reserve-list players look set to return (R48 / practising) and would stay excluded
  until their new week's roster row appears.
- **nfl.scoreizi.com freshness (user 2026-12-06, not now):** find out what the site currently shows (model version, data
  date) and whether it is stale. Known so far: root Docker app from /root/nflsim/nfl-sim (main d65c6a1), mounts only
  data/, reports/ and .env, root cron refresh 11:00 daily; it does not read the v2 / v2.1 forward outputs. Read-only
  check as root.
- **slot_ranks tie order (minor, 2026-12-06):** pbp_engine/fit.slot_ranks closes up depth-chart ranks with an
  ordinal rank after a non-stable sort, so tied ranks (26 team-game groups in 2023, 46 in 2024) take the file's row
  order; reordering the roles file moved 69 targets / 14 rushes in 2023-24 (WR4 <-> WR5, RB2 <-> RB3). Fix later with a
  stable tie-break (player_id); changes fitted values slightly, so only in a new fit.
- (2026-12-06, found building Phase A) `pass_mix.calls()` builds the backtest `[pass_mix]` fit from the LIVE engine
  config (fit 2023-25) and 2019-24 plays, so that backtest section is not clean of 2023-25. Minor (one sigma); the
  walk-forward splits use their own engine config and F only. Default path left unchanged.
