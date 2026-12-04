# Stage 3, item 1: QB ratings fit (2026-12-04)

Fit seasons 2019-2022, check seasons 2023-2024. Score: QB-change team-games, dropback-weighted squared error of the starter's opponent-adjusted EPA per dropback minus the team's pregame off_pass, per dropback (lower is better).

## Model selection: leave one fit season out (2019-22 only)

| candidate | fitted settings | CV loss | diff vs best | SE of diff |
|---|---:|---:|---:|---:|
| Stage 2 (no QB term) | 0 | 0.07040 | +0.00458 | 0.00176 | <!-- diff/SE 2.597 -->
| one prior, lambda = 1 | 4 | 0.07290 | +0.00707 | 0.00196 | <!-- diff/SE 3.603 -->
| one prior | 5 | 0.06865 | +0.00283 | 0.00127 | <!-- diff/SE 2.235 -->
| one prior + backup drop-off c | 6 | 0.06616 | +0.00034 | 0.00034 | <!-- diff/SE 1.016 -->
| draft-group prior | 8 | 0.06848 | +0.00266 | 0.00117 | <!-- diff/SE 2.268 -->
| draft-group prior + c | 9 | 0.06627 | +0.00045 | 0.00025 | <!-- diff/SE 1.778 -->
| draft group + experience prior | 9 | 0.06805 | +0.00223 | 0.00109 | <!-- diff/SE 2.043 -->
| draft group + experience prior + c | 10 | 0.06592 | +0.00009 | 0.00011 | <!-- diff/SE 0.894 -->
| draft group + experience + c, garbage weight tuned | 11 | 0.06582 | +0.00000 | 0.00000 | <!-- diff/SE 0.000 -->

Best: draft group + experience + c, garbage weight tuned. Chosen (simplest within one SE of the best): **draft group + experience prior + c**.

**User override: one prior + backup drop-off c** (user choice 2026-12-04 (one-SE rule picked 'draft group + experience prior + c'; near-tie, fewer settings)).

## Chosen settings, fit on 2019-22

| setting | value |
|---|---|
| K | 100 |
| halflife | 20.0 |
| season_carry | 0.5 |
| garbage_w | 1.0 |
| prior | one |
| prior one | -0.1005 |
| lambda | 0.311 (SE 0.116) |
| backup drop-off c | -0.0528 (SE 0.0120) |

## In-sample (2019-22) vs out-of-sample (2023-24)

| seasons | QB-change team-games | Stage 2 loss | Stage 3 loss | diff | SE | mean y | mean prediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 (in-sample) | 435 | 0.07040 | 0.06584 | -0.00456 | 0.00162 | -0.0594 | -0.0594 |
| 2023-24 (out-of-sample) | 240 | 0.05211 | 0.05032 | -0.00179 | 0.00203 | -0.0238 | -0.0621 |
