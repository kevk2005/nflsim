# Status 2026-12-09, corrected (report only; nothing changed)

Corrected version of `docs/status_2026-12-09.md` (written ~00:40 UTC). Checked again 2026-12-09 01:20-02:00 UTC
against the server (read-only: kevin's logs, crontab, results repo, odds ledger; root: `/root/nflsim` git and the
app image) and the repo. Every number below comes from a file or command run in this session unless marked
"estimate".

## Corrections
1. **v2.x grading:** the report said today's Wednesday runs grade week 13 for v2.x "for the first time". Wrong: the
   v2.x grader only picks up `weekNN_games.csv` (Tuesday files; `forward_v2_job.grade_pending`), and week 13 exists
   for v2.x only as `week13_sat_*`. Today's runs will grade nothing for v2.x (week 14 isn't final). Checked: job code
   at `bf00f49`, `ls ~/forward_results/2026/v2` (no `graded/`).
2. **v1's Wednesday run** (10:00 UTC, grade-only) was missing from the top line. Added; it hasn't run at the time of
   writing.
3. **Edge figures are backtests**, from the blind locks and 2026 backtests on weeks 1-7, not forward results.
   Labelled. No v2.x forward week is graded yet (correction 1).
4. **Rushing yards side picks:** the best of the 4 markets in the side-pick table (each shown for 5 versions; 9 markets in the log-loss table), so a
   1.3 SE result is what chance alone produces. Not evidence of an edge.
5. **Dry run:** clean for Tuesday mode only. Saturday mode (v2.2 reusing v2.1's refresh) is untested. The blank
   `refresh_log` line was the script looking at `data/refresh_log.json`. The jobs read
   `$V21_DATA/processed/refresh_log.json`, and the Dec 6 v2.2 log shows that path is `~/nflsim-v21/nfl-sim/data/`.
   The file exists today (dated Tue 10:01:02, copied from v1's refresh).
6. **Week-13 v2.x predictions:**
   - They were made Sunday Dec 6: v2.1 at 15:56, v2 at 16:00, v2.2 at 16:03 UTC (results-repo commits).
   - Only one week-13 game had already kicked off: 2026_13_KC_LA (Thu Dec 3). It is in none of the v2.x files and
     not in v1's (v1 predicted Fri Dec 4 10:58 UTC, 13 games, all graded).
   - v2 and v2.1 ran on the `-avail` tags (stamps `pbp-v2-avail` / `pbp-v2.1-avail`), 1-5 min before avail2 went
     live at 16:01. v2.2 ran on `pbp-forward-v2.2.1`.
   - None carries the ghost bug (ghost check 0 in all three logs). They differ from avail2 only in the reserve-only
     carry-forward rule. That rule only acts when a week has no published roster rows, and week 13's were published
     (logs: "weeks up to 13"). That last point is my reading of the rule, not a re-run.
   - New flag: these predictions came after Tuesday's early pull and are anchored to Sunday's game lines. So week 13
     can't be used for closing-line-value (CLV) tests against the early line for v2.x.
7. **`active-v2`:** built 2026-12-07 with the other two and pushed. It was not used in Tuesday's dry run (only v2.1 and
   v2.2 were). v2 stays unfixed as the control, so `active-v2` is never to be deployed while the control runs.
8. **RB1 "share" numbers measure different things:**
   - Dry run 0.682 -> 0.689 = sim RB1 rush attempts ÷ (RB1 + RB2) rush attempts, week 14 predictions. The props file
     has rush-attempt rows only for QB1, RB1 and RB2. Against all three: 0.563. Checked on the server's
     `week14_props.csv`.
   - Backlog 0.526 vs 0.602 = the pregame share-history estimate of RB1's share of team carries vs the actual share,
     2026 weeks 10-12, 43 games. The exact denominator of that earlier check isn't recorded in a file. Not comparable
     with the dry-run figure.
9. **Inactives probe / recommendation #3 rewritten.**
   - The 150-min ESPN lists can't contain game-day inactives (announced at T-90), so the existing data can't answer
     the timing question.
   - Week-13 close pulls vs T-90: 8 of 13 at exactly T-90 (the seven 1 pm ET games at 16:30 UTC, DAL @ SEA at 23:45),
     5 after (T-85 ×2, T-80, T-65 ×2), 0 before. KC @ LA has no close pull in kevin's log.
10. **Site commit:**
    - `/root/nflsim` HEAD = `9929fe3`; the reflog shows the checkout at 23:41:27.
    - The app image was built at 23:42:12 with no git label, so its commit is inferred from timing plus a clean tree.
      `streamlit_app.py` in the container has mtime 23:41:27.
    - `5b0a365` (README only) is not on the server. They differ only in that README.
11. **Precompute numbers:** use the logged values throughout: full slate 163.4 s (job log; 165 s was my wall clock),
    peak 0.95 GB; no-change runs 6.5-6.9 s, 0.35-0.37 GB (8 logged runs).
12. **Odds credits:** stored. `~/nflsim/nfl-sim/data/raw/odds/ledger.jsonl` records `remaining` from
    `x-requests-remaining` on every call. Last entry 2026-12-08 13:00:19 UTC: **19,427 remaining**, 573 used this
    month. The "~19,400 estimate" is replaced.
13. **Site odds source:**
    - The site reads only `site_results`. These are built from kevin's forward odds collection (merged with the old
      processed snapshots) by the 15-min job.
    - It can go stale silently. The manifest stores `odds_pulled_at`, but the page doesn't show it and nothing alerts.
      "🕒 Updated" is the job's write time.
14. **Crontab:** the dead Dec 8 line (`~/active_dry_tue.sh`) is now on the switch checklist under "remove at the next
    crontab edit".
15. **Rule history line added;** blocked windows updated to your new ones (Tue/Wed 09:45-13:00, Sat 13:45-16:00);
    v2's go-live date corrected (installed Dec 5, first scheduled run Tue Dec 8); TD slope labelled as anytime-TD
    calibration; open questions you've now decided are removed.

## Top line
- **Live jobs ran cleanly Tuesday Dec 8.** All four pushed their results: v1 10:03, v2 11:37, v2.1 12:02, v2.2
  12:32 UTC. Ghost check 0 for every v2.x run.
- **Wednesday:** v1 grade-only 10:00, then v2 11:35, v2.1 12:00, v2.2 12:30 UTC (results pending at the time of
  writing). The v2.x runs will grade nothing (correction 1).
- **Website:** step 4 worked. The container runs `9929fe3`, is healthy, and reads the precomputed results.
  Precompute: full slate 163.4 s / 0.95 GB; no-change runs 6.5-6.9 s / 0.35-0.37 GB.
- **Odds:** every week-13 close and final pull and the week-14 early pull (Tue 13:00 UTC) went through.
  **19,427 credits left** (ledger, Dec 8 13:00).
- **Model edge: none shown, and no forward evidence yet.**
  - **Backtest**, 2026 weeks 1-7 vs closing lines: every version loses to the market on log loss (v2.2: receiving
    yards +0.029, receptions +0.042 per prop), and a model-market blend is at best even.
  - Side picks win at the base rate in every market. The one positive (rushing yards, +1.5 to +2.6 points, about
    1.3 SE) is the best of 4 markets: chance, not an edge.
  - **Forward:** no v2.x week graded yet, and week 13 can't be graded for CLV (correction 6).
- **Rules:** props rule went v2 -> v2.4 between Dec 6 and Dec 7 (`39313a3` ... `5e08dbb`). v2.4 is LOCKED through
  the end of the 2026 season.

## 1. What's live now

### Forward jobs (server, user kevin)

| job | checkout (tag, commit) | schedule (UTC) | last successful run | ghost check |
|---|---|---|---|---|
| v1 (`forward_weekly`) | `~/nflsim/nfl-sim` at `92135e8` (frozen v1 engine per its commit messages) | Tue 10:00 sim + grade, Wed 10:00 grade-only | Tue Dec 8 10:03: week 14 predictions + week 13 grades (13 of 13 games), pushed `e458da8` | n/a |
| v2 | `pbp-v2-avail2` = `bf00f49` | Tue 11:35, Wed 11:35 grade-only, Sat 14:00 | Tue Dec 8 11:37: week 14 Tuesday, 164 s, pushed `f1f8205` | 0 |
| v2.1 | `pbp-v2.1-avail2` = `77bcb69` | Tue 12:00, Wed 12:00 grade-only, Sat 15:00 | Tue Dec 8 12:02: week 14 Tuesday, 171 s, pushed `bec5f9e` | 0 |
| v2.2 | `pbp-forward-v2.2.1` = `1f2f8ca` | Tue 12:30, Wed 12:30 grade-only, Sat 15:30 (reuses v2.1's same-day refresh from `~/nflsim-v21/nfl-sim/data/`) | Tue Dec 8 12:32: week 14 Tuesday, 170 s, pushed `a6929b3` | 0 |

- Worktrees are clean apart from their own log files. Each Tuesday run listed 8 "may return" players.
- Week 13 for v2.x: Saturday-mode runs only (Sun Dec 6, 15:56-16:03 UTC, correction 6). They are not graded by the
  jobs.
- Dec 12 is the first scheduled Saturday for all three.
- v2 stays on the unfixed share history on purpose (the control).
- No health pings for v2.2 and no weekly URL; alerts are Discord only.

### Website (nfl.scoreizi.com)
- `/root/nflsim` HEAD `9929fe3` (checked out 23:41:27). The image was built 23:42:12 from that tree (correction 10).
  The container is healthy; 343 MiB at the 00:15 check; no errors; HTTPS answers 401 (login).
- `site_results` link -> `/home/kevin/site_results`, mounted read-only. The container sees 15 week-14 games.
- Precompute job (kevin, cron 7,22,37,52):
  - manual full run 23:23: 30 sims, 163.4 s, peak 0.95 GB, lowest free RAM+swap 2.83 GB, no OOM;
  - 7 scheduled runs since 23:52, all no-change: 6.5-6.9 s, 0.35-0.36 GB.
- Data access: read-only bind mount to `/srv/nflsim-data`. Root's step 0 is done.
- Odds source: kevin's forward collection via `site_results` only. It can go stale silently (correction 13).
- My Bets is hidden. Modes: independent, market_anchored, plus the stored v2.2 Mode. Books: DraftKings, FanDuel,
  BetMGM.

### Odds job
- Cron as kevin: `--auto` every 15 min (early Tuesday pull, close 60-90 min before each kickoff); `--final` every
  3 min (8-15 min before kickoff). All recent runs are `ok: true`.
- Week 13: close and final pulls for all 13 Sunday/Monday games. Close timing vs T-90: 8 at T-90, 5 after
  (correction 9). Last: DAL @ SEA close Dec 7 23:45, final Dec 8 01:00 UTC.
- Week 14: early pull Tue Dec 8 13:00 UTC, all 15 games plus lines.
- **Credits:** 19,427 remaining, 573 used in December (ledger `data/raw/odds/ledger.jsonl`).

## 2. Done since Dec 5 (with commits)

**Forward / live**
- v2 frozen `pbp-forward-v2` (`4ec3db6`), installed 2026-12-05 (first scheduled run Tue Dec 8). v2.1 frozen
  `pbp-forward-v2.1` (`b906f9c`), installed 2026-12-05.
- Availability input-bug fix:
  - `pbp-v2-avail` / `pbp-v2.1-avail` (`c6443ec` / `bd2b0ba`);
  - then avail2 = reserve-list carry-forward only + information_as_of + may-return list: `pbp-v2-avail2`
    (`bf00f49`), `pbp-v2.1-avail2` (`77bcb69`). Live 2026-12-06 16:01 UTC.
- v2.2:
  - method tag `pbp-v2.2-method` (`ed101b8`);
  - forward `pbp-forward-v2.2` (`127bf18`), then `pbp-forward-v2.2.1` (`1f2f8ca`). Live 2026-12-06.
- Odds: final pull (`92135e8`); October backfill weeks 1-8 imported (`eb8a028`).
- `--dry-run` fix on branch `dryrun-fix` (`2b4cae6`): not tagged or deployed.
- Active-games fix:
  - branches `active-v2.1` (`2ae3411`) and `active-v2.2` (`82b995b`): Tuesday-mode dry run Dec 8, not tagged;
  - `active-v2` (`09e4758`): built, never to be deployed while v2 is the control (correction 7).

**Website**
- v2.2 Mode (`4ff8852`); anytime TD out of the cards + low-reliability label (`b4c4295`).
- Parts A / B (`63540f8`); My Bets hidden + backlog (`6c5f4e9`); cron PYTHONPATH fix (`9929fe3`, deployed);
  log-rotation backlog (`5b0a365`, README only, not on the server).

**Model (stage3-qb)**
- v2.2 work:
  - CU[12] (`9769fb5`);
  - cr2 (`fb39059`, moved to v2.3);
  - 4th-down audit + patch table (`b421d5e`, `f63ab46`, not in v2.2);
  - holdout check (`32d83cf`).
- Blind 2026 locks:
  - `pbp-blind-2026-w01-13` (`4a25d7c`) and `-v2` (`c4739be`);
  - blind reports (`fdc407c`, `5dc7f2c`, `a04da21`).
- v2.2 refit (`e22be34`); 2026 backtests (`e170de0`, `6d27d81`).
- V1 target counting fix (`9d9445c`), exemption E1 (`bec187b`).
- Catch-rate fix C1 / C2 (`3f58cbe`, `8f7f877`, `9152143`): both FAIL; stopped (`8f1bdb8`).
- Side-picking check (`52ab3fc`); QB passing-yards ladder (`f693a98`); era decision doc (`ad42018`).
- Props rule v2 -> v2.4 (`39313a3`, `12d01ff`, `ca74c0f`, `0300bed`, `5e08dbb`): v2.4 LOCKED through end of season.
- Plans: joint completion + YAC fix (`7c99f20`), Questionable model (`fb89b80`), player-specific (`ed749c1`).
- Phase A:
  - infrastructure: `a9e1be4`, `90877fe`, `ffe8ff2`, `f7fbf04`, `d4dc4aa`;
  - splits: 2025 `850ed68`, 2024 `c2da5fc`, 2026 `7518424`;
  - checks and fixes: `c3e80cd`, `d44f50b`, `42da515`, `f9908c4`.
- Phase B J1 / J2 (`e1f381e`, `60319f5`; 2026 split `7518424`).
- Props scoreboard weeks 1-7 (backtest; updated in `7518424`).
- Anytime-TD diagnosis (`e28c584`).
- Daily report 2026-12-06 (`407c45b`).

## 3. Tested but not adopted

| item | verdict | why it's waiting |
|---|---|---|
| V1 target counting fix (`9d9445c`) | Bug fix, exempt (E1); bettable stats bit-identical. In the rule baseline. | Decision 6: bundle into the active-games tags if the freeze check passes. |
| J1 (`60319f5`) | FAIL under v2.4 (TE1 catch-rate bias +0.015 > 2 SE). | Dead unless redesigned. |
| J2 | PASS under v2.4. Backtest WF26 weeks 1-7: log loss vs market unchanged. | Decision 3: wait for the YAC rounding fix. |
| C1 / C2 catch-rate | Both FAIL. | Stopped 2026-12-06. |
| cr2 | Fails (QB1 passing yards holdout +6.1 -> +7.3). | Superseded by J1 / J2. |
| 4th-down patch table | 27 -> 5 off cells, no margin / prop gain. | Replace with an interaction model (v2.3 list). |
| long-play fix v1 | Not adopted. | v2.3 list. |
| goal-line carry share | Not adopted. | Superseded by TD variant A. |
| 1c snap-count stand-in | Failed (`16a96b7`). | v2.1 runs without 1c for 2026. |
| `--dry-run` fix (`2b4cae6`) | Built and tested. | Decision 6, as V1. |

## 4. Paused or never finished

Session timers: no lost outputs found. The probe, the Tuesday dry run and the live jobs ran on the server and their
outputs are there. What the ended sessions cost: analyses never started (F's write-up, the forward scoreboard) and
`e28c584` not pushed (now covered by decision 10).

1. **Active-games switch, v2.1 / v2.2.**
   - Tuesday-mode dry run Dec 8, 13:30-13:40: all four runs exit 0 in 149-154 s. Week-14 sim means, old -> new:
     v2.1 RB1 rush attempts 12.87 -> 13.78 (RB1 ÷ (RB1 + RB2): 0.682 -> 0.689), WR1 targets 6.63 -> 7.09, TE1
     targets 4.65 -> 4.94. v2.2 is within 0.1.
   - Saturday mode is **untested** (correction 5).
   - Checklist (decision 1):
     - Saturday-mode dry run passes;
     - after Wednesday's 12:30 grade, tag `pbp-v2.1-active` (`2ae3411`) and `pbp-forward-v2.2.2` (`82b995b`),
       plus V1 / `--dry-run` if the freeze check passes;
     - freeze check on each;
     - switch with rollback scripts and a crontab backup;
     - **remove at the next crontab edit:** `30 13 8 12 * ... ~/active_dry_tue.sh`;
     - record the switch week in the results repo.
     - Window: outside Tue/Wed 09:45-13:00 and before Sat 13:45 UTC. The switch must keep
       `~/nflsim-v21/nfl-sim/data/` (v2.2's Saturday reuse path).
2. **TD diagnosis and fix plan.**
   - Diagnosis (`e28c584`): all-slot anytime-TD calibration fine on 2024-25 (ratio 1.00, slope 0.96). WR slopes
     0.68-0.76; RB2 0.85; backups 0.82.
   - Goal-line lift coefficient: +0.25 (SE 0.10) on 2024-25, +0.11 (SE 0.19) on 2026 weeks 1-13.
   - The active-games fix moves the 2026 anytime-TD calibration slope 1.06 -> 0.92.
   - Decision 2: build A, report only; B on hold.
3. **Questionable model.** Plan only. Decision 5: weekly snapshots GO (collection only); Q1 / Q2 ASK.
4. **Teammate over-credit.** Not started.
5. **Player-specific plan.** Approved; step 0 not run.
6. **Week-13 site cards vs closing lines.** Not started; after the scoreboard (decision 11).
7. **Inactives timing (F).** The probe ran and stopped Dec 8 02:00 UTC (30 events).
   - ESPN listed 4-7 "did not play" per team at the first poll (148-150 min before kickoff, all 26 team-games). Those
     are players already ruled Out: game-day inactives come at T-90, so this data can't time them.
   - nflverse showed week-13 INA only on Monday 07:02 UTC.
   - Close pulls straddle T-90 (correction 9).
   - Decision 8: redesign before rerunning, Monday games included.
8. **Tuesday dry-run cron:** ran 13:30-13:40 Dec 8 (Tuesday mode). Its crontab line is on the removal checklist.

Backlog carried: RB1 share of team carries still low (0.526 vs 0.602, 2026 weeks 10-12); YAC rounding (decision
4: randomized rounding, report only); QB rushes too high (4.2 vs 3.3-3.8); 3-point finals; OT frequency; same-game
correlation; slot_ranks tie order.

## 5. Open questions (only those not decided)
1. Health-ping URLs (`V22_HEALTHCHECK_URL`, weekly): not filled in.
2. GitHub ruleset bypass on `site-atd-lowrel` (decision 9: ASK; no pushes there meanwhile).
3. Q1 / Q2 build (decision 5: ASK).
4. Deploying the odds credit-logging change (Phase 2 F: ASK). The ledger already stores the balance
   (correction 12), so this may not be needed.

## 6. Next steps (ranked by what most helps finding real edges on prop lines)
1. **Forward scoreboard, weeks 13-14 (report only).** Includes CLV against the Tuesday early line where the
   prediction came before that pull: v1 and v2.x Tuesday runs from week 14 on. Week 13 v2.x can't be used for CLV
   (correction 6).
2. **Saturday-mode dry run, then the active-games switch** (decision 1, conditional).
3. **Injury-report snapshots** (collection only), so Q1 / Q2 can be judged later.
4. **Inactives probe redesign, plan only.** The existing data can't answer the timing question. The next step is a
   probe that starts ~4 h before kickoff, includes Monday games, diffs each poll against Friday's Out list, and logs
   each new name against T-90 and the close / final pulls.
5. **TD variant A** (report only, rule v2.4).
