# Forward test, rest of 2026 (frozen engine)

Started 2026-12-04, after End-game package 2 and the prepare_season fix. Frozen version: git tag
`pbp-forward-v1`. `config/forward_freeze.json` holds the SHA-256 of every engine source file and
`config/pbp_engine.toml` (fit as of 2026-12-03). `forward.py` refuses to run if any of them change.

Before each remaining week (after Tuesday's lines and before the week's first game):

    python -m nflsim.refresh
    python -m nflsim.pbp_engine.forward --week NN

Later engine work (Stage 3) changes those files. Then run the forward test from a worktree at the tag:

    git worktree add ../nfl-sim-forward pbp-forward-v1    # once; point data/ at the main checkout's data

Output, committed each week: `forward_test/2026/weekNN_games.csv` and `weekNN_props.csv`.
- Games: anchor-on mean margin, total, win probability, SDs, plays per team, anchor shifts, and the market
  lines used (nflverse schedule spread_line / total_line at run time).
- Props: depth-chart QB1, RB1-2, WR1-3, TE1: mean, median, 10th/90th percentile of the main stats, P(anytime TD).
- Each row has the frozen tag, the commit and the run date. A rerun for the same week adds only games not
  already saved.

Grading (after the season): game Brier and margin/total error vs the market; plays per game vs actual;
props: calibration of the percentiles and medians vs actual box scores.
