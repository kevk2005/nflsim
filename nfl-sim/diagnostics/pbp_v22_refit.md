# v2.2 refit on 2023-25 with corrected 2025 availability (2026-12-06)

    NFLSIM_FIT_ROLES=data/processed/roles_status_ho.parquet python -m nflsim.pbp_engine.fit --as-of 2026-09-01 \
        --out config/holdout/pbp_engine_2026_v22.toml           # 79 s
    python -m nflsim.pbp_engine.fit --as-of 2026-09-01 --out diagnostics/stage3/v22fit/pbp_engine_2026_baseline.toml   # 47 s

Same method (pbp-v2.2-method, ed101b8), same fitter, same seasons (2023-25 games before 2026-09-01); only input
change: the depth-chart roles, with 2025 players whose weekly roster status != ACT or Out / Doubtful removed
(stage3/roster_status.py --build-holdout). The Stage 3 sections of config/pbp_stage3.toml read no 2025 roles
(usage / share / calibration fits are 2019-22 backtest or 2019-24 live; [qb_c_live] reads QB games;
[shared_game_factor] sd_live reads game totals), so the play-level engine config is the only fit to redo.

## 1. Availability fix alone (baseline -> refit)

Plays whose receiver / rusher slot changed:

| season | targets | changed | rushes | changed | main moves |
|---|---:|---:|---:|---:|---|
| 2023 | 17,549 | 21 | 14,635 | 1 | WR4 <-> WR5 (rank ties, see below) |
| 2024 | 17,088 | 48 | 14,712 | 13 | WR4 <-> WR5, RB2 <-> RB3 (rank ties) |
| 2025 | 16,687 | 492 | 14,627 | 295 | RB3->RB2 157, WR3->WR2 128, RB2->RB1 126, WR4->WR3 117, WR5->WR4 94, WR2->WR1 69, QB2->QB1 38, TE3->TE2 25 |

2025: players behind a reserve-list ghost move up one slot. 2023-24: no availability change (pre-2025 rows of the two
roles files are identical as sets); fit.slot_ranks breaks ties in depth-chart rank (26 tied groups in 2023, 46 in
2024) by row order, which the join reordered. Backlog (minor).

Fitted values (5,290 numbers differ, nearly all small):
- Air yards / YAC by slot group: n-weighted means unchanged to 0.02 yd (WR1 12.30, WR2 12.41->12.40, TE1 7.48->7.47;
  YAC WR2 7.19->7.17, WR3+ 6.98->7.00); cell counts shift 20-110 plays between slot groups. 548 air-yards and 165
  YAC quantile values move > 10% relative, all near-zero quantiles in thin cells.
- Target weights (Luce): all within 0.01 except goal-line WR5 0.964 -> 0.891.
- Carrier weights: RB1 1.000, RB2 0.840 unchanged; RB3 0.402 -> 0.399.
- On-field odds weights: moves 0.02-0.06 in blowout / goal-line WR cells (thin).
- Throw: shares identical; intercepts move (incomplete const -0.163 -> -0.090, interception const -1.712 -> -1.791),
  offset by slot terms.
- QB exit: backup starts excluded 117 -> 106 (ghost QB1s removed), team-games 1,515 -> 1,526, real backup attempt
  share 0.04156 -> 0.04132.
- Team terms: throw beta[2][1] -0.490 -> -0.329; YAC stretch SE 0.556 -> 1.161 and yac se[0] 0.471 -> 0.894 (the
  team YAC term's uncertainty doubles; its point values move < 10%).

## 2. Dec 4 roles rebuild (committed fit -> baseline)

What: `nflsim.refresh --season 2026` on 2026-12-04 08:20-08:22 UTC (forward-test setup), which re-ingests 2026 and
rebuilds every processed table, roles.parquet included (08:21:36 UTC), one minute after the committed fit
(d8dbb13). Effect on 2023-25: none. The baseline fit equals the committed one (only fit dates differ). Slot of every
target and rush before vs after the rebuild (cached prepared data from before the rebuild): 0 changed in 2019, 2020,
2021, 2022, 2023, 2024 (season caches) and 0 in 2023-25 (three-season cache), so no RB1 / RB2 / WR1-3 / TE1
assignment changed.

## 3. Holdout decision and RB1 rushing gap

The rebuild cannot affect either: no slot changed, and the option 3 / cr2 runs (2026-12-05) and the RB1 gap
diagnostics all ran after the rebuild on the same roles file. The refit (section 1) can, slightly, through the
2026 holdout's engine config; the 2026 backtest on the refit shows that effect.
