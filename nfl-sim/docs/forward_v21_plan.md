# Forward track v2.1: freeze plan (approved 2026-12-05 in parts; freeze waits for the final-mode results and the fresh-data test)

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
- [usage_calibration_av_live]: done 2026-12-05 (74f2ae8), factors on 2019-24 full-availability team-games.
- [share_noise_live]: done 2026-12-05, concentrations on 2019-24 (e.g. carry RB1 11.9 vs 11.5, target WR1 91.4 vs 93.6).
- [pass_mix_live]: done 2026-12-05, sigma 0.2007 (SE 0.0099) on 2019-24; k = 1 (user).
- 2021 is left out only for availability (your rule); the others use 2019-24. 2025-26 is not used for fitting
  (holdout spent; not tuned to).

## Forward-time inputs

- **Item 1c in 2026:** no 2026 participation data. The snap-count stand-in (stage3/exit_proxy.py,
  diagnostics/pbp_stage3_exit_proxy.md) failed the rule set before its results (2023-25: recall 0.82, precision
  0.44, slot agreement 98.8% < 99%), so per the user's rule v2.1 runs **without 1c for 2026 games**: 2026 exit
  games stay in the snap history; 2016-25 history keeps participation exits out (as the backtest).
- **Tuesday:** every slot player has P(inactive / no status) and the exit hazard; the QB rule as in v2.
- **Saturday:** final report: Out / Doubtful leave the slots (as v2), Questionable via [q_active], others
  P(inactive / no status); re-simulates only games with a listed slot player (as v2).
- Props of players who sit in a sim: as v2 (own props over the sims where he plays).

## Validation before the freeze

1. Final-mode run (re-solved anchors) of plain vs plain_av_dir_pm on the control + QB-change samples, as the
   plan requires once per adopted item, done once for the bundle. Approved with a 60 min hard stop on a 35-40 min
   estimate; the timed probe (one anchor iteration, 400 games x 300 sims: 74 s) puts it at about 68 min, since
   the solve always runs all 9 iterations (max error never reaches 0.25 at 300 sims). Re-asked 2026-12-05.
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

## Decisions (user 2026-12-05)

- Live refits on 2019-24: approved, done. Proportional with QB fixed for RB / WR / TE: approved.
- Item 1c in 2026: stand-in only if it matches closely -> it doesn't; without 1c.
- Cron Tue 12:00, Wed 12:00 grade-only, Sat 15:00 UTC: approved. Alerts on Discord only until the user sends
  the nflsim-weekly and nflsim-v21 healthcheck URLs.
- Final-mode run: approved (both variants, 3 h ceiling, 4 workers after two memory stops); done 2026-12-05,
  diagnostics/pbp_stage3_final_v21.md. Pool workers now recycle and die with the runner (276a1a9).
- Fresh-data tests: v2.1 Tuesday and Saturday (each from its own fresh copy) and v2 pass. A Saturday-first run
  on a fresh checkout needed the Tuesday roles table: fixed (built when missing). Saturday simulation checked on a
  synthetic week-14 report (nflverse had not published week 14).
- Server memory: v2.1 is single-process like v1 / v2 (no pool, so no worker growth); full-week peak on the PC
  2.05 GB Tuesday, 2.28 GB Saturday vs v2 2.09 GB (v2 measured 1.29 GB on the server).
- Open: the user's OK to tag pbp-forward-v2.1.
