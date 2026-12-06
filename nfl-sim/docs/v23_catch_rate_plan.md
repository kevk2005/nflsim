# v2.3 step 2: catch-rate fix: plan (written 2026-12-06, before any change or fit)

Baseline: **v2.2 + V1** (target counting fix, props rule exemption E1, `docs/props_rule_exemptions.md`). Pre-holdout
variant `plain_av_dir_pm_gs4_cu12_tf`, holdout variant `plain_av_dir_pm_gs4_cu12_tf_rs`. Report only: nothing is
tagged, deployed or tuned on 2026.

## The gap (existing V1 runs, nothing fitted)
Catch rate = receptions / targets, players who played:

| | WR sim / real | TE sim / real | RB sim / real |
|---|---|---|---|
| 2019-24 | 0.655 / 0.634 | 0.723 / 0.699 | 0.766 / 0.774 |
| holdout 2025-26 | 0.658 / 0.620 | 0.722 / 0.717 | 0.768 / 0.784 |

Two sources:
1. **Too many untargeted throws.** Untargeted throws per team-game: sim 1.93 vs real 1.33-1.54 (throwaways, plus
   spikes in both). An attempt that is a throwaway in the sim but a targeted incompletion in reality makes the per-target
   rate too high, while completions per attempt stay right.
   - 2019-24: QB1 completions per attempt are sim 0.651 vs real 0.647 (+0.4 points), but per target the rate is about
     +1.6 points. About 1.2 of those points come from the untargeted share.
   - Holdout: completions per attempt 0.654 vs 0.642 (+1.1 points); per target about +2.0 points, of which about 0.8
     is the untargeted share.
2. **Completions on WR targets.** The excess differs by slot group:
   - WR +2.0 / +3.7 points (2019-24 / holdout);
   - TE +2.4 / +0.5;
   - RB -0.7 / -1.6.
   The RB sign is opposite, so a single league-wide intercept would make RBs worse.

## cr2 reconsidered
cr2 (config `[catch_rate]`, completion logit intercepts WR +0.04, TE +0.03, RB +0.22) was fit as
logit(real) - logit(sim) of catch rates. At the time, the sim's catch rate was deflated by the target leak: the
targets on nullified throws stayed in the denominator.
- Those values therefore push completions **up**: the wrong direction for WR and TE under correct counting.
- On the holdout they had already raised the QB1 passing-yards bias (+6.1 to +7.3, a fail).

**cr2's values are not a variant.** Its form (one completion intercept per slot group) is kept: refit under correct
counting, it is variant C1.

## Variants (at most 2)
- **C1: slot-group completion intercepts, refit.**
  - Engine path: cr2's (engine3 `usage["cr"]["b"]`). V1 is on.
  - b_g = logit(real catch rate) - logit(sim catch rate) by slot group (WR / TE / RB), pooled over the fit data.
  - Expected: WR and TE negative, RB positive.
- **C2: throwaway-rate shift + slot-group intercepts.**
  - First, one dropback logit shift on the `throwaway` class (engine3 `_TT.logit_add("dropback")`, variant token
    `_ta`), so that the sim's untargeted throws per team-game match the real number on the fit data:
    shift = log(real untargeted / sim untargeted). The other dropback classes renormalise.
  - Then C1's intercepts, refit on a run with the shift on.
  - This addresses source 1 directly. The intercepts then carry only the completion excess.
- No third variant. A player catch-skill term (backlog item 4) is not in this step.
- Adoption: the simplest variant that passes the frozen rule. If both fail, report and stop.

## Fit data (walk-forward; nothing from 2026)
- **Frozen props rule (2019-24, pre-holdout screen runs):**
  - Values are fit on the 2019-24 runs, in sample. This is how the rule has judged every v2.2 change, cr2 included,
    and it is flagged in the report.
  - The rule compares baseline v2.2 + V1 with C1 / C2 on the same 2019-24 runs.
- **Walk-forward test, 2026 weeks 1-13:**
  - Values are fit on the 2025 holdout run (2025 games simulated with the 2022-24 engine fit, out of sample; real
    2025 outcomes). Then 2026 is simulated with the 2023-25 holdout config (`_avfix` prep, as in step 1).
  - Nothing from 2026 enters a fit. This is also how a live v2.3 would get its values: from the last completed
    season, one season ahead.
- **No clean 2025 test.** It would need a new 2024 holdout-style run (engine fit on 2021-23), which does not exist.
  The 2019-24 runs use the live engine config, which has 2025 play-by-play and 2026 kickoff data, so they cannot be
  the fit for a 2025 test. 2025 is reported only as the fit season, labelled in sample.
- Every fitted number goes in `config/pbp_stage3.toml` `[catch_rate_v23]` with fit_date, fit data and split.

## Report (diagnostics/pbp_v23_catch_rate_eval.md)
- Catch rate by slot group, and QB1 completions per attempt, sim vs real.
- Untargeted throws per team-game (C2's target).
- Biases (sim mean - actual), player-games played:
  - receptions and receiving yards for WR1-3, TE1, RB1-2;
  - QB1 passing yards (bias and slope);
  - for baseline (v2.2 + V1), C1 and C2, on 2019-24 and 2026 (2025 in sample, labelled).
- Frozen props rule, 2019-24: v2.2 + V1 vs C1 and vs C2 (`props_rule.judge`).
- Receiving props over/under split, 2026 weeks 1-7, against closing lines:
  - the side the model favours vs the market, won share and model - market log loss, for receiving yards and
    receptions, as in `diagnostics/pbp_backtest_2026_v21_vs_v22refit.md`;
  - blind backtest switch (`NFLSIM_BACKTEST`), anchored predictions;
  - baseline = the existing v2.2-refit backtest. V1 leaves receptions and yards bit-identical, so it needs no re-run.
  - Results only, no recommendation; nothing is fit to it.
- Game-level guard: points, total, margin SD and pass rate. C2 moves the dropback mix slightly; C1 changes play
  outcomes. The rule's game-level checks are unchanged.

## Runs and estimate (6 workers, screen mode)
| run | estimate |
|---|---|
| 2019-24: C1, C2 shift only (for C2's intercept fit), C2 | 3 x 3.1 min |
| holdout 2025: C2 shift only (for C2's intercept fit) | 3.9 min |
| holdout 2026: C1, C2 | 2 x 2.4 min |
| backtest 2026 (anchored + props eval): C1, C2 | 2 x 6 min |
| report | ~2 min |
| **total** | **~32 min** (stop at 48 min) |

The baseline runs exist (step 1). Code needed:
- the `_ta` token in engine3 / remeasure;
- per-split `[catch_rate_v23]` values (variant tokens `_cr4` for C1, `_ta_cr5` for C2);
- variant support in the blind backtest;
- the report module.

## Result (written after the runs, 2026-12-06; `diagnostics/pbp_v23_catch_rate_eval.md`, `diagnostics/pbp_backtest_2026_v23_catch_rate.md`)
- **Frozen props rule: C1 and C2 both FAIL.** Per this plan: report and stop; nothing adopted.
  - The deciding row is QB1 passing yards bias on 2019-24: -2.17 to -6.87 (C1) and -6.01 (C2). The SE is 0.67, so the
    worsening is more than 2 SE pooled.
  - WR1 receiving yards also fail: worse by more than 1 SE in each era.
  - C1 has a further fail on WR3 receiving-yards slope (worse by more than 1 SE in each era).
  - Every catch-rate bias moves to within 0.011 of zero (WR1-3 and TE1).
- **Walk-forward 2026 weeks 1-13** (values fit on 2025). The fix helps where 2019-24 says it hurts:
  - WR catch rate +0.032 to +0.005 (both variants);
  - QB1 passing yards bias +2.35 to -0.13 / -0.37;
  - RB receptions closer to zero;
  - WR1 receptions -0.22 to -0.38, and WR1 receiving yards -4.6 to -6.5 (worse);
  - TE catch rate unchanged at +0.038: the 2025 TE fit was only -0.02.
  - Caveat: all slot rows are used, because 2026 has no participation data.
- **Why the two eras disagree:**
  - In-sample 2019-24 QB1 passing yards are already under (-2.2), while every forward sample is over: 2025 +8.7,
    2026 +2.4, backtest weeks 7-11 +9.2.
  - A completion intercept therefore trades QB yards in one direction for both eras. The frozen rule judges on 2019-24.
- **C2's premise was wrong.** The throwaway shift matched untargeted throws (1.45 vs 1.37; 1.60 vs 1.54), but it moved
  catch rates by only 0.0005-0.001. A removed throwaway becomes an ordinary throw at the normal completion rate, not a
  targeted incompletion. C2 is C1 with a slightly smaller QB-yards loss.
- **Receiving props, 2026 weeks 1-7, against closing lines (results only):**

  | market / side | n, won: v2.2 refit + V1 | C1 | C2 |
  |---|---|---|---|
  | receiving yards, over | 603, 45.9% | 577, 46.1% | 574, 45.8% |
  | receiving yards, under | 712, 51.1% | 738, 51.4% | 741, 51.1% |
  | receptions, over | 591, 46.7% | 557, 45.2% | 572, 46.7% |
  | receptions, under | 717, 52.0% | 751, 51.0% | 736, 52.0% |

  - Model - market log loss: receiving yards +0.0291 / +0.0293 / +0.0288; receptions +0.0422 / +0.0434 / +0.0422.
  - The market stays better than every version; the variants are not distinguishable from the baseline.

## Follow-up check: side-picking vs base rates (user 2026-12-06; report only, existing predictions, no new runs)

Receiving props, weeks 1-7, closing lines, pushes excluded:
- Overs hit 47.5% of receiving-yards markets (n = 1315; mean market P(over) 50.0%) and 47.4% of receptions markets
  (n = 1308; market 48.9%).

| version | market | over picks: n, won | under picks: n, won | all picks won | same mix of sides at random | market-implied for those picks |
|---|---|---|---|---:|---:|---:|
| v2.1 | receiving yards | 616, 47.2% | 699, 52.2% | 49.9% | 50.2% | 50.0% |
| v2.1 | receptions | 576, 45.7% | 732, 51.2% | 48.8% | 50.3% | 49.8% |
| v2.2 refit + V1 | receiving yards | 603, 45.9% | 712, 51.1% | 48.7% | 50.2% | 50.0% |
| v2.2 refit + V1 | receptions | 591, 46.7% | 717, 52.0% | 49.6% | 50.3% | 49.6% |
| C1 | receiving yards | 577, 46.1% | 738, 51.4% | 49.0% | 50.3% | 50.0% |
| C1 | receptions | 557, 45.2% | 751, 51.0% | 48.5% | 50.4% | 49.7% |
| C2 | receiving yards | 574, 45.8% | 741, 51.1% | 48.8% | 50.3% | 50.0% |
| C2 | receptions | 572, 46.7% | 736, 52.0% | 49.7% | 50.3% | 49.7% |

SE of "all picks won": about 1.4 points.

**No side-picking skill beyond the base rate.** In every version and both markets:
- the over side the model picks wins less often than overs hit overall (45-47% vs 47.4-47.5%);
- the under side it picks wins less often than unders hit overall (51-52% vs 52.5-52.6%);
- all picks together win 48.5-49.9%, which is 0.3-1.9 points below picking the same mix of sides at random (within
  about 1.4 SE).

The under-side "wins" of 51-52% come entirely from the base rate (unders hit 52.5%), not from the model.
Results only, no recommendation.

## Correction (2026-12-06)
"Fit data" above says the 2019-24 runs use "the live engine config, which has 2025 play-by-play and 2026 kickoff
data". In fact they use `config/holdout/pbp_engine_2025.toml`: engine fit on 2022-24, Stage 2 tuned on 2019-24,
kickoff tables from 2025. The conclusion that they cannot be the fit for a clean 2025 test stands, because of the 2025
kickoff data and the 2019-24 tuning.

