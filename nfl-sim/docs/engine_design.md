# Play-by-Play Engine: Design Doc

## What I want (plain language)
I want a simulator that plays out every NFL game one play at a time, the way the real game happens. On
each play it knows the situation (score, clock, down, distance, field position) and who is on the field,
and it decides what happens from those players' ratings and how they match up against the defense.

Today's engine decides how each drive ends first, then copies a real historical drive and swaps in names.
Because of that, player ratings can't change who scores ("ratings off" gave the same 84.2% win
probability). The new engine fixes this: a backup QB should actually stall more drives, an elite WR
against a man-heavy defense should actually produce more, and a blitz-heavy defense should actually
hurt a QB who struggles against the blitz.

What it must produce for every game, from 10,000+ simulations:
- Win probability, margin and total distributions
- Every player prop (passing, rushing, receiving, TDs, kicking) as a full distribution, not just a mean
- Same-game parlay probabilities, with correlations that come from simulating the plays together
  (if the QB throws for 300, his receivers' numbers go up in the same sims)
- The ranked per-game report: outcomes from most to least likely, compared with the book

---

## What stays and what changes
**Keep (do not rewrite):** nflverse data pipeline and daily refresh, odds feed, parlay builder UI, server
and deployment, rating calculations (shrinkage, decay, change detection, age, splits), backtest harness,
model-vs-market sanity flag.

**Build new:** the simulation engine, as a separate module next to the old one.

**Old engine:** stays live and untouched. It's the baseline the new engine must beat. The site switches
only after the new engine wins the backtest.

---

## Game state (tracked every play)
Quarter, game clock, play clock usage, score, possession, down, distance, yard line, timeouts left (both
teams), two-minute / end-of-half situations, which players are on the field (from depth chart, injuries
and usage ratings), and fatigue/rotation if data supports it (optional, later).

## Every play flow the engine must handle
Each step is a probability drawn from the situation plus the ratings of the players and units involved.
Flows marked **[core]** are built in Stage 1. Flows marked **[base rate]** start as league-average rates by
situation (fit from nflverse) and only get ratings later if the backtest shows it helps. Rare flows still
matter: pick-sixes, safeties, return TDs and overtime move totals, spreads and props, and the book prices them.

### A. Before the snap
1. **[core] Play call:** run, pass, punt, field goal, go for it on 4th, kneel, spike. From the offense's
   pass rate over expected, 4th-down aggressiveness, and the situation (score, time, down/distance, field
   position, timeouts).
2. **[core] Personnel:** who's on the field. Skill players from usage ratings and personnel tendencies.
3. **[core] Defensive call (pass plays):** blitz or not, man or zone, single-high or two-high, from each
   defense's situational tendencies (live 2026 rates from data/def_coverage_2026.csv, nflverse history
   otherwise).
4. **[base rate] Pre-snap penalties:** false start, delay of game, encroachment/neutral zone. Replay the
   down with yardage applied.
5. **[core] Timeouts:** offense/defense timeout use (end of half, saving clock, icing the kicker).

### B. Pass plays
6. **[core] Pass type:** standard dropback, screen (air yards at or behind the line), play action, and
   designed RPO-style quick throws if data supports it. Pass type changes completion, air yards and YAC.
7. **[core] Pressure:** OL pass protection vs pass rush (+ blitz call).
8. **[core] Dropback outcome:** sack, scramble, throwaway, or throw. QB sack avoidance and scramble rating,
   more likely under pressure.
   - **[base rate] Strip sack:** fumble on a sack. Recovery by offense or defense, possible defensive TD.
   - **[core] Safety:** sack or tackle in the offense's own end zone.
9. **[core] Target:** receivers' target shares, adjusted for who's on the field, pass type and coverage call.
10. **[core] Air yards:** QB aggressiveness + receiver depth role + situation (3rd and long, end of half).
11. **[core] Throw result:** complete, incomplete (including drops and batted/deflected passes),
    interception. QB accuracy + receiver separation/catch skill + coverage unit (+ pressure, blitz,
    coverage splits).
12. **[core] Yards after catch:** receiver YAC skill vs coverage unit, from a long-tailed distribution.
13. **[base rate] Interception return:** return yards, pick-six, touchback when caught in the end zone.
14. **[base rate] Pass penalties:** defensive pass interference (spot foul, can be huge), defensive holding,
    roughing the passer, offensive pass interference, intentional grounding.
15. **[base rate] End-of-half plays:** Hail Mary, laterals/hook-and-ladder on the last play.

### C. Run plays
16. **[core] Run type:** RB carry, designed QB run, QB sneak (short yardage), WR/jet sweep, kneel-down.
17. **[core] Ball carrier:** from carry shares, goal-line role near the end zone, and QB sneak tendency on
    3rd/4th and short.
18. **[core] Run yards:** RB efficiency + explosiveness + OL run blocking vs run defense, from a long-tailed
    distribution that includes tackles for loss and safeties.
19. **[base rate] Run penalties:** offensive holding (with accept/decline logic), illegal block, etc.

### D. Turnovers and scoring (any play)
20. **[core] Fumbles:** ball security vs takeaways on any play with a ball carrier. Then
    **[base rate] recovery** (offense or defense, roughly near 50/50 by situation) and return yards,
    including defensive TDs.
21. **[core] Touchdowns, field goals, safeties,** and the free kick after a safety.
22. **[core] Point after:** extra point (kicker rating) or two-point try (team tendency + score situation).
    **[base rate]** Defensive two-point return.

### E. Special teams
23. **[core] Kickoffs** under the current kickoff rules (verify the current NFL kickoff format: touchback
    rules and return rates changed recently): touchback, return yards, **[base rate]** return TD,
    out of bounds, **[base rate]** onside kick (only in the right score/time situations, with recovery rate).
24. **[core] Punts:** distance, fair catch, touchback, downed, out of bounds, return yards.
    **[base rate]** muffed punt, blocked punt, return TD, fake punt.
25. **[core] Field goals:** make probability by distance (kicker rating), miss (ball to the spot of the
    kick). **[base rate]** blocked FG (with possible return), fake FG.

### F. Clock and game management
26. **[core] Clock:** time used per play by type, result and situation (clock runs or stops on incompletions,
    out of bounds, first downs late in halves). Hurry-up/no-huddle, running out the clock, spikes, kneels,
    the two-minute warning, end of each quarter and half.
27. **[core] Coaching decisions:** 4th-down go/kick/punt, two-point attempts, timeout use, end-of-half
    aggressiveness, from team tendencies and the situation.
28. **[core] Overtime:** current NFL overtime rules (verify the current regular-season and playoff format)
    and regular-season ties.

### G. Things that change who plays (any time)
29. **[base rate] In-game injuries/exits:** probability a starter (especially the QB) leaves the game, then
    the backup takes over for the rest of the sim. This matters for props: some of a player's "under"
    outcomes come from him leaving early.
30. **[optional, later] Weather/environment:** wind, cold, rain and dome effects on passing and kicking, if
    reliable weather data is available before kickoff.

### Not modeled (on purpose)
Replay challenges, individual penalty decisions by specific officials, ejections and audibles. Their effects
are already inside the base rates.

### Level of detail: one step per snap
The engine works one snap at a time. Each play's result (yards, completion, tackle, turnover, time used) is
drawn as an outcome. It does NOT simulate player movement, routes or positions during the play. The clock
is tracked between snaps: time used per play, clock stopping/running, timeouts, quarter and half ends.

## How ratings combine
- **Yes/no outcomes** (pressure, sack, completion, INT, fumble, FG make): start from the league-average
  probability for the exact situation, convert to log-odds, add each relevant rating once, convert back.
- **Yardage outcomes** (air yards, YAC, run yards, punt distance): draw from situation-specific
  distributions fitted from nflverse (real shapes, with long tails for explosive plays). Ratings shift and
  stretch the distribution. They don't just move the average.
- **Every effect enters exactly once.** Ratings that overlap (QB accuracy vs receiver catch skill vs
  coverage) are estimated jointly so credit isn't counted twice.
- **Test:** league-average players against a league-average defense must reproduce league-average results
  in every situation.

## Market anchor (optional layer, on/off switch)
The market is very good at team-level questions. An optional calibration step nudges each team's overall
efficiency so the simulated mean margin and total land near the market spread and total, while players
and matchups still decide how the game happens. Backtest with it on and off. Keep whichever predicts props
better.

## Performance
- Must run on a 2 vCPU / 4 GB server. Target: 10,000 sims of one game in a reasonable time (report it;
  aim for under ~30 seconds).
- Ratings are precomputed lookups. Nothing is calculated per sim.
- Simulate many games in parallel as arrays (NumPy/Numba), not one play at a time in pure Python loops.
- Precompute and cache full-slate results in the daily job, so the website serves cached results.

## Outputs and storage
Every simulated game produces a full play log internally, but don't store all of them. 10,000 sims × ~150
plays is ~1.5M plays per game, which is too much for a 4 GB server across a full slate.
- **Store for every sim:** final score, margin, total, and every player's full stat line (plus team stats
  needed for game-level props). This is what props, parlays and the ranked report are built from.
- **Store full play logs for a small sample only** (configurable, default 20 per game), plus the ability to
  regenerate any sim's full log on demand from its random seed.
- Each sim gets a recorded seed so any game can be replayed exactly.
- Later feature (not now): a "watch a simulated game" page that replays one sampled log play by play.

## Debugging tool (required from day one)
A **game trace** command: simulate one drive or one game and print every play: situation, calls and their
probabilities, players involved and the rating values loaded, each outcome probability, the random draw
and the result. Every stage below must include a trace in its report.

---

## Build stages (each must pass its checks before the next starts; stop and report after each)

**Stage 1: Realistic average football.** All players and teams league-average. No ratings.
- Compute targets from the last 3 nflverse seasons, then check the engine matches them: points per team,
  plays per game, pass rate by down/distance, sack rate, INT and fumble rates, completion % and yards per
  attempt, yards per carry, explosive-play rates, drives per game, TD/FG/punt/turnover share of drives,
  4th-down go rate, game length and clock behavior.
- Also check the rare flows against their real rates: strip sacks, pick-sixes, safeties, return TDs,
  blocked kicks, onside kicks and recoveries, two-point tries and success rate, DPI yards, overtime rate.
- Report every flow from the flow list that hasn't been implemented yet.
- Report each target vs simulated value. Fix anything clearly off.

**Stage 2: Team strength.** Add team-level offense/defense strength (no individual players yet).
- Check vs the market on recent slates: win probability, margin and total vs no-vig moneyline, spread and
  total. Must track the market at least as well as the old engine (e.g. old engine: DEN 84.2% vs market
  89.3%).
- Backtest game outcomes vs the old engine.

**Stage 3: Player ratings, one at a time.** QB accuracy first, then target share, carry share, sack
avoidance, scrambles, RB efficiency, catch skill, YAC, and so on.
- For each: sensitivity test (e.g. swap the starter for a backup QB and show drives stall more, scoring
  drops and win probability falls) + backtest on the props it affects. Keep only ratings that improve
  holdout accuracy.
- Fix shrinkage first: low-sample players (e.g. Kyle McCord at −8.5 completion over expected) must land
  near their prior, not at extreme values.

**Stage 4: Units and matchups.** OL vs pass rush, run blocking vs run defense, coverage units, then
scheme splits (blitz, man/zone, shell), each behind the year-to-year persistence check.

**Stage 5: Correlation and parlays.** Verify same-game correlations from the sims (QB yards ↔ WR yards,
RB yards ↔ game script, totals ↔ TDs) against historical correlations. Price sample parlays vs the book.
- **Spread of production across teammates**, not just the stars. Compare sim vs real games: how often the
  WR2 or TE outgains the WR1, how often a non-WR1 leads the team in receiving yards, how often a backup RB
  has a 50+ yard run or a TD, and how often the team's 3rd/4th receiving option scores. The sim must
  produce "someone other than the star had a big game" as often as real games do.
- **Teammate trade-offs:** correlation between teammates' targets and yards (e.g. WR1 vs WR2, RB1 vs RB2)
  should match real games (usually negative, since there's one ball).
- **Known gap to report:** individual cornerback shadow matchups aren't modeled (coverage is a team unit).
  Note any props where this likely matters.

**Stage 6: Switch over.** Full backtest on holdout seasons: new engine vs old engine on game outcomes and
every prop type. Switch the site only if the new engine wins. Keep the old engine available for comparison.

---

## Rules for the agent
- Build in a new module. Don't modify the old engine.
- One stage at a time. Stop after each stage with a report (checks, trace, backtest numbers) and wait for
  my OK.
- Stay focused on the current stage, sorting anything you find into one of three cases:
  1. **A bug that blocks the current stage** (its checks can't pass without the fix): fix it now and say
     so in the report.
  2. **A serious bug elsewhere that makes results wrong** (e.g. ratings not loading, shrinkage not
     applied, data leaking from the future): stop and tell me right away. I'll decide whether to fix it now.
  3. **New features, ideas, and minor issues elsewhere:** add them to `docs/backlog.md` with a one-line
     note, and keep going.
- Make one change at a time, so when a result changes we know what caused it.
- Every fitted number lives in one config file with its value and fit date.
- Walk-forward only in backtests: no future data used to predict a past game. A test must enforce this.
- Explain results in plain language: what got better, what got worse, and why.
