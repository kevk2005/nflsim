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
