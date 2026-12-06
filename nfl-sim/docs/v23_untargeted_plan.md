# v2.3 step 1: untargeted pass attempts — plan (written 2026-12-06, before any change or run)

## The gap as reported
Receiving reconciliation, weeks 7-11 (`diagnostics/pbp_blind_2026_receiving_recon.md`): model 0.43 untargeted attempts
per team-game (pass attempts 33.37 - targets 32.94) vs real 1.19 (31.90 - 30.71). Targets +2.23, pass attempts +1.47.

## Diagnosis (before designing anything; v2.2.1 engine, week 14, 6 games x 400 sims, no fitted value touched)
Per team-game: dropbacks 37.07, pass attempts 32.95, throwaways 1.73 (gross), spikes 0.15, **throws net of penalties
30.96, targets 32.45**. So about 1.5 targets per team-game are credited on throws whose down is wiped out by an accepted
replay penalty (holding, DPI, personal foul, illegal man downfield ...): `engine.resolve` reverses `pass_att`, `throws`,
`pass_cmp` and `rec` on a nullified play but never `targets`. The interception path has the same leak (DPI wiping out
an interception). Real data counts no target on such plays: in nflverse 2024-25 no `no_play` row has a receiver
(DPI included: 0.51 per team-game, all `no_play`, no receiver), and player_stats targets = pbp pass attempts with a
receiver (31.27 vs 31.44 in 2024, 30.53 vs 30.70 in 2025).

The sim's true untargeted attempts (pass attempts - net throws) are about 2.0 per team-game, if anything above the real
1.5 (pbp, incl. spikes). The throwaway rate itself is not low (fitted dropback throwaway share 4.28%).

## Variants (at most 2; written before running)
1. **V1 = target counting fix** (no fit): on a nullified complete / incomplete throw, or a DPI-wiped interception,
   reverse the target (`targets -1` for the targeted slot). Draws no random numbers and changes no game state, so every
   other stat (pass attempts, completions, yards, TDs, scores, anchors) must come out bit-identical; only `targets`
   (and target shares / yards per target derived from it) change. Engine option off by default; on via the usage dict
   (`usage["tf"]`), variant token `_tf`.
2. **V2: none.** The diagnosis leaves no remaining untargeted shortfall for a fitted change to close (the sim's real
   untargeted rate is at or above real). A throwaway-rate change would also move pass attempts / completions, which this
   step must not touch. If V1 fails, that is reported; no third variant.

## Evaluation (walk-forward, fits unchanged)
- Splits: 2022-24 fit -> test 2025 (`config/holdout/pbp_engine_2025.toml`), 2023-25 fit -> test 2026 weeks 1-13
  (`config/holdout/pbp_engine_2026.toml`); the same Stage 2 / Stage 3 holdout prep as the 2026-12-06 `_avfix` holdout
  re-run (corrected availability, ratings / tendencies walk-forward per game as live). No refit: V1 changes no fitted
  number, and no 2026 data enters any fit.
- Baseline = v2.2 (`plain_av_dir_pm_gs4_cu12_rs`, existing `_avfix` outputs); V1 = `plain_av_dir_pm_gs4_cu12_tf_rs`
  (screen mode: 150 sims x 4 anchor iterations, then 200 sims per game). Estimated ~6 min for both seasons.
- Check 0 (mechanics): every stat other than targets / target share / yards per target identical to the baseline.
- Report vs v2.2: untargeted attempts per team-game (team pass attempts - team targets), targets per attempt,
  WR / TE / RB targets and receiving-yards biases (WR1-3, TE1, RB1-2), QB1 passing yards bias / slope.
- Pass rule: the frozen props rule (`src/nflsim/pbp_stage3/props_rule.py`) on the props stats vs v2.2, plus team
  targets bias closer to zero. Pass rate must not change (it cannot under V1; checked anyway).
- Report only; nothing tagged; live jobs untouched.
