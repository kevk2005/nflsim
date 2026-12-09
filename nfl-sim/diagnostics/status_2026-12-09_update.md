# Status 2026-12-09, update after Phase 2 (report only except step D)

Same format as `diagnostics/status_2026-12-09_corrected.md` (`be491a5`). This file covers only what changed since
then. Written ~01:50 UTC Wednesday Dec 9.

## Top line
- **Forward scoreboard (step A, `805fc53`, `918249c`):**
  - No CLV evidence yet. Week 13 had no run before its early pull. The week-14 runs qualify, and their closes come
    Thu-Mon.
  - Week 13 at the close: v1 is worse than the market in every main prop market; v2.x (Saturday mode) is close to
    it, with nothing significant.
  - Reaching 2 SE at v2.2's receiving-yards difference would take about 17 weeks.
- **Site week-13 cards:** rebuilt and graded. 64% beat the close, but against stale Dec 1 lines, so that's expected
  and isn't evidence of skill. Anytime-TD cards were the worst group.
- **Bug found (live, not fixed):** v1's grader mixes in-game odds into "close" game lines (468 close / 536 final
  week-13 rows pulled after kickoff). Props are unaffected.
- **Saturday-mode dry run (step B): partial.**
  - Passed: the data path (v2.1 refresh -> `refresh_log` -> v2.2 `reuse_v21_data`), exit codes, ghost check 0.
  - Untestable before Friday's injury report: on Wednesday no game has a flagged slot player, so the Saturday sims
    predict nothing and the old-vs-new means can't be compared.
  - **Switch (step C) not done: waiting on you.**
- **Injury snapshots (step D): live.** kevin's cron Wed-Sat 23:30 UTC; first snapshot saved.
- **Inactives probe v2 (step E): plan written** (`docs/inactives_probe_v2_plan.md`), not scheduled.
- **Step F:** credit logging isn't needed (the ledger already stores `remaining`: 19,427 on Dec 8). Health pings:
  no URLs.
- **Step G (TD variant A): not started.** It waits on C.

## 1. What's live now (changes only)
- kevin's crontab: +1 line `30 23 * * 3,4,5,6 ... injury_snapshots/snap.py` (16 lines; backup
  `~/crontab_backup_injsnap_20261209.txt`). The dead Dec 8 dry-run line is still there (removal on the switch
  checklist).
- `~/injury_snapshots/`: `snap.py` (= `scripts/injury_snapshot.py`, `083e40b`), first file
  `2026_2026-12-09_Wed.parquet` (4,182 rows, latest week 13: 79 DNP / 87 limited / 182 full), `snapshots.jsonl`.
- Scratch on the server (nothing live reads them): `~/active-dry-sat/` (run log and four sim logs; data folders
  deleted), `~/active_dry_sat.sh`.
- Forward jobs, odds job and website: unchanged.

## 2. Done this session (commits on stage3-qb)
- `be491a5` corrected status report.
- `805fc53` forward scoreboard module + report + CLV tests; `918249c` site cards + grader finding.
- `083e40b` injury snapshot script + inactives probe v2 plan.

## 3. Tested but not adopted
- Saturday-mode dry run of `active-v2.1` / `active-v2.2`: data path passes, sims untestable on a Wednesday (above).

## 4. Paused or unfinished
1. **Active-games switch (C).** Blocked on the dry-run question below. The bundle for decision 6 is designed but not
   built:
   - the `--dry-run` fix `2b4cae6` is job files only, based on v2.2.1;
   - V1 `9d9445c` needs `engine.py` / `engine3.py` plus `u["tf"] = True` in the forward runs;
   - both need a new freeze fingerprint, under the same tag names.
2. **v1 grader in-game odds bug:** waiting on you (a live file in the frozen v1 checkout).
3. **TD variant A (G):** not started.
4. **Site backlog:** not started (decision 11).

## 5. Decisions waiting on you (real open questions only)
1. **Active-games switch:** the Saturday-mode sim step can't be exercised before Friday's injury report. Options:
   - (a) rerun the same dry run Saturday 06:00-08:00 UTC, once Friday's statuses are in, and switch by 13:00 if it
     passes (tight, and needs you reachable Saturday morning);
   - (b) switch on today's evidence: the data path passes on Saturday's exact code path, and the sim code is the one
     Tuesday's dry run already passed;
   - (c) skip this Saturday and switch next week (rerun the dry run Sat Dec 19 morning).
   - My recommendation: (a), with (c) as the fallback if Saturday morning doesn't work for you.
2. **v1 grader fix** (keep only close / final game-line rows pulled before kickoff, latest snapshot per game): a
   change to a frozen live file, so it needs a new v1 tag or a grade-only patch. OK to plan it?
3. **Health-ping URLs** (`V22_HEALTHCHECK_URL`, weekly): still blank.
4. **GitHub ruleset:** pushes to `stage3-qb` also print "Bypassed rule violations ... Cannot update this protected
   ref" (as on `site-atd-lowrel`). Decision 9 covers only `site-atd-lowrel`; I kept pushing `stage3-qb` under
   decision 10.
5. **Inactives probe v2:** run it in week 15 (Thu Dec 17 - Mon Dec 21)?
6. **Q1 / Q2** (decision 5: ASK): still waiting.
