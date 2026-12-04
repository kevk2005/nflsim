# Step 3 results: fixing the model's blind spots, in independent mode

**Bottom line:** three fixes clearly help on actual outcomes: **pass volume, QB rushing and QB early exits (low tail)**. Together with practice reports ("combination A") they improve Brier from 0.1803 to **0.1784** and log loss from 0.5263 to **0.5210**, the largest gain of any model change on file. The remaining fixes are neutral or worse.

**The under lean against the book barely moves:** 117/45 becomes 112/50 this week. What's left is mostly information the book has and the model can't see (Roush, Dobbins), plus overconfidence that none of these fixes targets.

**Nothing has been switched on.** Every fix is behind a switch in `config/model_fixes.toml` and all of them are off. The live app is unchanged.

---

## Setup

| | |
|---|---|
| Model | **Independent mode**: no book input of any kind (no anchoring, no blending, no tuning to book lines). QB exits off unless a fix turns them on. |
| Test | Walk-forward over 2024 → 2026 week 12: 749 games, 2,000 simulations per game. Every model is refit on data from before each week. |
| Same seeds | Every variant uses the same random seeds per game, so differences come from the fix, not from simulation noise. |
| Tuning | Fix settings were chosen on **2022–2023 only**, before any test game: shrinkage from 3 candidates, scramble and prior strengths, and the pass-tilt scale measured on a 2023 game. Nothing was tuned on 2024–2026. |
| Lines for Brier / log loss | Book-free proxy lines: each player's trailing 8-game median, rounded down, + 0.5. They are the same for every variant. ~59,600 over/under markets across 8 stats. |
| Book comparison | Only this week's 162 main-line props (the consensus no-vig probability), and only after simulating. |
| **Graded games with real saved prices** | **0.** None of the week 13 games has been played yet (the first one is tonight). The October history is gone and wasn't re-bought. The first ~160 gradeable markets arrive after this weekend; one week is far too few to judge a fix. |

---

## 1. What giving up the book's game lines costs

| | Brier | Log loss | Under/over picks | Pick hit rate | This week vs book (under/over) |
|---|---|---|---|---|---|
| Market-anchored (previous default) | 0.1803 | 0.5263 | 44,316 / 15,206 | 71.1% | 118 / 44 |
| **Independent (new baseline)** | **0.1803** | **0.5263** | 44,001 / 15,624 | 71.0% | 117 / 45 |

**Nothing measurable.** For player props, anchoring each game's margin and total to the book's line did not improve accuracy on actual outcomes, and it wasn't the source of the under lean.

---

## 2–7. Each fix against the independent baseline

| Fix | Brier | Log loss | Under/over picks | QB attempts: correlation with actual | QB attempts below p10 | This week (under/over) | Gap > 10 pts (under/over) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Baseline (independent) | 0.1803 | 0.5263 | 44,001 / 15,624 | 0.015 | 19.2% | 117 / 45 | 58 / 14 | |
| 2. Looser shrinkage | 0.1808 ↑ | 0.5284 ↑ | 44,101 / 15,191 | 0.015 | 19.2% | 113 / 49 | 49 / 14 | Mixed: targets met for high-volume players, overshoots for low-volume ones, accuracy slightly worse |
| 3. QB pass volume | **0.1797** | **0.5247** | 44,381 / 15,117 | **0.191** | 17.6% | 116 / 46 | 59 / 17 | **Keep**: correlation target met |
| 4. QB rushing | **0.1793** | **0.5241** | 43,991 / 15,513 | 0.144 | 19.2% | 114 / 48 | 52 / 13 | **Keep**: largest single gain |
| 5. Practice reports | 0.1803 | 0.5264 | 43,915 / 15,689 | 0.015 | 19.2% | 113 / 49 | 51 / 14 | Neutral in the backtest; useful midweek (see below) |
| 5b. Role changes | 0.1808 ↑ | 0.5279 ↑ | 43,808 / 15,728 | 0.015 | 19.2% | 117 / 45 | 56 / 13 | **Drop** |
| 6. Low tail (QB early exits) | 0.1803 | **0.5256** | 44,199 / 15,298 | 0.002 | **14.4%** | 122 / 40 | 59 / 14 | **Keep**: target partly met |
| 7a. Center shift | 0.1806 ↑ | 0.5269 ↑ | 44,782 / 14,844 | — | — | (n/a) | | **Drop**: failed, as expected |
| 7b. Game pace | 0.1805 ↑ | 0.5271 ↑ | 44,007 / 15,495 | 0.064 | 18.8% | 115 / 47 | 55 / 14 | **Drop**: failed, as expected |

For reference, the actual under rate at these lines is 66.9%, and the baseline's average P(under) is 66.6%. **On actual outcomes the model has no overall under bias.**

### 2. Looser shrinkage (bias = actual − sim, as % of sim; 0 is right)

| Stat | Baseline low-volume fifth / high-volume fifth | With the fix |
|---|---|---|
| Receiving yards | −9.7% / +5.6% | +2.8% / +2.4% |
| Receptions | −5.6% / +3.4% | +7.8% / +0.1% |
| Targets | −3.2% / +3.1% | +9.7% / +0.5% |

- **High-volume players move to about zero.** That's the group the book posts props for.
- **Low-volume players overshoot** to too low.
- **Accuracy is slightly worse**, because looser shrinkage also chases noise.
- It doesn't touch QB or rushing bias, which come from volume, not usage shares.

### 3. QB pass volume

- **Correlation with actual attempts: 0.015 → 0.191**, matching the trailing average's 0.192, which was the target.
- **Spread of projected attempts across QBs:** sd 0.64 → 1.71.
- **QB volume bias, low-volume / high-volume fifth:** attempts −12.1% / +5.0% → −8.3% / +2.5%; pass yards −10.1% / +2.1% → −6.8% / +0.7%.
- **Spill-over to receivers barely shrinks.** The spread of team receiving-yard misses goes from 69.9 to 69.1 yards. QB attempt misses still move with receiver misses (correlation 0.58 → 0.56). Most of that is game-to-game randomness that no pregame input predicts.

### 4. QB rushing (rushing yards by the QB's own trailing rushing)

| QB group | Trailing | Actual | Baseline sim (bias) | With fix (bias) |
|---|---|---|---|---|
| Pocket passers | 2.3 | 5.2 | 16.8 (−11.5) | 9.0 (**−3.7**) |
| Q2 | 8.1 | 10.7 | 17.6 (−6.9) | 13.5 (−2.7) |
| Q3 | 15.3 | 15.7 | 18.7 (−3.0) | 18.1 (−2.4) |
| Q4 | 24.1 | 23.7 | 20.1 (+3.7) | 24.6 (−0.8) |
| Running QBs | 38.9 | 33.6 | 24.4 (+9.2) | 34.2 (**−0.5**) |

- **The error goes to about zero** for running QBs, and from 11.5 to 3.7 yards for pocket passers.
- **Rushing-yards Brier:** 0.1260 → 0.1233.
- **This also removes the slate's biggest over gap:** Stafford over 0.5 rushing yards at 85% drops out of the top 10.

### 5. Practice reports

**Backtest: neutral.** History keeps only each week's final report, and by Friday nearly every injured player already has a game status, which the model already uses. Only 29 players across three seasons had their chance of playing cut by more than 5 points.

**Midweek:** I measured the play rate for "DNP at the last known practice", any final status, over the 3 prior seasons:

| Last known practice | Played |
|---|---|
| DNP | 27% |
| Limited | 71% |

Those rates come from final-week rows. A Wednesday DNP plays more often than a Friday DNP, so this **overstates** the midweek effect; the daily snapshots will measure the real Wednesday/Thursday rates.

With the current Wednesday report:
- **Loveland** (DNP) gets 27%.
- **Sam Roush**, 3.5 receptions: model P(under) 95.5% → 93.5%, against the book's 57%.

The model still gives Roush about 1.2 catches, because it spreads Loveland's targets across the whole team rather than to Roush as the clear replacement. The book is pricing that specific role change.

**5c (daily snapshots):** in place. Every data refresh now saves `data/raw/injury_snapshots/<season>_<date>_<weekday>.parquet`. Today's (Thursday) is saved. The server only starts collecting once this code is deployed there.

### 5b. Role changes

Fails, both on the pre-test check (2022–23) and on 2024–26:
- **Brier** 0.1803 → 0.1808.
- **Rushing on role-change rows:** −12.5% → −11.6%.
- **No effect on the largest role-change misses:** QB completions (−16.5%) and pass yards (−11.5%) for new and backup starters. Those come from team passing volume, which fixes 3 and 6 partly address.
- **On the slate:** role-change cases in the top 20 gaps go from 10 to 11.

Kept in the code (off) for the record; not recommended.

### 6. Low tail (QB early exits)

| | Baseline | With fix |
|---|---|---|
| QB attempts below the sim's p10 (target ~10%) | 19.2% | **14.4%** |
| Completions below p10 | 19.6% | 14.4% |
| Pass yards below p10 | 15.9% | 12.2% |
| Average attempts (actual 31.3) | 32.6 | 31.6 |

- **About a third of the gap to 10% closes.** The rest of the short QB games are full games with low passing volume, not early exits.
- **Log loss improves; Brier is flat.**
- **This week it adds unders** (122/40). Those are backed by real short games, not a bias.

### 7. Center shift and pace

Both made things worse, as you expected:
- **Center shift:** a per-stat multiplier learned from earlier weeks only.
- **Pace:** team seconds per play.

---

## Combined

| | Brier | Log loss | QB attempts correlation | QB attempts below p10 | This week (under/over) | Gap > 10 pts | Gap > 20 pts | Mean \|gap\| vs book |
|---|---|---|---|---|---|---|---|---|
| Baseline (independent) | 0.1803 | 0.5263 | 0.015 | 19.2% | 117 / 45 | 58 / 14 | 16 / 7 | 10.6 pts |
| **A: pass volume + QB rushing + low tail + practice** | **0.1784** | **0.5210** | **0.238** | **12.0%** | 112 / 50 | 51 / 13 | 12 / 5 | **9.7 pts** |
| B: A + looser shrinkage | 0.1786 | 0.5223 | 0.238 | 12.0% | 113 / 49 | 46 / 12 | — | — |

### Calibration (proxy lines, picked side): model probability → actual hit rate

| Group | Baseline | Combination A |
|---|---|---|
| 50–60 | 54.9 → 53.8 | 54.9 → 53.9 |
| 60–70 | 64.8 → 60.7 | 64.7 → 61.8 |
| 70–80 | 74.7 → 68.3 | 74.6 → 69.7 |
| 80–90 | 84.8 → 77.4 | 84.8 → **79.1** |
| 90+ | 96.9 → 95.4 | 96.9 → 95.9 |

The combination is better calibrated in every group, but it's **still overconfident in the 60–90% range by 3–6 points**. None of these fixes targets that; it's the main remaining blind spot (see recommendation).

### Bias by stat, combination A

| Stat | Baseline bias | Combination A bias | Below sim median (should be 50%) |
|---|---|---|---|
| pass_att | −4.2% | +0.6% | 55.3% → 50.2% |
| completions | −5.3% | −0.8% | 56.3% → 50.7% |
| pass_yards | −3.3% | +1.2% | 51.9% → 48.5% |
| rec_yards | +1.4% | +2.7% | 49.0% → 48.4% |
| rush_yards | −4.0% | −6.4% | 50.1% → 50.7% |

Rushing is a little worse, driven by over-projected backup RBs: the bottom quintiles run 15–30% too high in both versions.

### Combination A by player-volume fifth (low-volume → high-volume)

| Stat | Baseline | Combination A |
|---|---|---|
| Pass attempts | −12.1% … +5.0% | −4.4% … +4.4% |
| Completions | −15.0% … +6.5% | −8.2% … +7.7% |
| Receiving yards | −9.7% … +5.6% | −8.5% … +6.6% |

### This week's slate (combination A vs the book's no-vig probability)

| | Baseline | Combination A |
|---|---|---|
| Unders / overs (any gap) | 117 / 45 | 112 / 50 |
| Gap > 5 pts | 85 / 23 | 87 / 23 |
| Gap > 10 pts | 58 / 14 | 51 / 13 |
| Gap > 20 pts | 16 / 7 | 12 / 5 |
| Mean gap toward under | +5.1 pts | +5.2 pts |
| Top 20 gaps, role-change cases | 10 | 12 |
| Top 20 gaps by game | KC@LA 7, JAX@CHI 4, … | KC@LA 8, JAX@CHI 4, DAL@SEA 4, … |

**Called-out players, model P(under) vs the book's no-vig:**

| Player | Market | Book | Baseline | Combination A |
|---|---|---|---|---|
| Joe Burrow | pass att 35.5 | 47.8% | 74.5% | **55.5%** |
| Joe Burrow | completions 23.5 | 47.2% | 70.3% | **56.8%** |
| Joe Burrow | pass yards 273.5 | 50.0% | 70.5% | **58.7%** |
| Joe Burrow | pass TDs 1.5 | 37.9% | 41.8% | 36.3% |
| Sam Roush | receptions 3.5 | 56.9% | 95.5% | 93.8% |
| Sam Roush | rec yards 25.5 | 50.0% | 87.1% | 84.5% |

**Biggest gaps remaining with combination A:**
1. J.K. Dobbins rush yards 7.5: book 50%, model 12% under. The book's line is a quarter of his trailing 31.5 yards, which signals news the model doesn't have.
2. Roush ×2.
3. Konata Mumpfield ×2.
4. Woody Marks ×2.
5. Stephen Carlson.
6. Dak Prescott pass attempts 36.5: model 76% under.
7. Emmett Johnson.

**Most are role or news cases** where the book's line sits far from the player's own recent numbers.

**Burrow is fixed**: his gaps go from 22–27 points to 6–9. **Roush isn't**, and can't be without knowing how the team plans to replace Loveland.

---

## Recommendation

1. **Switch to independent mode.** It costs nothing on props and meets your rule that no book information goes in.
2. **Turn on combination A:** `pass_volume`, `qb_rush`, `low_tail`, `practice`. It's the best on both scores, the best calibrated, and the most realistic on QB volume and rushing.
   - Practice is neutral in the backtest. I'd keep it because it's the only fix that acts on midweek reports. Leave it off if you'd rather only enable fixes proven in the backtest.
3. **Leave off:** `shrink` (it helps high-volume players but costs accuracy, and B is worse than A), `role_shift`, `pace`, and the center shift.
4. **Next blind spot, not in this round:** overconfidence. Picks the model rates 70–90% hit 4–6 points less often than it says. That's a spread problem in player usage (game-to-game share variation), separate from the center fixes tested here.

**The under lean against the book will remain** (112/50 with combination A), and the backtest says it isn't a bias against actual results. Whether those unders beat the book can only be answered by grading real prices. That data starts arriving this weekend, roughly 160 markets a week, and needs many weeks. The alternative is re-buying the October history, which I haven't done.

**To turn it on after your approval:** set `mode` to `independent` in the app settings, and set the four switches to `true` in `config/model_fixes.toml`. The app still needs one small change to read that file and pass the fixes to the simulation; it's not done yet, on purpose.

---

## What changed in the code (all switched off; the live app is unchanged)

- **`src/nflsim/fixes.py`** (new):
  - the `Fixes` switches and `load_fixes()`;
  - rate tables built from play-by-play (`data/processed/fix_rates.parquet`, `fix_qb_rates.parquet`);
  - each fix's logic.
- **`config/model_fixes.toml`** (new): every switch is `false`.
- **`simulator.py`:**
  - `Matchup.pass_tilt` and `pace_mult` (off = (0, 0) and (1, 1));
  - `pipeline.simulate_game(..., fixes=None)`.
- **`players.py`:**
  - `PlayerParams.k_share_qb`, `TeamPlayers.qb_scr_mult`, the `role_shift` option;
  - a separate random stream for the fixes, so results with every fix off are **identical** (checked).
- **`pipeline.py`:** the no-injury team model used by `inj_margin` is now cached per week, which makes independent mode ~2× faster with the same results.
- **`refresh.py`:** a daily injury-report snapshot step (5c).
- **App edge:**
  - changed to the model's chance minus the book's **no-vig** chance (the median of each book's de-vigged two-sided price), with pushes excluded;
  - one-sided markets (anytime TD) have no no-vig price: they keep 1/decimal and are flagged `vig_included`;
  - this is in the local code only, not deployed.
- **Diagnostics:**
  - `diagnostics/fix_backtest.py` (walk-forward and slate runs);
  - `diagnostics/fix_eval.py` (scoring);
  - `diagnostics/run_all.sh`;
  - outputs in `diagnostics/out/`.
- **Tests:** `tests/test_fixes.py`, covering the switches, the shipped config being all off, scramble conversion, and no-vig pairing.
