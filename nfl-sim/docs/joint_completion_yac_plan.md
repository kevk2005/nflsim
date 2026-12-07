# Joint fix: completion reduction + slot YAC-shift refit: plan (written 2026-12-06; no runs yet)

Judged under **props rule v2.4** (`props_rule_v2.py`; v2 as first written judged walk-forward 2023-25): walk-forward
**2024-25** (the 2023 split cannot be built, see `docs/era_decision.md` rule v2.4), each season fit only on its 3 prior
seasons; 2026 is a final look only. Baseline = v2.2 + V1 (target counting fix, exemption E1), rebuilt
walk-forward. Background: `docs/era_decision.md` Part 2, `diagnostics/pbp_qb_yards_ladder.md`. Nothing is tagged or
deployed.

## Phase A: walk-forward infrastructure
Rule v2 needs this before it can judge anything. It is shared by every later fix.

Per split s = 2023, 2024, 2025, plus the 2026 final look; fit seasons F = s-3 .. s-1.

1. **Engine config** `config/holdout/pbp_engine_<s>.toml` (`pbp_engine.fit --as-of <s>-09-01`, about 1 min each).
   - New: 2023 (fit 2020-22) and 2024 (fit 2021-23). 2025 and 2026 exist.
   - **All four also need the Stage 2 tuned sections refit on F:** `[team_ratings]`, `[team_tendencies]`,
     `[team_terms.*]` (tuned on 2019-24 today, even in the 2025 holdout config). For 2023 / 2024 that is a leak.
   - 2026's `[kickoff]` section uses 2025 only, which is fine.
   - The tuning runtime is not known yet; it is measured first.
2. **Stage 2 holdout prep for s:** walk-forward ratings and tendencies per game, as the 2025 / 2026 holdouts.
   - Roles: the corrected table for 2025-26.
   - 2023-24 depth charts predate the snapshot "ghost" problem, which was 2025+ only; this is checked on the way.
3. **Stage 3 calibrations refit on F**, written to `config/walkforward/pbp_stage3_<s>.toml` with fit_date and seasons:
   - shares / snap slots / buckets;
   - `[usage_calibration]` and `[usage_calibration_av]`;
   - **`[ypt_calibration]` (YAC shift)**;
   - `[qb_scramble]`, `[qb_c_walk]`, `[run_ypc_shrink]`, `[goal_line_usage]`, `[td_calibration]`, `[q_active]`;
   - `[availability]`, `[share_noise]`, `[pass_mix]`;
   - `[shared_game_factor]`, `[catch_up]`.
   Code work: each fitter gets a seasons argument and an output path. remeasure / engine3 read the split's file when
   `NFLSIM_S3_HOLDOUT=<s>`. Several fits need screen runs on F in order (shares, then calibration, then YAC, then run
   shrink, then TD, then shared factor and catch-up): about 6 runs on 3 seasons per split.
   - **Open (user):** availability leaves out 2021 (COVID lists). With 3 prior seasons, the 2023 and 2024 splits would
     have only 2 seasons for it. Options: keep the exclusion, or use 2021 for those two splits only.
4. **Baseline run** v2.2 + V1 per split, plus a manifest
   `{"season", "engine_fit_seasons", "stage3_fit_seasons"}`. Rule v2 refuses anything else.
5. **Step 0 diagnosis** (measurements only, no fit), per split:
   - completion % per attempt and per target (WR / TE / RB);
   - yards per completion and untargeted throws;
   - each **in sample** (F) vs **forward** (s).
   Earlier numbers suggest that in sample the per-attempt excess is about 0 and the WR per-target excess is +1.8 to
   +2.2 points, while forward both are larger. This tells us how much a fit on F can catch. It is reported before
   Phase B runs and does not change the variants below.

## Phase B: the joint fix (2 variants, designed together, values per split from F only)
Both variants change completions and refit the YAC shift on the same F, in this order:
1. fit the completion term on a run with the YAC shift **off**;
2. re-run F with the completion term on and the YAC shift off, and refit the YAC shift per slot group:
   real - sim yards per reception;
3. a check run with both on. If any group's catch rate or yards per reception moved by more than 0.005 / 0.05,
   do one more round (at most).

The YAC refit always sees the post-fix completions. That is the "designed together" part: fewer short completions
should mean a smaller YAC shift.

- **J1: slot-group completion intercepts + YAC refit.**
  - Completion-logit intercepts b_WR, b_TE, b_RB (engine3 `usage["cr"]["b"]`, the C1 form), fit to per-target catch
    rates on F.
  - Targets the WR excess that exists in every era, while RB (under) can move up.
- **J2 (replaced 2026-12-06, see below): J1 with recency-weighted fit seasons.**
  - Same terms, steps and YAC refit as J1. Each fit season's plays are weighted 1 / 2 / 4, oldest to newest
    (s-3 / s-2 / s-1), in the completion-intercept fit and in the YAC refit.
- *Original J2 (dropped before any Phase B run): one completion intercept for all throws + YAC refit.*
  - A single completion-logit shift fit to QB completions per attempt on F.
  - Simpler. It targets the per-attempt excess, which is the error that directly adds passing yards, and leaves the
    slot mix alone.
- Neither variant touches the scramble model or pass volume. QB rushes and 2019-22 volume are separate backlog items.
- Adoption: the simplest variant that passes rule v2, with a mechanism listed by hand before the runs (MECHANISM):
  - J1: catch-rate intercepts move RB receptions up (a mechanism for RB receptions / yards).
  - J2 (new): the same mechanism as J1.
  - Entered in `props_rule_v2.MECHANISM` (labels `J1`, `J2`; stats RB1 / RB2 receptions and receiving yards) on
    2026-12-06, before any Phase B run. Those RB receiving stats are not among the rule's judged stats, so the entry
    has no effect on a verdict today; it is recorded as planned.
  - If both fail: report and stop.

### Change to J2 (user, 2026-12-06, before any Phase B result)
- **What:** J2 = J1 with the fit seasons recency-weighted 1 / 2 / 4 (oldest to newest), replacing "one completion
  intercept for all throws".
- **Reason (user):** the in-sample per-attempt completion excess is about 0 (`docs/era_decision.md` Part 2), so a single
  intercept fit on F would find little. The forward excess comes from completion rates falling after the fit seasons.
  Weighting the newest fit season most lets the fit follow that trend.
- Recorded before step 0 and before any Phase B run; nothing was seen that bears on the choice.

## Report
- **Rule v2.4 verdict** for J1 and J2 vs the walk-forward baseline (2024-25 pooled and per season), with the
  report-only game-level section, plus the 2026 final
  look (reported only).
- **QB1 per game:** passing yards, attempts, completions, completion %, yards per completion.
- **Catch rate and YAC:** catch rate by slot group, and the refit YAC values per split next to today's 2019-22 /
  2019-24 values.
- **Props scoreboard:** 2026 weeks 1-7 against closing lines (`blind_eval backtest` props section).
  - Log loss vs market per market, and the receiving over/under side split against base rates
    (`v23_sidecheck`).
  - It uses the 2026 split's refit config. Because it is 2026 data, it is reported, never used to decide.
  - If the "props scoreboard script" from the user's earlier Parts 1-4 prompt (not received; to be resent) defines it
    differently, that version will be used.

## Runtime estimate (6 cores; ask before starting each phase)
| step | estimate |
|---|---|
| A1 engine fits (2 new) + Stage 2 retune x 4 splits | 3 min + **unknown tuning** (measured first; guess 5-15 min per split) |
| A2 holdout prep 2023, 2024 | ~10 min |
| A3 Stage 3 calibration chain: ~6 screen runs on 3 seasons x 4 splits, about 3 min each, + fits | ~80-100 min |
| A4 baseline per split (4) | ~16 min |
| A5 step 0 diagnosis | ~2 min |
| B fit, refit and check runs: 2 variants x 4 splits x ~3 runs, about 3 min each | ~70-80 min |
| B test-season runs: 2 variants x 4 seasons | ~30 min |
| props scoreboard backtests (2026 split refit config): baseline + 2 variants, 6 min each | ~18 min |
| **total compute** | **about 4.5-5.5 h**, plus the unknown Stage 2 tuning |

Code work is not included in the estimate: the fitter seasons arguments, per-split config files, engine3 / remeasure
reading them, the manifests, and the walk-forward tests.

Proposed order: build A for **one split (2025)** first, measuring its real runtime, then re-estimate before the other
three. The OK to start Phase A is the user's.
