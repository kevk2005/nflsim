# Era decision (decided 2026-12-06: walk-forward judging)

Created 2026-12-06 by Claude. The user asked for Part 2 to be added to "the era decision doc", but no such doc existed
in the repo, its branches or the notes. Part 1 is therefore a summary of the era question as the evidence stands
today. It is written by Claude and decides nothing. The frozen props rule is unchanged.

## Decision (user, 2026-12-06)
**Walk-forward judging.**
- Reason (user): the current rule's eras mix in-sample seasons (2023-24, inside the engine fit) with a different
  passing era (2019-22), as Part 2 shows.
- **Props rule v2** (`src/nflsim/pbp_stage3/props_rule_v2.py`, frozen at tag `props-rule-v2` before any fix is judged
  with it):
  - Candidate fixes are judged on pooled walk-forward seasons 2023, 2024 and 2025.
  - Each season is predicted by an engine **and** Stage 3 calibrations (the slot YAC shift included) fit only on its
    3 prior seasons (2023: 2020-22; 2024: 2021-23; 2025: 2022-24).
  - Thresholds, SE rules and stats are the same as v1. v1's "> 1 SE in each era" becomes "> 1 SE in each of 2023,
    2024 and 2025".
  - 2026 (fit on 2023-25) is a final look only: reported, never used to accept or reject.
  - Each season's outputs must carry a manifest recording the fit seasons; the rule refuses anything else
    (tests/test_props_rule_v2.py).
- The v1 rule file (`props_rule.py`) is unchanged, as history.
- cr2, C1 and C2 are not re-judged under v2 (user).
- **Rule v2.1** (user, 2026-12-06, before anything was judged; tag `props-rule-v2.1`): the availability calibration
  keeps its documented, pre-existing 2021 exclusion (COVID lists).
  - The 2023 split fits availability on 2020 and 2022; the 2024 split on 2022 and 2023.
  - The manifest check accepts exactly this one exclusion and nothing else.
  - Everything else in v2 is unchanged.
- **Rule v2.2** (user, 2026-12-06, before anything was judged; tag `props-rule-v2.2`): the 2025 split's engine
  kickoff tables use 2025 kickoffs. This is the documented 2026-12-03 exception: the 2025 kickoff rules have no
  earlier data.
  - The 2025 manifest lists `kickoff_fit_seasons = [2025]`; every other split must list its 3 prior seasons.
  - Kickoffs affect drive starts, not the passing / receiving props the rule judges.
- **Rule v2.3** (user, 2026-12-06, before anything was judged; tag `props-rule-v2.3`): the engine only models the
  2025 kickoff rules, so the 2023 and 2024 splits also use the 2025 kickoff tables (`kickoff_fit_seasons = [2025]`),
  as every 2019-24 screen run already did.
- **Run shrink** (user, same day): fit by **nested walk-forward**. Each of a split's fit seasons is simulated by an
  engine fit on its own 3 prior seasons, so k measures the out-of-sample shrink it exists for. Refit in sample
  (2022-24 on the 2022-24 engine) it was 0.93, against 0.25 out of sample on 2019-22 with the same method.
  - Same day (user): the hand-set v2.2 values (run-yards shrink, shared game factor, catch-up) are refit
    mechanically on each split's 3 prior seasons with their stated rules, not kept.
  - Superseded by rule v2.4 below: the nested fit cannot be built.
- **Rule v2.4** (user, 2026-12-06, before anything was judged; tag `props-rule-v2.4`, **locked**). After v2.4 the rule is **locked**: no changes before the joint fix is judged. If another data gap
  appears: report it and stop, no new exception.
  1. **2023 split dropped.** The engine's pressure / dropback models need `was_pressure`, which exists from 2023 only
     (2022 lacks it on sacks). An engine fit on 2020-22 has no pressure samples and the fit fails. The rule judges
     pooled 2024-25 and each of 2024 and 2025 ("> 1 SE in each" = each of 2024 and 2025). 2026 stays a final look.
  2. **Shared fixed constants** (user, 2026-12-06, resolving the two gaps below the same way). `[pass_mix]`,
     `[run_ypc_shrink]`, `[shared_game_factor]` and `[td_calibration]` use the **live v2.2 values**
     (`config/pbp_stage3.toml` at tag `pbp-forward-v2.2.1`), identical in the baseline and every candidate, in both
     splits, never refit: pass_mix k 1.0 / sigma 0.2007 (`[pass_mix_live]`), run shrink k 0.21, shared factor sd
     0.053 (`sd_live`), TD calibration RB2 [-0.3472, 0.9349]. Written by `walkforward.fix_sections`; the manifest and
     the rule check the values and source fit seasons (`FIXED_VALUES` / `FIXED_SECTIONS`).
     - **They are not walk-forward-clean.** pass_mix was fit on 2019-24 plays with the live engine (fit 2023-25). The
       shared factor's live value was fit on 2019-25. The 2019-22 constants (run shrink, TD calibration) were measured
       on simulations from an engine fit on 2022-24 with Stage 2 tuned on 2019-24.
     - **Why that is acceptable:** the rule judges baseline-vs-candidate differences; both sides use the same values;
       and the joint fix does not change these sections. Every rule report states this caveat
       (`props_rule_v2.CAVEAT`).
  3. **Game-level section** in every rule report (team points, margin SD, one-score and blowout rates, baseline vs
     candidate vs real). Report only.

### Which calibrations rule v2.4's constant policy covers (Claude, 2026-12-06)
Criterion: the calibration is fit by comparing **engine simulations** with real outcomes on the fit seasons, so an
engine fit on the same seasons makes the fit in-sample.

| calibration | in scope? | under v2.4 |
|---|---|---|
| `[run_ypc_shrink]` (run-yards shrink) | yes | **shared fixed constant**, live v2.2 k = 0.21 |
| `[shared_game_factor]` (game-total spread) | yes | **shared fixed constant**, live v2.2 sd = 0.053 |
| `[td_calibration]` (anytime TD) | yes | **shared fixed constant**, live v2.2 values (forward outputs only; the test path does not read it) |
| `[pass_mix]` (k = scale on the engine's team pass-tendency term; sigma = per-game residual around the engine's pass call) | yes: refit in sample on 2022-24, k comes out exactly 1.0000 | **shared fixed constant**, live v2.2 k 1.0 / sigma 0.2007 |
| `[ypt_calibration]` (slot YAC shift) | no: the per-completion shortfall exists inside the engine's fit window too (-0.28 yds per completion in 2023-24), so it corrects a structural shortfall; the joint fix refits it on F by design | refit on F |
| `[catch_up]` | no: it adds behaviour the engine lacks (kneels, lead run calls, go rates, trailing completions). Its original fit is pooled 2019-24, so it has no pre-test-season fit anyway | refit on F (mechanical, as decided) |
| `[usage_calibration]`, `[usage_calibration_av]` (share calibration; classification confirmed by the user) | no: they calibrate the Stage 3 share predictor, which is walk-forward per game, against real touches; no engine sims | refit on F |
| shares / buckets / snap slots, `[share_noise]`, `[goal_line_usage]`, `[qb_scramble]`, `[q_active]`, `[availability]`, `[qb_ratings]`, `[qb_c_walk]` | no: data-only fits of walk-forward predictors | refit on F |

### Two data gaps found while applying v2.4 (reported 2026-12-06; resolved by the user the same day: shared fixed constants, above)
1. **`[pass_mix]` has no clean pre-test-season fit.** Its original fit (`pass_mix.calls()`, default path) used the
   live engine config (fit 2023-25) and 2019-24 plays. That includes both test seasons.
2. **The original 2019-22 screen fits are not clean for the 2024 split.** The run-shrink 0.21, the shared factor
   0.047, `[td_calibration]` and the 2019-22 YAC shift were all measured on screen runs with
   `config/holdout/pbp_engine_2025.toml`: the play-level engine was fit on 2022-24 and Stage 2 was tuned on 2019-24.
   The data seasons are 2019-22, but the simulations used parameters learned from 2024 plays. For the 2025 split they
   are clean: every input is 2024 or earlier. (Claude earlier described 0.21 as "out of sample, before every test
   season". That holds for its data seasons, not for the engine that produced the sims.)

## Correction (2026-12-06, found while building Phase A)
Part 1 and Part 2 below say the 2019-24 screen runs use "the live engine config, fit on 2023-25". **That is wrong.**
`stage3/backtest.py` runs them on `config/holdout/pbp_engine_2025.toml`:
- the play-level engine is fit on **2022-24**;
- Stage 2 is tuned on 2019-24;
- the kickoff tables use 2025 kickoffs (the 2026-12-03 exception).

So the rule-v1 seasons inside the engine's fit window are **2022-24**, and 2019-21 are outside it. The measured
numbers stand, but the labels "2019-22 = outside" and "2023-24 = inside" should read: 2019-22 = mostly outside
(2022 inside), 2023-24 = inside. The decision's reason (in-sample seasons mixed with a different passing era) is
unaffected.

## Part 1: the question
Which seasons should engine fixes be fit on, and which should they be judged on?
- **Today:**
  - The frozen props rule judges on pooled 2019-24 screen runs, plus the two eras 2019-22 and 2023-24.
  - Stage 3 calibrations are fit on 2019-22 (backtest) or 2019-24 (live).
  - The holdout checks are 2025 (engine fit 2022-24) and 2026 (engine fit 2023-25).
- **Where the eras have disagreed:**
  - v2.3 step 2: catch-rate fixes C1 / C2 improved 2026 walk-forward but failed on 2019-24 QB1 passing yards
    (`docs/v23_catch_rate_plan.md`).
  - QB1 passing-yards bias is under on 2019-24 (v2.2 + V1 -2.2), but over in every forward sample: 2025 +8.7,
    2026 +2.4 anchored, backtest weeks 7-11 +9.2 unanchored.
- **A confound to keep in mind:** the 2019-24 screen runs use the live engine config, which is fit on 2023-25.
  - 2023-24 are therefore **inside** the engine's fit window.
  - 2019-22 are an earlier era **outside** it.
  - 2025 and 2026 holdout runs are true forward tests, each with its own earlier fit.
  - So "era" and "in sample vs out of sample" are mixed together in the rule's two eras.

## Part 2: completions and the slot YAC shift (2026-12-06; `diagnostics/pbp_qb_yards_ladder.md`)

### What each one is
- **Slot YAC shift** (Stage 3, added in v2). Yards added to the YAC of every completion, by target slot
  [WR1, WR2, WR3+, TE1, TE2+, RB/QB]. Completion rates are unchanged.
  - Backtest values `[ypt_calibration]`: fit on **2019-22**, [0.51, 0.73, 0.02, 0.46, 0, 0.21].
  - Live v2 / v2.1 / v2.2 values `[ypt_calibration_live]`: fit on **2019-24**, [0.76, 0.75, 0.35, 0.50, 0, 0.24].
    These are larger, mostly for WR1 and WR3+.
  - In the v1 -> v2.1 ladder it is the main source of the QB1 passing-yards increase: +6.5 yds (2025), +6.6 (2026
    weeks 7-11).
- **Completion excess.** Not a fitted Stage 3 term: it comes from the engine's completion model (fit with the engine
  window) and the target mix.

### By era: QB1 per game, sim - real (v2.1 path; 2019-24 anchored screen runs, 2025 / 2026 unanchored ladder runs)

| era | real completion % | completion % bias | yards per completion bias without YAC shift (plain0) | with 2019-22 YAC shift (lad3) | attempts bias (v2.1) | passing yards bias (v2.1) |
|---|---:|---:|---:|---:|---:|---:|
| 2019-22 (outside the engine fit window) | 64.6% | +0.9 pts | -0.31 | +0.03 | -0.97 | -2.7 |
| 2023-24 (inside the engine fit window) | 64.9% | -0.1 pts | -0.28 | +0.06 | +0.45 | +4.3 |
| 2025 (forward, fit 2022-24) | 64.2% | +1.6 pts | -0.19 | +0.16 | +0.56 | +12.9 |
| 2026 weeks 7-11 (forward, fit 2023-25) | 64.1% | +1.9 pts | -0.66 | -0.31 | +1.10 | +8.1 |

WR catch rate (receptions / targets, correct target counting, v2.2 + V1), sim vs real:

| era | sim | real |
|---|---|---|
| 2019-22 | 0.658 | 0.636 |
| 2023-24 | 0.649 | 0.632 |
| 2025 | 0.658 | 0.620 |
| 2026 | 0.652 | 0.621 |

### What this says
1. **The WR per-target excess exists in every era** (+1.7 to +3.7 points).
   - **Per attempt, the completion excess does not.** It is +0.9 points outside the fit window (2019-22), about 0
     inside it (2023-24), and +1.6 / +1.9 points forward.
   - Inside the window, the engine's completion model matches real completions per attempt. The WR excess there is
     offset by TE / RB and by the untargeted share.
   - Forward, real completion rates are lower (64.1-64.2% vs 64.6-64.9%) and the sim does not follow.
2. **Yards per completion are short without the YAC shift in every era** (-0.19 to -0.66). The shift fixes a real
   per-completion shortfall: with the 2019-22 values, every era but 2026 lands within +0.16.
   - The live 2019-24 values are larger, so they would overshoot more where the shortfall is small (2025), and help
     where it is large (2026).
3. **The 2019-24 "QB yards under" is about pass volume in 2019-22, not completions or YAC.** v2.1's 2019-22 attempts
   are -1.0 per QB1 game: the engine's 2023-25 tendencies pass less than teams did in 2019-22. In 2023-24 and in
   both forward seasons, passing yards are over.

### How the era choice affects each
- **YAC shift.** It is the gap between real and sim yards per reception, measured on the fit seasons.
  - Fit seasons with a bigger shortfall give bigger values: 2019-24 gave larger values than 2019-22.
  - The shortfall depends on how many short completions the sim produces. If the completion excess is cut first,
    the remaining completions may be longer, and a refit YAC shift will be smaller.
  - So the YAC shift has to be refit **after** (or jointly with) any completion change, on the chosen seasons.
- **Completion fix.**
  - Fit on 2019-24 pooled, it finds almost nothing to fix per attempt (+0.4 points): 2023-24 is in the fit window
    and 2019-22's excess is diluted.
  - Fit on forward-style data (each season predicted by an engine fit on earlier seasons, as the 2025 / 2026
    holdouts are), it finds +1.6-1.9 points.
  - Judged on 2019-24, any completion cut lowers QB yards where they are already under because of 2019-22 volume
    (the v2.3 step 2 failure). Judged on forward seasons, it moves QB yards toward zero.
- **Both together.** With the same fit seasons for both, a completion cut lowers yards and a YAC refit restores
  yards per completion. The net QB-yards effect depends on the chosen era, through how far completions and yards per
  completion are each off in it.
- **The volume issue** (2019-22 attempts) is separate from both. It affects any rule judged on 2019-22.

### Next (per the user, 2026-12-06)
After the user decides the era question:
- Plan only, no runs: one joint fix, a completion reduction plus a YAC-shift refit on the chosen seasons, designed
  together, with at most 2 variants.
- It will be judged under the rule as decided and scored on the props scoreboard.
- Nothing is fixed before then.
