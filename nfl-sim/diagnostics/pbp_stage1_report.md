# Play-by-play engine: Stage 1 report (realistic average football)

Status: **Stage 1 complete, with fixes 1-4. Waiting for your OK before Stage 2.**
- The old engine is untouched.
- New code is in `src/nflsim/pbp_engine/`. Branch `pbp-engine-stage1`.
- Every number below comes from 20,000 simulated games (seed 2026) vs 816 real regular-season games (2023-25). The config was fit 2026-12-03 on data before that date.

## In plain language

The engine plays a game one snap at a time. Before each snap it decides:
- the clock and timeouts, then kneel, spike or kick
- 4th down, run or pass, personnel, who's on the field, the defense's call, pressure
- sack, scramble or throw; the target; air yards; the catch; yards after the catch
- fumbles, penalties, and how much clock runs off before the next snap

Every probability is fit on the last three full seasons. In this stage both teams and all players are league average.

**Where it stands:**
- **The core checks match real games.** That covers scoring, volume, pass/run mix by down and distance, efficiency, explosive plays, turnovers, 4th downs, drive outcomes, penalties, kicking and the rare flows. Every check is listed below with its real value, sim value, tolerance and the reason for that tolerance.
- **The situational checks match:** dropback rate and pace by score margin and clock, and team pass attempts by final margin.
- **The new checks from this round:**
  - end-of-half/game decisions
  - QB exits by cause
  - depth-slot usage by situation

  All of these match except for the few cells listed under "What still misses".
- **Speed:** about 17 s per 10,000 games on this PC.

**What still misses** (5 flags; all explained, none hidden):
1. **Spikes** (0.08 per team vs 0.13 real) and the end-of-half timeout gaps below. Sim offenses reach the last seconds of a half with a timeout left more often than real ones, so they call timeouts where real teams have to spike.
   - The same cause shows up three more ways: fewer "no timeout" shot throws, more timeouts after short completions with under 10 s left, and twice as many "time ran out with a timeout still left" endings.
   - The fix belongs with team clock tendencies, so it's on the Stage 2 checklist.
2. **3rd-down conversion:** 38.0% vs 39.6%. That's exactly at the 4% line; it has hovered between -3.9% and -4.0% through all of this round's fixes.
3. **Goal line, WR1/WR2 on the field:** 65%/63% vs 57%/55% real.
   - About 22% of real goal-line snaps use a 6th offensive lineman, so only 4 skill players are on the field. Real goal-line snaps average 4.78 skill players.
   - Stage 1 always puts 5 skill players out, so the extra one comes out as a WR.
   - Modeling the extra lineman is a new personnel type, so it's written down in the backlog rather than built now.
4. **Blowouts, RB3 carries:** 23% vs 30% real. RB3's on-field share is close (25% vs 28%); the rest is RB1 and RB2 getting slightly more of the carries. Small, and it's in the backlog.

## Fix 2: end-of-half / end-of-game logic

**What changed:**
- **Field goals on 1st-3rd down in the last seconds.**
  - When a kick helps (Q2 at any score, or Q4/OT down 3 or fewer or tied) and the ball is inside the opponent's 40, the offense chooses kick, spike or play.
  - The choice uses real rates by seconds left and whether a timeout is left.
- **Look-ahead.**
  - Without a timeout and with 7 s or less, or with 6 s or less in any case, a normal play could let the clock run out. So the only play allowed is a throw into the end zone; otherwise the offense kicks.
  - When the runoff to the next snap would end the half and a field goal is available (or it's Q4/OT and the offense needs points), the offense calls its timeout.
- **Shot plays.** With one play left (6 s or less), or no timeout and 7-20 s left, the offense always passes.
  - Air yards, completion, interception and out-of-bounds rates come from real throws in exactly those moments, split by field-goal range.
  - A completion short of the goal line goes out of bounds at the real rate. If it stays in bounds and a timeout is left, the end-of-half timeout table (fitted on those moments) decides whether to call it.
- **Two clock bugs fixed:**
  - The pre-timeout runoff could run the half out before the timeout was called.
  - Real play durations had clock-log glitches up to 60 s, so a single scramble could burn the half. Durations are now capped at 15 s.

**Real vs sim:**

| What | Real | Sim |
|---|---:|---:|
| Field goals on 1st-3rd down in the last 20 s, per game | 0.27 | 0.32 |
| Time ran out in field-goal range without a kick, per game | 0.047 | 0.046 |
| ... of which a timeout was still left | 0.012 | 0.023 |
| Timeout called after an in-bounds completion, snap at 1-10 s (44 real plays) | 30% | 42% |
| ... snap at 11-20 s / 21-30 s / 31-45 s | 28% / 23% / 20% | 34% / 22% / 20% |

- The kick/spike/play split matches real within 3 points in every clock x timeout cell (table below).
- The sim has slightly more early-down kicks per game (0.32 vs 0.27) because it reaches those moments slightly more often, not because it chooses differently there.
- Shot throws match on air yards, completion and out-of-bounds rate. The sim has fewer "no timeout" shot throws, for the timeout reason in miss 1 above.

## Fix 3: QB exits by cause

**How causes are inferred from nflverse.** nflverse doesn't record why a QB stopped playing, so each exit is classified from the moment he left:

- **What counts as an exit:** the starter's last snap, after which another QB threw 3 or more passes. The starter is the QB on the first dropback, and he must be the depth chart's QB1. That leaves out the 117 games where a backup started from kickoff.
- **Injury:**
  - the play-by-play text on his last 3 plays says he was injured (50 of 86 injury exits), or
  - he left in a close or competitive game, where nothing else explains an exit.
- **Rest:** a lopsided game (17+) in Q4 or the last 5:00 of Q3, and he was leading, or trailing without a turnover. 15 of 18 rest exits are by the leading team.
- **Benching:** trailing in the 2nd half, either by 9+ after his own turnover or by 17+ late after a turnover.
  - Limitation: some of these are really "protect the starter" rests by losing teams. nflverse can't tell those apart.

**How the sim uses them.** Each cause gets its own hazard with its own drivers (`pbp_engine/exits.py`):
- **Rest:** per snap, only in lopsided late states (4 margin bands x 3 time bands). Fitted rate up 24+ in early Q4: 2% per snap.
- **Injury:** per play the QB is involved in, by what happened to him. Sacked 0.47%, ran 0.22%, pressured 0.16%, clean dropback 0.09%. It applies at any score and any time, and it's the only exit type in close games.
- **Benching:** per snap, trailing 9+ in the 2nd half, by his turnovers so far (1, or 2+).

The structure carries over to Stage 3: exposure snaps, involvement types, cause rules and the three hazards. RB/WR/TE injuries only need their own involvement types (carries, catches, hits).

**Real vs sim** (per team-game; full table below):

| | Real | Sim |
|---|---:|---:|
| Exits per team-game | 0.096 | 0.092 |
| Rest / injury / benching | 0.012 / 0.057 / 0.027 | 0.010 / 0.055 / 0.027 |
| Share of exits in close games (0-3) | 15% | 21% |
| Backup QB share of pass attempts | 3.66% | 3.74% |

- **Close-game exit rates were not raised.** Close-game exits are injuries only, at the fitted injury rate. The close-game share is a bit higher in the sim (21% vs 15%) only because Stage 1 has fewer blowouts (identical teams). That's on the Stage 2 checklist.
- **Backup-QB pass attempts now match:** 3.74% vs 3.66% real, with no close-game tuning. The cause model does it, with QB runs and sacks counted as injury exposure.
- **Backup-QB carries (the 0.6% vs 2.3% gap from the last report) are not closed:** 0.49% sim vs 1.93% real, on the same definition with scrambles included. Stage 1 can't close it, for two reasons:
  - **Half the real figure (0.97 points) is games where the depth chart's QB2 started.** The QB1 was benched or rested, or the chart was stale. The sim always starts QB1. Those games are left out of the exit fit on purpose.
  - **In games QB1 started, real is 1.04% vs sim 0.49%.** The rest is gadget use: real QB2s get 3.5% of goal-line carries in short-yardage packages. That's a team-specific role, not an exit, so it's in the Stage 3 plan.

## Fix 4: depth-slot usage

**What changed:**
- **Slot labels.** Depth-chart ranks are now closed up within each team-game. When a starter is ruled out, the next man moves up. Before, the team had no "WR1" that week; this affected about 6% of team-games.
- **Situations.** Every snap gets one, first match wins:
  1. blowout (Q4 margin 17+, or 2nd half 24+)
  2. two-minute drill
  3. goal line / short yardage (ball at the 2 or closer, or 3rd/4th & 1)
  4. red zone
  5. 3rd/4th down
  6. early downs
- **Situation-specific models.** Who's on the field, RB carrier choice and target choice are fitted separately per situation; thin cells fall back to the all-situation fit. The personnel model also gets the situation.

**What the real data says, and the sim now matches** (all situations, real / sim):
- **RB1** gets the majority of RB-type carries: 55% / 54% of all team carries. That drops to 35% / 38% in blowouts and 44% / 39% on 3rd down.
- **RB2** is the change-of-pace and 3rd-down back. On the field for 36% / 36% of 3rd-down snaps vs 27% / 27% on early downs.
- **RB3** rarely plays except in blowouts: 13% / 11% of early-down snaps, 28% / 25% in blowouts.
- **Goal line:** RB1 42% / 42% of carries, QB1 23% / 26% (sneaks and designed runs).
- **WR1-3** are the 11-personnel receivers. WR4/WR5 are on the field 29% / 29% and 29% / 27%.
  - That's not "rare" in the data. Depth charts list many receivers, and every receiver ranked 5th or lower, or not on the pregame chart, falls into WR5.
  - Their target shares are small: 5% each.
- **Red zone:** WR1 19% / 19% and TE1 16% / 15% of targets (TE1 is 14% elsewhere).
- **TE1** is on the field for 65% / 68% of snaps. TE2 shows up in 12/13 personnel. TE3 is a goal-line blocker: 37% / 37% of goal-line snaps vs 14% / 14% on 3rd down.
- **FB** only appears when 2+ backs are on the field (21/22/heavy).
- **Depth players play more in blowouts:** RB3, WR5 and TE3 on the field 28%/43%/32% real vs 25%/44%/33% sim.

Full tables are below; the three flagged cells are misses 3 and 4 above.

## Also changed in this round
- The trace prints field position as "own 32" / "opp 36" instead of "opp 68". It also now shows the second timeout when both teams call one in the same stoppage (it was applied but not printed).
- `validate.py` now prints each check's tolerance and the reason for it.

## Close-game trace (excerpt)
Sim seed 17667403683197114226: a tied game, decided on the last snap.
- The home team kicked a 50-yard field goal on 4th & 6 at 2:08 to tie it 24-24.
- The away team got the ball at its own 32 with 1:57 left and 3 timeouts.
- It reached the opponent's 36 by 0:40 without using a timeout.
- It ran once more to let the clock run, then called its first timeout with 1 second left. The end-of-half table drew the timeout; the cap kept the runoff from using up the last second. The home defense used its last timeout too (icing the kicker).
- On **2nd down** the away team kicked the winning 51-yarder (fix 2's 1st-3rd-down kick).

Full game: `diagnostics/pbp_stage1_trace_close.txt`. Replay: `python -m nflsim.pbp_engine.trace --sim-seed 17667403683197114226`.

The whole drive, one line per snap and result:

```
# Play-by-play engine trace (Stage 1: realistic average football)
# sim seed 17667403683197114226  (replay: python -m nflsim.pbp_engine.trace --sim-seed 17667403683197114226)
# config fit 2026-12-03 on seasons [2023, 2024, 2025] (data before 2026-12-03, 816 games)
# ratings loaded: none. Every player and team is league average (all rating adjustments = 0).
# HOME = team 0, AWAY = team 1. 'opp N' / 'own N' = the opponent's / the offense's N-yard line.
# Each decision line: name: probabilities  draw=u -> result   (result = first option whose
#   cumulative probability exceeds the draw)
[SNAP] Q4 01:57 AWAY ball 1&10 at own 32 | score H24-A24 (off +0) | TO H2 A3 | clock stopped
  => RB1 rb run for 3
    timeout_defense: no=0.797 TO=0.203 draw=0.0032 -> TIMEOUT
[SNAP] Q4 01:28 AWAY ball 2&7 at own 35 | score H24-A24 (off +0) | TO H1 A3 | clock stopped
  => pass complete to WR2 (19 air + 0 YAC)
[SNAP] Q4 01:23 AWAY ball 1&10 at opp 46 | score H24-A24 (off +0) | TO H1 A3 | clock running
  => RB1 rb run for 1 (out of bounds)
[SNAP] Q4 01:15 AWAY ball 2&9 at opp 45 | score H24-A24 (off +0) | TO H1 A3 | clock stopped
  => pass complete to RB2 (0 air + 6 YAC)
[SNAP] Q4 00:48 AWAY ball 3&3 at opp 39 | score H24-A24 (off +0) | TO H1 A3 | clock running
  => pass complete to RB2 (-5 air + 8 YAC) (out of bounds)
[SNAP] Q4 00:40 AWAY ball 1&10 at opp 36 | score H24-A24 (off +0) | TO H1 A3 | clock stopped
  => RB2 rb run for 3
    timeout_offense: no=0.809 TO=0.191 draw=0.1355 -> TIMEOUT
    second_timeout: draw=0.9755 -> defense also calls a timeout
[SNAP] Q4 00:01 AWAY ball 2&7 at opp 33 | score H24-A24 (off +0) | TO H0 A2 | clock stopped
  => 51-yard field goal GOOD
```

The last two snaps with every decision:

```
[SNAP] Q4 00:40 AWAY ball 1&10 at opp 36 | score H24-A24 (off +0) | TO H1 A3 | clock stopped
    kneel: no=0.995 kneel=0.005 draw=0.8069 -> no
    spike: no=1.000 spike=0.000 draw=0.8791 -> no
    call_pass: run=0.534 pass=0.466 draw=0.9994 -> RUN
    personnel: 11=0.522 12=0.215 21=0.039 13=0.118 22=0.099 10/01=0.002 heavy=0.006 draw=0.2208 -> 11
    run_type: rb=0.964 qb_designed=0.029 qb_sneak=0.001 wr_te=0.006 draw=0.9584 -> rb
    carrier: QB1=0.000 QB2=0.000 RB1=0.000 RB2=1.000 RB3=0.000 FB=0.000 WR1=0.000 WR2=0.000 WR3=0.000 WR4=0.000 WR5=0.000 TE1=0.000 TE2=0.000 TE3=0.000 draw=0.6379 -> RB2
    run_yards: draw=0.4494 -> 3 table run[rb,z4,s0]
    fumble: no=0.993 fumble=0.007 draw=0.2961 -> no
  => RB2 rb run for 3
    timeout_offense: no=0.809 TO=0.191 draw=0.1355 -> TIMEOUT
    timeout_defense: no=0.725 TO=0.275 draw=0.5284 -> no
    second_timeout: draw=0.9755 -> defense also calls a timeout
[SNAP] Q4 00:01 AWAY ball 2&7 at opp 33 | score H24-A24 (off +0) | TO H0 A2 | clock stopped
    kneel: no=0.997 kneel=0.003 draw=0.9486 -> no
    kick_now: 0.943 0.026 0.031 draw=0.9278 -> KICK
    spike: no=1.000 spike=0.000 draw=0.8309 -> no
    field_goal: P(block)=0.018 P(make|kick)=0.746 draw=0.1787 -> GOOD 51 yards
  => 51-yard field goal GOOD
FINAL  HOME 24 - AWAY 27
  HOME: 53 plays, 20/35 230 pass yds, 17-93 rushing, 2 INT, 0 fum lost, 1 sacks, 6-33 pen, TO used 5
```

## Every check: real, sim, tolerance and why

### Scoring

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Points per team | 22.6 | 23 | +2.0% | ±4% | yes |
| SD of game total* | 13.6 | 12.7 | -6.6% | info | n/a |
| SD of margin* | 14.3 | 13.7 | -4.3% | info | n/a |
| Overtime rate | 5.3% | 4.6% | -11.9% | ±35% | yes |
| Tie rate | 0.1% | 0.5% | +275.4% | info | n/a |

*Why these tolerances:* Points feed totals and spreads directly, and the real 3-season mean is known to about 1%, so 4%. Overtime happens in ~40 of 816 real games (standard error ~15%), so 35%. SDs and ties are info only: both Stage 1 teams are identical, so they can't match real games that include strength gaps.

### Volume and pace

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Offensive plays per team | 62.2 | 62.7 | +0.9% | ±3% | yes |
| Dropbacks per team | 37.1 | 37.6 | +1.3% | ±4% | yes |
| Pass attempts per team | 32.8 | 33.2 | +1.1% | ±4% | yes |
| Rush attempts per team | 26.1 | 26.2 | +0.4% | ±4% | yes |
| Dropback share of plays | 60.6% | 60.9% | +0.5% | ±3% | yes |
| Drives per team | 10.8 | 11.1 | +2.3% | ±3% | yes |
| First downs per team | 19.4 | 19.9 | +2.3% | ±4% | yes |

*Why these tolerances:* Averages over ~100k real plays (standard error under 1%) that drive volume props, so 3-4%.

### Passing

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Completion % | 64.7% | 65.6% | +1.4% | ±2% | yes |
| Yards per attempt | 7.06 | 7.15 | +1.3% | ±3% | yes |
| Average depth of target | 7.79 | 7.85 | +0.8% | ±5% | yes |
| Passing yards per team | 232 | 237 | +2.5% | ±4% | yes |
| Sack rate (per dropback) | 6.6% | 6.6% | -0.2% | ±6% | yes |
| Scramble rate (per dropback) | 5.3% | 5.5% | +3.8% | ±8% | yes |
| INT rate (per attempt) | 2.2% | 2.3% | +4.4% | ±8% | yes |
| Completions of 20+ (per attempt) | 8.9% | 9.3% | +3.5% | ±6% | yes |
| Completions of 40+ (per attempt) | 1.4% | 1.3% | -5.0% | ±12% | yes |
| Pressure rate | 30.0% | 31.2% | +3.7% | ±5% | yes |
| Blitz rate (FTN, 1+ blitzer) | 28.4% | 29.6% | +4.2% | ±5% | yes |
| Screen share of dropbacks | 8.9% | 9.5% | +6.1% | ±10% | yes |
| Play-action share (not screen/RPO) | 19.0% | 19.3% | +1.8% | ±8% | yes |

*Why these tolerances:* Completion %, yards per attempt and passing yards: huge samples and core props, 2-4%. Sacks, pressure, blitz: 5-6%. INTs (~1,200 real) and scrambles: 8%. 20+ completions 6%; 40+ (~750 real) 12%. Screens and play action are charted by FTN with their own definitions, so 8-10%.

### Rushing

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Yards per carry | 4.49 | 4.51 | +0.5% | ±3% | yes |
| Rushing yards per team | 117 | 118 | +0.9% | ±4% | yes |
| Runs of 10+ | 11.5% | 11.6% | +1.2% | ±6% | yes |
| Runs of 20+ | 2.4% | 2.4% | +0.1% | ±12% | yes |

*Why these tolerances:* Per-carry averages over ~40k carries: 3-4%. 10+ runs 6%; 20+ runs (~1,000 real) 12%.

### Turnovers

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| INTs per team | 0.733 | 0.775 | +5.6% | ±8% | yes |
| Fumbles per play | 0.0154 | 0.0154 | -0.3% | ±10% | yes |
| Fumbles lost per team | 0.444 | 0.433 | -2.5% | ±10% | yes |

*Why these tolerances:* ~1,200 INTs and ~700 lost fumbles in the real data (standard error 3-4%), so 8-10%.

### Downs and decisions

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| 3rd-down conversion | 39.6% | 38.0% | -4.0% | ±4% | **no** |
| 4th-down go rate | 21.1% | 21.1% | -0.1% | ±8% | yes |
| 4th-down decisions per team | 7.45 | 7.17 | -3.7% | ±6% | yes |
| Punts per team | 3.82 | 3.8 | -0.6% | ±6% | yes |
| FG attempts per team | 2 | 2.08 | +4.1% | ±6% | yes |
| FG % | 85.2% | 85.6% | +0.5% | ±2% | yes |
| XP % | 95.5% | 95.4% | -0.1% | ±2% | yes |
| Two-point tries per game | 0.478 | 0.442 | -7.5% | ±15% | yes |
| Two-point success | 47.2% | 47.0% | -0.4% | ±10% | yes |

*Why these tolerances:* 3rd-down conversion (~20k attempts) drives drive length, so 4%. FG% and XP% 2% (big samples, every kicker average here). 4th-down go rate 8%, decisions and punts 6%. Two-point tries (~390 real) 10-15%.

### Drive outcomes (share of drives)

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| TD | 22.0% | 21.8% | -1.1% | ±5% | yes |
| FG | 15.7% | 16.1% | +2.3% | ±7% | yes |
| Punt | 35.1% | 34.3% | -2.2% | ±5% | yes |
| Turnover | 10.0% | 10.1% | +0.8% | ±10% | yes |
| Downs | 5.8% | 6.0% | +4.5% | ±15% | yes |
| End of half | 7.4% | 7.9% | +7.2% | ±20% | yes |
| Missed FG | 2.7% | 2.7% | +0.0% | ±20% | yes |
| Safety | 0.2% | 0.3% | +16.4% | ±50% | yes |
| Opp TD | 1.1% | 0.8% | -23.6% | ±40% | yes |
| Average drive start (own yard line) | 29.9 | 30.9 | +3.4% | ±4% | yes |

*Why these tolerances:* Tolerance widens as the outcome gets rarer: TD and punt 5%, FG 7%, turnover 10%, downs 15%, end of half and missed FG 20%, opponent TD 40%, safety 50% (~45 real safeties).

### Penalties

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Accepted scrimmage penalties per team | 5.25 | 5.11 | -2.8% | ±10% | yes |
| Penalty yards per team | 43 | 39.7 | -7.6% | ±12% | yes |
| Pre-snap penalties per team | 2.18 | 2.2 | +0.7% | ±10% | yes |
| DPI per team | 0.524 | 0.496 | -5.4% | ±15% | yes |
| DPI yards per team | 8.03 | 6.9 | -14.0% | ±20% | yes |

*Why these tolerances:* Penalty counts depend on how nflverse records declined, offsetting and multiple flags (Stage 1 allows one per play), so 10-20%.

### Clock and game management

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Timeouts per team (all; info) | 3.69 | 3.27 | -11.2% | info | n/a |
| Timeouts per team that precede another snap | 3.43 | 3.27 | -4.5% | ±15% | yes |
| Kneels per team | 0.776 | 0.821 | +5.8% | ±25% | yes |
| Spikes per team | 0.133 | 0.0789 | -40.7% | ±35% | **no** |
| Snaps in last 2 min of Q2/Q4 per team | 8.08 | 8.88 | +9.8% | ±10% | yes |
| Snaps in last 2 min of Q2 per team | 4.7 | 5.03 | +7.0% | ±12% | yes |

*Why these tolerances:* Timeouts, kneels and spikes are small counts with clock-log noise in nflverse: 15% / 25% / 35%. Late-half snap counts 10-12%.

### Rare flows

| Check | Real (2023-25) | Simulated | Diff | Tolerance | OK |
|---|---:|---:|---:|---:|:--:|
| Strip sacks (fumbles per sack) | 11.9% | 12.4% | +4.2% | ±15% | yes |
| Pick-six per INT | 0.0852 | 0.0807 | -5.3% | ±30% | yes |
| Pick-sixes per game | 0.125 | 0.125 | -0.0% | ±30% | yes |
| Safeties per game | 0.0539 | 0.0649 | +20.4% | ±35% | yes |
| Fumble-return TDs per game | 0.0625 | 0.0609 | -2.6% | ±40% | yes |
| Punt-return TDs per game | 0.0368 | 0.035 | -4.9% | ±40% | yes |
| Punt block rate | 0.4% | 0.4% | +0.3% | ±40% | yes |
| FG block rate | 1.8% | 1.8% | +3.8% | ±30% | yes |
| Kickoff touchback rate (2025+ rules) | 19.2% | 18.1% | -5.3% | ±10% | yes |
| Kickoff-return TDs per game (2025+) | 0.0222 | 0.0214 | -3.5% | ±50% | yes |
| Onside kicks per game | 0.188 | 0.185 | -2.0% | ±40% | yes |

*Why these tolerances:* 30-100 real events each (standard error 10-18%), so 15-50%. Kickoff checks use 2025 games only (new kickoff rules).


*Tolerances for the tables below:*
- Situational play: 8 points on dropback rate and 4 s on pace, in cells with 300+ real snaps. A 300-snap cell has a ~3-point standard error on a 50% rate, so 8 points is about 2.5-3 standard errors. 4 s is about one tempo gear (hurry-up vs normal).
- Pass attempts by final margin: 8% in bands with 100+ real team-games. Volume is what drives props.
- End of half: 15 points on kick share in cells with 80+ real snaps; 0.03 per game on time running out in field-goal range. These are small real samples (35-184 snaps a cell).
- QB exits: 25% on exits per team-game and on backup pass share. 145 real exits gives a ~8% standard error.
- Depth slots: 6 points on a slot's share in situations with 400+ real plays.

### Pass rate by down and distance (real / simulated)

| Down | 1 to go | 2-3 to go | 4-6 to go | 7-10 to go | 11-15 to go | 16+ to go |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 23% / 22% | 35% / 32% | 39% / 33% | 51% / 51% | 64% / 64% | 77% / 73% |
| 2 | 33% / 31% | 40% / 39% | 53% / 53% | 70% / 70% | 81% / 76% | 85% / 84% |
| 3 | 26% / 24% | 70% / 69% | 91% / 92% | 95% / 94% | 93% / 92% | 84% / 85% |
| 4 | 27% / 28% | 88% / 87% | 95% / 94% | 96% / 98% | 95% / 99% | 99% / 100% |

Largest gap in cells with 400+ real and simulated plays: 6.1% points.

### Situational play: score margin x game clock (real / sim, real snap count)

Cells with 300+ real snaps are checked: ⚠ marks a dropback-rate gap over 8% points or a pace gap over 4 s. '–' = fewer than 60 snaps.

#### Dropback rate, all downs

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 66% / 65% <sub>3195</sub> | 87% / 86% <sub>502</sub> | 81% / 81% <sub>2548</sub> | 79% / 80% <sub>982</sub> | 68% / 69% <sub>607</sub> |
| down 9-16 | 61% / 61% <sub>7373</sub> | 85% / 84% <sub>1119</sub> | 78% / 78% <sub>2900</sub> | 93% / 94% <sub>1226</sub> | 96% / 95% <sub>713</sub> |
| down 1-8 | 59% / 60% <sub>19012</sub> | 81% / 80% <sub>2227</sub> | 62% / 62% <sub>3669</sub> | 74% / 74% <sub>1581</sub> | 87% / 86% <sub>2125</sub> |
| tied | 58% / 59% <sub>17014</sub> | 79% / 78% <sub>630</sub> | 60% / 61% <sub>1155</sub> | 62% / 60% <sub>386</sub> | 69% / 68% <sub>395</sub> |
| up 1-8 | 58% / 59% <sub>14108</sub> | 80% / 80% <sub>1978</sub> | 55% / 55% <sub>3421</sub> | 38% / 35% <sub>1308</sub> | 21% / 20% <sub>479</sub> |
| up 9-16 | 55% / 56% <sub>4916</sub> | 78% / 79% <sub>932</sub> | 46% / 45% <sub>2055</sub> | 24% / 22% <sub>693</sub> | 11% / 11% <sub>148</sub> |
| up 17+ | 52% / 53% <sub>2086</sub> | 72% / 73% <sub>265</sub> | 36% / 36% <sub>1605</sub> | 18% / 18% <sub>526</sub> | 14% / 11% <sub>148</sub> |

#### Dropback rate on 1st & 10

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 56% / 54% <sub>1268</sub> | 88% / 85% <sub>186</sub> | 77% / 77% <sub>977</sub> | 75% / 75% <sub>378</sub> | 59% / 62% <sub>210</sub> |
| down 9-16 | 50% / 49% <sub>2962</sub> | 85% / 82% <sub>439</sub> | 76% / 75% <sub>1117</sub> | 95% / 93% <sub>445</sub> | 97% / 95% <sub>245</sub> |
| down 1-8 | 47% / 48% <sub>7605</sub> | 82% / 79% <sub>839</sub> | 50% / 51% <sub>1427</sub> | 65% / 66% <sub>601</sub> | 90% / 86% <sub>758</sub> |
| tied | 48% / 47% <sub>6654</sub> | 83% / 80% <sub>233</sub> | 46% / 46% <sub>465</sub> | 46% / 45% <sub>132</sub> | 66% / 64% <sub>163</sub> |
| up 1-8 | 45% / 47% <sub>5627</sub> | 80% / 78% <sub>777</sub> | 38% / 40% <sub>1286</sub> | 13% / 13% <sub>463</sub> | 2% / 3% <sub>119</sub> |
| up 9-16 | 43% / 44% <sub>1995</sub> | 77% / 76% <sub>360</sub> | 27% / 28% <sub>784</sub> | 5% / 6% <sub>226</sub> | – |
| up 17+ | 38% / 40% <sub>864</sub> | 70% / 70% <sub>106</sub> | 18% / 19% <sub>582</sub> | 6% / 6% <sub>196</sub> | – |

#### Pace: game-clock seconds from a snap to the same offense's next snap (same drive)

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 30s / 29s <sub>2643</sub> | 11s / 10s <sub>382</sub> | 25s / 25s <sub>2176</sub> | 20s / 18s <sub>847</sub> | 20s / 18s <sub>443</sub> |
| down 9-16 | 32s / 31s <sub>6152</sub> | 12s / 11s <sub>846</sub> | 27s / 27s <sub>2474</sub> | 16s / 15s <sub>1059</sub> | 12s / 11s <sub>562</sub> |
| down 1-8 | 33s / 31s <sub>15780</sub> | 12s / 11s <sub>1718</sub> | 32s / 31s <sub>3106</sub> | 21s / 21s <sub>1378</sub> | 12s / 11s <sub>1677</sub> |
| tied | 33s / 32s <sub>14159</sub> | 12s / 12s <sub>484</sub> | 33s / 32s <sub>978</sub> | 25s / 23s <sub>309</sub> | 12s / 12s <sub>285</sub> |
| up 1-8 | 33s / 32s <sub>11585</sub> | 12s / 11s <sub>1528</sub> | 34s / 33s <sub>2845</sub> | 22s / 21s <sub>1068</sub> | 12s / 15s <sub>284</sub> |
| up 9-16 | 33s / 32s <sub>4058</sub> | 12s / 11s <sub>724</sub> | 35s / 34s <sub>1719</sub> | 21s / 18s <sub>545</sub> | 22s / 22s <sub>72</sub> |
| up 17+ | 34s / 33s <sub>1719</sub> | 14s / 12s <sub>193</sub> | 37s / 36s <sub>1311</sub> | 33s / 30s <sub>414</sub> | 36s / 31s <sub>60</sub> |

#### Team pass attempts by final margin (real / sim)

| Final margin | Share of team-games | Mean pass att | SD pass att | 40+ attempts | Mean dropbacks |
|---|---:|---:|---:|---:|---:|
| lost by 17+ | 14.0% / 12.7% | 33.7 / 33.9 | 7.7 / 6.4 | 22% / 19% | 38.9 / 39.2 |
| lost by 9-16 | 8.8% / 12.1% | 36.1 / 35.9 | 8.2 / 6.4 | 31% / 28% | 41.3 / 41.0 |
| lost by 1-8 | 27.1% / 25.0% | 35.2 / 35.4 | 7.8 / 6.4 | 28% / 25% | 39.8 / 40.2 |
| tied | 0.1% / 0.5% | – | – | – | – |
| won by 1-8 | 27.1% / 25.0% | 31.9 / 32.4 | 7.4 / 6.3 | 15% / 13% | 35.8 / 36.5 |
| won by 9-16 | 8.8% / 12.1% | 30.0 / 30.3 | 6.2 / 5.3 | 6% / 4% | 33.5 / 33.9 |
| won by 17+ | 14.0% / 12.7% | 28.8 / 29.7 | 6.2 / 5.1 | 5% / 3% | 32.0 / 33.0 |
| all | 100.0% / 100.0% | 32.8 / 33.2 | 7.8 / 6.5 | 19% / 17% | 37.1 / 37.6 |

Correlation of team pass attempts with final margin: real -0.24, sim -0.27. Sim margins are narrower than real (identical teams), so the band shares differ by design; compare the per-band means.

### End of half / game (real / sim)

Field-goal range = ball inside the opponent 40. 'A kick helps' = Q2 at any score, or Q4/OT down 3 or less or tied.

#### Kick, spike or play on 1st-3rd down in field-goal range when a kick helps (share of snaps)

| Clock at the snap | Timeout left | Kick | Spike | Play | Real snaps |
|---|---|---:|---:|---:|---:|
| 1-3 s | no | 80% / 82% | 15% / 14% | 4% / 4% | 112 |
| 1-3 s | yes | 97% / 95% | 0% / 2% | 3% / 3% | 35 |
| 4-7 s | no | 53% / 53% | 28% / 27% | 19% / 20% | 111 |
| 4-7 s | yes | 60% / 59% | 2% / 6% | 38% / 35% | 45 |
| 8-12 s | no | 10% / 12% | 13% / 14% | 77% / 75% | 99 |
| 8-12 s | yes | 1% / 1% | 5% / 5% | 94% / 94% | 83 |
| 13-20 s | no | 0% / 0% | 10% / 7% | 90% / 93% | 155 |
| 13-20 s | yes | 0% / 0% | 3% / 3% | 97% / 97% | 184 |

Time ran out with the offense in field-goal range (no kick) per game: real 0.047, sim 0.046; with a timeout still left: real 0.012, sim 0.023 (with a timeout left, it's the play itself that used up the last seconds).

#### After an in-bounds completion, offense needs the clock and has a timeout

| Clock at the completion's snap | Timeout | Next snap, no timeout | Period ended | Real plays |
|---|---:|---:|---:|---:|
| 1-10 s | 30% / 42% | 55% / 29% | 16% / 29% | 44 |
| 11-20 s | 28% / 34% | 67% / 56% | 5% / 10% | 137 |
| 21-30 s | 23% / 22% | 74% / 72% | 3% / 6% | 198 |
| 31-45 s | 20% / 20% | 80% / 76% | 1% / 4% | 352 |

#### Shot plays (offense needs the clock: one play left at 6 s or less, or no timeout with 7-20 s)

| Situation | Ball | Throws per game | Air yards | Thrown into end zone | Completion | Out of bounds (completions) |
|---|---|---:|---:|---:|---:|---:|
| one play left | in range | 0.053 / 0.076 | 13.6 / 18.6 | 65% / 66% | 28% / 30% | 25% / 25% |
| one play left | outside range | 0.156 / 0.046 | 22.5 / 23.2 | 13% / 5% | 42% / 42% | 26% / 26% |
| no timeout, 7-20 s | in range | 0.326 / 0.127 | 10.8 / 11.5 | 48% / 25% | 35% / 35% | 51% / 55% |
| no timeout, 7-20 s | outside range | 0.252 / 0.186 | 14.5 / 14.0 | 1% / 1% | 52% / 54% | 29% / 28% |

One play left outside range: real throws include Hail Marys; the sim's Hail Marys are a separate play (not in this row).

### Starting-QB exits by cause (real / sim, per team-game)

Real: 1515 team-games, 2023-25; the 117 games a backup started from kickoff are left out. 145 exits (starter's last snap, then the other QB threw 3+ passes). Margin and quarter are at the time he left.

| Cause | close (0-3) | one score (4-8) | two scores (9-16) | 17+ | All |
|---|---:|---:|---:|---:|---:|
| rest | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0119 / 0.0099 | 0.0119 / 0.0099 |
| injury | 0.0145 / 0.0189 | 0.0185 / 0.0170 | 0.0099 / 0.0129 | 0.0139 / 0.0058 | 0.0568 / 0.0546 |
| bench | 0.0000 / 0.0000 | 0.0000 / 0.0000 | 0.0040 / 0.0060 | 0.0231 / 0.0209 | 0.0271 / 0.0270 |
| all | 0.0145 / 0.0189 | 0.0185 / 0.0170 | 0.0139 / 0.0189 | 0.0488 / 0.0367 | 0.0957 / 0.0915 |

| Quarter | Q1 | Q2 | Q3 | Q4 | OT |
|---|---:|---:|---:|---:|---:|
| exits | 0.0079 / 0.0108 | 0.0165 / 0.0155 | 0.0271 / 0.0238 | 0.0442 / 0.0412 | 0.0000 / 0.0003 |

Share of exits in close games (0-3): real 15%, sim 21%. Close-game exits are all injuries in both.

Backup QB share of team pass attempts: real 3.66% (after a permanent exit; 4.16% counting brief relief appearances too), sim 3.74%.

### Depth-slot usage (real / sim)

Slots come from each team's pregame depth chart (players not on it take the last slot of their position). Situations, first match wins: blowout (Q4 margin 17+, or 2nd half 24+) > two-minute drill (last 2:00 of Q2, or of Q4 when down 1-16 or tied) > goal line / short yardage (ball at the 2 or closer, or 3rd/4th & 1) > red zone > 3rd/4th down > early downs.


#### On the field (share of the offense's snaps)

| Situation | RB1 | RB2 | RB3 | FB | WR1 | WR2 | WR3 | WR4 | WR5 | TE1 | TE2 | TE3 | Real n |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 57% / 58% | 29% / 30% | 15% / 13% | 8% / 8% | 73% / 75% | 70% / 71% | 53% / 54% | 29% / 29% | 29% / 27% | 65% / 68% | 41% / 42% | 25% / 24% | 99692 |
| early downs | 63% / 63% | 27% / 27% | 13% / 11% | 9% / 10% | 72% / 74% | 68% / 69% | 50% / 51% | 27% / 28% | 27% / 25% | 65% / 68% | 45% / 46% | 27% / 27% | 54296 |
| 3rd/4th down | 42% / 43% | 36% / 36% | 18% / 17% | 4% / 6% | 83% / 83% | 80% / 80% | 62% / 62% | 31% / 31% | 29% / 27% | 69% / 72% | 28% / 30% | 14% / 14% | 13290 |
| goal line / short yardage | 61% / 63% | 30% / 30% | 13% / 11% | 13% / 13% | 57% / 65% ⚠ | 55% / 63% ⚠ | 40% / 46% | 22% / 24% | 23% / 23% | 67% / 70% | 57% / 56% | 37% / 37% | 3939 |
| red zone | 61% / 61% | 27% / 28% | 13% / 12% | 9% / 9% | 73% / 75% | 70% / 71% | 52% / 54% | 27% / 28% | 27% / 25% | 67% / 70% | 43% / 44% | 24% / 24% | 10348 |
| two-minute drill | 50% / 50% | 33% / 34% | 16% / 15% | 3% / 3% | 80% / 82% | 78% / 79% | 62% / 63% | 32% / 33% | 29% / 27% | 70% / 71% | 29% / 29% | 14% / 13% | 10362 |
| blowout | 39% / 41% | 33% / 35% | 28% / 25% | 7% / 8% | 59% / 60% | 62% / 64% | 55% / 56% | 36% / 37% | 43% / 44% | 53% / 57% | 39% / 41% | 32% / 33% | 7457 |

#### Carries (share of the team's carries, scrambles excluded)

| Situation | QB1 | QB2 | RB1 | RB2 | RB3 | FB | WR1 | WR2 | TE1 | TE2 | Real n |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 5% / 5% | 1% / 0% | 55% / 54% | 23% / 25% | 12% / 11% | 0% / 1% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 39126 |
| early downs | 2% / 3% | 1% / 0% | 60% / 59% | 23% / 25% | 11% / 10% | 0% / 0% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 25303 |
| 3rd/4th down | 10% / 9% | 2% / 0% | 44% / 39% | 29% / 31% | 13% / 15% | 1% / 3% | 0% / 1% | 1% / 0% | 0% / 0% | 0% / 0% | 1396 |
| goal line / short yardage | 23% / 26% | 3% / 1% | 42% / 42% | 18% / 20% | 8% / 7% | 2% / 2% | 1% / 1% | 1% / 1% | 1% / 0% | 0% / 0% | 2906 |
| red zone | 6% / 6% | 1% / 0% | 57% / 55% | 22% / 24% | 9% / 10% | 0% / 1% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 4741 |
| two-minute drill | 9% / 7% | 1% / 0% | 51% / 46% | 25% / 30% | 11% / 13% | 1% / 1% | 1% / 1% | 0% / 0% | 0% / 0% | 0% / 0% | 1847 |
| blowout | 2% / 4% | 2% / 1% | 35% / 38% | 29% / 32% | 30% / 23% ⚠ | 0% / 1% | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% | 2933 |

#### Targets (share of the team's targets)

| Situation | RB1 | RB2 | RB3 | FB | WR1 | WR2 | WR3 | WR4 | WR5 | TE1 | TE2 | TE3 | Real n |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 10% / 10% | 5% / 5% | 3% / 2% | 1% / 1% | 20% / 20% | 17% / 17% | 11% / 12% | 5% / 5% | 6% / 5% | 14% / 14% | 6% / 6% | 3% / 3% | 51068 |
| early downs | 12% / 12% | 5% / 5% | 2% / 2% | 1% / 1% | 20% / 20% | 16% / 16% | 10% / 11% | 5% / 5% | 5% / 5% | 14% / 14% | 6% / 6% | 3% / 3% | 25057 |
| 3rd/4th down | 6% / 6% | 6% / 6% | 2% / 2% | 0% / 0% | 22% / 22% | 20% / 19% | 13% / 13% | 6% / 6% | 6% / 5% | 13% / 14% | 4% / 5% | 2% / 2% | 9651 |
| goal line / short yardage | 5% / 7% | 4% / 3% | 2% / 2% | 2% / 2% | 19% / 18% | 18% / 19% | 10% / 12% | 3% / 3% | 6% / 6% | 17% / 16% | 9% / 8% | 6% / 5% | 851 |
| red zone | 11% / 11% | 5% / 5% | 2% / 2% | 1% / 1% | 19% / 19% | 17% / 17% | 11% / 11% | 5% / 5% | 5% / 4% | 16% / 15% | 6% / 6% | 4% / 4% | 4609 |
| two-minute drill | 8% / 8% | 6% / 6% | 3% / 2% | 0% / 0% | 20% / 20% | 18% / 17% | 12% / 12% | 6% / 6% | 6% / 5% | 14% / 14% | 5% / 5% | 2% / 2% | 7069 |
| blowout | 8% / 8% | 6% / 6% | 5% / 5% | 1% / 1% | 17% / 16% | 16% / 15% | 12% / 12% | 7% / 7% | 8% / 9% | 12% / 12% | 5% / 6% | 4% / 5% | 3831 |

⚠ = off by more than 6% (snaps) or 6% (carries, targets) in a situation with 400+ real plays.

### Checks outside tolerance

- 3rd-down conversion: real 0.3961, sim 0.3801 (-4.0%, tolerance 4%)
- Spikes per team: real 0.133, sim 0.07885 (-40.7%, tolerance 35%)
- Depth slots: On the field, goal line / short yardage, WR1: real 57%, sim 65%
- Depth slots: On the field, goal line / short yardage, WR2: real 55%, sim 63%
- Depth slots: Carries, blowout, RB3: real 30%, sim 23%

## Flows not built yet

All [core] and [base rate] flows are in. These are not:

| Flow | Current handling |
|---|---|
| In-game injuries for non-QB players | Only the starting QB can leave (rest, injury or benching). Other slots play the whole game; depth players get more snaps in blowouts through the usage tables. Planned for Stage 3 using the fix-3 exit structure |
| 6 offensive linemen (jumbo) personnel | Always 5 skill players. Real goal-line snaps average 4.78 |
| Weather, wind, dome, surface | Not modeled. Every game uses league-average conditions |
| RPO as its own play | RPO is a pass type on dropbacks. RPO hand-offs count as ordinary runs |
| Fake punts and fake FGs | They happen at the real rate, then play out as an ordinary 4th-down attempt |
| Personal foul on a sack | Not split into during the play (sack erased, 15 from the line of scrimmage) vs after the play (sack stands) |
| Coach's challenges and replay reviews | Not modeled |
| Penalties on kickoffs, punts and returns | Not modeled. Returns use real net yardage |
| Offsetting penalties; more than one penalty on a play | One accepted or declined penalty per play at most |
| Fair catches as their own event | Folded into the punt and kickoff yardage tables |
| Laterals | Only on end-of-game desperation plays |
| Playoff OT | Periods continue until a score; timeouts and the coin toss are simplified. Not checked (regular-season targets only) |

## Written down, not fixed

Everything found during this round that belongs to a later stage or is a small display fix is in `docs/backlog.md`. Additions to the Stage 2 and Stage 3 plans are in `docs/stage_plan.md`.

---

## Addendum (2026-12-03): overfitting check, fixes, offense lean, ties

**Overfitting check** (`diagnostics/overfit/report.md`):
- No meaningful overfitting. The thin cells predict 2025 better than simpler versions almost everywhere.
- Applied the two optional simplifications:
  - the kneel table borrows more from the overall kneel rate
  - out-of-bounds cells with fewer than 300 plays use the broader rate
- Effect on the checks: noise only.

**Offense lean.** The sim scored about 0.8 points per game (both teams) above the 2023-25 average. Where it comes from, in points per game:

| Lead | Points per game | Finding |
|---|---:|---|
| Field position | +0.93 | The sim plays under the current (2025) kickoff rules. The 2023-25 target mixes rule eras: kickoff drives started at own 25.5 in 2023 and own 30.8 in 2025. Sim drive starts match 2025 (69.3 vs 69.3 yards from the goal); by how the drive began, every type is within 1.6 yards. |
| More drives | +0.46 | Real drives per team fell from 11.07 (2023) to 10.71 (2024) and 10.48 (2025); the sim has 10.87 drives with a snap. Pace between snaps, by type of previous play, matches the 3-season average (31.5 vs 31.6 s). 2025 is about 0.5 s per snap slower: league drift. |
| Points per drive from the same start | about −0.6 | Remainder. |
| **vs 2025 alone** | **0** | **Points per team: sim 23.0, real 2025 23.0.** |

Other leads:
- **Drives check +2.3%:** about half is counting. The sim has 0.20 drives per team with no snap (mostly a kickoff as Q2 runs out after a late score), real has 0.08. No points; this is the known end-of-half clock issue (backlog item 3).
- **3rd-down conversion −4%: counting bug, fixed.** 3rd-down TDs weren't counted as conversions, and interceptions weren't counted as attempts. Counted the nflverse way: sim 39.7%, real 39.6%. The simulated plays are unchanged.
  - By yards to go, the sim converts at or above the real rate.
  - The sim has fewer 3rd-and-1s (1.11 vs 1.53 per team) and more 3rd-and-10+ (2.57 vs 2.36). This is in the backlog.
- **FG attempts +4%:** the go / punt / FG choice by field position × yards to go matches real in every cell (net +0.003 FG per game). The extra attempts come from more 4th downs in field-goal range, which follows from more drives and current-rule field position.
- **Kick and punt returns:** match. Kickoff drives start 0.65 yards worse than 2025; punt drives 0.2 yards worse.
- **Onside kicks:** dropped. The field isn't flipped: after a failed onside kick the receiving team starts about 45 yards from the goal in the sim (45.3) and in real games (44.3-45.3).

Engine change: the 3rd/4th-down counter only.

**Decision for Stage 2:** points, drives and drive start depend on the kickoff rules. Their targets should probably use current-rule seasons (2025+) instead of the 3-season mix; the other checks can stay on 3 seasons.

**Ties.** The 0.1% real tie rate in the check is 1 tie in 816 games (2023-25, mostly the old OT rule).

| | Tie rate (all games) | Ties per OT game | OT rate | OT drives per OT game | OT games using the full 10:00 |
|---|---:|---:|---:|---:|---:|
| Sim (20,000 games; 2025 rule) | 0.47% | 10.0% | 4.7% | 2.87 | 19% |
| Real 2025-26, current rule (451 games, 27 OT) | 0.44% | 7.4% (2 of 27) | 6.0% | 2.30 | 11% |
| Real 2017-24, old rule (2,111 games, 118 OT) | 0.33% | 5.9% | 5.6% | 2.59 | 12% |

- The tie rate matches the current rule.
- The sim's overtime runs longer: more possessions, and the full 10:00 is used more often. Real 2025+ OT games mostly end after two drives (22 of 27); the sim ends 50% there.
- 27 real games are too few to fit, so this is in the backlog for Stage 2, where team strength changes OT scoring.
