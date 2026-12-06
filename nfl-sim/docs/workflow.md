# Fix-cycle workflow (play-by-play engine)

While iterating on a fix:

    python -m nflsim.pbp_engine.fit --as-of <date>                      # refits only what changed (disk cache)
    python -m nflsim.pbp_engine.validate --as-of <date> --quick --only core,endgame --match kneel,spike

- `--quick` = 3,000 sims, report to `data/cache/pbp_engine/quick_checks.md` (never overwrites the committed report).
- `--only` sections: core, situational, endgame, exits, usage. `--match` keeps core-table checks whose name contains a word.

Before every commit and for reports, run the full set (20,000 sims, all 458 checks) and the tests:

    python -m nflsim.pbp_engine.validate --as-of <date>     # writes diagnostics/pbp_stage1.md / .json
    python -m pytest -q tests/test_pbp_engine.py

Caching (`src/nflsim/pbp_engine/cache.py`): labeled play-by-play, FTN and participation data, the fitter's prepared
frame, every logistic model, quantile table and slot-weight fit, and the real-data side of the checks are stored in
`data/cache/pbp_engine/`. Keys include the raw files' size and modification time and the source code that makes
each value, so a change to the data or that code recomputes it. Results are identical to an uncached run
(checked: same config bytes, same full report). `PBP_NO_CACHE=1` turns it off; deleting the folder is always safe.

Timing: every fit and validate run logs its steps to `data/cache/pbp_engine/timing_log.csv`;
`python -m nflsim.pbp_engine.cache [n]` prints the last n runs with the idle time between them.

Stage 2 team ratings (`src/nflsim/pbp_engine/team_ratings.py`):

    python -m nflsim.pbp_engine.team_ratings --as-of <date>    # tune (cached) + write data/processed/pbp_team_ratings.parquet
    python -m pytest -q tests/test_pbp_team_ratings.py         # walk-forward tests

The fitter also writes the tuned settings to `[team_ratings]` in `config/pbp_engine.toml` (tuned on 2019-2024 only).

## Evaluation data caveats (read before writing any 2026 report)

- **2026 has no participation / snap data (found 2026-12-06).** In the Stage 3 usage outputs (`usage_*.parquet`,
  `props_check` actuals) every 2026 row has `played == "none"`, so "players who played" cannot be measured for 2026.
  - A filter `played != "none"` silently drops all of 2026.
  - For 2026, use all depth-chart slot rows that have an actual, and label the table that way. The corrected
    availability already removes reserve and inactive players.
  - Pooled ratios (catch rate) are robust to this. Per-slot biases include slots whose player did not play.
  - The blind / backtest reports (`blind_eval`) are not affected: they define "played" from player_stats rows plus
    snap_counts via pfr_id.
- **Known mislabel:** in `diagnostics/pbp_v23_untargeted_eval.md` (v2.3 step 1), the slot-bias table headed
  "holdout 2025-26" is 2025 only (n = 564). The team-passing and catch-rate tables there are correct.

