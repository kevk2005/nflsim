# Forward track v2 (Stage 3 model): design, waiting for OK (2026-12-05)

Goal: run the Stage 3 model next to the frozen v1 for the remaining 2026 weeks, on the same odds pulls, graded the
same way, so the two are compared on identical games and props. v1, its tag `pbp-forward-v1`, its cron lines and
its outputs stay as they are.

## What v2 is

Frozen at a new tag `pbp-forward-v2` on stage3-qb, taken at your OK (after the current mean-fix items):
- engine3 with plain walk-forward touch shares (calibrated: other-player mass, slot-class factors), snap slots
  from the Tuesday roles table (no injury filter on Tuesday);
- Stage 3 QB term with the live c ([qb_c_live], fit 2023-25);
- slot YAC shift [ypt_calibration_live] (2019-24), per-QB scramble rate with the engine offset and yards shifts,
  kneels credited to the QB, run-yards matchup shrink (k = 0.21);
- the TD fix only if you approve it and it passes before the tag; otherwise v2 starts without it;
- anchors solved with engine3 + usage (the final-mode rule), same targets as v1 (consensus spread/total).

Not in v2: availability, Dirichlet share variation, pass/run mix (later items; a v3 tag if you want them in the
forward track).

## Runs

1. **Tuesday** (cron, 11:00 UTC = 06:00 EST, after v1's 10:00 UTC job, before the 08:00 ET early odds pull):
   uses v1's refreshed data, so no second refresh. Skips and alerts if v1's job is still running or if RAM +
   swap free is under 2.5 GB.
2. **Saturday re-run** (cron, Saturday 14:00 UTC), after Friday's final injury report: players listed Out or
   Doubtful are removed from their slots; Questionable players stay, weighted by P(active | Questionable) fit on
   2019-22 injury reports. Only games with a status change are re-simulated (cache keyed on the input hash).
   Before building: check that nflverse's injuries file is updated by Saturday morning in season; if it is not,
   Saturday is dropped until a source is found.
3. **Sunday inactives**: optional, not built until a live source is found (approved).

## Isolation and fingerprint

- Server: a second checkout `~/nflsim/nfl-sim-v2` at `pbp-forward-v2` (git worktree of the existing clone), its
  own venv, `data/` pointing at the main checkout's data read-only. v2 never writes to the main checkout.
- `config/forward_freeze_v2.json`: SHA-256 of every file the v2 run reads (frozen v1 engine sources,
  `pbp_stage3/*.py`, `config/pbp_engine.toml`, `config/pbp_stage3.toml`, the on-field config). `forward_v2.py`
  refuses to run if any of them differs. v1's fingerprint file is not touched.
- Outputs: `forward_test/2026/v2/weekNN_{games,props,prop_pctl}.csv` (Tuesday) and `weekNN_sat_*.csv`
  (Saturday), same columns as v1 plus `model = v2`, the tag, commit and run time; pushed to the same results repo
  and branch (forward-results) in the v2 folder. Discord post with the SHA-256 of each saved file, as v1.

## Grading

`forward_grade` with a `--model v2` folder option (v1 grading unchanged):
- same tables as v1: game Brier and margin/total error vs the close consensus; props per pull: sim P(over) vs
  no-vig market, log loss, Brier, line moves toward the sim;
- v2 Tuesday graded against the early pull; v2 Saturday against the close pull (no extra odds credits);
- calibration by bin: prop P(over) bins (as v1), plus anytime-TD calibration by bin (predicted P(TD) vs hit
  rate) and percentile coverage (share of actuals below the 10th / 50th / 90th percentile);
- a v1 vs v2 table on the props both models priced (same player, stat, pull).
Results only, no betting columns or recommendations.

## Cost (measured on the PC, scaled to the server: 2 cores, AMD EPYC, 3.9 GB RAM, 3.25 GB available next to the app)

- Sims: v2 runs at 408 sims/s per process vs v1 414 (PC). A week = anchor solve (up to 9 x 300 sims x 16
  games = 43k) + final run (4,000 x 16 = 64k) = about 107k sims, plus about 4 s of usage and scramble setup.
- Server time per v2 run: about 2-3 min of sims on 2 processes if the server core matches the PC core
  (unverified; up to about 5 min on one process), plus data loading: **estimate 4-8 min**. Saturday re-run: at most
  the same, usually less (changed games only). The first server run will be timed and the estimate corrected.
- Memory: peak 1.42 GB in one process (PC). The usage tables add 0.6 GB and the scramble history (play-by-play
  2016 on) 0.4 GB; both get cached as small files during the refresh, bringing the peak to about 0.8 GB, plus
  about 0.35 GB per extra sim process. It runs after the refresh (2.66 GB peak) and v1 have finished, never at the
  same time.

## Build items (after OK)

1. `pbp_stage3/forward_v2.py`: usage, slots and the QB term for unplayed games (Tuesday roles table, walk-forward
   shares at the game date), anchor solve with engine3 + usage, outputs and stamp; fingerprint check.
2. Check: on a past week (2024 week 10), forward_v2 reproduces the backtest pipeline's means within sim noise.
3. Cache for the usage and scramble inputs (memory).
4. Saturday mode (injury report, P(active | Q) fit 2019-22, changed-games-only).
5. `forward_grade --model`, TD calibration and percentile coverage.
6. Server: worktree, venv, two cron lines (Tuesday, Saturday), a dry run timed. These are changes to kevin's
   crontab and need your explicit OK on the day.

Timeline: build and checks about one working day after OK. Week 14 (Tuesday Dec 8) is possible but tight; week
15 (Dec 15) is safe. Weeks 14-18 leave 4-5 regular-season weeks plus the playoffs.

## Needs your OK

- The design above (tag contents, Saturday re-run, grading additions).
- Whether v2 waits for the TD fix or starts without it.
- The server changes in item 6 (worktree, venv, cron lines), at build time.

## As built (2026-12-05, after OK)

User decisions: TD fix first (done, diagnostics/pbp_stage3_td_fix.md), target week 15, never change v2 in place (a fix
is a new tag, v2.1, run separately), v1 and v2 through the playoffs, server changes approved, v2 jobs ping a
healthcheck and alert Discord on failure.

- Code: `pbp_stage3/forward_v2.py` (predictions), `forward_v2_grade.py` (grading), `forward_v2_job.py` (cron);
  fingerprint `config/forward_freeze_v2.json` covers every engine and Stage 3 source file, `players.py` and the configs.
- Unplayed games, QB starter rule (user 2026-12-05; forward_v2.qb_starters): the regular starter (add_qb_flags rule)
  unless (a) his latest nflverse weekly-roster status is RES (reserve: IR, PUP, NFI, suspension) or his most recent
  injury report since his last start says Out / Doubtful: depth-chart QB1 (QB2 if QB1 is him); (b) he has been
  listed for an injury since his last start (game status or limited / no practice; "Not injury related" ignored)
  and the depth chart has someone else at QB1: depth-chart QB1; (c) fallback: he did not start the team's most
  recent game and has no injury listing: that game's starter, with a Discord alert. Otherwise the regular starter;
  if the depth chart's QB1 differs, he is kept, both logged (games file: depth_qb1_*, regular_qb_*, qb_rule_*) and
  a Discord alert. Week 14 on the Dec 5 data: NE DeVito (Maye listed), CLE Sanders (Watson RES), IND Richardson and
  PIT Rudolph by the fallback (Jones and Rodgers cut), 2 alerts; the other 26 teams the regular starter. Weekly
  rosters are fetched by the v2 job each run (data/raw/rosters_weekly, not in v1's refresh).
- Saturday injury file, checked 2026-12-05: the 07:01 UTC build had Friday's game statuses for all 24 Sunday teams
  of week 13 (144 players: 86 Questionable, 55 Out, 3 Doubtful). Monday's teams had none (their final report is
  Saturday), so on Saturday the Monday game keeps its Tuesday prediction.
- Usage history now runs through the seasons on disk (2016-2026; walk-forward by season, 2023-24 usage arrays
  identical to before to 1e-16).
- Check on 2024 week 10 with the v2 code path vs the backtest re-measure (same games): QB1 pass yds 230.6 vs 230.6,
  RB1 carries 13.3 vs 13.4, WR1 targets 6.47 vs 6.49, team points 22.8 vs 23.1 (live config, live c, engine3
  anchors differ by design); per team-game correlation 0.95-0.996.
- Data: the v2 checkout has its own data/. Tuesday and grade-only copy the main checkout's data (rsync, after v1's
  refresh); Saturday runs its own refresh (memory floor 3.2 GB as v1). v2 never writes to the main checkout.
- Saturday: nflverse's injury file is rebuilt daily at about 07:00 UTC (confirmed above); the job also checks that the coming week has statuses for
  at least 75% of teams and otherwise skips with an alert (the Tuesday prediction stands). Questionable players:
  P(active | group, practice status) ([q_active], fit 2019-22; leave-one-season-out log loss better than one rate
  per group by 0.033, SE 0.006).
- Healthcheck: V2_HEALTHCHECK_URL (a separate check, so a v2 success can't hide a v1 failure); without it only
  failures are pinged to WEEKLY_HEALTHCHECK_URL/fail.
- Playoffs: the forward schedule includes WC/DIV/CON/SB; both tracks pick each round up on the next Tuesday once
  nflverse adds the matchups. No change needed; to verify after week 18.
- Measured (PC): week 14 (15 games) 3 min 4 s at 200 final sims (anchor solve 119 s); a 2-game Saturday run 66 s.
- Freeze history: pbp-forward-v2 was first tagged at b741a38; the first server run (2026-12-05, before any
  prediction) failed because Tuesday mode read data/processed/stage3_roles.parquet, which only Saturday mode built
  (the PC had an old copy). Fixed in b1063bb; with the user's OK the tag moved to the fixed commit and the
  fingerprint was redone. The never-in-place rule runs from v2's first real prediction. Before any future freeze,
  run `pytest -m slow tests/test_forward_v2_fresh_data.py` (Tuesday mode from a fresh data copy without Stage 3's
  own processed tables or the cache; it fails on b741a38).
- Server timing (2026-12-05, week 14, 15 games, 4,000 sims): 2 min 43 s (roles 19 s, anchors 61 s, final 76 s),
  peak 1.29 GB.
