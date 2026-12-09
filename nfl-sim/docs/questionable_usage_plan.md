# Questionable-player usage multiplier: plan (user 2026-12-09; plan only, nothing built or run)

## Why
`diagnostics/pbp_questionable_model.md`: WR / RB / TE players listed **Questionable who then play** get less work than
their usual, relative to unlisted players. Each is a ratio to the player's last 6 active games, 2022-25, 959
player-games:
- snap share 0.94x vs 1.08x (difference -0.14, SE 0.02);
- targets 0.97x vs 1.19x (-0.22, SE 0.04);
- carries 0.78x vs 1.05x (-0.27, SE 0.06).

Today the sim gives a Questionable player his full share whenever he's active:
- Saturday mode keeps him active with P = `[q_active]` and then gives him the full share;
- the rule's split runs and Tuesday runs keep him in his slot at full share.

2026 to date (135) shows the shortfall only for snaps (-0.08, SE 0.06). It's reported, not used to choose.

## Variants (at most 2, fixed now)
Both act only on slot players listed **Questionable on the final report** that week, and only on that player's shares
(the sim's "active" logic is untouched).
- **U1, one multiplier per kind:** the player's carry shares (all 4 buckets) x m_car, target shares x m_tgt, and
  on-field multiplier x m_snap.
- **U2, U1 by final practice status:** the same three multipliers per final practice status (DNP / limited / full), each
  shrunk toward U1's value with K = 50 player-games. That's 9 numbers instead of 3.

For both, the freed share goes to the team's other tracked slots in proportion to their current shares (bucket by
bucket, each bucket's total unchanged), as in the TD variant A rescale. Team totals and the untracked-slot rate don't
move.

**Fit (walk-forward, per split, data only):**
- m = (Questionable ratio) / (control ratio), computed exactly as the report's usage table but only on the split's fit
  seasons F = s-3 .. s-1, regular season, players who played.
- Control = WR / RB / TE not on the report that week, same position group. Simplification noted in the report: by
  position group, not the same slot.
- Nothing from season s or later. Written to `diagnostics/stage3/wf/<s>/fit/q_usage.json`, no config change.
- The 2024 split's F = 2021-23 includes 2021: kept, because this isn't the availability calibration (the one
  documented exclusion). The plan says so before any run.

## Judged by
1. **Props rule v2.4, unchanged:** pooled 2024-25 plus each season, baseline `plain_av_dir_pm_gs4_cu12_tf` vs `_qu1` /
   `_qu2`.
   - **Baselines re-run alongside each candidate.** The 2025 split always runs with `NFLSIM_S3_ROLES =
     data/processed/wf/stage3_roles_status_ho_2025.parquet` (the rule's standard table; see `pbp_td_variant_a.md`).
   - **Plausible mechanisms, entered now, before any run:** share moves from Questionable starters to their backups,
     so: WR3_rec, WR3_rec_yds, RB2_rush_yds, TE1_rec, TE1_rec_yds (TE1 gains when a WR is limited). A screen hit on
     any of these fails.
   - U2 is judged only if U1 passes, and U2 must also pass the rule.
2. **Targeted check (report only):** for Questionable slot players who played (2024-25), the bias of targets,
   receptions, receiving yards, carries and rushing yards, baseline vs candidate. Plus the same for their teammates in
   those team-games (where the share went).
3. **Scoreboard (report only):** the 2026 props scoreboard (2026 split, `blind.py` Phase B path, closing lines), for
   props of Questionable players and their teammates. Win rate vs base and log loss vs market, baseline vs candidate.
   It's a final look and is never used to accept or reject.

## Adoption (set now)
- U1 is adopted for a later forward version only if it passes the rule and the targeted check shows the Questionable
  players' bias moves toward 0 by more than 1 SE pooled.
- U2 replaces U1 only if it also passes and its targeted-check bias is closer to 0 than U1's by more than 1 SE.
- Adoption is a separate decision by Kevin; nothing goes live from this plan.

## Risks
- **Selection:** "played" includes players with very few snaps (about 22% of played Questionable players had under 10
  offensive snaps in 2025). The multiplier is fit on all who played, which is what the sim needs when it makes him
  active.
- **Overlap with `[q_active]`:** Saturday mode already removes him in some sims. The multiplier applies only in sims
  where he's active, so there's no double counting.
- **Small cells (U2):** DNP-then-played is about 110 player-games across 2022-25. Hence the shrinkage and the 1-SE
  rule.
- **2026 doesn't show it** for targets / carries (small n). The final look may disagree; it decides nothing.

## Runtime (estimate)
Fit: under 1 min per split. Screen runs: U1 on 2024 / 2025 / 2026 with paired baselines, about 12 min; U2 the same
again if U1 passes. Scoreboard pass: about 5 min. Code: one module (`pbp_stage3/q_usage.py`) plus the remeasure token,
the same pattern as `td_gla`, about 1 h. No server use.
