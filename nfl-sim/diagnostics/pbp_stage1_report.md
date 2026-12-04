# Play-by-play engine: Stage 1 report (realistic average football)

Status: **Stage 1 complete (with the situational-urgency fix below), waiting for your OK before Stage 2.** The old engine is untouched (`src/nflsim/simulator.py` etc.).
All new code is in `src/nflsim/pbp_engine/`.

## In plain language

The new engine plays a game one snap at a time. Before each snap it decides what happens next: kneel or spike, go for it on 4th down, run or pass, personnel, who's on the field, the defense's call, pressure, sack/scramble/throw, target, air yards, catch, yards after catch, fumbles, penalties, and how much clock runs off before the next snap. Every probability is fit on the last three full regular seasons (2023-25, 816 games, 141k plays). In this stage both teams and all players are league average.

**How it compares with real games:**
- 20,000 simulated games match real games on almost every check: scoring, plays, pass/run mix by down and distance, efficiency, explosive plays, turnovers, 4th-down decisions, drive outcomes, penalties, kicking, kickoffs under the 2025 rules, and the rare plays (strip sacks, pick-sixes, safeties, return TDs, blocked kicks, onside kicks, 2-point tries).
- One check misses: **spikes** (0.06 per team vs 0.13 real).
  - The spike decision is right. In each real end-of-half state, the sim spikes as often as real teams.
  - The gap is in timeouts. Sim offenses reach the final 30 seconds with timeouts left more often than real ones (timeouts that precede a snap are 6% low), so they call a timeout instead of spiking.
  - I stopped tuning here. Each further fix moved only the last 10% of a 2-minute clock detail, and Stage 2 is where team tendencies change these situations anyway.
- Game-to-game spread is a bit narrower than real (SD of total 12.5 vs 13.6). That is expected because both teams are identical here; real games include strength differences.
- Ties come out at 0.6% of games vs 0.1% real (1 tie in 816 games, so the real figure is noisy). Overtime follows the 2025 rules: 10 minutes, both teams get the ball, and regular-season games can end tied.

**Update: urgency when the score and clock matter.** A follow-up check asked whether trailing teams speed up and throw more, or still default to the run. They did throw more, but not enough late in the 4th; leading teams threw too much late; tied teams in the last 2:00 were too slow; and end-of-half clock management lost points (a team at the 3-yard line let the half run out). Fixes, all fitted on the same 2023-25 data:
- **Run/pass call:** the model now has its own adjustment for every score band (down 17+, 9-16, 1-8, tied, up 1-8, 9-16, 17+) in each late-game clock band (Q2 last 2:00, Q4 15:00-5:01, 5:00-2:01, last 2:00), plus a separate 1st-down adjustment, instead of one smooth slope for the score.
- **Time between snaps:** keyed by the same score and clock bands, so a team up 17 in the 4th burns clock and a team down 9 in the two-minute drill hurries.
- **End of half:** when a team needs the clock (Q2 at any score, or Q4/OT down 16 or less or tied), its timeout odds and its time to the next snap come from tables fitted on exactly those moments, by seconds left and field-goal range. The time to the next snap is a share of the clock left, so teams pace to the time remaining.
  - Plays where the half ran out count as "ran out", so the sim runs out of time as often as real teams. In field-goal range with 6-15 s left, that's about 5% in both.
  - Teams down 17+ late are treated as conceding, as real teams do.
- **Timeout tables** use the same 7 score bands, so defenses down 17+ stop burning timeouts.
- Result: every cell of the new situational tables with 300+ real snaps is within 8 points (dropback rate) and 4 s (pace).
  - Team pass attempts by final margin match within about 1 attempt in every band.
  - The trace moment now ends with a 21-yard field goal at 0:01.
  - The new tables are a standing check in `validate.py` (code in `pbp_engine/situational.py`).

**What got better during the stage, and why:**
- **Timeouts.** They were 35% low, for two reasons:
  - Some fitting steps relied on the order of rows after joins, which isn't guaranteed. The fit now always sorts plays by game and play number before using "previous play" or "next play". This also fixed several clock tables.
  - The engine only modeled timeouts inside a drive. Real teams also call them between a change of possession and the next snap, and occasionally both teams call one in the same stoppage. Both are now modeled.
- **Points per team** went from 21.3 to 22.4 (real 22.6) and **TD drive share** from 20.4% to 21.7% (real 22.0%).
  - A long touchdown run or catch in the data stops at the goal line. The gain was "at least" that far, but the yardage tables treated it as the exact gain, which cut off the long tail near the end zone.
  - Yardage tables now treat TD plays as "at least this far" (a standard survival-analysis fit). The engine stops gains at the goal line, so long plays now produce TDs at the real rate.
- **First downs** now count TD plays that reached the line to gain, matching nflverse's definition.
- **Average depth of target** is now computed only on throws to a receiver, the same way on both sides.
- **Plays per team.** It was high only because penalty no-plays were counted as plays; they no longer are.

**Speed:**
- 10,000 games run in about 16 s on this PC with NumPy limited to 2 threads, plus 0.6 s to save results.
- Peak memory is about 180 MB.
- That fits the 2 vCPU / 4 GB target of under ~30 s. The server's cores are likely slower than this PC, so I'll re-time on the server once it's set up.

**Backtest:** Stage 1 has no team differences, so there are no game-by-game predictions to backtest yet. The walk-forward rule is still enforced now: the tests check that the loader never returns a game on or after the cutoff date, and that the config was fit only on games before its `as_of` date.

## What was built

| Piece | File | What it does |
|---|---|---|
| Labels | `pbp_engine/data.py` | Loads nflverse play-by-play before a date and labels plays the same way for fitting and checking |
| Fitter | `pbp_engine/fit.py` | `python -m nflsim.pbp_engine.fit [--as-of DATE]` writes **`config/pbp_engine.toml`**. Every fitted number is in that one file, along with `fit_date`, `as_of` and seasons. Rules (kickoff spots, OT length...) are hand-set in `engine.RULES` |
| Engine | `pbp_engine/engine.py` | Vectorized NumPy game loop, one step per snap. Uses a counter-based random stream for each sim |
| Checks | `pbp_engine/validate.py` | `python -m nflsim.pbp_engine.validate --sims 20000` writes `diagnostics/pbp_stage1.md` and `.json` (all tables below) |
| Trace | `pbp_engine/trace.py` | `python -m nflsim.pbp_engine.trace --seed 7 [--sim k] [--drive k] [--sim-seed S] [--out f]` |
| Storage | `pbp_engine/store.py` | `save()` / `load()` / `replay(seed)` (see storage notes below) |
| Situational checks | `pbp_engine/situational.py` | Dropback rate and pace by score band x clock band, team pass attempts by final margin; run by `validate.py` |
| Tests | `tests/test_pbp_engine.py` | 11 tests, all passing: replay, storage round trip, walk-forward, scoring invariants, player lines summing to team totals |

**Storage** (`store.save`):
- Saved for every sim:
  - its seed
  - the final score (margin and total are derived)
  - OT flag
  - every team stat
  - every player's stat line
- Full play-by-play logs are saved for the first 20 sims only (`log_sample=20`).
- Any other sim's log comes from `replay(seed)`. Each sim's random stream depends only on its own seed, so the replay is exact, alone or in any batch; a test checks this.
- 10k sims take 3.5 MB on disk.

## Sample trace
Abridged from the end-of-first-half drive. Each snap shows the situation and the state of the clock and timeouts. Under it is every decision: its probabilities, the random draw, and the result, plus the yardage table used and the players by lineup slot. No ratings are loaded in this stage; the header says so. The full game is in `diagnostics/pbp_stage1_trace_seed7.txt`.

```
# Play-by-play engine trace (Stage 1: realistic average football)
# sim seed 14232521865600346940  (replay: python -m nflsim.pbp_engine.trace --sim-seed 14232521865600346940)
# config fit 2026-12-03 on seasons [2023, 2024, 2025] (data before 2026-12-03, 816 games)
# ratings loaded: none. Every player and team is league average (all rating adjustments = 0).
## drive 9 of 20: the end of the first half (4 of its 10 entries shown; full game in diagnostics/pbp_stage1_trace_seed7.txt)
[SNAP] Q2 02:10 AWAY ball 1&10 at opp 73 | score H6-A17 (off +11) | TO H3 A3 | clock stopped
    kneel: no=1.000 kneel=0.000 draw=0.0469 -> no
    spike: no=1.000 spike=0.000 draw=0.3738 -> no
    call_pass: run=0.504 pass=0.496 draw=0.1892 -> PASS
    personnel: 11=0.550 12=0.270 21=0.101 13=0.044 22=0.018 10/01=0.007 heavy=0.011 draw=0.9882 -> 10/01
    pass_type: std=0.667 play_action=0.119 screen=0.201 rpo=0.014 draw=0.6255 -> std
    def_call: P(blitz)=0.233 P(man)=0.284 P(1-high)=0.399 draw=0.9853 -> no blitz, zone, 1-high (draws 0.985/0.357/0.298)
    pressure: clean=0.799 pressure=0.201 draw=0.9026 -> clean
    dropback: throw=0.947 sack=0.000 scramble=0.041 throwaway=0.011 draw=0.7925 -> throw
    target: QB1=0.000 QB2=0.000 RB1=0.000 RB2=0.000 RB3=0.000 FB=0.000 WR1=0.238 WR2=0.214 WR3=0.183 WR4=0.000 WR5=0.179 TE1=0.186 TE2=0.000 TE3=0.000 draw=0.3666 -> WR2
    air_yards: draw=0.0915 -> 3
    throw_result: complete=0.848 incomplete=0.144 int=0.008 draw=0.7546 -> COMPLETE
    yac: draw=0.7675 -> 5
  => pass complete to WR2 (3 air + 5 YAC)
    timeout_offense: no=0.985 TO=0.015 draw=0.6782 -> no
    timeout_defense: no=0.993 TO=0.007 draw=0.9954 -> no
    runoff_secs: draw=0.5711 -> 34.8 tempo Q1-Q3 (not Q2 last 2:00), up 9-16
    ...
[SNAP] Q2 00:21 AWAY ball 3&3 at opp 46 | score H6-A17 (off +11) | TO H3 A3 | clock running
    kneel: no=0.995 kneel=0.005 draw=0.4477 -> no
    spike: no=0.976 spike=0.024 draw=0.7031 -> no
    call_pass: run=0.131 pass=0.869 draw=0.5260 -> PASS
    personnel: 11=0.937 12=0.035 21=0.005 13=0.004 22=0.003 10/01=0.014 heavy=0.003 draw=0.2878 -> 11
    pass_type: std=0.960 play_action=0.013 screen=0.023 rpo=0.003 draw=0.1353 -> std
    def_call: P(blitz)=0.291 P(man)=0.537 P(1-high)=0.392 draw=0.3295 -> no blitz, zone, 1-high (draws 0.330/0.853/0.269)
    pressure: clean=0.722 pressure=0.278 draw=0.6621 -> clean
    dropback: throw=0.933 sack=0.000 scramble=0.059 throwaway=0.008 draw=0.6464 -> throw
    target: QB1=0.000 QB2=0.000 RB1=0.147 RB2=0.000 RB3=0.000 FB=0.000 WR1=0.265 WR2=0.237 WR3=0.000 WR4=0.000 WR5=0.199 TE1=0.000 TE2=0.152 TE3=0.000 draw=0.2909 -> WR1
    air_yards: draw=0.7989 -> 18
    throw_result: complete=0.579 incomplete=0.376 int=0.044 draw=0.5691 -> COMPLETE
    yac: draw=0.6631 -> 3
  => pass complete to WR1 (18 air + 3 YAC) (out of bounds)
    timeout_offense: no=0.746 TO=0.254 draw=0.2085 -> TIMEOUT
    timeout_defense: no=0.942 TO=0.058 draw=0.1925 -> no
[SNAP] Q2 00:11 AWAY ball 1&10 at opp 25 | score H6-A17 (off +11) | TO H3 A2 | clock stopped
    kneel: no=0.997 kneel=0.003 draw=0.7920 -> no
    spike: no=1.000 spike=0.000 draw=0.4293 -> no
    call_pass: run=0.250 pass=0.750 draw=0.4965 -> PASS
    personnel: 11=0.832 12=0.109 21=0.024 13=0.012 22=0.008 10/01=0.010 heavy=0.006 draw=0.3567 -> 11
    pass_type: std=0.831 play_action=0.052 screen=0.109 rpo=0.007 draw=0.8211 -> std
    def_call: P(blitz)=0.202 P(man)=0.347 P(1-high)=0.785 draw=0.5324 -> no blitz, man, 1-high (draws 0.532/0.028/0.709)
    pressure: clean=0.783 pressure=0.217 draw=0.6065 -> clean
    dropback: throw=0.942 sack=0.000 scramble=0.036 throwaway=0.022 draw=0.4844 -> throw
    target: QB1=0.000 QB2=0.000 RB1=0.139 RB2=0.000 RB3=0.000 FB=0.000 WR1=0.250 WR2=0.224 WR3=0.192 WR4=0.000 WR5=0.000 TE1=0.196 TE2=0.000 TE3=0.000 draw=0.4823 -> WR2
    air_yards: draw=0.8259 -> 20
    throw_result: complete=0.439 incomplete=0.530 int=0.031 draw=0.2756 -> COMPLETE
    yac: draw=0.5721 -> 2
  => pass complete to WR2 (20 air + 2 YAC)
    timeout_offense: no=0.658 TO=0.342 draw=0.5973 -> no
    timeout_defense: no=0.912 TO=0.088 draw=0.7867 -> no
    runoff_secs: draw=0.7535 -> 4.4 end-of-half table
[SNAP] Q2 00:01 AWAY ball 1&3 at opp 3 | score H6-A17 (off +11) | TO H3 A2 | clock running
    kneel: no=0.997 kneel=0.003 draw=0.8273 -> no
    spike: no=1.000 spike=0.000 draw=0.9752 -> no
    field_goal: P(block)=0.018 P(make|kick)=0.992 draw=0.0556 -> GOOD 21 yards
  => 21-yard field goal GOOD
```

## Every check: real vs simulated

20,000 simulated games of two league-average teams (seed 2026) vs 816 real regular-season games (2023-2025). Config fit 2026-12-03 on seasons [2023, 2024, 2025].

Run time: 28.2 s for 20,000 games (14.1 s per 10,000).

*Real game-level spread includes real team-strength differences; Stage 1 teams are identical, so smaller SDs are expected.


### Scoring

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Points per team | 22.6 | 22.8 | +0.9% | yes |
| SD of game total* | 13.6 | 12.7 | -6.4% | n/a |
| SD of margin* | 14.3 | 13.6 | -5.4% | n/a |
| Overtime rate | 5.3% | 4.7% | -11.6% | yes |
| Tie rate | 0.1% | 0.6% | +393.7% | n/a |

### Volume and pace

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Offensive plays per team | 62.2 | 62.5 | +0.5% | yes |
| Dropbacks per team | 37.1 | 37.5 | +1.0% | yes |
| Pass attempts per team | 32.8 | 33.1 | +0.8% | yes |
| Rush attempts per team | 26.1 | 26.2 | +0.2% | yes |
| Dropback share of plays | 60.6% | 60.8% | +0.5% | yes |
| Drives per team | 10.8 | 11 | +1.8% | yes |
| First downs per team | 19.4 | 19.9 | +2.2% | yes |

### Passing

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Completion % | 64.7% | 65.9% | +1.8% | yes |
| Yards per attempt | 7.06 | 7.16 | +1.4% | yes |
| Average depth of target | 7.79 | 7.82 | +0.4% | yes |
| Passing yards per team | 232 | 237 | +2.2% | yes |
| Sack rate (per dropback) | 6.6% | 6.6% | -0.1% | yes |
| Scramble rate (per dropback) | 5.3% | 5.5% | +4.0% | yes |
| INT rate (per attempt) | 2.2% | 2.3% | +3.1% | yes |
| Completions of 20+ (per attempt) | 8.9% | 9.2% | +3.3% | yes |
| Completions of 40+ (per attempt) | 1.4% | 1.3% | -7.7% | yes |
| Pressure rate | 30.0% | 31.2% | +3.8% | yes |
| Blitz rate (FTN, 1+ blitzer) | 28.4% | 29.7% | +4.3% | yes |
| Screen share of dropbacks | 8.9% | 9.5% | +6.2% | yes |
| Play-action share (not screen/RPO) | 19.0% | 19.3% | +1.8% | yes |

### Rushing

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Yards per carry | 4.49 | 4.51 | +0.5% | yes |
| Rushing yards per team | 117 | 118 | +0.7% | yes |
| Runs of 10+ | 11.5% | 11.7% | +1.5% | yes |
| Runs of 20+ | 2.4% | 2.5% | +1.1% | yes |

### Turnovers

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| INTs per team | 0.733 | 0.762 | +3.9% | yes |
| Fumbles per play | 0.0154 | 0.0153 | -0.5% | yes |
| Fumbles lost per team | 0.444 | 0.429 | -3.4% | yes |

### Downs and decisions

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| 3rd-down conversion | 39.6% | 38.0% | -4.0% | yes |
| 4th-down go rate | 21.1% | 21.0% | -0.6% | yes |
| 4th-down decisions per team | 7.45 | 7.19 | -3.5% | yes |
| Punts per team | 3.82 | 3.79 | -0.9% | yes |
| FG attempts per team | 2 | 2.05 | +2.6% | yes |
| FG % | 85.2% | 85.6% | +0.6% | yes |
| XP % | 95.5% | 95.5% | +0.0% | yes |
| Two-point tries per game | 0.478 | 0.428 | -10.4% | yes |
| Two-point success | 47.2% | 47.8% | +1.3% | yes |

### Drive outcomes (share of drives)

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| TD | 22.0% | 21.7% | -1.6% | yes |
| FG | 15.7% | 15.9% | +1.3% | yes |
| Punt | 35.1% | 34.4% | -2.1% | yes |
| Turnover | 10.0% | 10.0% | +0.0% | yes |
| Downs | 5.8% | 5.9% | +1.2% | yes |
| End of half | 7.4% | 8.4% | +14.1% | yes |
| Missed FG | 2.7% | 2.7% | -1.0% | yes |
| Safety | 0.2% | 0.3% | +25.2% | yes |
| Opp TD | 1.1% | 0.8% | -25.8% | yes |
| Average drive start (own yard line) | 29.9 | 30.8 | +3.2% | yes |

### Penalties

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Accepted scrimmage penalties per team | 5.25 | 5.1 | -2.9% | yes |
| Penalty yards per team | 43 | 39.6 | -7.9% | yes |
| Pre-snap penalties per team | 2.18 | 2.19 | +0.4% | yes |
| DPI per team | 0.524 | 0.493 | -6.0% | yes |
| DPI yards per team | 8.03 | 6.82 | -15.0% | yes |

### Clock and game management

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Timeouts per team (all; info) | 3.69 | 3.22 | -12.6% | n/a |
| Timeouts per team that precede another snap | 3.43 | 3.22 | -6.0% | yes |
| Kneels per team | 0.776 | 0.755 | -2.7% | yes |
| Spikes per team | 0.133 | 0.0619 | -53.4% | **no** |
| Snaps in last 2 min of Q2/Q4 per team | 8.08 | 8.65 | +7.1% | yes |
| Snaps in last 2 min of Q2 per team | 4.7 | 4.87 | +3.6% | yes |

### Rare flows

| Check | Real (2023-25) | Simulated | Diff | OK |
|---|---:|---:|---:|:--:|
| Strip sacks (fumbles per sack) | 11.9% | 12.2% | +2.4% | yes |
| Pick-six per INT | 0.0852 | 0.0796 | -6.5% | yes |
| Pick-sixes per game | 0.125 | 0.121 | -2.9% | yes |
| Safeties per game | 0.0539 | 0.0693 | +28.6% | yes |
| Fumble-return TDs per game | 0.0625 | 0.0582 | -6.9% | yes |
| Punt-return TDs per game | 0.0368 | 0.0326 | -11.3% | yes |
| Punt block rate | 0.4% | 0.4% | -1.9% | yes |
| FG block rate | 1.8% | 1.8% | -1.1% | yes |
| Kickoff touchback rate (2025+ rules) | 19.2% | 18.0% | -6.0% | yes |
| Kickoff-return TDs per game (2025+) | 0.0222 | 0.0226 | +1.7% | yes |
| Onside kicks per game | 0.188 | 0.19 | +0.6% | yes |

### Pass rate by down and distance (real / simulated)

| Down | 1 to go | 2-3 to go | 4-6 to go | 7-10 to go | 11-15 to go | 16+ to go |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 23% / 21% | 35% / 32% | 39% / 33% | 51% / 51% | 64% / 63% | 77% / 73% |
| 2 | 33% / 31% | 40% / 39% | 53% / 53% | 70% / 70% | 81% / 76% | 85% / 84% |
| 3 | 26% / 25% | 70% / 69% | 91% / 92% | 95% / 94% | 93% / 92% | 84% / 85% |
| 4 | 27% / 28% | 88% / 87% | 95% / 94% | 96% / 98% | 95% / 98% | 99% / 100% |

Largest gap in cells with 400+ real and simulated plays: 5.9% points.

### Situational play: score margin x game clock (real / sim, real snap count)

Cells with 300+ real snaps are checked: ⚠ marks a dropback-rate gap over 8% points or a pace gap over 4 s. '–' = fewer than 60 snaps.

#### Dropback rate, all downs

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 66% / 65% <sub>3195</sub> | 87% / 86% <sub>502</sub> | 81% / 81% <sub>2548</sub> | 79% / 80% <sub>982</sub> | 68% / 69% <sub>607</sub> |
| down 9-16 | 61% / 61% <sub>7373</sub> | 85% / 84% <sub>1119</sub> | 78% / 78% <sub>2900</sub> | 93% / 94% <sub>1226</sub> | 96% / 95% <sub>713</sub> |
| down 1-8 | 59% / 60% <sub>19012</sub> | 81% / 80% <sub>2227</sub> | 62% / 62% <sub>3669</sub> | 74% / 74% <sub>1581</sub> | 87% / 87% <sub>2125</sub> |
| tied | 58% / 59% <sub>17014</sub> | 79% / 79% <sub>630</sub> | 60% / 61% <sub>1155</sub> | 62% / 60% <sub>386</sub> | 69% / 68% <sub>395</sub> |
| up 1-8 | 58% / 58% <sub>14108</sub> | 80% / 80% <sub>1978</sub> | 55% / 55% <sub>3421</sub> | 38% / 35% <sub>1308</sub> | 21% / 19% <sub>479</sub> |
| up 9-16 | 55% / 56% <sub>4916</sub> | 78% / 78% <sub>932</sub> | 46% / 46% <sub>2055</sub> | 24% / 23% <sub>693</sub> | 11% / 11% <sub>148</sub> |
| up 17+ | 52% / 53% <sub>2086</sub> | 72% / 72% <sub>265</sub> | 36% / 36% <sub>1605</sub> | 18% / 18% <sub>526</sub> | 14% / 11% <sub>148</sub> |

#### Dropback rate on 1st & 10

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 56% / 54% <sub>1268</sub> | 88% / 85% <sub>186</sub> | 77% / 77% <sub>977</sub> | 75% / 76% <sub>378</sub> | 59% / 62% <sub>210</sub> |
| down 9-16 | 50% / 49% <sub>2962</sub> | 85% / 83% <sub>439</sub> | 76% / 75% <sub>1117</sub> | 95% / 94% <sub>445</sub> | 97% / 96% <sub>245</sub> |
| down 1-8 | 47% / 49% <sub>7605</sub> | 82% / 79% <sub>839</sub> | 50% / 51% <sub>1427</sub> | 65% / 66% <sub>601</sub> | 90% / 87% <sub>758</sub> |
| tied | 48% / 47% <sub>6654</sub> | 83% / 81% <sub>233</sub> | 46% / 46% <sub>465</sub> | 46% / 44% <sub>132</sub> | 66% / 64% <sub>163</sub> |
| up 1-8 | 45% / 47% <sub>5627</sub> | 80% / 78% <sub>777</sub> | 38% / 39% <sub>1286</sub> | 13% / 13% <sub>463</sub> | 2% / 3% <sub>119</sub> |
| up 9-16 | 43% / 43% <sub>1995</sub> | 77% / 75% <sub>360</sub> | 27% / 28% <sub>784</sub> | 5% / 6% <sub>226</sub> | – |
| up 17+ | 38% / 40% <sub>864</sub> | 70% / 70% <sub>106</sub> | 18% / 21% <sub>582</sub> | 6% / 6% <sub>196</sub> | – |

#### Pace: game-clock seconds from a snap to the same offense's next snap (same drive)

| Offense | Q1-Q3 (not Q2 last 2:00) | Q2 last 2:00 | Q4 15:00-5:01 | Q4 5:00-2:01 | Q4 last 2:00 |
|---|---:|---:|---:|---:|---:|
| down 17+ | 30s / 29s <sub>2643</sub> | 11s / 10s <sub>382</sub> | 25s / 25s <sub>2176</sub> | 20s / 18s <sub>847</sub> | 20s / 17s <sub>443</sub> |
| down 9-16 | 32s / 31s <sub>6152</sub> | 12s / 11s <sub>846</sub> | 27s / 27s <sub>2474</sub> | 16s / 15s <sub>1059</sub> | 12s / 11s <sub>562</sub> |
| down 1-8 | 33s / 31s <sub>15780</sub> | 12s / 11s <sub>1718</sub> | 32s / 31s <sub>3106</sub> | 21s / 21s <sub>1378</sub> | 12s / 11s <sub>1677</sub> |
| tied | 33s / 32s <sub>14159</sub> | 12s / 12s <sub>484</sub> | 33s / 32s <sub>978</sub> | 25s / 23s <sub>309</sub> | 12s / 12s <sub>285</sub> |
| up 1-8 | 33s / 32s <sub>11585</sub> | 12s / 11s <sub>1528</sub> | 34s / 33s <sub>2845</sub> | 22s / 21s <sub>1068</sub> | 12s / 15s <sub>284</sub> |
| up 9-16 | 33s / 32s <sub>4058</sub> | 12s / 11s <sub>724</sub> | 35s / 34s <sub>1719</sub> | 21s / 18s <sub>545</sub> | 22s / 21s <sub>72</sub> |
| up 17+ | 34s / 33s <sub>1719</sub> | 14s / 12s <sub>193</sub> | 37s / 36s <sub>1311</sub> | 33s / 29s <sub>414</sub> | 36s / 31s <sub>60</sub> |

#### Team pass attempts by final margin (real / sim)

| Final margin | Share of team-games | Mean pass att | SD pass att | 40+ attempts | Mean dropbacks |
|---|---:|---:|---:|---:|---:|
| lost by 17+ | 14.0% / 12.2% | 33.7 / 33.8 | 7.7 / 6.3 | 22% / 19% | 38.9 / 39.1 |
| lost by 9-16 | 8.8% / 12.2% | 36.1 / 35.8 | 8.2 / 6.5 | 31% / 28% | 41.3 / 41.0 |
| lost by 1-8 | 27.1% / 25.2% | 35.2 / 35.3 | 7.8 / 6.4 | 28% / 24% | 39.8 / 40.0 |
| tied | 0.1% / 0.6% | – | – | – | – |
| won by 1-8 | 27.1% / 25.2% | 31.9 / 32.1 | 7.4 / 6.2 | 15% / 12% | 35.8 / 36.2 |
| won by 9-16 | 8.8% / 12.2% | 30.0 / 30.3 | 6.2 / 5.3 | 6% / 5% | 33.5 / 34.0 |
| won by 17+ | 14.0% / 12.2% | 28.8 / 29.6 | 6.2 / 5.1 | 5% / 3% | 32.0 / 32.9 |
| all | 100.0% / 100.0% | 32.8 / 33.1 | 7.8 / 6.5 | 19% / 16% | 37.1 / 37.5 |

Correlation of team pass attempts with final margin: real -0.24, sim -0.27. Sim margins are narrower than real (identical teams), so the band shares differ by design; compare the per-band means.

### Not in the real-data table
- Onside recovery rate (sim): 7.3%
- Starting-QB exits per team-game (sim): 0.085

### Checks outside tolerance

- Spikes per team: real 0.133, sim 0.0619 (-53.4%, tolerance 35%)

## Flows not implemented yet

All [core] and [base rate] flows are in. These are not:

| Flow | Current handling |
|---|---|
| In-game injuries for non-QB starters | Only the starting QB can leave (normal and blowout rates fitted). Other slots play the whole game |
| Weather, wind, dome, surface | Not modeled. Every game uses the league-wide average for all of them |
| RPO as its own play | RPO is a pass type on dropbacks only. RPO hand-offs count as ordinary runs |
| Fake punts and fake FGs | They occur at the real rate, then play out as an ordinary 4th-down attempt. There are no fake-specific outcomes |
| Coach's challenges and replay reviews | Not modeled. A lost challenge doesn't cost a timeout |
| Penalties on kickoffs, punts and returns | Not modeled. Returns use real net yardage, so the yards are partly baked in |
| Offsetting penalties; more than one penalty on a play | One accepted or declined penalty per play at most |
| Fair catches as their own event | Folded into the punt and kickoff yardage tables |
| Laterals | Only on end-of-game desperation plays |
| Playoff OT | Periods continue until a score, but timeouts and coin toss detail are simplified. Not checked, because the targets are regular season only |

## Problems found outside Stage 1 (written down, not fixed)

1. **Spikes and late-half timeouts** (above): sim teams keep timeouts slightly longer than real teams at the end of halves. This is a team-tendency problem; revisit in Stage 2. A related small gap: up 1-8 in the Q4 last 2:00, real offenses snap again within 8 s 82% of the time vs 65% in the sim, because real trailing defenses use timeouts more aggressively there. The average pace gap is 3 s, inside tolerance.
2. **Backup QB carries**: they come out at 0.6% vs 2.3% real.
   - Real "QB2" carries include backups who played after an injury or in a blowout. In the sim, QB2 plays only after a modeled exit.
   - Starter + backup total matches (12.9% vs 13.4%).
   - This belongs to per-player usage in Stage 2/3.
3. **Lone-WR and lone-RB picks look random in traces** (for example, WR5 as the only WR in 13 personnel).
   - This is what the data shows: real 1-WR sets spread the snaps widely.
   - The "WR5" slot pools every WR ranked 5th or lower.
   - Carry and target shares by slot match real data within about 0.5 points everywhere except QB2 (item 2).
   - Real player identities in Stage 3 should replace the slot pooling.
4. **Data path:**
   - `data/def_coverage_2026.csv` (mentioned in old notes) does not exist.
   - The coverage table is at `data/raw/coverage_tendencies/2026_2026-12-03.csv`.
   - This only matters once coverage ratings start (later stage).
5. **Game spread:** real SDs of total and margin are larger partly because real teams differ in strength. Check again after Stage 2 adds team strength.
