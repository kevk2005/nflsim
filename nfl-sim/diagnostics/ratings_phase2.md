# Rating system — Phase 2 report (receivers: target share, catch skill, red-zone role)

Date: 2026-12-03. Tuning 2019–2023, holdout 2024–2025, 2026 separately.
**Result: both ratings tested in the sim fail the gate, so nothing is switched on.** `config/ratings.toml` has
every rating `false`. Tests: 135 passed. With ratings off, the sim matches the current model bit for bit.

## Scope actually built
| Rating | Built | Rating-level test | Sim test |
|---|---|---|---|
| Target share (usage) | yes | yes | yes |
| Receiver catch skill | yes | yes | yes |
| Red-zone role (TD share) | yes | yes | **no** (cut at your request) |
| QB sack / INT / scramble / aggressiveness, air-yards share, separation, YAC | **no** | — | — |

The last row was deferred because no saved odds market prices sacks or interceptions. The scramble rating
already exists as comboA's `qb_rush` fix. Air-yards share and YAC are still to build.

## 1. Target share
Engine: n = team targets, s = player targets. Settings fit on 2019–23.

| Variant | Settings | Holdout gain (×1e-3 log loss per target) | 2026 gain |
|---|---|---|---|
| a. Current hand-set formula | half-life 6, season carry .5, k 60 | 0 | 0 |
| b. Shrinkage only | K=80, no decay | −35.5 | −35.0 |
| c. + recency | K=20, half-life 2 | +0.8 | −5.4 |
| d. + decline-only change detection | z 2.5 | +0.6 | −5.5 |
| e. + symmetric change detection | z 2.5 | +0.6 | −5.5 |
| f. + vacated-share adjustment | | +1.3 | −4.2 |
| g. + new-starting-QB reset | carry .75 | +1.5 | −3.8 |
| h. + team-change reset | carry .75 | +1.7 | −3.6 |
| **Full best (refit K / half-life)** | K=20, half-life 4, adjust, QB .75, team .75 | **+3.7** | **+2.0** |

In plain language:
- **Usage stabilizes almost at once.** K = 20 team targets means one game (about 33 targets) earns about 60%
  trust, and older games count half after 4 games played.
- **The "no decay" model is far worse.** Roles change constantly.
- **Change detection adds nothing on top of a short half-life.**
- **Resets and the fill-in adjustment help:**
  - games with a different starting QB keep 75% of their weight;
  - games for another team keep 75%;
  - games where usual teammates were out are deflated.

Accuracy by career games (mean absolute error of the share, 2024–26):

| Career games | First game | 1–3 | 4–8 | 9+ |
|---|---|---|---|---|
| Rating | .0446 | .0430 | .0447 | .0476 |
| Current formula | .0453 | .0447 | .0456 | .0480 |

The rating is slightly better at every sample size.

## 2. Receiver catch skill
Value per target: complete − cp. Fit: K = 200 targets, half-life 34 games, scale 1.06. Change detection adds
+0.002 (none).

| Method | Holdout gain (×1e-3 per target) | 2026 gain |
|---|---|---|
| Baseline: cp only | 0 | 0 |
| Current raw catch rate (as a receiver effect) | +0.80 | +0.34 |
| Catch-skill rating | **+0.92** | **+0.91** |

Priors (completion over expected): WR +0.35 pts, TE +1.04, RB −0.54.

## 3. Red-zone role (rating level only; no sim test)
Who scores a receiving TD, among receivers who played: log loss per TD.

| Propensity | Tuning | Holdout | 2026 |
|---|---|---|---|
| Current sim (share × catch × TD/reception) | 2.0473 | 2.0075 | 2.0944 |
| Target-share rating only | 2.0569 | 2.0202 | 2.0849 |
| Red-zone (inside-20) share rating, K=20 hl 17 | 2.0857 | 2.0439 | 2.1109 |
| Inside-10 share rating, K=20 hl 34 | 2.0980 | 2.0597 | 2.1133 |
| Blend: ts^0.79 × rz^0.02 × rz10^0.38 | **2.0445** | **2.0058** | **2.0823** |

- On its own, a red-zone share is worse than the current method (too few red-zone targets per game).
- Blended with overall share, with inside-the-10 doing the work, it's slightly better on holdout and clearly
  better on 2026.
- It's untested in the sim.

## 4. Sim gate (749 games, 2,000 sims, same seeds; proxy lines)
Change in log loss, ×1e-3 (negative = better; ± SE clustered by game):

| Variant | Receptions, holdout | Receptions, 2026 | Rec yards, holdout | Rec yards, 2026 | All props log loss, holdout (base → new) |
|---|---|---|---|---|---|
| + target share | +0.3 ± 1.1 | **+7.3 ± 2.0** | +0.6 ± 1.0 | +4.4 ± 1.8 | .5275 → .5278 |
| + catch skill | **+4.8 ± 1.0** | **+5.8 ± 1.8** | **+3.1 ± 0.8** | +0.9 ± 1.3 | .5263 → .5280 |
| + both | **+5.3 ± 1.6** | **+12.9 ± 2.7** | **+3.6 ± 1.4** | **+5.9 ± 2.3** | .5275 → .5295 |
| comboA + both (vs comboA) | **+5.6 ± 1.5** | **+12.7 ± 2.7** | **+3.6 ± 1.4** | **+6.5 ± 2.2** | .5337 → .5354 |

- Correlations of the simulated mean with actual targets, receptions and yards are unchanged to within 0.007.
- QB stats are untouched, as designed.
- Pinball loss is slightly worse for receptions and rec yards in every variant.

Why props got worse when the ratings predict better (my reading; not yet verified):
1. **Catch skill drops the depth role.**
   - The current raw catch rate does two jobs at once. It carries skill, and it carries how deep a player is
     usually targeted: deep WRs catch about 55%, RBs about 78%.
   - The new likelihood uses the play's own cp, the same for every receiver on that play, plus a small skill
     shift.
   - So on an incomplete deep pass, an RB and a deep WR become almost equally likely targets.
   - Fixing this needs a receiver depth (air-yards) profile, the "air-yards share / aDOT" rating, which
     isn't built.
2. **Target share's game-to-game spread was fit for the old formula.**
   - The sim spreads each game's shares around their mean using a Dirichlet dispersion of α = 63.5,
     estimated against the old, smoother shares.
   - The new shares are faster-moving, and the rating-level test scored only the mean, not the spread
     around it.
   - Refitting the dispersion with the new rating is the obvious next test.
   - The 2026 deterioration (+7.3 ± 2.0) is significant, so this isn't just noise.

## 5. McCord shrinkage check (your request)
| | Value |
|---|---|
| Draft | round 6, pick 181 → prior group rounds 4–7 |
| Sample | 3 games, 104 attempts (MIA–IND 31 att −12.8 pts; MIA–BUF 33 att −26.6; NYJ–MIA 40 att −1.4) |
| Raw completion over expected | −11.3 pts (−11.9 with garbage time weighted) |
| Effective sample after garbage weighting / decay | 78 attempts |
| K | 100 attempts |
| Trust in his own data | 78 / (78 + 100) = **0.44** |
| Prior (rounds 4–7 rookies' first season) | **−5.86 pts** |
| Rating | 0.44 × (−11.9) + 0.56 × (−5.86) = **−8.46 pts** (change detection z = 0, so no extra discount) |
| Used in the sim (× scale 0.863) | −7.30 pts → log-odds shift −0.327 |

**Is that too extreme?** I checked whether QBs at the same trust level live up to their ratings: next game's
actual result regressed on the rating, where slope 1 = right size and < 1 = too extreme.

| QB trust in own data | QB-games | Slope |
|---|---|---|
| < .10 | 245 | 0.56 ± 0.78 |
| .10–.25 | 111 | 0.97 ± 0.52 |
| **.25–.50 (McCord)** | 291 | **1.16 ± 0.24** |
| .50–.75 | 712 | 0.80 ± 0.14 |
| > .75 | 3,599 | 0.79 ± 0.09 |

- QBs in McCord's trust band have, if anything, done slightly worse than their ratings. So the shrinkage
  weight isn't too loose for him.
- More than half of his −8.5 comes from the prior, and that prior is the shakiest number: rounds 4–7 rookies
  are a small group.
- The best-supported concern is the opposite end. Well-established QBs' ratings run about 20% too extreme
  (slope 0.79 ± 0.09), which the 0.863 scale only partly absorbs.

Most extreme QB ratings among 2026 QBs:

| QB | Rating | Effective attempts | Trust |
|---|---|---|---|
| McCord | −8.5 | 78 | .44 |
| Kaliakmanis | −7.1 | 22 | .18 |
| Anthony Richardson | −7.1 | 253 | .72 |
| Josh Johnson | −6.4 | | |
| Cooper Rush | −6.0 | | |
| Stetson Bennett | −5.85 | 1 | .01 (prior only) |
| Burrow | +5.75 | | |
| Maye | +5.5 | | |
| Purdy | +3.3 | | |
| Hurts | +3.1 | | |

## 6. Do small-sample receivers have the same problem? Mostly no
Catch skill for 2026 receivers, by career targets:

| Career targets | Receivers | Spread of raw values | Spread of ratings | Largest rating |
|---|---|---|---|---|
| < 30 | 145 | ±23.8 pts | ±0.9 | 2.2 |
| 30–100 | 108 | ±7.0 | ±1.2 | 2.9 |
| 100–300 | 121 | ±4.6 | ±1.5 | 5.1 |
| 300+ | 100 | ±3.0 | ±1.7 | 4.8 |

- **Small samples are pulled hard to the prior** (K = 200 targets). No receiver with under 100 targets is
  beyond ±2.9 pts.
- **Same check as for QBs, by trust band:**

  | Receiver trust | Slope |
  |---|---|
  | < .10 | 1.56 ± 0.39 (if anything too shrunk) |
  | .10–.25 | 0.87 ± 0.20 |
  | .25–.50 | 0.79 ± 0.12 |
  | .50–.75 | 1.11 ± 0.13 |

  The .25–.50 band runs about 20% too extreme.
- **The extremes sit in the 100–300-target range,** where decay has cut trust back to about .25–.37. For
  example, Jonathan Mingo: −20.2 raw on 143 targets → −5.1; Xavier Hutchinson: −12.2 on 190 → −4.4.
- **Target share, small samples:** new players stay near their role prior. Max Hurleman, one game at a 16.3%
  share, gets a 12.4% rating against a 6.2% role prior. That's the K = 20 design: one game buys a lot of
  trust. Measured on first games, the rating is still more accurate than the current formula
  (MAE .0446 vs .0453).

## 7. Target-share spot checks (first 4 games)
| Player | Situation | Rating before g1 | Current before g1 | Actual g1–4 |
|---|---|---|---|---|
| DK Metcalf 2025 | SEA→PIT | .185 | .197 | .212 |
| Davante Adams 2025 | NYJ→LA | .274 | .271 | .263 |
| Stefon Diggs 2025 | HOU→NE, off ACL | .200 | .229 | .182 |
| Garrett Wilson 2025 | new QB (Fields) | .211 | .225 | **.365** |
| Tee Higgins 2025 | same QB (control) | .201 | .216 | .175 |
| Tetairoa McMillan 2025 | rookie, #8 pick | .189 | .189 | .245 |
| Travis Hunter 2025 | rookie, two-way | .185 | .185 | .152 |
| Brock Bowers 2024 | rookie TE | .138 | .138 | .183 |
| Calvin Ridley 2024 | JAX→TEN | .196 | .206 | .179 |
| Keenan Allen 2024 | LAC→CHI | .264 | .278 | .238 |

- **The rating's resets pull team-changers down from their old role,** which was right for Diggs, Ridley and
  Allen but wrong for Metcalf.
- **Neither method saw Garrett Wilson's 2025 jump coming.**
- **Rookies start at the same role prior in both methods.** The rating catches up faster: McMillan's games 1–4
  average .215 vs .208.
- **Injury fill-in games** (usual teammates out, vacated share ≥ 15%, 4,877 player-games):

  | | Mean share |
  |---|---|
  | Actual | .092 |
  | Rating (before renormalizing) | .074 |
  | Current formula | .084 |

  The sim renormalizes shares over active players, which lifts both.

## 8. Sanity flags (this week's slate: model vs book no-vig gap > 20 pts)
| Model | Flagged (under/over) |
|---|---|
| base | 23 (16/7) |
| base + target share + catch | 24 (17/7) |
| comboA | 17 (12/5) |
| comboA + target share + catch | 19 (14/5) |

## 9. Runtime
- Per game at 2,000 sims: 1.9 s with ratings off, 2.0–2.3 s with ratings on.
- The target-share estimate is computed once per game from the precomputed inputs table (a few vector
  operations per player). Catch skill is a table lookup.

## 10. What I'd try next (not done)
1. **Catch skill:** add the receiver depth profile (air-yards share / aDOT) before testing again.
2. **Target share:** refit the Dirichlet game-to-game dispersion (α) with the new rating as the mean, then
   rerun the sim gate.
3. **Red-zone blend:** hook it into the sim for TD plays. Anytime TD is the biggest saved market (2,147
   prices), but it isn't scored by the current proxy-line harness; that needs an anytime-TD scorer.
4. **Calibration:** the 20% over-extension of high-trust QB ratings and mid-trust receiver ratings could be
   handled with a trust-dependent scale.

Files:
- code: `src/nflsim/ratings/{engine,target_share,catch_skill,redzone}.py`, `players.py`, `pipeline.py`;
- config: `config/ratings.toml`;
- scripts: `diagnostics/ratings_phase2_{usage,catch,redzone,sim,checks}.py`;
- outputs: `diagnostics/out/`.
