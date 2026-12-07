# Stage 3, item 1: QB ratings fit (2026-12-07)

Fit seasons 2021-2023, check seasons 2023-2023. Score: QB-change team-games, dropback-weighted squared error of the starter's opponent-adjusted EPA per dropback minus the team's pregame off_pass, per dropback (lower is better).

## Model selection: leave one fit season out (2019-22 only)

| candidate | fitted settings | CV loss | diff vs best | SE of diff |
|---|---:|---:|---:|---:|
| Stage 2 (no QB term) | 0 | 0.06391 | +0.00324 | 0.00160 | <!-- diff/SE 2.018 -->
| one prior, lambda = 1 | 4 | 0.06707 | +0.00640 | 0.00205 | <!-- diff/SE 3.119 -->
| one prior | 5 | 0.06296 | +0.00228 | 0.00127 | <!-- diff/SE 1.801 -->
| one prior + backup drop-off c | 6 | 0.06090 | +0.00022 | 0.00033 | <!-- diff/SE 0.668 -->
| draft-group prior | 8 | 0.06303 | +0.00235 | 0.00123 | <!-- diff/SE 1.912 -->
| draft-group prior + c | 9 | 0.06105 | +0.00037 | 0.00026 | <!-- diff/SE 1.427 -->
| draft group + experience prior | 9 | 0.06235 | +0.00167 | 0.00116 | <!-- diff/SE 1.437 -->
| draft group + experience prior + c | 10 | 0.06068 | +0.00000 | 0.00000 | <!-- diff/SE 0.000 -->
| draft group + experience + c, garbage weight tuned | 11 | 0.06073 | +0.00005 | 0.00010 | <!-- diff/SE 0.517 -->

Best: draft group + experience prior + c. Chosen (simplest within one SE of the best): **one prior + backup drop-off c**.

## Chosen settings, fit on 2019-22

| setting | value |
|---|---|
| K | 100 |
| halflife | 20.0 |
| season_carry | 0.7 |
| garbage_w | 1.0 |
| prior | one |
| prior one | -0.0954 |
| lambda | 0.194 (SE 0.135) |
| backup drop-off c | -0.0518 (SE 0.0130) |

## In-sample (2019-22) vs out-of-sample (2023-24)

| seasons | QB-change team-games | Stage 2 loss | Stage 3 loss | diff | SE | mean y | mean prediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 (in-sample) | 364 | 0.06391 | 0.06032 | -0.00359 | 0.00148 | -0.0569 | -0.0569 |
| 2023-24 (out-of-sample) | 118 | 0.04988 | 0.04903 | -0.00085 | 0.00240 | -0.0306 | -0.0578 |
