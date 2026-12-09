# Forward scoreboard, 2026 weeks 13-14 (report only; results only, no recommendation)

Forward = predictions frozen and pushed before the games, graded on the server's own odds pulls (kevin's collection). Not a backtest. Props rule v2.4 is locked; nothing here changes a model.

## Summary (written by hand on 2026-12-09 from the tables below; the module does not regenerate it)
- **No closing-line-value evidence yet.** No week-13 run was made before that week's early pull (Fri Dec 4 09:08
  UTC). All four week-14 Tuesday runs were (10:03-12:32 vs the 13:00 pull), but week 14's close pulls only happen
  Thu Dec 10 - Mon Dec 14. Re-run this after Monday's game.
- **Week 13 at the close, forward:**
  - v1 (Tuesday information) is worse than the market in every main market: receptions +0.077 (SE 0.044),
    receiving yards +0.084 (0.037), rushing yards +0.128 (0.072) log loss per prop.
  - v2 / v2.1 / v2.2 (Saturday mode, Sunday information) are close to the market and none is significant. v2.2:
    receiving yards -0.009 (0.018), receptions +0.014 (0.021), anytime TD +0.001 (0.011).
  - Side picks are within about 1.3 SE of the base rate everywhere except one market: anytime TD sides won less
    than base in every version (-4 to -10 points; v1 -10.2, SE 3.9).
- **Not comparable rows:** v2.x week 13 used Sunday information (final injury report, anchored to Sunday's game
  lines) and v1 used Friday's. The gap between them is mostly timing, not model quality.
- **What one or two weeks can show:** only large failures. At v2.2's observed receiving-yards difference (-0.009)
  it would take about 17 weeks for 2 SE (section 3), and the others longer. v1's worse-than-market results are
  already near 2 SE after one week. Expect the CLV table to need the rest of the season before it can say anything
  about an edge.
- The supplementary week-13 v1 CLV (57-58% toward the model on receptions / receiving yards, SE about 5) is not
  clean: that run came after the early pull.

## Runs and timing

- Week 13 pulls (UTC): close Sun 06 16:30-Mon 07 23:45; early Fri 04 09:08-Fri 04 09:08; final Sun 06 17:45-Tue 08 01:00
- Week 13 v1 tuesday: file committed Fri 04 10:58 UTC; AFTER the early pull; games left out (kicked off before): none; graded rows 1919
- Week 13 v2 saturday: file committed Sun 06 16:00 UTC; AFTER the early pull; games left out (kicked off before): none; graded rows 2002
- Week 13 v2.1 saturday: file committed Sun 06 15:56 UTC; AFTER the early pull; games left out (kicked off before): none; graded rows 2002
- Week 13 v2.2 saturday: file committed Sun 06 16:03 UTC; AFTER the early pull; games left out (kicked off before): none; graded rows 2002
- Week 14 pulls (UTC): early Tue 08 13:00-Tue 08 13:00
- Week 14 v1 tuesday: file committed Tue 08 10:03 UTC; before the early pull; games left out (kicked off before): none; graded rows 327
- Week 14 v2 tuesday: file committed Tue 08 11:37 UTC; before the early pull; games left out (kicked off before): none; graded rows 324
- Week 14 v2.1 tuesday: file committed Tue 08 12:02 UTC; before the early pull; games left out (kicked off before): none; graded rows 324
- Week 14 v2.2 tuesday: file committed Tue 08 12:32 UTC; before the early pull; games left out (kicked off before): none; graded rows 324

## 1. Closing-line value (Tuesday runs made before the early pull)

No run qualifies yet (see timing above).

### Supplementary, NOT clean: Tuesday-mode runs made after the early pull

Their prediction could use information from between the early pull and the run (and v1 anchors on the game lines it saw). Shown only so the method can be checked; not evidence either way.

#### early -> close

| version | market | props with a side | moved | toward model (SE) | same-line props | no-vig move toward model, pts (SE) |
|---|---|---:|---:|---|---:|---|
| v1 | anytime TD (market keeps vig) | 165 | 155 | 63.2% (3.9%) | 165 | +0.68 (0.20) |
| v1 | pass attempts | 23 | 22 | 59.1% (10.5%) | 13 | +0.46 (0.42) |
| v1 | completions | 23 | 23 | 34.8% (9.9%) | 17 | -0.77 (0.72) |
| v1 | interceptions | 23 | 23 | 73.9% (9.2%) | 23 | +0.75 (0.32) |
| v1 | passing TDs | 24 | 24 | 50.0% (10.2%) | 22 | +0.99 (0.63) |
| v1 | passing yards | 24 | 24 | 33.3% (9.6%) | 1 | +0.15 (nan) |
| v1 | receptions | 111 | 111 | 57.7% (4.7%) | 100 | +0.13 (0.33) |
| v1 | receiving yards | 112 | 99 | 57.6% (5.0%) | 39 | -0.02 (0.13) |
| v1 | rush attempts | 37 | 37 | 43.2% (8.1%) | 30 | -0.23 (0.49) |
| v1 | rushing yards | 57 | 52 | 51.9% (6.9%) | 25 | -0.01 (0.12) |

## 2. Log loss and side picks at the close pull

| version / mode | market | n | model - market log loss (SE) | blend - market (SE) | side won | base | skill (SE) |
|---|---|---:|---|---|---:|---:|---|
| v1 / tuesday | anytime TD (market keeps vig) | 162 | +0.0326 (0.0195) | +0.0086 (0.0095) | 46.9% | 57.1% | -10.2% (3.9%) |
| v1 / tuesday | pass attempts | 23 | +0.1079 (0.0852) | +0.0330 (0.0373) | 47.8% | 49.3% | -1.5% (10.4%) |
| v1 / tuesday | completions | 23 | +0.1660 (0.1056) | +0.0501 (0.0450) | 43.5% | 48.8% | -5.3% (10.3%) |
| v1 / tuesday | interceptions | 23 | +0.0129 (0.0204) | +0.0053 (0.0102) | 39.1% | 50.5% | -11.3% (10.2%) |
| v1 / tuesday | passing TDs | 24 | -0.0121 (0.0162) | -0.0068 (0.0082) | 54.2% | 46.5% | +7.6% (10.2%) |
| v1 / tuesday | passing yards | 24 | -0.0573 (0.0643) | -0.0407 (0.0295) | 66.7% | 55.6% | +11.1% (9.6%) |
| v1 / tuesday | receptions | 124 | +0.0767 (0.0438) | +0.0093 (0.0189) | 50.8% | 50.2% | +0.6% (4.5%) |
| v1 / tuesday | receiving yards | 124 | +0.0835 (0.0368) | +0.0206 (0.0161) | 52.4% | 48.9% | +3.5% (4.5%) |
| v1 / tuesday | rush attempts | 46 | +0.1132 (0.1162) | -0.0154 (0.0468) | 58.7% | 57.2% | +1.5% (7.3%) |
| v1 / tuesday | rushing yards | 66 | +0.1278 (0.0722) | +0.0213 (0.0313) | 50.0% | 52.3% | -2.3% (6.2%) |
| v2 / saturday | anytime TD (market keeps vig) | 173 | +0.0024 (0.0119) | -0.0019 (0.0059) | 58.4% | 64.3% | -5.9% (3.7%) |
| v2 / saturday | pass attempts | 24 | +0.0949 (0.0751) | +0.0304 (0.0338) | 45.8% | 47.9% | -2.1% (10.2%) |
| v2 / saturday | completions | 24 | +0.1363 (0.0906) | +0.0430 (0.0396) | 41.7% | 46.9% | -5.2% (10.1%) |
| v2 / saturday | interceptions | 24 | +0.0072 (0.0190) | +0.0025 (0.0093) | 54.2% | 51.4% | +2.8% (10.2%) |
| v2 / saturday | passing TDs | 25 | +0.0179 (0.0226) | +0.0074 (0.0111) | 44.0% | 45.6% | -1.6% (9.9%) |
| v2 / saturday | passing yards | 25 | -0.0237 (0.0527) | -0.0202 (0.0256) | 56.0% | 59.5% | -3.5% (9.9%) |
| v2 / saturday | receptions | 129 | +0.0236 (0.0236) | +0.0029 (0.0114) | 51.9% | 49.7% | +2.3% (4.4%) |
| v2 / saturday | receiving yards | 129 | -0.0025 (0.0201) | -0.0077 (0.0097) | 55.8% | 52.0% | +3.8% (4.4%) |
| v2 / saturday | rush attempts | 48 | +0.1076 (0.1171) | -0.0115 (0.0360) | 58.3% | 52.3% | +6.0% (7.1%) |
| v2 / saturday | rushing yards | 70 | +0.0515 (0.0502) | +0.0043 (0.0225) | 58.6% | 51.2% | +7.3% (5.9%) |
| v2.1 / saturday | anytime TD (market keeps vig) | 173 | -0.0008 (0.0109) | -0.0029 (0.0054) | 54.9% | 59.3% | -4.4% (3.8%) |
| v2.1 / saturday | pass attempts | 24 | +0.0850 (0.0676) | +0.0286 (0.0309) | 45.8% | 47.9% | -2.1% (10.2%) |
| v2.1 / saturday | completions | 24 | +0.1216 (0.0840) | +0.0392 (0.0374) | 45.8% | 47.2% | -1.4% (10.2%) |
| v2.1 / saturday | interceptions | 24 | +0.0051 (0.0179) | +0.0016 (0.0088) | 50.0% | 51.0% | -1.0% (10.2%) |
| v2.1 / saturday | passing TDs | 25 | +0.0048 (0.0187) | +0.0013 (0.0092) | 56.0% | 46.4% | +9.6% (9.9%) |
| v2.1 / saturday | passing yards | 25 | -0.0319 (0.0512) | -0.0239 (0.0249) | 64.0% | 57.3% | +6.7% (9.6%) |
| v2.1 / saturday | receptions | 129 | +0.0195 (0.0212) | +0.0025 (0.0103) | 51.2% | 49.6% | +1.5% (4.4%) |
| v2.1 / saturday | receiving yards | 129 | -0.0067 (0.0188) | -0.0090 (0.0092) | 56.6% | 52.3% | +4.3% (4.4%) |
| v2.1 / saturday | rush attempts | 48 | +0.0347 (0.0648) | -0.0062 (0.0268) | 58.3% | 52.9% | +5.5% (7.1%) |
| v2.1 / saturday | rushing yards | 70 | +0.0328 (0.0412) | +0.0018 (0.0192) | 57.1% | 51.3% | +5.8% (5.9%) |
| v2.2 / saturday | anytime TD (market keeps vig) | 173 | +0.0007 (0.0111) | -0.0023 (0.0055) | 54.9% | 60.4% | -5.5% (3.8%) |
| v2.2 / saturday | pass attempts | 24 | +0.0837 (0.0674) | +0.0281 (0.0306) | 50.0% | 48.3% | +1.7% (10.2%) |
| v2.2 / saturday | completions | 24 | +0.1133 (0.0846) | +0.0350 (0.0375) | 54.2% | 47.2% | +6.9% (10.2%) |
| v2.2 / saturday | interceptions | 24 | +0.0054 (0.0202) | +0.0015 (0.0099) | 41.7% | 51.0% | -9.4% (10.1%) |
| v2.2 / saturday | passing TDs | 25 | -0.0053 (0.0213) | -0.0040 (0.0105) | 60.0% | 47.2% | +12.8% (9.8%) |
| v2.2 / saturday | passing yards | 25 | -0.0369 (0.0494) | -0.0259 (0.0241) | 60.0% | 60.6% | -0.6% (9.8%) |
| v2.2 / saturday | receptions | 129 | +0.0137 (0.0212) | -0.0003 (0.0103) | 51.2% | 49.6% | +1.5% (4.4%) |
| v2.2 / saturday | receiving yards | 129 | -0.0089 (0.0183) | -0.0098 (0.0090) | 57.4% | 52.4% | +5.0% (4.4%) |
| v2.2 / saturday | rush attempts | 48 | +0.0360 (0.0650) | -0.0059 (0.0272) | 56.2% | 52.6% | +3.6% (7.2%) |
| v2.2 / saturday | rushing yards | 70 | +0.0339 (0.0412) | +0.0024 (0.0193) | 55.7% | 51.7% | +4.0% (5.9%) |

## 2. Log loss and side picks at the final pull

| version / mode | market | n | model - market log loss (SE) | blend - market (SE) | side won | base | skill (SE) |
|---|---|---:|---|---|---:|---:|---|
| v1 / tuesday | anytime TD (market keeps vig) | 162 | +0.0325 (0.0198) | +0.0083 (0.0096) | 47.5% | 57.4% | -9.9% (3.9%) |
| v1 / tuesday | pass attempts | 24 | +0.0904 (0.0835) | +0.0246 (0.0370) | 45.8% | 48.6% | -2.8% (10.2%) |
| v1 / tuesday | completions | 24 | +0.1183 (0.1039) | +0.0276 (0.0444) | 50.0% | 50.0% | +0.0% (10.2%) |
| v1 / tuesday | interceptions | 24 | +0.0111 (0.0207) | +0.0043 (0.0105) | 33.3% | 50.0% | -16.7% (9.6%) |
| v1 / tuesday | passing TDs | 24 | -0.0088 (0.0155) | -0.0051 (0.0078) | 58.3% | 47.2% | +11.1% (10.1%) |
| v1 / tuesday | passing yards | 24 | -0.0544 (0.0641) | -0.0391 (0.0295) | 66.7% | 55.6% | +11.1% (9.6%) |
| v1 / tuesday | receptions | 125 | +0.0803 (0.0431) | +0.0118 (0.0185) | 49.6% | 50.1% | -0.5% (4.5%) |
| v1 / tuesday | receiving yards | 126 | +0.0872 (0.0365) | +0.0224 (0.0160) | 50.8% | 49.4% | +1.4% (4.5%) |
| v1 / tuesday | rush attempts | 46 | +0.1145 (0.1166) | -0.0152 (0.0469) | 58.7% | 57.2% | +1.5% (7.3%) |
| v1 / tuesday | rushing yards | 67 | +0.1420 (0.0723) | +0.0272 (0.0313) | 49.3% | 52.3% | -3.1% (6.1%) |
| v2 / saturday | anytime TD (market keeps vig) | 173 | +0.0024 (0.0121) | -0.0019 (0.0060) | 57.2% | 63.2% | -5.9% (3.8%) |
| v2 / saturday | pass attempts | 25 | +0.0851 (0.0726) | +0.0261 (0.0328) | 48.0% | 47.4% | +0.6% (10.0%) |
| v2 / saturday | completions | 25 | +0.1017 (0.0890) | +0.0266 (0.0389) | 52.0% | 48.8% | +3.2% (10.0%) |
| v2 / saturday | interceptions | 25 | +0.0067 (0.0188) | +0.0023 (0.0093) | 52.0% | 50.4% | +1.6% (10.0%) |
| v2 / saturday | passing TDs | 25 | +0.0216 (0.0222) | +0.0093 (0.0109) | 44.0% | 45.6% | -1.6% (9.9%) |
| v2 / saturday | passing yards | 25 | -0.0210 (0.0520) | -0.0186 (0.0254) | 56.0% | 59.5% | -3.5% (9.9%) |
| v2 / saturday | receptions | 130 | +0.0311 (0.0235) | +0.0066 (0.0112) | 52.3% | 49.8% | +2.5% (4.4%) |
| v2 / saturday | receiving yards | 131 | +0.0097 (0.0207) | -0.0020 (0.0100) | 55.0% | 51.7% | +3.2% (4.3%) |
| v2 / saturday | rush attempts | 48 | +0.1077 (0.1170) | -0.0116 (0.0360) | 58.3% | 52.3% | +6.0% (7.1%) |
| v2 / saturday | rushing yards | 71 | +0.0651 (0.0514) | +0.0095 (0.0229) | 56.3% | 51.2% | +5.2% (5.9%) |
| v2.1 / saturday | anytime TD (market keeps vig) | 173 | -0.0007 (0.0111) | -0.0030 (0.0056) | 54.3% | 59.0% | -4.7% (3.8%) |
| v2.1 / saturday | pass attempts | 25 | +0.0764 (0.0654) | +0.0248 (0.0299) | 44.0% | 47.8% | -3.8% (9.9%) |
| v2.1 / saturday | completions | 25 | +0.0914 (0.0822) | +0.0249 (0.0366) | 56.0% | 49.0% | +7.0% (9.9%) |
| v2.1 / saturday | interceptions | 25 | +0.0047 (0.0177) | +0.0014 (0.0088) | 48.0% | 50.2% | -2.2% (10.0%) |
| v2.1 / saturday | passing TDs | 25 | +0.0085 (0.0179) | +0.0033 (0.0088) | 56.0% | 46.4% | +9.6% (9.9%) |
| v2.1 / saturday | passing yards | 25 | -0.0296 (0.0506) | -0.0225 (0.0248) | 56.0% | 59.5% | -3.5% (9.9%) |
| v2.1 / saturday | receptions | 130 | +0.0248 (0.0213) | +0.0051 (0.0103) | 52.3% | 49.8% | +2.6% (4.4%) |
| v2.1 / saturday | receiving yards | 131 | +0.0037 (0.0192) | -0.0041 (0.0093) | 54.2% | 52.2% | +2.0% (4.4%) |
| v2.1 / saturday | rush attempts | 48 | +0.0347 (0.0649) | -0.0064 (0.0269) | 58.3% | 52.9% | +5.5% (7.1%) |
| v2.1 / saturday | rushing yards | 71 | +0.0431 (0.0420) | +0.0061 (0.0195) | 56.3% | 51.5% | +4.9% (5.9%) |
| v2.2 / saturday | anytime TD (market keeps vig) | 173 | +0.0007 (0.0112) | -0.0024 (0.0056) | 54.3% | 59.0% | -4.7% (3.8%) |
| v2.2 / saturday | pass attempts | 25 | +0.0748 (0.0649) | +0.0243 (0.0296) | 44.0% | 47.8% | -3.8% (9.9%) |
| v2.2 / saturday | completions | 25 | +0.0863 (0.0825) | +0.0223 (0.0365) | 60.0% | 48.8% | +11.2% (9.8%) |
| v2.2 / saturday | interceptions | 25 | +0.0057 (0.0195) | +0.0017 (0.0096) | 44.0% | 50.4% | -6.4% (9.9%) |
| v2.2 / saturday | passing TDs | 25 | -0.0016 (0.0212) | -0.0021 (0.0104) | 64.0% | 48.0% | +16.0% (9.6%) |
| v2.2 / saturday | passing yards | 25 | -0.0329 (0.0491) | -0.0237 (0.0241) | 56.0% | 59.5% | -3.5% (9.9%) |
| v2.2 / saturday | receptions | 130 | +0.0189 (0.0211) | +0.0023 (0.0102) | 51.5% | 49.8% | +1.8% (4.4%) |
| v2.2 / saturday | receiving yards | 131 | +0.0013 (0.0188) | -0.0051 (0.0092) | 56.5% | 52.3% | +4.2% (4.3%) |
| v2.2 / saturday | rush attempts | 48 | +0.0356 (0.0651) | -0.0062 (0.0273) | 56.2% | 52.6% | +3.6% (7.2%) |
| v2.2 / saturday | rushing yards | 71 | +0.0447 (0.0420) | +0.0069 (0.0195) | 56.3% | 51.7% | +4.6% (5.9%) |

## 3. How many weeks would it take?

Rough: weeks for the observed close-pull log-loss difference to reach 2 SE, if the effect and the per-week row count stayed as observed (SE shrinks with the square root of the rows). An effect near zero needs effectively forever; a negative difference = model better than the market.

| version / mode | market | rows per week | observed model - market | weeks to 2 SE |
|---|---|---:|---:|---:|
| v1 / tuesday | anytime TD (market keeps vig) | 162 | +0.0326 | 1 |
| v1 / tuesday | receptions | 124 | +0.0767 | 1 |
| v1 / tuesday | receiving yards | 124 | +0.0835 | 1 |
| v1 / tuesday | rush attempts | 46 | +0.1132 | 4 |
| v1 / tuesday | rushing yards | 66 | +0.1278 | 1 |
| v2 / saturday | anytime TD (market keeps vig) | 173 | +0.0024 | 101 |
| v2 / saturday | receptions | 129 | +0.0236 | 4 |
| v2 / saturday | receiving yards | 129 | -0.0025 | 250 |
| v2 / saturday | rush attempts | 48 | +0.1076 | 5 |
| v2 / saturday | rushing yards | 70 | +0.0515 | 4 |
| v2.1 / saturday | anytime TD (market keeps vig) | 173 | -0.0008 | 804 |
| v2.1 / saturday | receptions | 129 | +0.0195 | 5 |
| v2.1 / saturday | receiving yards | 129 | -0.0067 | 32 |
| v2.1 / saturday | rush attempts | 48 | +0.0347 | 14 |
| v2.1 / saturday | rushing yards | 70 | +0.0328 | 6 |
| v2.2 / saturday | anytime TD (market keeps vig) | 173 | +0.0007 | 1,143 |
| v2.2 / saturday | receptions | 129 | +0.0137 | 9 |
| v2.2 / saturday | receiving yards | 129 | -0.0089 | 17 |
| v2.2 / saturday | rush attempts | 48 | +0.0360 | 13 |
| v2.2 / saturday | rushing yards | 70 | +0.0339 | 6 |

## 4. The site's week-13 "Biggest gaps" cards vs the close (rebuild; report only)

**How it was rebuilt.**
- Code: the code the site ran in week 13 (`d65c6a1`).
- Inputs: root's processed backup of Sun Dec 6 12:00 UTC (`processed-20261206.tar.gz`). It holds the stale odds
  snapshot of Dec 1 06:13 UTC, and the model inputs on disk that Sunday (the Dec 6 11:00 refresh was OOM-killed).
- Settings: the site's defaults. Mode market_anchored (from `prop_wf_best.json`), also run in independent; 10,000
  sims, seed 0, QB exits off, alternates off.
- Cards: the page's own rule, edge > 1 point, one per player and market, top 6 per game. That gives 66 cards in
  market_anchored and 78 in independent.
- Graded against kevin's close pull: props at each game's own close; game lines at the last close snapshot before
  kickoff. Results from the box scores. KC @ LA (Thursday) has no close in kevin's collection, so its 12 cards are
  graded on result only.

| mode | kind | cards | with a close | beat the close (SE) | won (SE) | units at the card price, per bet (SE) |
|---|---|---:|---:|---|---|---|
| market_anchored (site default) | all | 66 | 58 | 63.8% (6.3%) | 53.2% (6.3%) | +0.17 (0.16) |
| market_anchored | anytime TD | 21 | 19 | 47.4% (11.5%) | 23.5% (10.3%) | -0.37 (0.30) |
| market_anchored | other props | 35 | 29 | 72.4% (8.3%) | 65.7% (8.0%) | +0.27 (0.16) |
| market_anchored | game lines | 10 | 10 | 70.0% (14.5%) | 60.0% (15.5%) | +0.76 (0.57) |
| independent | all | 78 | 71 | 66.2% (5.6%) | 51.9% (5.7%) | +0.06 (0.12) |
| independent | anytime TD | 16 | 14 | 42.9% (13.2%) | 13.3% (8.8%) | -0.61 (0.27) |
| independent | other props | 29 | 24 | 66.7% (9.6%) | 65.5% (8.8%) | +0.25 (0.17) |
| independent | game lines | 33 | 33 | 75.8% (7.5%) | 57.6% (8.6%) | +0.19 (0.19) |

**What this does and doesn't show.**
- **Beating these stale lines is expected, not skill.** The cards' "book" numbers were up to 5 days old (Dec 1).
  The model's inputs that Sunday already held later news (injury reports through Friday), which the Dec 1 lines
  didn't. A card picking the side the news favoured would "beat the close" without any modelling skill. Nobody could
  bet those Dec 1 prices on Sunday either: the books had moved.
- **Anytime TD cards were the worst group in both Modes:** below the close and lost money (13-24% won). This matches
  the low-reliability label added in `b4c4295`, and the decision to keep anytime TD out of the cards.
- **Units are at the stale card prices and are not significant** (within about 1 SE of zero). One week, about
  60-80 cards.
- **The rebuild is approximate.** The cards visitors saw on Thu-Sat came from earlier inputs than Sunday's backup,
  and the old site re-simulated per visitor with their own settings. These are the default-view cards as of Sunday
  noon.

## 5. Found while grading: v1's live grader mixes in-game odds into "close" game lines
- Every close or final pull of game lines fetches all games. For games already under way, The Odds API returns live
  in-game prices: 468 week-13 close rows and 536 final rows were pulled after their game's kickoff (props: 0).
- `forward_grade.grade_games` takes the median spread / total over all of a game's close rows, and the no-vig win
  probability only from books with exactly 2 rows. So v1's committed week-13 game grading mixes in-game lines into
  the close numbers for the early games. The v2.x graders call the same function. This covers the close-market win
  Brier, margin / total MAE and the "moved toward the sim" counts.
- Prop grading is unaffected (props are pulled per game, before kickoff). This report's props tables are unaffected.
  Section 4 uses the last close snapshot before each kickoff.
- The fix (keep `pulled_at < commence_time`, latest snapshot per game) is a change to a live job file. Not made:
  waiting on Kevin.
