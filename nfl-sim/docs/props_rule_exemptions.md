# Props rule exemptions

The props rule (`src/nflsim/pbp_stage3/props_rule.py`, user 2026-12-05) stays frozen: its thresholds, data and failure
conditions do not change. This file records the changes the user has explicitly exempted from it and the reason.
Exemptions only change whether a change needs to pass the rule. They do not deploy anything.

## E1: V1 target counting fix (user 2026-12-06)

- **Change:** `engine.resolve` reverses the target on a throw whose down is nullified by an accepted replay penalty,
  and on a DPI-wiped interception. This matches how nflverse counts targets.
  - Engine option `usage["tf"]`, variant token `_tf`.
  - Plan: `docs/v23_untargeted_plan.md`. Evaluation: `diagnostics/pbp_v23_untargeted_eval.md` (commit 9d9445c).
- **Rule result:** FAIL. WR2 catch rate (receptions / targets) bias went from -0.002 to +0.027 on 2019-24, which is
  more than 2 SE (0.007) pooled and more than 1 SE in each era.
- **Exempted as a bug fix. Reason (user):**
  - Check 0 shows that every bettable stat is bit-identical: max |difference| 0.0 over 91,386 holdout and 193,946
    2019-24 non-target game-stat means. This covers receptions, receiving yards and QB passing yards.
  - Only the target tally, and the stats derived from it, change: target share, yards per target and catch rate.
  - The catch-rate "worsening" is not new error. With targets counted correctly, the measurement shows that sim catch
    rates were already 2-4 points too high. Under the old counting, the inflated target count had hidden this.
- **Consequences:**
  - From v2.3 step 2 on, the baseline for the props rule is v2.2 + V1 (variant suffix `_tf`).
  - The catch-rate error V1 exposes is handled by a separate change (v2.3 step 2, `docs/v23_catch_rate_plan.md`),
    and that change is judged under the frozen rule.
- **Status:** not deployed. It will reach the live jobs only with a future tag, with the user's OK.
