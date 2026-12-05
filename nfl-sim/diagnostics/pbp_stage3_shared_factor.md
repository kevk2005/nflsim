# v2.2 shared game-level factor, screen (2026-12-05)

v2.1 model (plain_av_dir_pm) on Part C's screen anchors (plain, re-solved under engine3), 989 control + QB-change games, 200 sims, common seeds; the per-sim draw z ~ N(0, gs) is added to both offenses' pass and run ratings (anchor-shift scale). Runtime: grid 689 s (4 variants, 4 workers, 23:12-23:23 UTC).

Real within-game score covariance (residuals against closing lines), all games: 2019-22 (all games) +3.5, 2023-24 (all games) -0.9, 2019-25 pooled (all games) +2.5 (one season's SE about 5).

## 2019-22

| gs | points / team | cov(home, away) | total noise | margin noise | margin SD | total SD | blowout | one-score |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| real (these games) | 22.51 | +4.7 | 13.17 | 12.44 | 14.15 | 13.78 | 15.7% | 52.1% |
| 0.000 | 22.72 (+0.21) | -5.5 | 12.73 | 13.57 | 15.21 (+7.5%) | 13.48 (-2.2%) | 18.3% (+16.7%) | 46.2% (-11.3%) |
| 0.025 | 22.75 (+0.24) | -4.9 | 12.84 | 13.58 | 15.25 (+7.8%) | 13.56 (-1.6%) | 18.4% (+17.3%) | 46.1% (-11.4%) |
| 0.040 | 22.78 (+0.27) | -3.9 | 13.03 | 13.62 | 15.27 (+7.9%) | 13.75 (-0.2%) | 18.6% (+18.0%) | 46.4% (-10.9%) |
| 0.055 | 22.85 (+0.34) | -2.0 | 13.30 | 13.60 | 15.24 (+7.6%) | 14.01 (+1.7%) | 18.4% (+16.8%) | 46.2% (-11.2%) |

Same-game correlations (sim: mean within-game correlation across sims; real: correlation across games of actual minus sim mean, which also holds the sim's own mean errors):

| pair | real | sim gs 0.000 | sim gs 0.025 | sim gs 0.040 | sim gs 0.055 | n |
|---|---:|---:|---:|---:|---:|---:|
| QB1 vs opposing QB1 passing yards | +0.112 | +0.045 | +0.051 | +0.062 | +0.072 | 655 |
| points vs own QB1 passing yards | +0.326 | +0.344 | +0.354 | +0.358 | +0.366 | 1310 |
| points vs own RB1 rush + rec yards | +0.230 | +0.254 | +0.251 | +0.260 | +0.265 | 1310 |
| points vs own WR1 rec yards | +0.197 | +0.189 | +0.191 | +0.195 | +0.198 | 1310 |
| points vs own TE1 rec yards | +0.093 | +0.088 | +0.094 | +0.095 | +0.097 | 1309 |

## 2023-24

| gs | points / team | cov(home, away) | total noise | margin noise | margin SD | total SD | blowout | one-score |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| real (these games) | 21.91 | -1.1 | 12.82 | 12.99 | 14.43 | 13.13 | 17.1% | 53.3% |
| 0.000 | 21.54 (-0.37) | -8.0 | 12.41 | 13.64 | 14.82 (+2.7%) | 13.08 (-0.4%) | 17.1% (+0.4%) | 46.9% (-12.0%) |
| 0.025 | 21.54 (-0.37) | -7.7 | 12.42 | 13.60 | 14.78 (+2.4%) | 13.06 (-0.5%) | 17.2% (+0.6%) | 46.9% (-11.9%) |
| 0.040 | 21.61 (-0.30) | -5.7 | 12.67 | 13.53 | 14.72 (+2.1%) | 13.32 (+1.4%) | 16.8% (-1.3%) | 47.2% (-11.4%) |
| 0.055 | 21.61 (-0.30) | -4.5 | 12.84 | 13.52 | 14.71 (+2.0%) | 13.51 (+2.9%) | 17.0% (-0.2%) | 47.3% (-11.3%) |

Same-game correlations (sim: mean within-game correlation across sims; real: correlation across games of actual minus sim mean, which also holds the sim's own mean errors):

| pair | real | sim gs 0.000 | sim gs 0.025 | sim gs 0.040 | sim gs 0.055 | n |
|---|---:|---:|---:|---:|---:|---:|
| QB1 vs opposing QB1 passing yards | +0.071 | +0.030 | +0.038 | +0.045 | +0.051 | 334 |
| points vs own QB1 passing yards | +0.347 | +0.328 | +0.333 | +0.340 | +0.347 | 668 |
| points vs own RB1 rush + rec yards | +0.247 | +0.262 | +0.269 | +0.265 | +0.272 | 668 |
| points vs own WR1 rec yards | +0.200 | +0.178 | +0.179 | +0.181 | +0.187 | 668 |
| points vs own TE1 rec yards | +0.095 | +0.088 | +0.085 | +0.090 | +0.096 | 668 |

## Fit

- 2019-22: covariance -5.5 at gs 0, slope 1164 per unit gs^2
- 2023-24: covariance -8.0 at gs 0, slope 1242 per unit gs^2
- backtest (fit 2019-22): target +3.5 -> gs 0.0882
- live (pooled 2019-25): target +2.5 -> gs 0.0880
