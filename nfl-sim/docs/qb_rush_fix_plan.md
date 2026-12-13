# QB rushing fix for the site's drive model: plan (user 2026-12-13)

Follows `diagnostics/qb_rushing_diagnosis.md`. Plan first, then build and test. Nothing is deployed without a
GO. Nothing is fit or tuned on 2026: 2026 is a report-only look at the end.

## What changes, and where
The site's drive model (`nflsim.players` + `nflsim.pipeline`, branch `site-atd-lowrel`), both Modes
(independent and market_anchored use the same player layer). The work goes on a new branch, `site-qb-rush`, as an
option that is off by default (`simulate_game(..., qb_rush=None | "R1" | "R2")`). With it off, results are
bit-identical to today's (tested).

### R1: a per-QB scramble rate
- **His rate:** per QB, scrambles / dropbacks (pass attempts + sacks + scrambles) from his games before the game
  date. Recency weight 0.5^(games back / 32), this season and last, shrunk to the league rate with K = 50 dropbacks.
  The league rate is all seasons before the game's season.
  - These are the constants the v2.2 engine already uses (`[qb_scramble]`: fit on 2019-22 starters, Dec 4). They
    are reused, not refit. Same estimator, same fit seasons, no new tuning.
- **Ratio** m = his rate / league rate. Applied only to plays the expected starter is on the field for.
- **m < 1:** each template scramble is kept with probability m. A dropped scramble becomes a dropback:
  - a targeted pass with the scramble's yards, complete if the yards are positive, otherwise incomplete;
  - a scramble TD becomes a passing TD;
  - the receiver is drawn as for any other target.
- **m > 1** (mobile QBs; the diagnosis shows they're under-predicted): keep-or-drop alone can't raise the rate,
  so R1 also does the mirror step.
  - Each template pass (not intercepted) becomes a scramble with probability (m − 1) · s / (1 − s), capped at 1.
    s = the game's template scramble share of dropbacks. This makes the expected scramble share s · m.
  - The converted play keeps the pass's yards if it was complete. If it was incomplete, it takes yards drawn from
    the same game's template scrambles. A passing TD becomes a rushing TD.
  - This is the natural reading of "keep or drop with probability rate ÷ league rate" for QBs above the league
    rate. I'm flagging it because the request only spelled out the drop side.
- **Unchanged:** drive outcomes, team scores and kneels. Only who gets the play and its kind change, so game lines
  don't move.
- **Data:** a new processed table `qb_rush_games.parquet` (per QB-game: dropbacks, scrambles, and designed runs
  on ≤ 1 yard to go by yard bin), built from raw play-by-play like the other processed tables. A deploy would need
  this table rebuilt on the server: one step, listed in the deploy steps when we get there.

### R2: R1 plus a QB-only designed-run yard profile (sneak-heavy)
- **Today:** a QB's designed-run yard bins are his own runs shrunk (30 carries) toward the QB position average.
  That average is dominated by mobile QBs' long designed runs. So pocket QBs, with few runs of their own, get
  mobile-QB yards: 3.6 vs 1.1 designed-run yards a game.
- **R2:** the QB prior becomes the yard bins of QB designed runs on ≤ 1 yard to go (sneaks and short-yardage
  keepers), seasons before the game, the last 2 seasons.
  - k_bins stays 30. A QB with many runs keeps his own profile; one with few runs gets the sneak profile.
  - Because a designed run is assigned in proportion to share × P(yard bin | player), the profile also moves how
    many long template runs a QB receives. This is reported, not tuned.
- No fitted parameter: the prior is a count table.

## Test (2024-25, the decision set)
Walk-forward backtest, the same harness as the diagnosis: 1,000 sims, both Modes, QB exits off. Baseline = the
diagnosis run, which is the same seeds. By QB type (pocket / middle / mobile, from the previous 10 games):
1. Scrambles, rush attempts and rushing yards per game, model vs real (mean and median).
2. P(over) at 0.5 / 1.5 / 9.5 / 19.5 rushing yards (and 1.5 / 2.5 / 4.5 attempts), model vs real, with SEs.
3. Knock-on effect on passing: pass attempts, completions and passing yards by QB type (bias and p10-p90
   coverage), and the top receivers' targets (the extra targets must go somewhere).
4. Game lines unchanged (team scores identical by construction; checked).

**How I'll choose (fixed before running):**
- R1 is adopted if, on 2024-25, the pocket and mobile gaps in scrambles and rushing yards shrink by at least half,
  and the middle group gets no worse by more than 1 SE.
- R2 is adopted over R1 only if it also cuts the pocket designed-run yard gap by at least half without hurting
  mobile QBs' rushing yards by more than 1 SE.
- Passing must not get worse by more than 1 SE in bias or coverage in any QB group.
- If neither passes, I report and stop.

## Report-only (2026)
- The 2026 closing-line calibration (diagnosis section 4) for the chosen variant: QB rushing and passing, Brier vs
  market, the model's side hit rate vs break-even.
- 2026 rows by QB type.
- Not used to choose.

## Runtime (estimate)
- One variant ≈ the diagnosis run: about 12 min on 4 workers. Two variants ≈ 25 min. That's over 20 min, so they
  run one at a time, each with a 1.5× timeout (18 min).
- Analysis: about 2 min.

---

# 2. QB passing: after the rushing fix
With the chosen rushing variant, re-measure QB passing by QB type:
- bias of attempts / completions / yards;
- model SD vs real error;
- p10-p90 coverage;
- slope of real on model.

Only then plan the passing fix (pass_shock on; team-specific volume), at most 2 variants, the same way.

# 3. Cards: a fixed 50/50 blend of model and market (plan only)
**Finding first: the blend changes nothing about which cards appear.**
- Blended probability = ½ model + ½ market, so its gap from the market is exactly half the current gap. The
  ranking is the same, and so are the top 6 per game. The only effect is the 1-point minimum gap, which becomes a
  2-point minimum on the raw gap.
- Today's cards (14 games, v1 Modes, the eligible rows saved at 08:23 UTC):

| ranking | cards | same as today | QB1 cards | QB rushing | mean gap shown | largest |
|---|---:|---:|---:|---:|---:|---:|
| today (model − market) | 168 | 168 | 111 | 40 | 21.3 pts | 38.2 pts |
| 50/50 blend, probability | 168 | 168 | 111 | 40 | 10.6 pts | 19.1 pts |
| 50/50 blend, log-odds | 168 | 166 | 110 | 40 | 11.4 pts | 22.6 pts |

- So the blend makes the numbers on the cards more honest, about half the size, but doesn't fix the flood.

**Options that would change the mix (none fitted, to be decided):**
- (a) Rank by the blend gap divided by a fixed per-market uncertainty. For example, divide by the market's
  typical model-vs-market disagreement on past seasons, so a market where the model always disagrees by 15 points
  needs a bigger gap to show.
- (b) Cap cards per market group per game (for example, at most 2 QB cards of 6).

If you want the blend anyway for display (halved, more honest gaps), it's a one-line change in the card code. I'd
pair it with (a) or (b).

# 4. Pre-registration
`docs/card_hypothesis_2026.md` gets a note:
- The hypothesis is unchanged.
- Model changes during the test period (weeks 14-18) are logged there with dates.
- The weekly table reports results by model version as well as overall.
