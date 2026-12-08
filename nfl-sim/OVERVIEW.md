# nfl-sim: what it does, what goes in, what comes out

A Monte Carlo simulator for NFL games built only from information available before kickoff. It simulates a game thousands of times, drive by drive, then turns each simulated game into a team and player box score. From those simulated games it prices bets: game lines, player props, and same-game parlays where the legs are correlated. Every model change is judged by a walk-forward backtest. That means predicting each week using only data from before that week, against a keep rule written down before the change is tested.

This file is the map. `README.md` has the detailed results and run notes; `../SPEC.md` has the plan, milestones and keep rules.

---

## 1. The big picture

```
 INPUTS                          PROCESSING                                   OUTPUTS
 ──────                          ──────────                                   ───────
 nflverse data  ──► ingest ──► features (ratings, QB, injuries, travel) ──┐
 (free, nightly)               players (usage, roles, rosters, templates) │
                                                                          ▼
                               team_model (Elo + drive-outcome model) ──► simulator ──► player layer
                                                                          │   (N games)     (box scores)
 The Odds API ──► odds_feed ──► saved lines/props ──┐                     │
 (paid credits)                                     ├──► anchor (optional: match market spread/total)
                                                    ▼                     ▼
                               markets / parlay ◄── simulated games ──► game report, backtests
                                       │
 Open-Meteo ──► weather (display only) │
 You (app/CLI) ─ legs, prices, settings┘──► Streamlit app, CLI results, saved parlay log
```

Two rules hold everywhere:
- **As-of only.** A prediction for a game uses data dated strictly before that game. That includes ratings, injuries, rosters and odds snapshots taken before kickoff.
- **Market lines are never model inputs.** They're used only as a benchmark, or as an explicit anchor in `market_anchored` mode.

---

## 2. Inputs

### 2.1 nflverse (free; downloaded by `python -m nflsim.ingest`, refreshed by `python -m nflsim.refresh`)
Stored as `data/raw/<dataset>/<season>.parquet`, 2016 to the current season. `data/raw/manifest.json` records download times and errors. Re-running downloads only missing seasons plus the current season. Team codes are normalized (OAK→LV, SD→LAC, STL/LAR→LA, JAC→JAX), and players are keyed by `gsis_id`.

| Dataset | Used for |
|---|---|
| `schedules` | Games, dates, venues, home/neutral, final scores (the labels), closing spread/total/moneyline (benchmark only) |
| `pbp` (play-by-play) | Drives, EPA and success rates, team and QB ratings, play templates, PAT/2-pt rates, pace, field position |
| `player_stats` | Weekly player stats: usage history, pass-rush production, grading bets against actual results |
| `rosters` | Positions, IDs |
| `snap_counts` | Who actually played, OL starters, P(active) history |
| `depth_charts` | Pregame starting QB and role (rank) per position |
| `injuries` | Weekly injury report: game status (Questionable/Doubtful/Out) and last practice participation |

### 2.2 The Odds API (paid credits; `python -m nflsim.odds_feed ...`)
- **What's pulled:** live game lines (moneyline, spread, total) and 9 player-prop markets for **upcoming** games only. The markets are pass yds, pass TDs, completions, pass attempts, rush yds, rush attempts, receptions, rec yds and anytime TD. Alternate prop lines are optional and cost extra credits.
- **Budget:** a hard credit budget with monthly caps by category, plus a ledger. `--dry-run` shows the cost first. One approved 2026 backfill is the only historical pull.
- **Storage:** every pull is saved permanently with its UTC pull time: raw JSON in `data/raw/odds/`, plus normalized `odds_snapshots.parquet` and `prop_snapshots.parquet`. The saved history is what real-line ROI is measured on.
- **Player matching:** names are matched to rosters, with a reviewed alias list and no fuzzy matching. Unmatched names go to `odds_unmatched_players.csv`.
- **Key:** the API key lives in `nfl-sim/.env` (`ODDS_API_KEY`). It's never printed, logged or saved.

### 2.3 Open-Meteo (free; `python -m nflsim.weather`)
- Kickoff forecasts (temperature, wind, chance of rain) for upcoming games. Raw pulls go to `data/raw/weather/`, the latest forecast to `weather_forecasts.parquet`, and indoor venues are flagged.
- **Display only.** There are no historical forecasts, so weather can't be backtested and is never a model input.

### 2.4 What you supply
- **App:**
  - game picker;
  - simulation settings: mode, QB early exits on/off, number of simulations, seed, push settlement rule, bootstrap refits;
  - parlay legs (clicked prices);
  - optionally the book's same-game-parlay price;
  - refresh and reload buttons.
- **CLI:** game ID, legs (`market:player:side:line`), leg odds, parlay odds, settlement rule, mode, simulation count, spread/total overrides.
- **Config:** `config/tail_thresholds.toml` sets the game-report threshold grid (every 5 yards for rush/rec, every 25 for passing, and so on). `.streamlit/config.toml` sets the app theme.

---

## 3. What happens inside (by module, `src/nflsim/`)

| Module | Does |
|---|---|
| `ingest.py` | Downloads and caches nflverse datasets (2.1). |
| `features.py` | Builds the drive table, PAT table, team-game and QB-game tables. Computes **as-of team ratings**: offense/defense EPA per play and success rate, opponent-adjusted, recency-weighted (8-game half-life, ×0.5 per season boundary) and shrunk toward league average (400-play prior). Also builds QB features (pregame starting QB, his shrunk EPA per dropback, QB-change flags), rest days, home/neutral, travel, injury features and P(plays). Writes `game_features.parquet`. With `--tag`, writes rating variants for tests. |
| `availability.py` | P(a listed player plays \| status, last practice, QB or not), estimated only on earlier seasons. Team injury features: expected missing skill-player usage (`inj_skill`), OL starters (`inj_ol`), opponent's top-2 pass rushers (`inj_rush`). |
| `travel.py` | Great-circle miles from each team's home stadium to the venue, and the time-zone shift. |
| `team_model.py` | Elo with home-field advantage. A multinomial logistic **drive-outcome model** (TD / FG / missed FG / punt / turnover / downs / end of half / safety / defensive TD), conditioned on the matchup, field position, clock and score state. Also empirical pace, field-position and PAT/2-pt tables. `M5Options` switches the Milestone 5 inputs; `KEPT_M5` holds the defaults. |
| `simulator.py` | Vectorized drive-level game simulator: kickoffs, possessions, clock by half, quarter scoring, overtime rules by season, ties, starting-QB early exits. Simulates N games at once with an optional drive log. |
| `players.py` | **Player layer.** Turns simulated drives into player box scores: who is active (P(active), with injury caps), target and carry shares (with dispersion), yards from play templates, TDs, QB stats. Correlations between players emerge from the shared simulated drives rather than being entered by hand. |
| `anchor.py` | `market_anchored` mode: shifts each offense's scoring log-odds so the simulated mean margin and total match the market's spread and total. It's also used to hold each game's total at the no-injury model's value (`inj_margin`). |
| `pipeline.py` | Loads everything once (`load_context`); `simulate_game()` runs team + player layers for one game in either mode, and lists every assumption used. |
| `markets.py` | Bet leg definitions. Grades each leg in each simulation as win / loss / push / void. |
| `parlay.py` | Joint evaluation of legs on the same simulated games. Outputs the joint probability K/N with a Wilson CI, the independence benchmark, the leg correlation matrix, settlement rules, fair odds, EV against an offered price, and bootstrap model uncertainty. |
| `odds.py` | American ↔ decimal ↔ probability, two-way de-vig, fair odds, EV/ROI. |
| `odds_feed.py` | The Odds API client (2.2): pulls, budget, ledger, snapshots, consensus, player mapping. |
| `weather.py` | Open-Meteo forecasts (2.3). |
| `tails.py` / `gamereport.py` | Game report: every player-stat distribution, hit % at every threshold, the data behind each number, and its backtest. |
| `backtest.py` | Weekly walk-forward: refit on data before each week, simulate every game, score against results and benchmarks. Also the player, prop and SGP backtests. |
| `app_support.py` | App logic: market board per book, sportsbook categories, main/alt lines, leg conflicts, injury-report freshness, grading, parlay log. |
| `site_odds.py` | The site's odds: the configured books only (`config/site.toml`, default DraftKings, FanDuel, BetMGM); median no-vig Book % at the most common line; each book's own line; 'not offered'. No line shopping. |
| `site_precompute.py` / `site_results.py` | Server job (run by kevin) that simulates the slate in both Modes at fixed sims and seed and prices the configured books; the saved results the site reads. |
| `refresh.py` | One-command refresh: re-download the current season, then features → players → features. |

### Model switches (defaults after Milestone 5)
| Switch | Default | Meaning |
|---|---|---|
| `qb_split` | on | Offense rated as QB + designed-run + non-QB passing parts |
| `player_avail` | on | Questionable/Doubtful players' P(active) capped at their estimated P(plays) |
| `key_injuries` + `inj_margin` | on | Missing key players move the predicted margin; the expected total is held at the no-injury model's |
| `qb_avail`, `travel`, `--qb-prior draft`, `--sos-current`, `--fumble-luck` | off | Tested and failed the keep rule; code kept |
| `--mode` | `independent` | Or `market_anchored` |
| `--qb-exits` | on | Simulated starting-QB early exits |
| `--pass-shock` | off | Per-game passing shock (Milestone 2.7, failed) |

---

## 4. Outputs

### 4.1 Streamlit app (`streamlit run app/streamlit_app.py`)
Reads saved files only: it never simulates, never calls The Odds API and never refreshes data. Every game's
simulations (both Modes, 10,000 sims, seed 0) and prices come from the server job `nflsim.site_precompute`;
the page shows when they were last updated. Odds: DraftKings, FanDuel and BetMGM only (`config/site.toml`).
- **Header:** matchup, kickoff, venue, weather forecast, final score if played. Under it, the injury-report warning for upcoming games: not loaded, partly loaded, or inputs out of date.
- **Sidebar:** Mode, push settlement for parlays, which books, when the model data was refreshed. No sim count, seed, bootstrap, reload or refresh controls.
- **Game tab:** win probability, margin and score distributions, QB and game context.
- **Props tab:** one row per market at the books' most common line: model %, Book % (median of the books' no-vig chances), gap, each book's own line and price, fair odds; 'not offered' when none of the books has it. Anytime TD flagged low reliability and kept out of the gap cards.
- **Parlay Builder:** sportsbook layout.
  - Category tabs: Popular, Game Lines, TD Scorers, Passing, Rushing, Receiving, plus Combos, Defense/ST, Halves/Quarters and Other when the data has them.
  - A 2×3 game-line grid with alt lines.
  - Market-first prop tables with Over/Under buttons and model %.
  - Filters: search, team, position, priceable only, main lines only, selected only, by player.
  - Prices: median of the configured books' prices for that exact leg; 'main' = their most common line.
  - A sticky bet slip that re-prices on every change from the saved simulations: book odds, sim hit %, fair odds, independence benchmark, CI. It also shows leg breakdown, correlation matrix, Monte Carlo error, a QB + own WR/TE warning, Save to My Bets, and the actual result for played games.
- **My Bets:** saved parlays, grading against official results, win rate, P&L, P&L chart.
- **Research:** the saved game reports and backtest pages (reports are built on the server, not from the page).
- Only the open tab is rendered on each click.

### 4.2 Command-line results
- `python -m nflsim.simulator --game-id ... --sims N`: one matchup's distribution and drive log.
- `python -m nflsim.parlay --game-id ... --leg ... [--leg-odds] [--parlay-odds]`: per-leg probabilities, joint probability with CI, independence benchmark, correlations, fair odds, EV, model uncertainty, and the assumptions list.
- `python -m nflsim.gamereport build [--days 7]`: game reports for upcoming games.

### 4.3 Files (`data/processed/` unless noted)
| File | Contents |
|---|---|
| `games`, `drives`, `pat`, `team_games`, `qb_games` `.parquet` | Cleaned tables built from nflverse |
| `game_features.parquet` | One row per game: every as-of pregame feature (ratings, QB, injuries, travel, Elo; weather marked unavailable) |
| `availability.parquet` | Injury-report rows with estimated P(plays) |
| `drive_plays`, `player_games`, `roles` `.parquet` | Play templates, player usage per game, pregame roles/rosters |
| `odds_snapshots`, `prop_snapshots`, `odds_consensus` `.parquet` | Saved odds history (every pull, timestamped) |
| `weather_forecasts.parquet` | Latest pre-kickoff forecast per game |
| `wf_predictions*.parquet`, `wf_sim_samples*.parquet`, `wf_report*.json` | Game walk-forward predictions, sampled simulated scores, and the scored report. Suffixes mark modes and test runs (`_anchored`, `_noexits`, `_m5-...`) |
| `prop_wf_*` | Prop/SGP walk-forward outputs and `prop_wf_best.json` (Milestone 3) |
| `tail_actuals.parquet`, tail report JSON | Game-report backtest inputs and results (Milestone 4) |
| `m5/*.json` | Milestone 5 keep-test results (paired deltas with bootstrap CIs, rule verdicts), tuning grid, `player_avail` test |
| `variants/` | Rating-variant feature files used in tests |
| `parlay_log.jsonl` | Your saved bets and their grades |
| `refresh_log.json` | Last data refresh: times and step durations |
| `reports/<game_id>/` | Game report: `team_dist`, `team_probs`, `player_stats`, `player_thresholds`, `player_history`, `player_usage`, `market_lines`, `correlations` (.csv), plus `report.html` and `meta.json` |
| `data/raw/manifest.json`, odds ledger | Download and credit records |

---

## 5. How results are validated
- **Game walk-forward**, 2021 → 2026 week 12, 1,603 games, 4,000 simulations each. Each week is refit on data before that week, then compared against a home-team baseline, Elo, and the closing market.
- **Current default:** Brier 0.2185, log loss 0.6270, 65.0% accuracy, margin MAE 10.04, total MAE 10.68. Closing market: 0.2114 / 0.6102 / 66.8% / 9.71. **The model is worse than the market** on every metric. It beats Elo and the home-team baseline.
- **Player and prop backtests** (Milestones 2–4): calibration by stat and probability band, percentile checks, and real-line ROI on saved prices. Against book lines, props are overconfident and add no information beyond the market.
- **Keep rules** are written before each test. Changes that fail stay off and aren't re-tuned to pass.

---

## 6. Known limitations (short list; full list in README)
- Worse than the closing market. EV against book prices isn't a betting signal.
- **Injuries:** only from the nflverse weekly report, and only after a refresh. Until a game's report is loaded, everyone is assumed healthy (the app warns).
- **Totals run about 0.75 points high.** Close-game endings, ties and timeouts aren't realistic.
- **QB–receiver correlations are too low** (0.04–0.07), so QB + own WR/TE parlays are likely mispriced.
- **Unpriceable markets:** only 9 prop markets plus moneyline/spread/total can be priced. Longest plays, interceptions, combos, first TD, defense and kicking can't.
- **Not modeled:** weather (display only), coaching/scheme changes, game-day inactive lists, return TDs credited to players.

---

## 7. Command reference
```bash
# setup and data
python -m nflsim.ingest                       # download/cache nflverse
python -m nflsim.features                     # build tables + game features
python -m nflsim.players                      # build player tables
python -m nflsim.refresh                      # weekly: new injury reports etc. (all of the above, current season)
python -m pytest -q                           # tests (need the data above)

# odds and weather (odds cost credits; use --dry-run first)
python -m nflsim.odds_feed credits --refresh
python -m nflsim.odds_feed pull-lines [--dry-run]
python -m nflsim.odds_feed pull-props --days 7 [--markets ...] [--alternates] [--dry-run]
python -m nflsim.weather --days 7

# simulate and price
python -m nflsim.simulator --game-id 2026_07_DAL_PHI --sims 10000
python -m nflsim.parlay --game-id 2024_01_BAL_KC --leg "passing_yards:Patrick Mahomes:over:249.5" \
    --leg "moneyline:KC" [--leg-odds ...] [--parlay-odds ...] [--mode market_anchored]
python -m nflsim.gamereport build --days 7

# backtests
python -m nflsim.backtest --start 2021 --sims 4000 [--mode market_anchored] [--m5 ...] [--features TAG]
python -m nflsim.backtest --props
python -m nflsim.tails backtest
python scripts/m5_report.py <baseline_suffix> <candidate_suffix> <subset>

# app
streamlit run app/streamlit_app.py
```
