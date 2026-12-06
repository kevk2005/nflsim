# Player-specific usage and receiving skill: plan (written 2026-12-06; plan only, no code until the user reviews it)

Goal: move from slot averages to player-level target-share trends and catch skill, with shrinkage toward the slot
average, recency weighting and minimum-sample rules. Tested under props rule v2.1 (walk-forward 2023-25) and on the
props scoreboard (`pbp_stage3/props_scoreboard.py`; 2026 reported, never used to decide).

## What is player-level today, and what is not
- **Touch shares are already per player** (`usage.py`, `[usage_shares]`, fit 2019-22).
  - Each player's carry and target share comes from his own earlier active games.
  - Recency: weight 0.5^(games back / half-life), half-life 4 games for targets; last season counts x 0.25.
  - Shrinkage: toward a snap-slot prior with K1 pseudo-touches (targets: 80).
  - On top of that, `[usage_calibration_av]` scales shares by slot.
- **Everything after the target is per slot group, not per player** (`pbp_engine` throw / air-yards / YAC models,
  6 slot groups: WR1, WR2, WR3+, TE1, TE2+, RB/QB):
  - completion probability: the team / QB term plus the slot group (v2.2 catch-rate term);
  - air yards (depth of target): by slot group;
  - YAC: by slot group, plus the Stage 3 slot YAC shift.
  - So a sure-handed slot receiver and a deep threat in the same slot get the same catch rate, depth and YAC.
- So the new part is **per-player receiving efficiency**. For shares, the open question is whether a short-term
  trend adds anything beyond the existing recency weighting. That is measured first (step 0) and is not a variant.

## Step 0: measurements only (no fit, no runs; about 10 minutes)
On the 3 fit seasons of each split, real plays only:
1. **Share trend residual:** does a player's target share over his last 3 games, minus his walk-forward share,
   predict his next-game share error? Slope with SE.
   - If the slope is under 2 SE, shares stay as they are.
   - If it is significant, a share-trend variant is written up as a separate plan later. Not a variant here.
2. **Year-to-year stability** of each skill, players with 40+ targets in both seasons:
   - catch rate over expected (CROE: real catches minus the engine's expected catches for the same throws, per target);
   - depth (air yards per target) over the slot-group average;
   - YAC per reception over expected.
   Each is reported as a split-half correlation within a season and a season-to-season correlation. A skill with
   season-to-season correlation under 0.15 is dropped before any variant is built (rule set now).

## Variants (at most 2, both chosen now; each applied on top of the adopted baseline)
Both use the same estimator, per player, from his earlier games only:
- **Estimate:** a per-target residual (real minus the engine's expected value for that throw).
  - Weighted by recency: 0.5^(games back / H) with H chosen on F (grid 4 / 8 / 16 games / no decay), last
    season x carry (grid 0.25 / 0.5 / 1).
  - Shrunk toward 0 (the slot-group average) with K pseudo-targets, K fit by marginal likelihood on F.
- **Minimum sample:** fewer than 15 weighted targets means no player term at all (the slot average is used).
  Rookies and new signings start at the slot average.
- **Mechanics:** a per-game, per-slot offset array (games x 2 teams x 14 slots) built from who fills each slot that
  game. The engine adds it to the completion logit (and, in P2, to air yards and YAC) for throws to that slot.
  - The offsets move with the player when the availability model moves players between slots (next man up);
    otherwise a replacement would inherit the starter's skill. That needs a change in the availability path and a
    test.

- **P1: catch skill only.** A per-player completion-logit offset (CROE on the logit scale).
- **P2: catch skill + depth + YAC.** P1, plus a per-player air-yards scale and a per-player YAC offset (each only if
  it passes the step 0 stability rule).
  - The slot YAC shift is refit after the player YAC offsets (as in the joint fix plan), so the two do not
    double-count.

Adoption (set now): the simpler variant that passes rule v2.1, with these mechanisms listed by hand before any run:
- P1: player catch skill moves receptions for low-CROE / high-CROE players in opposite directions, so the slope of
  WR1-3 / TE1 receptions can move.
- P2: the same for receiving yards.
If both fail: report and stop.

## Order with other work
- After the joint completion / YAC fix (Phase B). Both change the completion logit and the YAC shift, and per-player
  terms are residuals on top of whatever slot-level terms are adopted. Doing this first would mix the two.
- Needs Phase A (walk-forward splits) for all 4 splits.

## Testing
- **Rule v2.1** on 2023-25 (each season fit on its 3 prior seasons; manifests checked), baseline = the adopted
  model at the time.
- **Props scoreboard**, 2026 weeks 1-7 (and later weeks as they come):
  - log loss vs the market and 50/50 blend vs the market per market;
  - side picking vs the base rate, with SEs.
  - Reported only. Player-level terms are where a model could differ from the market most. Book prices already
    include player information, so small gains are the likely outcome.
- **Per-player checks** (report): for players in the top / bottom fifth of estimated catch skill, sim vs real
  receptions per target in the test season, by split.

## Risks
- **Overfitting and small samples.** Catch rate is noisy: about 60 targets per season for a typical WR2, so a
  season's CROE has an SE of about 6 points. Shrinkage, the 15-target minimum and the stability rule are the
  guards. The variants are fixed now and nothing new is added after seeing results.
- **Double counting.**
  - The team / QB completion term already contains some of the receivers' skill (team ratings are built from the
    same plays).
  - Player terms are estimated as residuals against the engine's own expected values, which include the team term,
    so the overlap is measured, not assumed. It is reported as the change in team-level completion bias.
- **Selection.** Better receivers draw harder targets. Using residuals against expected values for the same throw
  (depth, pass type, pressure) handles part of this; the rest stays.
- **Role changes.** A trade or a new QB changes a player's catch rate and depth. Recency weighting covers part of it;
  a reset on QB change is not included (it would be a third variant).
- **Availability interplay.** Moving offsets with players needs a code change in a path that has had bugs before
  (V1, the target-count fix). Covered by a dedicated test before any run.
- **Runtime creep.** A skill table per split is built from 3 seasons of expected values per real target (engine
  features per play).

## Runtime estimate (6 cores)
| step | estimate |
|---|---|
| step 0 measurements, 4 splits | ~10 min |
| skill tables per split (expected values per real target, 3 seasons) | ~5-10 min per split, ~30 min |
| fit runs on F for the YAC refit (P2 only), 4 splits | ~15 min |
| test-season runs: 2 variants x 4 seasons | ~30 min |
| props scoreboard backtests (2026 split): 2 variants | ~12 min |
| **total compute** | **about 1.5-2 h** |

Code work is not included: offsets array, availability move-with-player, estimator module, tests.
