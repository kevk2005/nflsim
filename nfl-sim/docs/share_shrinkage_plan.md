# Share shrinkage toward slot averages: plan (user 2026-12-09; plan only, nothing built or run)

## Why
- **The TD diagnosis** (`diagnostics/pbp_td_diagnosis_addendum.md`, section 5): within a slot, real outcomes follow
  the model's game-to-game differences in a player's share of team TDs only partly. 2024-25 ratios:
  - WR1 0.57x, WR2 0.73x, WR3 0.79x;
  - TE2+ 0.82x, other backups 0.76x (SE 0.09), RB1 0.64x;
  - RB2 0.99x and TE1 0.96x are about right.
  - Team scoring isn't the problem: outcomes follow it as strongly or more.
- **The likely cause** is the player-share estimate in `usage.estimate`. The live model is "plain": the overall share
  is shrunk to a snap-based prior with K1 = 20 (carries) / 80 (targets) team touches, and the same share is used in
  every bucket. K1 was chosen on 2019-22 by who-got-each-touch log loss, which isn't the same as calibrated props.
- **Two smaller items** from the same diagnosis:
  - Because plain uses one share in every bucket, the model gives RBs their overall target share inside the 5 (RB1
    0.101 vs real 0.064, RB2 0.051 vs 0.024) and too few QB1 carries there (0.097 vs 0.124).
  - The `[td_calibration]` RB2 layer overshoots (RB2 actual / model 0.91 raw -> 1.12 calibrated, 2024-25; the same
    in 2026).

## Step 0: check where the noise sits (report only, before any variant)
- On each split's fit-season screens (`wf/<s>/fit/screen`, baseline `plain_av_dir_pm_gs4_cu12_tf`, F = s-3 .. s-1),
  per slot class (RB1 / RB2, WR1-3, TE1, TE2+), regress, within slot (deviations from the slot's mean):
  - actual targets and carries on the model's mean targets and carries (the touch part);
  - actual anytime TD on log touches and log TDs per touch (the efficiency part).
- If the touch slopes are within 1 SE of 1 for WRs (the worst TD class), the noise isn't in the touch shares.
  **Stop there and report, with no variant built**: the fix would be the per-touch efficiency estimates, which is a
  different plan.

## Variants (at most 2, fixed now)
- **S1, touch shares shrunk toward the slot average:** for each team-game and kind (carries, targets), each tracked
  slot's share becomes `slot mean + lambda_c x (share - slot mean)`, then the team's tracked total is rescaled to
  its old value. The untracked rate and overflow slots (RB3, WR5, TE3) don't change.
  - The slot mean = that slot's average share on the split's fit seasons.
  - lambda_c per slot class c (RB, WR, TE; QB1 carries untouched) = the Step-0 within-slot slope of actual on model
    touches, fit walk-forward on F only, clipped to [0, 1]. One number per class and kind: at most 6 numbers per
    split, no tuning on the test season.
  - Applied in the remeasure hook (token `_sh1`), like `_gla` / `_qu1`; the engine is unchanged.
- **S2, S1 plus goal-line allocation:**
  - In usage buckets 2 (short yardage / goal line) and 3 (red zone), target shares use the slot's bucket profile
    (`Prep.rho`, the bucketed model's per-slot bucket ratio, fit on F). That lowers RB targets and raises TE1 / WR1
    targets inside the 10.
  - QB1's bucket-2 carry share is set to its bucket profile; the difference is taken from the other carry slots in
    proportion.
  - For the anytime-TD readout only, the `[td_calibration]` RB2 layer isn't applied. The rule judges sims, which the
    layer never touches.
  - S2 is judged only if S1 passes the rule. If S1 fails, S2 isn't run.

## Judged by
1. **Props rule v2.4, unchanged:** pooled 2024-25 plus each season, baseline vs `_sh1` / `_sh2`.
   - Baselines re-run alongside each candidate, on the same roles table. The rule now refuses a pair whose table
     stamps differ; the 2025 split sets `NFLSIM_S3_ROLES = data/processed/wf/stage3_roles_status_ho_2025.parquet`.
   - **Plausible mechanisms, entered now, before any run:** shrinkage moves share from high-share to low-share slot
     players and changes each prop's spread, so WR1_rec, WR1_rec_yds, RB1_rush_yds, WR3_rec, WR3_rec_yds, TE1_rec,
     TE1_rec_yds, and for S2 RB1_rec, RB1_rec_yds, RB2_rec, RB2_rec_yds. A screen hit on any of these fails.
2. **Anytime TD (report only):** calibration by slot and probability bin, and within-slot flatness (addendum
   section 5), baseline vs candidate, 2024-25 and the 2026 final look. Log loss with SEs.
3. **Full props scoreboard (report only, every prop market, not just TD):** the 2026 split's props vs closing
   lines through the `blind.py` Phase B path: win rate vs base, log loss vs market, and CRPS. Shown by slot and
   market, baseline vs candidate. It's a final look and never accepts or rejects.

## Adoption (set now)
- S1 is a candidate for a later forward version only if it passes the rule and the TD within-slot ratios for WR1-3
  move toward 1 by more than 1 SE pooled.
- S2 replaces S1 only if it also passes and its inside-5 RB target and QB carry shares are closer to real than S1's.
- Adoption is a separate decision; nothing goes live from this plan. Rule v2.4 stays locked.

## Risks
- **Shrinkage also flattens real differences** (a true alpha WR1). The rule's slope rows catch it: WR1 receiving
  slopes are already about 0.83, so over-shrinking shows as slopes above 1.
- **Overlap with the share-noise layer** (`share_noise.py`, per-game share variation in the sims): S1 changes the
  predicted share, not the noise around it. The rule's spread rows (p10 / p90 coverage) cover the interaction.
- **Step 0 could point at efficiency, not touches.** In that case this plan stops, as stated.

## Runtime (estimate)
- Step 0: a few minutes.
- S1 with paired baselines on 3 splits: about 15-20 min. S2 the same again.
- Scoreboard pass: about 5 min.
- Code: one module plus the hook, about 1-2 h.
- No server use.
