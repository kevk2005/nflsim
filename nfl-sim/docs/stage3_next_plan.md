# Stage 3 next items: availability -> Dirichlet -> pass/run mix (plan, 2026-12-05, approved 2026-12-05)

All on stage3-qb in src/nflsim/pbp_stage3/; frozen v1 / v2 code, tags and server jobs untouched (the fingerprints
would catch a change). Each item: fit 2019-22, check 2023-24, screen re-measure (control + QB-change samples,
200 sims, common seeds) against the current plain model, report, stop for OK. Judged by VR toward 1, CRPS by the
one-SE rule, calibration slopes (flag < 0.85), anytime-TD tables, and team points / totals within their checks.
Final mode (re-solved anchors) once per adopted item.

## 1. Non-QB availability (RB1-2, WR1-3, TE1)

Why: games where RB1 was inactive or under 35% of snaps (12-17% of team-games) carry 46-60% of the RB1
carry-share excess error; affected-game RB1 carry-share VR 9.95 vs 2.79 in normal games.

a. Pre-game, backtests on the final injury report: Out / Doubtful already leave their slots. New: Questionable
   slot players active per sim with P(active | group, practice status) ([q_active], fit 2019-22, already used by
   v2 Saturday); a small P(inactive | no designation) per slot group for surprise inactives (fit 2019-22).
b. In-game exits: from participation data, an exit = a slot player whose snaps stop early (under 35% of the team's
   offensive snaps) and who is listed with an injury the next week or does not play it. Hazard per offensive snap
   by position group, constant through the game (checked against exit timing by quarter). In engine3, each sim
   draws an exit play per slot player; after it, his touch shares and on-field weight are zeroed and the rest
   renormalized (the hook already does this for missing slots). QB exits stay as v1 has them.
c. Exit games and the games he missed leave the walk-forward snap-share history (a 20% injury game no longer
   lowers his share). Report exit counts and causes (injury listed / missed next week / neither).
Checks: affected-game VR down, normal-game VR unchanged, RB1/RB2 means and anytime-TD tables, teammates' shares
in the exit sims vs real games where the player exited.

## 2. Per-game share variation (Dirichlet)

Remaining width in normal games: RB carry-share VR 2.5-2.8, target shares 1.5-2.0.
- Per sim at kickoff: shares ~ Dirichlet(alpha x walk-forward shares), one concentration alpha per kind x group
  (RB carries; RB / WR / TE targets); the drawn/base ratio scales the player in all four situation buckets.
- Fit by Dirichlet-multinomial likelihood on 2019-22 real touch counts given the walk-forward shares, games where
  the player played throughout (exit games excluded, so availability is not counted twice). No sims; check the
  likelihood on 2023-24 against the plain multinomial.
- Means are unchanged by construction; checks as above plus share VRs near 1.

## 3. Pass/run mix

Team dropbacks VR 1.5-1.8 (per-game spread too narrow) while designed-run counts have calibration slope
0.78-0.85 (means spread too much across games): two parts.
- Per sim at kickoff, a team pass-rate shift on the logit scale ~ N(0, sigma^2), sigma fit on 2019-22 from the
  residual variance of neutral-situation pass rate around its expectation, minus binomial noise.
- A shrink factor on the team pass-tendency term (as run_k did for run yards), fit by calibration slope on
  2019-22.
- Anchors re-solved; team points, plays and pass / rush yards within their checks.
- Then recheck the Stage 2 game-level checks (margin SD, total SD, blowout rate, one-score rate, OT rate): the
  kickoff pass-rate shift must not double-count game script (user 2026-12-05).

## Estimates

Build plus screen per item about half a day; each screen re-measure about 5 min (measured 4 min 41 s for the TD
fix), each final-mode run about 15-20 min (will ask first if over 20). Runs use a hard stop at 1.5x the estimate.

## Forward track

Any adopted item reaches the forward track only as a new tag (v2.1 or later), run separately from v2, with the
fresh-data test passing before the freeze.

## As built (2026-12-05)

- Item 1: exits use a 60% window (not 35%); fits leave out COVID-list player-games; the share calibration is refit
  on full-availability team-games ([usage_calibration_av]); replacement redistribution (user-approved) with QB
  shares held fixed and RB1 / RB2 replace shares apart. 1c (exit games out of the snap-share history) not built.
  Reports: diagnostics/pbp_stage3_availability_screen.md, diagnostics/pbp_stage3_k1_retest.md (K1 stays 80).
- Item 2: one concentration per kind x slot class (not per group: the class fits differ about 4x); gamma
  multipliers with a per-team mean correction. Report: diagnostics/pbp_stage3_share_noise_screen.md.
