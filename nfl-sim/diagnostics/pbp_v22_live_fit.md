# v2.2 live game config (2026-12-06): config/pbp_engine_v22.toml

    NFLSIM_FIT_ROLES=data/processed/roles_status_ho.parquet python -m nflsim.pbp_engine.fit --as-of 2026-12-03 \
        --out config/pbp_engine_v22.toml                                    # 65 s

Same fitter, method and data window as v2.1's live config/pbp_engine.toml (games before 2026-12-03: 2023-25 plays,
141,125 plays / 816 games; 2026 games only where the fitter uses the cutoff date: kickoff / onside / free-kick
tables, team-rating data date). Only input change: corrected availability for 2025-26 (stage3/roster_status.py).
User decision 2026-12-06: use v2.1's window so v2.1 and v2.2 are comparable; the method is unchanged.

Checks (diff of every number):
- v2.1's committed live config vs the same fit with the old roles (diagnostics/stage3/v22fit/
  pbp_engine_live_baseline.toml): no number differs (only fit dates). Nothing else changed.
- baseline -> this config: the availability fix alone, the same 5,290 values as the 2023-25 refit
  (diagnostics/pbp_v22_refit.md, section 1).
- 2023-25 refit (config/holdout/pbp_engine_2026_v22.toml, used in the 2026 backtest) -> this config: 263 values, only
  kickoff (2025 rules: 2025 -> 2025-26 kicks, n 2,735 -> 4,561; touchback rate 0.211 -> 0.192, kicking team
  recovers 0.0066 -> 0.0079, return TD 0.0022 -> 0.0020), onside (n 145 -> 178, recovery 0.076 -> 0.073), free kick
  (n 138 -> 145) and the data dates. Team ratings: tuned settings identical (K, half-life, carry, weights); only
  data_before 2026-09-01 -> 2026-12-03 (the ratings themselves are walk-forward from the games at run time).
