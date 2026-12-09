# Week-13 site cards graded against the close (report only)

Cards from the rebuilt week-13 site (d65c6a1, Dec 6 backup inputs, both Modes): 144 card rows, **99 after collapsing duplicates** (same game, selection and line in both Modes = one card; the better price kept). Win = the bet won at the card's price (pushes left out of win rate, 0 in ROI); ROI = profit per 1-unit bet at the card's price; beat the close = the close was worse for the bettor than the card (as in the scoreboard: the game's last close snapshot before kickoff). KC_LA (Thursday) has no close. Starter = v1's QB1 / RB1 / WR1 / WR2 / TE1 for that game; backup = any other slot or no v1 slot. SEs: per-card, cards treated as independent (same-game cards are correlated, so the real SE is larger).

**Caveat (unchanged from the scoreboard):** the cards used Dec 6 inputs against Dec 1 card lines, so the model knew injury news the stale lines didn't. Beating those lines is expected and isn't evidence of skill.

### Overall

| all | cards | win rate (SE) | ROI per unit (SE) | beat the close (SE), n |
|---|---:|---|---|---|
| all cards | 99 | 52.6% (5.1%) | +0.11 (0.11) | 67.0% (5.0%), 88 |

### Props vs game lines

| type | cards | win rate (SE) | ROI per unit (SE) | beat the close (SE), n |
|---|---:|---|---|---|
| game lines | 37 | 56.8% (8.3%) | +0.26 (0.21) | 73.0% (7.4%), 37 |
| props | 62 | 50.0% (6.6%) | +0.02 (0.13) | 62.7% (6.8%), 51 |

### Over vs under

| type | direction | cards | win rate (SE) | ROI per unit (SE) | beat the close (SE), n |
|---|---|---:|---|---|---|
| game lines | over | 12 | 91.7% (8.3%) | +0.77 (0.16) | 83.3% (11.2%), 12 |
| game lines | side (spread / ML) | 21 | 47.6% (11.2%) | +0.21 (0.33) | 81.0% (8.8%), 21 |
| game lines | under | 4 | 0.0% (0.0%) | -1.00 (0.00) | 0.0% (0.0%), 4 |
| props | over | 13 | 61.5% (14.0%) | +0.21 (0.28) | 55.6% (17.6%), 9 |
| props | under | 25 | 64.0% (9.8%) | +0.23 (0.19) | 76.2% (9.5%), 21 |
| props | yes (anytime TD) | 24 | 25.0% (9.9%) | -0.29 (0.23) | 52.4% (11.2%), 21 |

### Starter vs backup (props only)

| role | cards | win rate (SE) | ROI per unit (SE) | beat the close (SE), n |
|---|---:|---|---|---|
| backup | 11 | 40.0% (16.3%) | -0.02 (0.37) | 40.0% (16.3%), 10 |
| backup (no slot in v1 file) | 18 | 33.3% (12.6%) | -0.30 (0.21) | 87.5% (12.5%), 8 |
| starter | 33 | 60.6% (8.6%) | +0.22 (0.18) | 63.6% (8.5%), 33 |

### By market

| market | cards | win rate (SE) | ROI per unit (SE) | beat the close (SE), n |
|---|---:|---|---|---|
| Moneyline | 7 | 42.9% (20.2%) | +0.67 (0.83) | 85.7% (14.3%), 7 |
| Spread | 14 | 50.0% (13.9%) | -0.03 (0.27) | 78.6% (11.4%), 14 |
| Total | 16 | 68.8% (12.0%) | +0.33 (0.23) | 62.5% (12.5%), 16 |
| anytime td | 24 | 25.0% (9.9%) | -0.29 (0.23) | 52.4% (11.2%), 21 |
| completions | 4 | 50.0% (28.9%) | -0.12 (0.51) | 25.0% (25.0%), 4 |
| pass attempts | 3 | 33.3% (33.3%) | -0.37 (0.63) | 66.7% (33.3%), 3 |
| passing tds | 2 | 50.0% (50.0%) | +0.27 (1.27) | 100.0% (nan%), 1 |
| passing yards | 4 | 75.0% (25.0%) | +0.42 (0.47) | 75.0% (25.0%), 4 |
| receiving yards | 4 | 75.0% (25.0%) | +0.42 (0.47) | 100.0% (0.0%), 3 |
| receptions | 4 | 75.0% (25.0%) | +0.37 (0.46) | 66.7% (33.3%), 3 |
| rush attempts | 6 | 50.0% (22.4%) | -0.02 (0.44) | 75.0% (25.0%), 4 |
| rushing yards | 11 | 72.7% (14.1%) | +0.43 (0.28) | 75.0% (16.4%), 8 |

### By game

| game_id | cards | win rate (SE) | ROI per unit (SE) | beat the close (SE), n |
|---|---:|---|---|---|
| 2026_13_BUF_NE | 8 | 71.4% (18.4%) | +0.77 (0.59) | 71.4% (18.4%), 7 |
| 2026_13_CAR_MIN | 2 | 0.0% (0.0%) | -1.00 (0.00) | 100.0% (0.0%), 2 |
| 2026_13_CIN_CLE | 7 | 28.6% (18.4%) | -0.16 (0.55) | 57.1% (20.2%), 7 |
| 2026_13_DAL_SEA | 9 | 55.6% (17.6%) | +0.05 (0.33) | 66.7% (16.7%), 9 |
| 2026_13_DET_ATL | 7 | 85.7% (14.3%) | +0.63 (0.27) | 85.7% (14.3%), 7 |
| 2026_13_GB_NO | 6 | 0.0% (0.0%) | -1.00 (0.00) | 33.3% (21.1%), 6 |
| 2026_13_HOU_PIT | 7 | 71.4% (18.4%) | +0.36 (0.35) | 57.1% (20.2%), 7 |
| 2026_13_JAX_CHI | 6 | 83.3% (16.7%) | +0.54 (0.31) | 83.3% (16.7%), 6 |
| 2026_13_KC_LA | 9 | 33.3% (16.7%) | -0.32 (0.34) | -, 0 |
| 2026_13_LAC_TB | 5 | 0.0% (0.0%) | -1.00 (0.00) | 80.0% (20.0%), 5 |
| 2026_13_MIA_DEN | 7 | 42.9% (20.2%) | -0.17 (0.39) | 57.1% (20.2%), 7 |
| 2026_13_PHI_ARI | 9 | 85.7% (14.3%) | +0.70 (0.30) | 75.0% (16.4%), 8 |
| 2026_13_SF_NYG | 11 | 72.7% (14.1%) | +0.54 (0.34) | 63.6% (15.2%), 11 |
| 2026_13_WAS_TEN | 6 | 40.0% (24.5%) | +0.06 (0.56) | 66.7% (21.1%), 6 |

### Every card

The per-card list (prices, card lines, close lines) holds odds, so it is kept out of git (like the scoreboard rows): it was sent separately.
