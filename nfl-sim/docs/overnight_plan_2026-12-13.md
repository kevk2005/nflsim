# Overnight plan, 2026-12-13 (written 10:10 UTC, before any run; rules fixed here, not changed after)

Site drive model, branch `site-qb-rush`. Decision sets: 2024-25 decides, 2022-23 confirms (untouched by
anything so far). 2026 weeks 1-13 is report-only. Independent Mode, 1,000 sims, QB exits off (as in the R1/R2
test). QB type = previous 10 games' non-kneel rushes per game (pocket < 2.5, middle 2.5-4.5, mobile > 4.5).
"Gap" = mean(model − real) per QB-game in a group; its SE = SD / √n. Stop at 13:00 UTC, when the queue is done,
or after 3 failed variants in a row tonight.

## 1. R1b: per-QB scramble ratio, same-window league rate
- Exactly R1, except the league rate divides by the pooled scrambles / dropbacks of every QB-game in the table in
  this season and last, dated before the cutoff. This is the same window as the QB's own rate, unweighted. No
  fitted constant.
- **Adopt only if all of these hold on 2024-25 AND on 2022-23** (baseline = the same code with the option off,
  same seeds):
  - (a) pocket and mobile: |gap| in scrambles and in rushing yards ≤ ½ |baseline gap|;
  - (b) middle: |gap| in scrambles and rushing yards ≤ |baseline gap| + 1 SE;
  - (c) passing, every QB group: |gap| in pass attempts, completions and passing yards ≤ |baseline gap| + 1 SE;
  - (d) p10-p90 coverage of pass attempts and passing yards, every group: |cov − 0.80| ≤ |baseline − 0.80| + 1 SE,
    with SE = √(0.16 / n).

## 2. R2b (only if R1b is adopted): sneak-heavy designed-run prior for low-run QBs only
- On top of R1b. A QB whose designed carries in his last 10 games before the cutoff average < 1.5 a game (no
  history counts as < 1.5) gets the sneak-profile prior from R2. Every other QB keeps the QB position prior.
- Adopt only if (a)-(d) hold vs the **R1b** run, plus, on both sets:
  - (e) pocket designed-run yard gap: |gap| ≤ ½ |R1b gap|;
  - (f) mobile rushing-yard |gap| ≤ |R1b gap| + 1 SE.

## 3. Passing, on top of the chosen rushing version (baseline if none is adopted)
- **P1:** the per-game passing shock on (`pass_shock` = PASS_SHOCK_SD = 0.4, the existing option, estimated on
  2018-23).
- **P2:** a per-team fixed pass-share tilt.
  - For each team, take its drives in its last 16 games before the cutoff. Each drive's pass share is placed in
    its template cell's pass-share order (mid-rank) of the cutoff's PaceTable, giving a percentile; p̄ = their
    mean.
  - tilt = √2 · Φ⁻¹(p̄), the tilt that moves a uniform's mean percentile to p̄. It's applied to every drive of
    that team through the same mechanism as the shock, with no fitted constant and no shock.
- **Adopt only if, on 2024-25 AND 2022-23, vs the passing baseline:**
  - p10-p90 coverage of pass attempts and of passing yards (all QBs) both move toward 0.80 (|cov − 0.80|
    decreases);
  - no QB group's gap in pass attempts, completions or passing yards worsens by more than 1 SE (|gap| ≤ |base| +
    1 SE).
- If both pass, the one with coverage closer to 0.80 on 2024-25 wins.

## 4. Cards (plan, build as an option off by default, show week 14)
- **(i) Uncertainty ranking:** rank by gap ÷ u_m, where u_m is market m's error spread relative to the model's
  own claim on 2024-25 starters (QB1, RB1, WR1-2, TE1):
  - u_m = √(mean (y − p)²) / √(mean p(1 − p)), with p = model P(over) at the walk-forward median and fixed
    lines (`prop_wf_props_noexits.parquet`, 2024-25 rows only);
  - u = 1 means calibrated; above 1 means overconfident. No 2026 data.
- **(ii) Cap:** at most 2 QB1 prop cards per game (per Mode), the rest by gap.
- **Week-14 cards** under each: from the eligible rows saved today at 08:23 UTC (14 games). Report the QB share,
  the market mix and the gap per market.
- No adoption rule (it's a display choice for you); I report both against criterion 4 of "realistic edges".

## 5. Realism audit (best version so far)
- Every prop market the drive model prices for starters, 2024-25, independent Mode:
  - calibration slope of real on model P(over) at the walk-forward median and fixed lines (target 0.8-1.2), and
    the worst probability bin in SEs (target ≤ 2);
  - p10-p90 coverage (target 0.77-0.83);
  - bias by QB type for QB markets, by slot otherwise;
  - mean card gap per market.
- 2026 closing lines: model vs market Brier and the side-picking hit rate vs break-even (report only).
- Name the next biggest problem and write its plan (not built).

## Compute
- One harness run covers several (variant, season set) jobs on 4 workers, with a 3 GB free-memory floor.
- Estimated 35-45 min for item 1 (R1b on 2022-23 and 2024-26, plus the 2022-23 baseline and an all-player
  2024-26 baseline for the audit), and 35-45 min for item 3.
- Actual times are logged in the morning report.
