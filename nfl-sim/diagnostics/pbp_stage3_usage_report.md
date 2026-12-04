# Stage 3 item 1: player usage, report and plan (2026-12-04)

Fit 2019-22, check 2023-24, screen mode (200 sims per game, cached anchors, common seeds). Detail tables:
`pbp_stage3_usage_screen.md` (re-measure, items 3-4), `pbp_stage3_participation.md` (item 5a),
`pbp_stage3_airyards.md` (item 5b). Runtimes: cutoff fit 3 s; share fit (leave one season out) 2 min 53 s;
re-measure plain + bucketed 4 min 33 s (v1 reused from cache); Tuesday variants 4 min 14 s; personnel check 42 s.

## Usage model

**Bucket cutoffs** (2019-22, gain in log-likelihood of which slot gets each touch; game-clustered SE):
- 2nd-and-long = 2nd and 20+. Every lower cutoff is more than 1 SE worse (10: -157, 12: -34, 15: -19 vs SE 9-24):
  2nd-and-10 to 19 touches go to the same slots as normal downs.
- Two-minute = last 60 s of a half (240 s is within 1 SE).
- Trailing late = last 15 min of the game, down 19+ (last 10 min within 1 SE; down 15 or 12 is worse by more than 1 SE).
- Touches by bucket: normal 62%, obvious passing 19%, short yardage / goal line 9%, red zone 10%.

**Shares** (leave one season out on 2019-22, log-loss of who got each touch):
- The snap-scaled prior wins for both carries and targets, plain and bucketed. This prior is the position's
  touch rate × the player's walk-forward snap share, and it is what detects role changes. Over the slot
  average it gains 0.07-0.13 per team-game for carries and 0.38 for targets.
- On share log-loss, bucketed beats plain by 0.73 per team-game for carries (SE 0.03) and 0.24 for targets
  (SE 0.02).
- **On props, plain and bucketed tie, so plain is chosen by the one-SE rule.** Scaled CRPS per team-game,
  bucketed − plain:
  - 2019-22: +0.107 (SE 0.105) in control games, −0.024 (SE 0.089) in QB-change games.
  - 2023-24: +0.23 (SE 0.32) and −0.32 (SE 0.23).
- Plain settings:

  | kind | half-life (games) | last-season weight | K1 (team touches) |
  |---|---:|---:|---:|
  | carries | 4 | 0.25 | 20 |
  | targets | 4 | 0.25 | 80 |

  These are in config/pbp_stage3.toml, `[usage_buckets]` and `[usage_shares]`, with `chosen_model = "plain"`.

**engine3** (commit d6fcdf0): with `usage=None` it is bit-identical to v1 (test). The touch is drawn first, the
player is always on the field (test), and the personnel mix is unchanged: 11 personnel 63.8% → 64.2%,
12 personnel 20.9% → 21.1%.

## Re-measure (plain vs v1, same games and seeds)

**Scaled CRPS per team-game** (lower is better):

| seasons | control | QB-change |
|---|---|---|
| 2019-22 | −3.58 (SE 0.26) | −2.68 (SE 0.30) |
| 2023-24 (check) | −3.41 (SE 0.37) | −2.49 (SE 0.40) |

**Variance ratios**, control games 2019-22, v1 → plain:

| layer | stat | v1 | plain |
|---|---|---:|---:|
| share | WR1 target share | 2.39 | 1.59 |
| share | TE1 target share | 2.32 | 1.51 |
| share | RB1 carry share | 5.24 | 4.38 |
| share | RB2 carry share | 5.44 | 3.97 |
| outcome | RB1 carries | 2.94 | 1.92 |
| outcome | WR1 targets | 2.31 | 1.59 |
| outcome | WR1 receiving yards | 1.76 | 1.35 |

Median VR by layer: share 2.26 → 1.67, outcome 1.81 → 1.45. Efficiency stays at about 1.0-1.08. Volume
stays at 1.45, because dropbacks and pass rate are unchanged.

**Means improved:**
- WR1 targets −1.17 → −0.25.
- WR1 receiving yards −11.4 → −4.6.
- RB1 carries, 2023-24: −1.9 → −0.6.

**Team totals:**
- Plays, dropbacks, designed runs and pass rate are unchanged (VR within 0.02, bias within 0.1).
- Points, 2019-22 control: bias −0.41 → −0.76 and VR 1.04 → 1.07. In 2023-24 they are unchanged.
- **Pass yards per team-game moved:**

  | games | v1 | plain |
  |---|---:|---:|
  | 2019-22 control | −12.3 | −15.0 |
  | 2019-22 QB-change | −7.6 | −10.5 |
  | 2023-24 control | +1.7 | +0.2 |

  Cause: RBs' share of targets went from 18.4% (v1) to 20.3% (plain), and the real share in the same games is
  19.8%. The target mix is now more realistic, and it meets yards-per-target that were already too low: the
  backlogged −12 pass-yards bias. This needs your call (see "Needs your OK").

## Report item 3: availability and the RB carry-share gap

"Affected" means RB1 was inactive or played under 35% of snaps, or RB2 was inactive.

- RB1 out or under 35% accounts for 12% of control team-games and 17% of QB-change team-games.
- With plain shares, those games produce 46% (control) and 60% (QB-change) of the RB1 carry-share excess
  error, and 42% / 58% of the RB1 carries excess.
- In normal games the RB1 carry-share VR is 2.79 (affected games: 9.95), and RB1 carries VR is 1.56.

**Availability explains a large part. By your rule, non-QB inactives and in-game exits move ahead of per-game
share variation for RBs.**

## Report item 4: information timing

Tuesday information means the depth chart and each player's history, with no injury report. 3,740 player-games
that the final report rules out stay in their slots. Rebuilding the current roles reproduces
processed/roles.parquet exactly, so the injury filter is the only difference.

Cost of Tuesday information (scaled CRPS per team-game, Tuesday minus ruled-out removed):

| model | control | QB-change |
|---|---|---|
| v1 | +0.49 (SE 0.14) | +0.51 (SE 0.15) |
| plain | +0.94 (SE 0.18) | +0.80 (SE 0.19) |

Plain on Tuesday information still beats v1 with the injury report by about 2.6 in control games.
Player-specific shares make late news worth more, because a ruled-out WR1 is now a specific player's prop.

**Proposal for v2 later news (design only):**
1. **Tuesday run, as now:** v2-Tue uses Tuesday information.
2. **Saturday re-run:** after Friday's final injury report. Out and Doubtful players are removed;
   Questionable players are kept, weighted by a P(active) fit on 2019-22 history. Only games with a status
   change are re-simulated; the cache is keyed on the input hash, so unchanged games cost nothing.
3. **Sunday re-run (optional):** about 75 minutes before kickoff, once inactives are posted. This needs a live
   injury or inactives source. nflverse lands weekly, so a source must be chosen and checked first.
4. **Grading:** each snapshot is graded against the market at the same time (Tuesday forecast vs Tuesday
   lines, Saturday vs Saturday) and stored separately, so the value of each update is measured.
5. v1 and its server jobs stay frozen.

## Report item 5: diagnostics (no changes)

**5a. Participation** (2019-24, on-field share of team dropbacks):

| slot | mean | p10 | p90 |
|---|---:|---:|---:|
| WR1 | 0.88 | 0.73 | 1.00 |
| WR2 | 0.82 | | |
| WR3 | 0.64 | 0.32 | 0.89 |
| TE1 | 0.73 | | |
| RB1 | 0.59 | 0.33 | 0.84 |

Within-player variation in on-field rate explains 11-20% of within-player target variance (WR1 11%, WR3 20%).
The rest is targets per on-field dropback. The on-field layer stays a minor side channel, as designed.

**5b. Yards per target by player vs the sim** (plain; actual minus sim mean yards per target, player-seasons
with 20+ targets):
- Residual SD 1.67 yards per target.
- Year-to-year correlation +0.10 (SE 0.05).
- Correlation with the previous season's aDOT above the slot average: +0.20 (SE 0.04), a slope of +0.12 yards
  per target per yard of aDOT.
- WR1s are under by 0.49 yards per target on average, TE1s by 0.33.

The signal is real but small. A per-player aDOT adjustment would reduce bias in WR1 and deep-threat yards but
would barely touch widths. **Plan only:** fold walk-forward aDOT above the slot average into the air-yards draw
(one coefficient, fit 2019-22). It would come after the share-variation item, and only if you want the WR1
yards bias fixed.

## Plan: per-game share variation (wait for OK)

Remaining width in normal games (plain): RB carry share VR 2.5-2.8, target shares 1.5-2.0. Order:

1. **Non-QB availability, first for RBs (item 3):**
   - Pre-game: the slot player is active with P(active). In backtests the final injury report decides; in
     Tuesday mode P(active) comes from status history.
   - In-game exit hazard per snap for RB1/WR1-3/TE1, fit on 2019-22 snap counts: a player under 35% of snaps
     with an injury designation, or none the following week.
   - When a player exits, his slot's shares are zeroed and renormalized over the remaining players, as the hook
     already does for missing slots. QB exits stay as they are.
   - Check: affected-game VR and the normal-game VR unchanged.
2. **Per-game share variation:** a Dirichlet draw per sim at kickoff around the walk-forward shares, with one
   concentration per kind × position group (RB carries, RB/WR/TE targets).
   - Fit by Dirichlet-multinomial likelihood on 2019-22 real touch counts given the walk-forward shares. This
     needs no sims; check on 2023-24.
   - Then a screen re-measure, judged on the share/outcome VRs (target about 1), CRPS by the one-SE rule against
     no variation, and means and team totals unchanged.
3. Pass/run mix variation (dropbacks VR 1.5), as agreed, after item 2.

## Needs your OK

- Accept plain shares (one-SE) and the pass-yards explanation, or require the −12 / −15 pass-yards bias
  (backlog) to be fixed before moving on.
- The plan above: availability first, then Dirichlet share variation.
- Queued after: your metric screening prompt, then the v2 forward-track design.
