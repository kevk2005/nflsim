# Under-bias diagnosis

**Question:** this week the model leans under on most props, and the biggest gaps against the book are 70–94% unders (Sam Roush 94% under 3.5 receptions vs the book's 57–60%; all four Burrow props under). Is the simulator biased low, and why?

**Short answer:** the simulator is **not** biased low overall. On 749 backtest games it runs slightly **high**, and its probabilities are well calibrated against real results. The under lean comes from disagreeing with the book **about specific players**: the starters and QBs the book posts props for. Three causes:

1. Shrinkage pulls high-volume players toward their role average.
2. QB pass volume is almost the same for every QB.
3. Role and injury news that the book prices and the model doesn't see.

A single across-the-board "center" correction would make the lean **worse**, not better.

No model code was changed. Everything below comes from `diagnostics/under_bias.py`, with raw numbers in `diagnostics/out/*.json` and charts in `diagnostics/figs/`.

---

## Data and method

| Part | Source | Leakage control |
|---|---|---|
| Backtest (items a–c, f–h) | `tail_pit.parquet`: 71,285 player × stat × game rows, 749 games, 2024 → 2026 week 12, app default settings (market-anchored, QB exits off, 2,000 sims) | Walk-forward: every prediction is fitted only on games before it. Trailing averages use games strictly before the predicted one. |
| Self-set line calibration (d, e) | `prop_wf_props_anchored_noexits.parquet`: 141k over/under predictions at the model's median and at a fixed grid | Same walk-forward run |
| Live slate | This week's saved book props: 162 main lines in 7 games, consensus no-vig P(under) across books, priced like the app (10,000 sims, seed 0) | Pre-kickoff snapshots only; games not played yet |
| Book history | **Not available.** The October price backfill is gone (see below), so the historical book comparisons in d and e use the numbers recorded in the README in October. | — |

**Limitation:** the request asked for actual hit rates next to the book's no-vig probability per confidence level. That needs graded historical book prices. The only real prices on disk are for week 13, which hasn't been played. The October backfill (2026 weeks 1–7, ~103k priced props) would answer this directly. Getting it back means a backup or re-buying it for ~18.6k credits.

---

## a–c. Bias, spread and tails per stat (backtest)

Bias = actual − sim mean; negative means the sim ran **high**. "Below sim median" should be 50%. The spread ratio is the actual error divided by the sim's own spread; 1.0 is right and above 1 means the sim is too narrow. The tail columns should read 10/10 and 5/5.

| Stat | n | Sim mean | Actual | Bias | Below sim median | Spread ratio | Below p10 / above p90 | Below p5 / above p95 |
|---|---|---|---|---|---|---|---|---|
| pass_yards | 1,416 | 228.5 | 223.7 | −4.8 (−2.1%) | 51.2% | 1.20 | 15.3 / 11.4 | 9.4 / 6.6 |
| pass_att | 1,416 | 32.6 | 31.2 | −1.4 (−4.3%) | 55.7% | **1.33** | **19.6** / 10.6 | **13.2** / 6.7 |
| completions | 1,416 | 21.2 | 20.2 | −1.0 (−4.9%) | 55.4% | **1.27** | **19.0** / 10.9 | **11.6** / 6.1 |
| pass_td | 1,416 | 1.46 | 1.46 | +0.0 | 50.5% | 1.02 | 10.9 / 12.3 | 4.7 / 6.5 |
| rush_att | 4,820 | 7.80 | 7.46 | −0.33 (−4.3%) | 53.6% | 1.00 | 13.1 / 8.5 | 7.3 / 3.8 |
| rush_yards | 4,780 | 34.0 | 33.0 | −1.0 (−3.1%) | 55.1% | 1.10 | 13.9 / 10.0 | 6.9 / 5.3 |
| receptions | 11,414 | 2.59 | 2.49 | −0.10 (−3.7%) | 52.8% | 1.02 | 11.1 / 9.0 | 5.7 / 4.5 |
| rec_yards | 11,140 | 28.4 | 28.2 | −0.24 (−0.8%) | 52.0% | 1.06 | 10.9 / 9.8 | 5.6 / 4.9 |
| targets | 12,607 | 3.55 | 3.42 | −0.13 (−3.7%) | 53.2% | 1.02 | 11.7 / 8.7 | 5.8 / 4.4 |
| anytime TDs | 4,101 | 0.50 | 0.47 | −0.03 | 52.6% | 1.23 | 10.6 / 9.0 | 5.5 / 4.9 |

**Findings:**

- **Center:** every stat comes in at or **below** the sim, not above it. Pooled over all players, the sim is slightly high (by 1–5%). Taken alone, that would make the model lean **over**.
- **Spread:** receiving and rushing spreads are about right (ratio 1.00–1.10). **QB volume is too narrow:** attempts and completions land below the sim's p10 about 19% of the time instead of 10%. The missing mass is in the **low** tail (blowouts, early hooks, weather), not the high tail.
- **Tails:** actuals land in the sim's top 5% at 4–7% and in the top 10% at 8.5–12%. That's about right. The high tails are not too thin.

![PIT histograms](figs/pit_histograms.png)

*Flat = the sim's distribution matches reality. Receiving is close to flat with a slight lean to the left (sim slightly high). Pass yards spikes at 0 (low-tail games missing) and is lumpy elsewhere.*

![Sim vs actual by decile](figs/sim_vs_actual_deciles.png)

*Each point is a tenth of the backtest, sorted by sim mean. The gray line is "sim = actual". Low projections come in too high; top projections come in too **low** (top decile: rec yards sim 65, actual 69; pass yards sim 252, actual 258). That's the shrinkage pattern from item g.*

---

## d. Calibration

### Backtest, at the model's own lines (2024 → 2026 week 12)

| Model P(picked side) | Under picks: n | Model | Actual | Over picks: n | Model | Actual |
|---|---|---|---|---|---|---|
| 50–60 | 31,504 | 53.1% | 54.8% | 8,419 | 54.8% | 53.1% |
| 60–70 | 13,543 | 64.8% | 64.8% | 9,120 | 65.0% | 64.0% |
| 70–80 | 13,055 | 75.2% | 75.7% | 7,199 | 75.0% | 73.6% |
| 80–90 | 16,339 | 85.0% | 85.1% | 7,384 | 84.8% | 85.0% |
| 90+ | 29,750 | 96.3% | 96.3% | 5,320 | 94.8% | 94.3% |

![Calibration](figs/calibration.png)

**Against reality, the model's unders are calibrated, and slightly *under*-confident in the 50–60 group.** Its overs are 1–1.5 points optimistic. In other words, on the lines it sets for itself, the model has no under bias.

### Against the book: no-vig probabilities (recorded in October, not reproducible now)

From the README, on 2026 weeks 1–7 book lines:

| | Model | Book (no-vig) | Actual |
|---|---|---|---|
| Mean P(over) | 0.452 | — | **0.479** |
| Brier | 0.2597 | **0.2469** | — |
| Spread of probabilities (sd) | 0.134 | 0.057 | — |
| Over hit rate where the model said ≤ 20% over (≥ 80% under) | ≤ 0.20 | — | **0.43** |
| Over hit rate where the model said 60–70% | 0.65 | — | 0.57 |
| Model's information beyond the book (regression coefficient) | 0.06 (SE 0.06): none | | |

**This is the direct evidence on your question.** Against book lines, the model's strong unders (80%+) hit only about 57%, close to what the book implied. The model is overconfident, and its under lean against the book was wrong by about 2.7 points on average.

---

## e. Under lean

| Setting | Share of picks that are unders | Under-pick hit rate | Over-pick hit rate |
|---|---|---|---|
| Backtest, fixed line grid | 67.4% | 82.2% | 72.1% |
| Backtest, model's median lines | 98.6%¹ | 56.2% | 47.7% |
| October, book lines | under-leaning (model mean P(over) 0.452) | overs hit 47.9% | |
| **This week, book main lines** (162) | **73% (118 / 44)**; gap > 5 pts: 91 / 24; > 10 pts: 59 / 11; > 20 pts: 17 / 6 | not played yet | |

¹ An artifact, not a bias: on whole-number stats, a line at the median puts more than 50% of the probability on the under.

![This week's gaps](figs/slate_gaps.png)

**Where this week's net lean comes from** (mean model − book P(under) = +5.8 points):

| Markets | n | Mean gap toward under | Share of the net lean |
|---|---|---|---|
| Receptions + receiving yards | 78 | +9.4 pts | **≈ 79%** |
| QB (attempts, completions, yards, TDs) | 48 | +3.5 pts (yards +6.9, attempts +4.5) | ≈ 18% |
| Rushing (attempts, yards) | 36 | +0.9 pts | ≈ 4% |

---

## f. Role changes

A **role change** is flagged when any of these holds: fewer than 4 prior games, a projection more than 35% away from the trailing 8-game average, or a depth-chart role different from the usage role. On the live slate the test is a book line more than 35% away from the trailing average.

**Backtest:** the error is much bigger on role-change rows, and in the **under** direction, meaning the sim projects too high for players whose role is shifting:

| Stat | Bias, stable role | Bias, role change | Below sim median (stable → change) |
|---|---|---|---|
| pass_yards | −0.6% | **−11.5%** | 49% → 64% |
| completions | −2.8% | **−15.4%** | 52% → 71% |
| rush_yards | +4.1% | **−13.6%** | 48% → 61% |
| rec_yards | +3.1% | −4.7% | 49% → 54% |

**This week:**

| | n | Mean gap toward under | Mean absolute gap |
|---|---|---|---|
| Stable role | 124 | +6.5 pts | 9.5 pts |
| Role change (book line far from trailing average) | 38 | +3.4 pts | **14.5 pts** |

Role-change markets drive the **size** of the biggest gaps: **10 of the 20 largest**. They account for only ~14% of the net lean, because they point both ways. The two cases you named:

- **Sam Roush, 3.5 receptions:** trailing 8-game average 1.4, sim median 1, line 3.5. The book is pricing a bigger role. Wednesday's injury report has **Colston Loveland (CHI TE1) as Did Not Participate**. The model's injury input only acts on game statuses (Out / Doubtful / Questionable), and those come out Friday, so it still gives Roush his old share. That's a role change the book sees and the model doesn't, not a sim bias. The model's 94% is untrustworthy here.
- **Joe Burrow, all four props:** trailing averages of 37 attempts, 27.5 completions, 312 yards. Sim means: 31.4 / 20.7 / 232. Lines: 35.5 / 23.5 / 273.5. **This is cause #2 below:** the sim doesn't know Burrow throws more than an average QB.

---

## g. Stars vs others (shrinkage)

Backtest, grouped by the player's trailing average (prior games only; Q5 = top fifth):

| Stat | Q5 trailing | Q5 sim | Q5 actual | Q5 bias | Q1 bias | Q5 below sim median |
|---|---|---|---|---|---|---|
| rec_yards | 66.1 | 55.6 | 59.9 | **+4.3 (+7.7%)** | −0.5 | **44.9%** |
| receptions | 5.30 | 4.65 | 4.83 | +0.18 (+3.9%) | −0.09 | 46.1% |
| rush_yards | 76.6 | 65.3 | 70.3 | **+5.0 (+7.7%)** | −7.0 | 44.7% |
| pass_yards | 275.7 | 238.6 | 245.7 | **+7.1** (Q4: +13.2) | −17.0 | 46.0% |
| pass_att | 37.3 | 32.5 | 34.1 | +1.7 | −3.9 | 46.0% |
| completions | 24.8 | 21.5 | 23.0 | +1.5 | −3.0 | 41.2% |

**Shrinkage is too strong.** The sim pulls stars down and low-volume players up. Pooled, these cancel out, which is why the pooled bias in item a looks small. **But books post props almost only for Q4/Q5 players.** This week's receivers average a trailing 40 receiving yards, so the props you see are drawn from exactly the group where the sim runs low. For Q5 players the actual beats the sim median about 55% of the time, so the model overstates the under by ~5 points before any other effect.

**QB volume is the extreme case.** Across 1,307 QB1 games:

| | sd across QBs | Correlation with actual attempts |
|---|---|---|
| Sim mean pass attempts | **0.64** | **0.04** |
| Trailing average | 5.34 | 0.19 |
| Actual | 8.88 | — |

The sim gives essentially every QB about 32.5 attempts. Its projection carries no player or team information about pass volume, and it is uncorrelated with the QB's own history (−0.09). This also flows down to receivers: QB pass-attempt misses correlate 0.56 with the team's receiving-yard misses.

**Related miss (it pushes toward *over*):** QB rushing isn't personalized either. Pocket passers (trailing 2.4 rushing yards) are simulated at 16.7 and run for 5.0; 86% land below the sim median. This produces the slate's largest **over** gap: Stafford over 0.5 rushing yards at 85% vs the book's 41%.

---

## h. Game level

| Check | Sim | Actual | Reading |
|---|---|---|---|
| QB1 pass attempts per team-game | 32.6 | 31.3 | The sim's volume is slightly **high**, not low |
| Tracked rushing attempts per team-game | 26.5 | 25.3 | Same |
| Share of player PIT variance explained by team-game: rec yards | 13.4% | 13.4% expected if independent | No excess game-level clustering |
| … receptions | 14.9% | 13.1% expected | Slight |
| … rush yards | 29.3% | 31.3% expected | None |

**"One low game script drags every prop in a game under" is not a backtest-wide pattern.** The sim's average game volume is slightly high, and player misses don't cluster by game beyond chance. Game-level misses come from QB volume (the narrow low tail in item b), and those feed receivers. That's cause #2 again, not a separate pace problem.

**This week's edges do cluster:** the top 20 gaps come from just 7 games, and **17 of them from 4 games**.

| Game | Top-20 gaps |
|---|---|
| KC @ LA | **7** (Corum, Emmett Johnson ×2, Stafford rushing, Mumpfield ×2, …) |
| JAX @ CHI | 4 (Roush ×2, Carlson ×2) |
| HOU @ PIT | 3 |
| CIN @ CLE | 3 (Burrow) |

The KC @ LA cluster is not one game script. The model and the book disagree on **who** gets the carries and targets: the model has Emmett Johnson at 49 rushing yards vs a 20.5 line, and Corum at 47 vs a 74.5 line. That's a role disagreement (item f). JAX @ CHI is the Loveland injury.

---

## Causes, ranked by how much of the under lean they explain

The shares are estimates from the slate breakdown and the backtest corrections. They don't add up neatly because the causes overlap.

| # | Cause | Explains | Evidence |
|---|---|---|---|
| **1** | **Shrinkage too strong for high-volume players**, and **QB pass volume with no player/team signal** | **~45–55% of the net lean**: most of the steady 5–10 point under lean on starters' receiving and QB markets | Q5 players beat the sim median 55% of the time (g); sim QB attempts sd 0.64, correlation with actual 0.04 (g); the book posts props for Q4–Q5 players only; receiving + QB = 97% of the lean (e) |
| **2** | **Role, injury and depth news the book prices and the model doesn't** | **~15% of the net lean, but half of the extreme gaps** (10 of the top 20, incl. Roush 94%) | Role-change rows: bias −5 to −15%, absolute gaps 14.5 vs 9.5 points (f); Loveland DNP on Wednesday (Roush); KC @ LA backfield disagreement (h) |
| **3** | **Overconfidence against the book**: the model's probabilities spread 2.4× wider than the market's | Amplifies 1 and 2 into 80–95% numbers | October: sd 0.134 vs 0.057; ≤20%-over picks hit 43% (d) |
| 4 | **QB volume distribution too narrow at the bottom** | Small; pushes some QB props toward over at low lines, toward under in the middle | Attempts/completions below p10: 19% (b) |
| — | Pooled center bias | **None, it points the other way**: the sim runs 1–5% *high*. Correcting it pooled adds unders (118/44 → 128/34) | (a) and the what-if below |
| — | Thin tails | **Not a cause**: top-5% and top-10% rates are about right | (c) |
| — | Game-level pace / one low script | **Not a cause in the backtest**; this week's edges concentrate by game because of role disagreements | (h) |
| ? | Unexplained remainder | ~30%: whatever else the book knows | October: the book beats the model, and the model adds no information beyond it |

### Quick what-ifs on this week's slate (analysis only, model untouched)

Each row adjusts the simulated samples using numbers fitted on the backtest, then recounts the unders and overs.

| Adjustment | Unders / overs (any gap) | Gap > 10 pts | Gap > 20 pts | Mean gap toward under |
|---|---|---|---|---|
| Baseline | 118 / 44 | 59 / 11 | 17 / 6 | +5.8 |
| Pooled center shift (backtest bias) | 128 / 34 | 64 / 8 | 19 / 6 | +7.2 ↑ |
| Wider spread (backtest ratio) | 119 / 43 | 58 / 9 | 13 / 6 | +5.8 |
| Center + spread | 131 / 31 | 63 / 6 | 16 / 6 | +7.1 ↑ |
| Per-quintile shift (stars up, low down) | 127 / 35 | 59 / 12 | **10** / 6 | +6.1 |
| Linear recalibration of the sim's own means | 131 / 31 | 60 / 7 | 20 / 6 | +7.5 ↑ |

**None of the after-the-fact corrections removes the lean.** Corrections built on the sim's own projection can't fix a projection that ignores player-specific volume. The per-quintile shift helps only at the extremes (17 → 10 gaps above 20 points). That points to fixing the **inputs** (player/QB volume, role news) or **blending with the book**, rather than shifting or stretching the output.

---

## What this means for step 3 (no changes made yet)

Ordered by expected value given the diagnosis:

1. **Model/book blend (0.2 / 0.3 / 0.5).** October's numbers say this is the biggest Brier and log-loss gain available, and it caps the overconfidence directly. *Catch:* scoring it against the book needs graded historical book prices, and those are gone. You'd need to either re-buy the backfill (~18.6k credits, your call) or grade week 13 onward as games finish (~160 markets a week, so many weeks before the numbers are reliable).
2. **Looser shrinkage for high-volume players, plus a QB/team pass-volume term** (trailing attempts, team pass rate). This targets cause #1, and the backtest data on disk can test it with no credits needed.
3. **Use Wednesday/Thursday practice status** (DNP / Limited) for the injury input instead of waiting for game statuses. This targets the Roush-type gaps.
4. **Wider low tail for QB volume** only. Small.
5. **Pooled center-bias correction:** I'd **skip** it or make it per-quintile, because the pooled version makes the under lean worse.
6. **Game-level pace:** low priority; the backtest shows no excess game clustering.

Each would sit behind a config flag with the current model kept as the default, and be reported against the baseline: Brier, log loss, under/over pick ratio, and hit rate per confidence level, against the book wherever book prices exist.

**Waiting on your approval before touching model code.** Also tell me whether book-relative scoring should use re-bought October prices (credits) or only live weeks going forward.
