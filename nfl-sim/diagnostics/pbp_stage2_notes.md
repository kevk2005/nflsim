# Stage 2 working notes (feed the Stage 2 report)

## Step 4: team clock habits (timeouts, spikes)

Checklist item 4 asked to fix the end-of-half timeout/spike gap (backlog item 3) with team clock tendencies.
First check: do teams have persistent timeout habits? `diagnostics/stage2_timeout_tendencies.py` rates each
team's timeout calls against the Stage 1 timeout tables (last 5:00 of each half, outside the end-of-half
table), with the same walk-forward machinery as the other tendencies (2018-2026, tuned on 2019-2024).

| Tendency | Tuning skill (2019-24) | Holdout 2025 | Holdout 2026 |
|---|---:|---:|---:|
| Offense timeouts | 0.3% | 0.3% | 0.1% |
| Defense timeouts | 1.1% | 0.1% | 1.6% |
| (for comparison) pace | 31% | 23% | 27% |

Skill = share of game-to-game variation the team's past explains. Timeout habits barely persist, so a team
term would add noise, not fix the gap. **Not added to the engine.** The spike / late-timeout gap is a
league-level end-of-half modeling issue (sim offenses reach the last seconds with a timeout left more often).
Open for the user: fix it at league level in Stage 2, or leave it in the backlog.

## Step 5: recency weights for time between snaps

Stage plan item 8. Mean runoff (normal tempo) by season: 2022 30.45 s, 2023 30.32, 2024 30.42, 2025 30.98,
2026 30.82. `diagnostics/stage2_recency.py` trains on 3 seasons with weights r^(seasons before the latest) and
scores the next season's cell means:

| r | Tuning loss (test 2021-24) | Holdout loss (test 2025, 2026) |
|---:|---:|---:|
| 1.0 (equal, Stage 1) | 2.78 | 1.53 |
| 0.6 | 2.54 | 1.48 |
| **0.4 (chosen)** | **2.49** | 1.50 |
| 0.2 | 2.55 | 1.58 |

Applied to the runoff and out-of-bounds runoff tables (2023/2024/2025 weights 0.16/0.4/1). The 2024->2025 jump
(+0.66 s) can't be predicted from earlier seasons by any weighting; recency mostly helps 2026. Quick check:
plays per team 62.7 -> 62.4, drives 11.1 -> 11.0.
