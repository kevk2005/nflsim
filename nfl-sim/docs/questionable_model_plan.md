# Questionable-player model: plan (written 2026-12-06; plan only, no code until the user reviews it)

Goal: the chance that a player listed **Questionable** plays, from practice participation, final status, position
and injury type. Fit walk-forward (each season from its 3 prior, as props rule v2.1); evaluate on 2025 against the
current rule. Report only: nothing tuned on 2026.

## What exists today
- **`[q_active]`** (`pbp_stage3/q_active.py`, fit 2019-22, checked 2023-24): P(plays | Questionable, final practice
  status, position group), cell rates shrunk toward the group rate with K = 20 pseudo-players.
  - Used by the Saturday re-simulations of forward v2 / v2.1 / v2.2 (`forward_v2.questionable`) and by the
    screen/backtest availability model (`availability.py`).
- **"Questionable = plays"** is what the other paths do. A Questionable player stays in his slot in:
  - the Tuesday / Wednesday forward runs (before the reports);
  - the 2026 blind and backtest runs, and therefore the props scoreboard (`stage3_roles_status_ho`: players are
    removed only for roster status other than ACT, or for Out).
- So the comparison on 2025 has two baselines: "Questionable = plays" and today's `[q_active]`.

## Data facts (checked 2026-12-06)
- **Practice participation by day is not in the history.** The nflverse injury table has one row per player-week:
  the final practice status (usually Friday's) and the game status.
  - A Wed / Thu / Fri pattern (for example DNP-DNP-limited vs full-full-limited) cannot be built for 2019-25.
  - Daily patterns exist only from our own snapshots: `data/raw/injury_snapshots/` holds one file today (2026-12-03,
    Thursday). Collecting Wed / Thu / Fri snapshots from now on would make a day-pattern model possible later
    (about a season of data before it could be fit). That collection is a separate decision; it is not part of
    this plan.
- Injury type: `report_primary_injury` (free text; grouped below into 10 body-part groups).
- "Played" = any offensive or special-teams snap (PFR snap counts joined to gsis ids), as in `q_active.py`.

## How often Questionable players actually played (2019-25; WR / RB / TE; 2,881 player-games)
Overall: **67.3%**. That means "Questionable = plays" is wrong about a third of the time.

By final practice status:

| final practice status | n | played |
|---|---:|---:|
| did not practice (DNP) | 460 | 44.6% |
| limited | 1,835 | 69.6% |
| full | 539 | 77.7% |
| none listed | 47 | 76.6% |

By position and final practice status:

| position | DNP | limited | full |
|---|---:|---:|---:|
| RB | 37.6% (125) | 64.7% (556) | 73.5% (166) |
| WR | 48.6% (257) | 72.5% (926) | 78.7% (239) |
| TE | 42.3% (78) | 70.0% (353) | 81.3% (134) |

By injury group (all statuses; and when the final status is DNP):

| injury group | n | played | n (DNP) | played (DNP) |
|---|---:|---:|---:|---:|
| groin / hip / quad / calf | 489 | 70.8% | 65 | 52.3% |
| knee | 451 | 69.0% | 64 | 35.9% |
| ankle | 424 | 68.9% | 56 | 37.5% |
| hamstring | 411 | 57.9% | 54 | 25.9% |
| shoulder / arm / hand | 304 | 66.8% | 30 | 33.3% |
| back / ribs / chest | 280 | 67.9% | 43 | 39.5% |
| foot / toe | 194 | 72.7% | 38 | 50.0% |
| illness | 166 | 65.1% | 89 | 64.0% |
| concussion | 96 | 62.5% | 5 | 40.0% |
| rest / personal | 23 | 52.2% | 10 | 50.0% |

By season: 64.2% (2019), 66.8%, 71.2%, 70.4%, 65.4%, 64.6%, 67.7% (2025).

What this suggests (descriptive only; nothing is fit yet):
- Final practice status carries most of the signal: DNP 45% vs full 78%.
- Hamstring is the clearest injury effect: 58% overall and 26% after a DNP.
- An illness DNP is much less telling (64% played).
- Cells get small fast: injury x status x position has many cells under 30.

## Model (at most 2 variants, both chosen now)
Both predict P(plays) for each Questionable WR / RB / TE player-week from that week's final report only.
- **Q1: today's `[q_active]` form, refit walk-forward.** Cells = position group x final practice status, shrunk
  toward the group rate (K = 20). The only change is the fit window.
- **Q2: Q1 + injury group.** A logistic regression with a penalty (ridge), on:
  - position group and final practice status (as Q1);
  - injury group (10 groups above);
  - one interaction, DNP x injury group, because the table shows the injury matters most after a DNP.
  - The penalty strength is chosen by leave-one-season-out on the 3 fit seasons only.
- Not included: day-by-day practice pattern (no history; see above), player history (for example how often this
  player played when Questionable before; too sparse), and team effects. Each is a candidate for later, not a
  variant now.

## Fit and evaluation (walk-forward, matching rule v2.1)
- Season s is predicted by a model fit on s-3 .. s-1 only (2025: fit on 2022-24).
  - **Open for the user:** whether to drop 2021 here as for availability. The rule v2.1 exclusion names the
    availability calibration. `[q_active]` feeds availability, but its 2019-22 fit includes 2021. Suggested
    default: follow availability (drop 2021) so one rule covers both. This only matters for the 2023 / 2024 splits.
- **Primary test: 2025**, against both baselines ("Questionable = plays", i.e. P = 1, and today's `[q_active]` fit
  2019-22):
  - log loss and Brier score per player-week, with SEs (bootstrap over team-weeks);
  - calibration by decile and by final practice status;
  - "Questionable = plays" scores very badly on log loss by construction (P = 1 is infinitely wrong on a miss).
    The log loss uses P clipped at 0.99, and the Brier score is reported as the fairer comparison.
- Also reported (not used to choose): 2023 and 2024 walk-forward results, and 2026 to date as a final look.
- Adoption rule, set now: Q2 replaces Q1 only if its 2025 Brier score is lower by more than 1 SE. Otherwise Q1.
- **Downstream effect (report only):** one screen run on the 2025 split, v2.2 + V1 with the chosen model in the
  availability path, vs the same with "Questionable = plays". Reported as prop biases for the players who were
  Questionable. Judged under rule v2.1 only if it is later proposed as an engine change.

## Usage when a Questionable player plays (report only; added 2026-12-06 at the user's request)
Do Questionable players who play get their usual workload? Today the sim gives them their full share.
- **Who:** Questionable WR / RB / TE player-weeks where the player played (2022-25, plus 2026 to date reported
  separately).
- **Measured:** offensive snap share, targets and carries in that game, each as a ratio to his **prior active
  average** = the mean over his last 6 active games before that week (same or previous season; at least 3 games, or
  the row is left out).
- **Control:** the same ratio for the same slots' players who were not on the report that week, so regression to the
  mean and game script are netted out. Reported: Questionable ratio, control ratio, difference with SE (bootstrap
  over team-weeks).
- **Split by:** final practice status (DNP / limited / full), position group, and hamstring vs other.
- Decides nothing. A clear shortfall (for example DNP-then-played at about 80% of usual snaps) would become a
  separate plan for a usage multiplier, judged under the rule.
- Runtime: data only, a few minutes. Same module as the fit (`q_model.py`), no extra sims.

## Proposal (not built): weekly injury-report snapshots on the server
Gives the day-by-day practice pattern that the history lacks (see "Data facts").
- **What:** a small script `~/injury_snapshots/snap.py`, run by kevin's crontab **Wed, Thu and Fri at 23:30 UTC**
  (after the day's report, about 20:00-21:00 UTC during the season), plus Sat 23:30 UTC for the final statuses of
  Saturday games.
- **How:** download the current season's injuries file from the same data release the existing data refresh already
  uses for `data/raw/injuries/<season>.parquet`, and save it unchanged with a `snapshot_utc` column as
  `~/injury_snapshots/<season>_<date>_<Day>.parquet` (the 2026-12-03 file has this form). About 0.5 MB per file,
  under 10 seconds.
- **Check before building:** whether that release really updates each day during the week. The 2026-12-03 Thursday
  file has practice statuses, but one file cannot show it. If it updates only once a week, the job saves nothing new
  and another source would have to be proposed separately.
- **Does not touch the odds job:** its own script, directory and crontab line. It shares no files, locks or
  credentials with the odds pull, uses no API key, and does not read `.env`. Its times avoid the odds job's fixed
  runs and the 10:45-11:30 UTC window. It writes nothing as root and does not change the website or Docker.
- **Copying back:** with the weekly results pull, read-only (scp as kevin). Snapshots stay out of git, like odds.
- Building it needs the user's OK (server change).

## Risks
- **Selection in the label:** a Questionable player can be ruled out on game day, and some played only special
  teams. "Played" is any snap, so a player who played 3 snaps counts as played, while props treat him as active
  (books do not void). Reported: the share of "played" with fewer than 10 offensive snaps, by status.
- **Free-text injuries:** grouping by keyword. Unmatched text goes to "other". Reported: the share of rows in "other".
- **Report changes over time:** the "Questionable" bar moved after the 2016 removal of "Probable", and teams use it
  differently. The season rates are stable (64-71%), so a 3-season window looks safe.
- **Game-day news:** inactives come out about 90 minutes before kickoff (item F). Any run after that should use the
  actual list, not this model. This model is for runs before that.
- Overfitting: Q2 has about 25 coefficients on about 1,200 player-weeks per 3-season window. The penalty and the
  1-SE rule are there for that.

## Runtime estimate
- Fit and evaluate Q1 / Q2 on all splits: under 5 minutes (data only).
- Downstream screen run on the 2025 split: about 5 minutes, after Phase A for 2025 is built.
- Code: one module (`pbp_stage3/q_model.py`) plus tests that the fit window is s-3 .. s-1. No code until reviewed.
