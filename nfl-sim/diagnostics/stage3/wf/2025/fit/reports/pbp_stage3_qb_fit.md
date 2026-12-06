# Stage 3, item 1: QB ratings fit (2026-12-06)

Fit seasons 2022-2024, check seasons 2024-2024. Score: QB-change team-games, dropback-weighted squared error of the starter's opponent-adjusted EPA per dropback minus the team's pregame off_pass, per dropback (lower is better).

## Model selection: leave one fit season out (2019-22 only)

| candidate | fitted settings | CV loss | diff vs best | SE of diff |
|---|---:|---:|---:|---:|
| Stage 2 (no QB term) | 0 | 0.05392 | +0.00283 | 0.00147 | <!-- diff/SE 1.922 -->
| one prior, lambda = 1 | 4 | 0.05398 | +0.00290 | 0.00124 | <!-- diff/SE 2.328 -->
| one prior | 5 | 0.05218 | +0.00110 | 0.00063 | <!-- diff/SE 1.732 -->
| one prior + backup drop-off c | 6 | 0.05261 | +0.00152 | 0.00091 | <!-- diff/SE 1.673 -->
| draft-group prior | 8 | 0.05159 | +0.00051 | 0.00034 | <!-- diff/SE 1.501 -->
| draft-group prior + c | 9 | 0.05216 | +0.00108 | 0.00074 | <!-- diff/SE 1.454 -->
| draft group + experience prior | 9 | 0.05108 | +0.00000 | 0.00000 | <!-- diff/SE 0.000 -->
| draft group + experience prior + c | 10 | 0.05170 | +0.00062 | 0.00068 | <!-- diff/SE 0.917 -->
| draft group + experience + c, garbage weight tuned | 11 | 0.05170 | +0.00062 | 0.00068 | <!-- diff/SE 0.917 -->

Best: draft group + experience prior. Chosen (simplest within one SE of the best): **draft group + experience prior**.

**User override: one prior + backup drop-off c** (user choice 2026-12-06 (one-SE rule picked 'draft group + experience prior'; near-tie, fewer settings)).

## Chosen settings, fit on 2019-22

| setting | value |
|---|---|
| K | 100 |
| halflife | 10 |
| season_carry | 0.85 |
| garbage_w | 1.0 |
| prior | one |
| prior one | -0.0621 |
| lambda | 0.454 (SE 0.136) |
| backup drop-off c | -0.0300 (SE 0.0121) |

## In-sample (2019-22) vs out-of-sample (2023-24)

| seasons | QB-change team-games | Stage 2 loss | Stage 3 loss | diff | SE | mean y | mean prediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 (in-sample) | 366 | 0.05392 | 0.05081 | -0.00311 | 0.00134 | -0.0381 | -0.0381 |
| 2023-24 (out-of-sample) | 122 | 0.05587 | 0.05007 | -0.00580 | 0.00290 | -0.0211 | -0.0411 |
