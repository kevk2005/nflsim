# Item 1c in 2026: snap-count stand-in for injury exits (2026-12-05)

stage3/exit_proxy.py. Stand-in exit = injury evidence (as the participation rule) and offensive snap share below C x his walk-forward snap estimate; C from [0.4, 0.5, 0.6, 0.7, 0.8] by F1 on 2019-22 -> **C = 0.6**; 2023-25 checked. Universe: active RB / FB / WR / TE on the pregame list. Runtime 10 s.

## Exits caught / false flags vs participation-based exits

| C | seasons | participation exits | caught | missed | false flags | recall | precision |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.4 | 2019-22 | 486 | 288 | 198 | 224 | 0.59 | 0.56 |
| 0.4 | 2023-25 | 293 | 155 | 138 | 175 | 0.53 | 0.47 |
| 0.5 | 2019-22 | 486 | 345 | 141 | 300 | 0.71 | 0.53 |
| 0.5 | 2023-25 | 293 | 198 | 95 | 230 | 0.68 | 0.46 |
| 0.6 ** | 2019-22 | 486 | 392 | 94 | 406 | 0.81 | 0.49 |
| 0.6 ** | 2023-25 | 293 | 239 | 54 | 305 | 0.82 | 0.44 |
| 0.7 | 2019-22 | 486 | 433 | 53 | 543 | 0.89 | 0.44 |
| 0.7 | 2023-25 | 293 | 262 | 31 | 413 | 0.89 | 0.39 |
| 0.8 | 2019-22 | 486 | 457 | 29 | 731 | 0.94 | 0.38 |
| 0.8 | 2023-25 | 293 | 271 | 22 | 536 | 0.92 | 0.34 |

## Effect on slot rankings (RB1-2, WR1-3, TE1 assignments per team-game)

| seasons | build | assignments | same as participation-based | team-games all same |
|---|---|---:|---:|---:|
| 2019-22 | stand-in | 13257 | 13015 (98.17%) | 2054 of 2210 (92.94%) |
| 2019-22 | no exits dropped | 13257 | 12780 (96.40%) | 1949 of 2210 (88.19%) |
| 2023-25 | stand-in | 10252 | 10127 (98.78%) | 1632 of 1710 (95.44%) |
| 2023-25 | no exits dropped | 10252 | 9807 (95.66%) | 1465 of 1710 (85.67%) |

Returning starters (in RB1, WR1-3 or TE1 at a participation exit; next active game; rank vs actual snap rank):

| seasons | return games | mis-slotted: no exits dropped | participation exits dropped | stand-in exits dropped |
|---|---:|---:|---:|---:|
| 2019-22 | 142 | 90 | 70 | 74 |
| 2023-25 | 89 | 64 | 50 | 49 |

Stand-in exits flagged in 2026 so far: 122.

## Decision (rule set before the results)

- recall >= 0.80: pass
- precision >= 0.80: FAIL
- slot agreement >= 99%: FAIL
- keeps >= 80% of the mis-slot reduction: pass
- share of item 1c's mis-slot reduction kept (2023-25): 107%

**Does not match closely: v2.1 runs without item 1c for 2026 games.**
