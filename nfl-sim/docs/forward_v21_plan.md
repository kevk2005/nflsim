# Forward track v2.1: freeze plan (draft 2026-12-05, waiting for OK)

v2.1 = v2 plus Stage 3 items 1-3, run beside v1 and v2 (both untouched) for the rest of the 2026 season and the
playoffs. Nothing is frozen until this plan is approved.

## Model (vs v2)

| part | v2 (tag pbp-forward-v2) | v2.1 |
|---|---|---|
| Slots | snap slots | snap slots with injury-exit games out of the history (item 1c) |
| Availability | Saturday: Questionable slot players active with [q_active]; nothing else | + surprise inactives (P(inactive / no status)), in-game exits (hazard per team play), proportional redistribution with QB shares fixed; Tuesday and Saturday |
| Share calibration | [usage_calibration] | [usage_calibration_av] (full-availability games) |
| Per-game share variation | none | gamma multipliers, a per kind x slot class ([share_noise]) |
| Pass/run mix | none | per-sim per-team pass-call shift, sigma ([pass_mix]); proe scale stays 1 |
| Everything else | QB term, YAC shift, scramble, run shrink, goal line, RB2 TD calibration, QB starter rule | unchanged (same code paths) |

## Live configs (to fit before the freeze; each with its fit date)

- [availability_live]: done (2019-24 without 2021, COVID-list player-games out).
- [usage_calibration_av_live]: factors refit on 2019-24 full-availability team-games (backtest version: 2019-22).
- [share_noise_live]: concentrations refit on 2019-24.
- [pass_mix_live]: sigma refit on 2019-24 (k stays 1).
- 2021 is left out only for availability (your rule); the others use 2019-24. 2025-26 is not used for fitting
  (holdout spent; not tuned to).

## Forward-time inputs

- **Item 1c in 2026:** play-level participation data for 2026 is not on disk (2016-25 are), so 2026 exits can't be
  found the backtest way. Proposal: a snap-count proxy (PFR snap share below 60% of his walk-forward estimate,
  plus the same injury evidence), validated on 2019-25 against the participation-based exits (precision /
  recall reported) before the freeze. If nflverse publishes 2026 participation, use it instead. On Tuesdays the
  last game's evidence (next week's injury listing) is not out yet, so that game stays in the history until
  Saturday's run.
- **Tuesday:** every slot player has P(inactive / no status) and the exit hazard; the QB rule as in v2.
- **Saturday:** final report: Out / Doubtful leave the slots (as v2), Questionable via [q_active], others
  P(inactive / no status); re-simulates only games with a listed slot player (as v2).
- Props of players who sit in a sim: as v2 (own props over the sims where he plays).

## Validation before the freeze

1. Final-mode run (re-solved anchors) of plain vs plain_av_dir_pm on the control + QB-change samples, as the
   plan requires once per adopted item, done once for the bundle. **Estimate about 35-40 min (two variants,
   about 15-20 min each). Over 20 min, so it needs your OK; hard stop at 1.5x (60 min).**
2. Fresh-data tests for v2.1 Tuesday and Saturday modes (copy of src / config / raw / v1-processed files, no
   stage3_* tables, no cache), plus the v2 test still passing.
3. All fast and slow tests; walk-forward tests.
4. A dry run of week 15 on the PC (Tuesday + Saturday), output columns checked against v2.

## Code and outputs

- New module stage3/forward_v21.py reusing the v2 functions; config/forward_freeze_v21.json (SHA-256 of every
  file read), output folder <season>/v2.1/, grading by forward_v2_grade into v2.1/graded/.
- New job module stage3/forward_v21_job.py: same steps as v2's job, waits for v1 *and* v2 to finish, own log.
- Tag pbp-forward-v2.1 on the branch commit after the tests pass; the freeze file fingerprinted at that commit.

## Server (needs your OK at the time; nothing installed before)

- New worktree ~/nflsim-v21 at the tag, own venv, own .env (copy of v2's, own data copy), rsync as v2.
- Cron (UTC): Tue 12:00, Wed 12:00 grade-only, Sat 15:00 (each after the v2 job). Three new lines; v1 and v2
  lines unchanged; crontab backed up first.
- Healthcheck: a new check (period 4 days, grace 1 day) for V21_HEALTHCHECK_URL; I need its URL (or an API key
  to create it).
- First run timed and reported; memory check as v2 (RAM + swap >= 2.5 GB).

## Open decisions

1. OK for the ~35-40 min final-mode run.
2. Live refits on 2019-24 as listed (or keep the 2019-22 fits for some).
3. The 2026 exit proxy for item 1c (or run v2.1 without 1c for 2026 games).
4. Cron times and the healthcheck URL.
