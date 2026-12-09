# Inactives probe v2: plan only (not scheduled; needs Kevin's OK)

Written 2026-12-09 (Phase 2 step E). Nothing here is built or scheduled.

## Why a second probe
Question: how long before kickoff can we know a game's inactives, and how does that time compare with the odds
pulls? If the inactives are reliably public before the books finish moving, a post-inactives re-price of the props
(especially teammates of a late scratch) is the most realistic timing edge we have. If they're not, drop the idea.

The first probe (week 13, Dec 6-8; `~/inactives_probe/events.jsonl`, 30 events) can't answer it:
- It polled ESPN from T-150 min. Every team already had 4-7 "did not play" players at the first poll (148-150
  min), so the lists held players already ruled Out on Friday, not the game-day inactives. Those are announced
  about T-90, so they can't be in a T-150 list.
- It logged only the first time a list appeared, not each new name, so it can't time the inactives within the list.
- It skipped the Monday game.
- nflverse's weekly rosters showed week-13 INA statuses only on Monday 07:02 UTC, after the games. No use before
  kickoff.

Week 13 also showed that the close pull straddles the announcement: 8 of 13 close pulls landed at exactly T-90, 5 at
T-65 to T-85, and none before.

## Design
- **Source:** ESPN's core API team roster per event (as in v1; the site API answers 403 to the server). Stdlib only,
  read-only, no API key, generic user agent.
- **Games:** every game of the week, including Thursday and Monday. Game list and kickoffs from the schedule file on
  disk (the server's data), not from ESPN's scoreboard.
- **Window:** from T-240 min to T+15 min for each game. Poll every 2 min from T-120 to T-60 (the announcement
  window), every 5 min otherwise. About 70 polls per team-game, 2 requests each, so about 2,200 requests on a
  13-game Sunday, spread over 8 hours.
- **Baseline:** Friday's final injury report (Out / Doubtful) and the reserve lists from the same weekly-roster and
  injury files the forward jobs fetch, saved at the start of the run.
- **What to log (one JSON line per event):**
  - for every name that appears in a team's "did not play" list: player, team, game, first-seen time, minutes before
    kickoff, and whether he was on Friday's Out / Doubtful list, a reserve list, or neither (a true game-day
    inactive);
  - names that disappear again (list corrections);
  - for each game: the odds job's close and final pull times (read from `forward_odds/2026/runs.jsonl` after the
    fact, not by the probe);
  - errors, and the HTTP status of each failed request.
- **Output:** the first-seen time of each true game-day inactive relative to T-90, the close pull and the final pull.
  Summary per game: the share of true inactives known before the close pull and before the final pull.
- **Stop:** by itself after the last game's T+15. No crontab line needed for a one-week probe: started by hand with
  `nohup` and a hard `timeout`.

## Safety and limits
- Runs as kevin from its own directory (`~/inactives_probe_v2/`). Shares no files, locks or credentials with any job;
  reads no `.env`.
- Memory under 100 MB; no conflict with the 11:00 refresh (Sunday games start 18:00 UTC). Thursday's and Monday's
  windows (about 21:15-01:30 UTC) are clear of every blocked window.
- Request rate at most about 1 every 3 s at the busiest time. If ESPN answers 429 or 403 twice in a row for a team,
  back off to 10 min for that team and log it.

## What the result decides (no build before Kevin's call)
- If most true inactives are public before the close pull: a plan for an optional post-inactives re-price of the
  props of affected teams (report only first: graded like the forward scoreboard against the final pull).
- If they come after the close but before the final pull: the same, judged against the final pull only.
- If they come only at T-90 or later and the final pull already has them priced: drop the idea and record why.

## Effort
About 1 h to build and test (against a past week's event ids, read-only), and about 30 min to write the report after
the week. Proposed run: week 15 (Thu Dec 17 - Mon Dec 21), if Kevin approves.
