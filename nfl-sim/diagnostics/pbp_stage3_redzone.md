# Red-zone scoring mix, sim vs real (2026-12-05)

v2.1 on Part C's screen anchors, 50 sims per game, every play logged; real = pbp for the same games. Per team-game. Definitions in src/nflsim/pbp_stage3/redzone_diag.py.

## 2019-22 (1310 team-games)

| zone | type | plays sim | plays real | ratio | TD per play sim | real | TDs sim | TDs real | ratio |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1-5 | designed run (non-QB) | 1.166 | 1.084 | 1.08 | 0.407 | 0.397 | 0.475 | 0.431 | 1.10 |
| 1-5 | QB designed run | 0.118 | 0.202 | 0.59 | 0.631 | 0.511 | 0.075 | 0.103 | 0.72 |
| 1-5 | dropback | 1.039 | 1.112 | 0.93 | 0.390 | 0.428 | 0.405 | 0.476 | 0.85 |
| 1-5 | dropback share | 0.447 | 0.464 | | | | | | |
| 6-10 | designed run (non-QB) | 0.911 | 0.784 | 1.16 | 0.112 | 0.103 | 0.102 | 0.081 | 1.26 |
| 6-10 | QB designed run | 0.091 | 0.095 | 0.96 | 0.257 | 0.137 | 0.023 | 0.013 | 1.80 |
| 6-10 | dropback | 1.241 | 1.198 | 1.04 | 0.263 | 0.246 | 0.326 | 0.295 | 1.10 |
| 6-10 | dropback share | 0.553 | 0.577 | | | | | | |
| 11-20 | designed run (non-QB) | 2.085 | 1.811 | 1.15 | 0.046 | 0.046 | 0.095 | 0.083 | 1.15 |
| 11-20 | QB designed run | 0.115 | 0.182 | 0.63 | 0.107 | 0.067 | 0.012 | 0.012 | 1.01 |
| 11-20 | dropback | 2.845 | 2.819 | 1.01 | 0.124 | 0.122 | 0.354 | 0.343 | 1.03 |
| 11-20 | dropback share | 0.564 | 0.586 | | | | | | |

| inside the 20 | sim | real | ratio |
|---|---:|---:|---:|
| red-zone trips | 3.349 | 3.277 | 1.02 |
| trips ending in TD | 1.857 | 1.855 | 1.00 |
| trips ending in FG made | 0.923 | 0.971 | 0.95 |
| trips ending otherwise | 0.569 | 0.451 | 1.26 |
| 4th-down FG attempts | 0.923 | 0.866 | 1.07 |
| 4th-down go | 0.350 | 0.325 | 1.08 |
| 4th-down punts | 0.001 | 0.000 | nan |
| TDs inside the 20 (all) | 1.868 | 1.837 | 1.02 |
| of which rushing | 0.783 | 0.723 | 1.08 |
| TD per trip | 0.555 | 0.566 | |
| FG made per trip | 0.276 | 0.296 | |

## 2023-24 (668 team-games)

| zone | type | plays sim | plays real | ratio | TD per play sim | real | TDs sim | TDs real | ratio |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1-5 | designed run (non-QB) | 1.108 | 1.088 | 1.02 | 0.403 | 0.413 | 0.446 | 0.449 | 0.99 |
| 1-5 | QB designed run | 0.123 | 0.201 | 0.61 | 0.630 | 0.522 | 0.078 | 0.105 | 0.74 |
| 1-5 | dropback | 1.005 | 0.967 | 1.04 | 0.382 | 0.412 | 0.384 | 0.398 | 0.96 |
| 1-5 | dropback share | 0.449 | 0.429 | | | | | | |
| 6-10 | designed run (non-QB) | 0.856 | 0.819 | 1.04 | 0.107 | 0.093 | 0.092 | 0.076 | 1.20 |
| 6-10 | QB designed run | 0.095 | 0.097 | 0.97 | 0.255 | 0.277 | 0.024 | 0.027 | 0.90 |
| 6-10 | dropback | 1.208 | 1.181 | 1.02 | 0.253 | 0.255 | 0.305 | 0.301 | 1.01 |
| 6-10 | dropback share | 0.560 | 0.563 | | | | | | |
| 11-20 | designed run (non-QB) | 1.994 | 1.880 | 1.06 | 0.045 | 0.042 | 0.091 | 0.079 | 1.14 |
| 11-20 | QB designed run | 0.118 | 0.195 | 0.61 | 0.100 | 0.069 | 0.012 | 0.013 | 0.88 |
| 11-20 | dropback | 2.772 | 2.692 | 1.03 | 0.114 | 0.112 | 0.316 | 0.302 | 1.05 |
| 11-20 | dropback share | 0.568 | 0.565 | | | | | | |

| inside the 20 | sim | real | ratio |
|---|---:|---:|---:|
| red-zone trips | 3.229 | 3.198 | 1.01 |
| trips ending in TD | 1.737 | 1.775 | 0.98 |
| trips ending in FG made | 0.920 | 1.000 | 0.92 |
| trips ending otherwise | 0.573 | 0.422 | 1.36 |
| 4th-down FG attempts | 0.924 | 0.906 | 1.02 |
| 4th-down go | 0.332 | 0.323 | 1.03 |
| 4th-down punts | 0.001 | 0.000 | nan |
| TDs inside the 20 (all) | 1.747 | 1.751 | 1.00 |
| of which rushing | 0.742 | 0.750 | 0.99 |
| TD per trip | 0.538 | 0.555 | |
| FG made per trip | 0.285 | 0.313 | |

