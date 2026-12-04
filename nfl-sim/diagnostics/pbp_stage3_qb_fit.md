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

## Chosen settings, fit on 2019-22

| setting | value |
|---|---|
| K | 200 |
| halflife | 20.0 |
| season_carry | 0.7 |
| garbage_w | 1.0 |
| prior | group_exp |
| prior round1 | -0.0722 |
| prior round2_3 | -0.1275 |
| prior round4_7 | -0.1710 |
| prior undrafted | -0.1942 |
| prior exp | +0.0211 |
| lambda | 0.376 (SE 0.112) |
| backup drop-off c | -0.0490 (SE 0.0120) |

## In-sample (2019-22) vs out-of-sample (2023-24)

| seasons | QB-change team-games | Stage 2 loss | Stage 3 loss | diff | SE | mean y | mean prediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 (in-sample) | 435 | 0.07040 | 0.06537 | -0.00503 | 0.00171 | -0.0594 | -0.0594 |
| 2023-24 (out-of-sample) | 240 | 0.05211 | 0.04926 | -0.00284 | 0.00215 | -0.0238 | -0.0609 |
