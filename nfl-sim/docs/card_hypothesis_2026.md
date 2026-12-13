# Pre-registered forward hypothesis: starter prop cards (registered 2026-12-09, before week 14)

Registered on Wednesday 2026-12-09, before the first week-14 kickoff (2026-12-11 01:15 UTC). The git commit date of
this file is the registration record. Anything here changed after week 14 starts is a new hypothesis, dated again.
Week 13's card results (`diagnostics/site_cards_w13_graded.md`) suggested this hypothesis, so they're not part of
the test.

## Hypothesis
**Non-anytime-TD player-prop cards on starters (QB1, RB1, WR1, WR2, TE1) in the site's "Biggest gaps" section win
more often than their break-even, i.e. have positive ROI at the card's price.**

## What counts
- **Cards:** the page's default "Biggest gaps" cards (both teams, every market, minimum gap 0, the books' most common
  line, alternates off; gap > 1 point; one per player and market; top 6), Modes independent and market_anchored.
  They're recomputed by `nflsim.site_cards_archive` (site branch `site-atd-lowrel`, 441f950) from the site job's
  results. The v2.2 Mode isn't included: it's read from stored forward runs, not the site job.
- **Which snapshot:** for each game, the last archive taken before kickoff.
- **In the test:** player-prop cards (group not "Game lines") whose player is the game's QB1 / RB1 / WR1 / WR2 / TE1
  by the site's own `pslot` (QB1 = expected passer, others by depth-chart rank). Anytime TD never gets a card. No other
  filter on market, side, gap or price.
- **Duplicates:** the same game, player, market, side and line in both Modes is one card, at the lower (worse) of the
  two prices.
- **Price:** the card's `price` = median American price of DraftKings / FanDuel / BetMGM at that line (what the page
  shows; no line shopping). Break-even = 1 / decimal price.
- **Result:** from the nflverse box score, as the forward graders do. A push counts 0 in ROI and is left out of the
  win rate. A player who doesn't play: void, card dropped (as books void it).
- **Weeks:** 14 through 18, regular season 2026. No week is excluded after the fact.

## Statistic and decision
- **Primary:** ROI per 1-unit card, mean over cards. SE clustered by game, since cards on the same game are
  correlated.
- **Secondary (reported, not decided on):** win rate vs mean break-even, with the same clustered SE; beat-the-close
  rate.
- **Decision at the end of week 18:** the hypothesis is supported if ROI > 0 by more than 1.64 clustered SEs
  (one-sided 5%). Otherwise not supported. Weekly numbers are a running table only; nothing is decided on them, and
  the rule isn't changed mid-way.
- **Scale (estimate, from week 13):** about 33 starter prop cards a week before the backup filter. Over 5 weeks that's
  roughly 150-200 cards, an SE on ROI of about 0.07-0.08. Only an edge of about +0.12 per unit or more would be
  detected. A null result isn't evidence of no edge.

## Weekly reporting
Each weekly card grading reports this hypothesis separately, as a running table: one row per week plus a cumulative
row, with columns cards, wins / losses / pushes, win rate (SE), mean break-even, ROI (clustered SE) and beat the
close. Other card groups (game lines, backups before the site filter, all cards) are reported apart and never pooled
into it. Per-card rows hold prices: they stay out of git.

## Known limits
- **Possible archive gap:** the archive starts when its cron is added (needs a GO). Until then, nothing is archived.
  If the first week-14 game kicks off before that, its cards are missing: reported as missing, not rebuilt.
- **Site filter timing:** until the site's starter-only filter is deployed, the live page also shows backup cards,
  which can push some starter cards out of the top 6. The archive uses the starter-only rule from day one. Any gap
  between the two is reported.
- **Model versions:** the site's model (v1 engine, independent / market_anchored) can change during the test only
  through data refreshes. Any code change to the site's model or cards is noted in the weekly table.

## Archive log (records only; the hypothesis above is unchanged)
- 2026-12-13 07:36 UTC: archive cron live (kevin, `12,27,42,57 * * * *`); site deployed at 441f950 (starter-only
  cards) the same minute. First snapshot 07:42 UTC: 168 cards, 14 games, 0 non-starter prop cards.
- **Missing: 2026_14_MIN_NE** (Thursday Dec 10, kicked off 2026-12-11 01:15 UTC), before the archive started. Not
  rebuilt; left out of the test and listed as missing in every weekly table. Every game from Sunday Dec 13 on is
  captured.

## Model change log (user 2026-12-13; the hypothesis above is unchanged)
Any change to the site's model or card code during the test period (weeks 14-18) is logged here with its date and
time (UTC), commit and which Modes it affects. Each archived card carries the model version it was made with, from
the site job's run time and this log. The weekly table then reports results by model version as well as overall.
The decision after week 18 is still made once, on the overall cumulative row, as registered.

| date (UTC) | change | commit | Modes |
|---|---|---|---|
| 2026-12-13 07:36 | starting version for the test: v1 drive model, starter-only cards | 441f950 | independent, market_anchored |
