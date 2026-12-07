# Stage 3, item 1: QB ratings fit (2026-12-07)

Fit seasons 2023-2025, check seasons 2025-2025. Score: QB-change team-games, dropback-weighted squared error of the starter's opponent-adjusted EPA per dropback minus the team's pregame off_pass, per dropback (lower is better).

## Model selection: leave one fit season out (2019-22 only)

| candidate | fitted settings | CV loss | diff vs best | SE of diff |
|---|---:|---:|---:|---:|
| Stage 2 (no QB term) | 0 | 0.05981 | +0.00346 | 0.00192 | <!-- diff/SE 1.798 -->
| one prior, lambda = 1 | 4 | 0.05981 | +0.00346 | 0.00136 | <!-- diff/SE 2.541 -->
| one prior | 5 | 0.05729 | +0.00093 | 0.00085 | <!-- diff/SE 1.093 -->
| one prior + backup drop-off c | 6 | 0.05774 | +0.00139 | 0.00106 | <!-- diff/SE 1.313 -->
| draft-group prior | 8 | 0.05690 | +0.00055 | 0.00033 | <!-- diff/SE 1.698 -->
| draft-group prior + c | 9 | 0.05754 | +0.00119 | 0.00070 | <!-- diff/SE 1.699 -->
| draft group + experience prior | 9 | 0.05635 | +0.00000 | 0.00000 | <!-- diff/SE 0.000 -->
| draft group + experience prior + c | 10 | 0.05701 | +0.00066 | 0.00060 | <!-- diff/SE 1.099 -->
| draft group + experience + c, garbage weight tuned | 11 | 0.05679 | +0.00044 | 0.00059 | <!-- diff/SE 0.751 -->

Best: draft group + experience prior. Chosen (simplest within one SE of the best): **draft group + experience prior**.

**User override: one prior + backup drop-off c** (user choice 2026-12-07 (one-SE rule picked 'draft group + experience prior'; near-tie, fewer settings)).

## Chosen settings, fit on 2019-22

| setting | value |
|---|---|
| K | 100 |
| halflife | 20.0 |
| season_carry | 0.7 |
| garbage_w | 0.75 |
| prior | one |
| prior one | -0.0989 |
| lambda | 0.490 (SE 0.126) |
| backup drop-off c | -0.0253 (SE 0.0128) |

## In-sample (2019-22) vs out-of-sample (2023-24)

| seasons | QB-change team-games | Stage 2 loss | Stage 3 loss | diff | SE | mean y | mean prediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 (in-sample) | 361 | 0.05981 | 0.05576 | -0.00405 | 0.00162 | -0.0404 | -0.0404 |
| 2023-24 (out-of-sample) | 121 | 0.07429 | 0.06965 | -0.00463 | 0.00290 | -0.0752 | -0.0385 |
