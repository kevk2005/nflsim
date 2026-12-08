# Anytime-TD diagnosis (report only, 2026-12-07)

Model = rule v2.4 baseline on each walk-forward split's test season (plain_av_dir_pm_gs4_cu12_tf = v2.2 + V1; fit on the 3 prior seasons, shared fixed constants as live v2.2), screen mode, 200 sims per game, same anchors and seeds as the stored screen files, every play logged (logging does not change the draws: checked, identical). 2024 = 285 games, 2025 = 285, 2026 = weeks 1-13 (180 games; the 2026 split, fit 2023-25). P(any TD) is per slot, before the post-hoc [td_calibration] layer unless stated. Real side: the same pre-game slot labels (walk-forward snap slots; QB1 = actual starter), player_stats TDs, pbp plays at the opponent's 10 or closer (designed runs: kneels and scrambles out; targets: pass plays with a receiver; 2-point tries out). 'other backups' = QB2, RB3, FB, WR4-5, plus real players outside the 14 slots (TD and share tables only). 2026 has no participation data, so all slot rows are used everywhere (a slot player who did not play counts as no TD, as in the model, whose P includes availability).

Runtime: 2024 86 s sims+inputs, 86 s total, 285 games; 2025 78 s sims+inputs, 78 s total, 285 games; 2026 54 s sims+inputs, 54 s total, 180 games; capped reruns 2025 78 s sims+inputs, 78 s total, 285 games; 2026 50 s sims+inputs, 50 s total, 180 games.

Calibration slope = b in logistic(a + b logit P) fit to the outcomes; 1 = right spread, above 1 = probabilities too compressed (too flat), below 1 = too spread out.

## 1. Calibration by slot

### 2024-25 pooled

| slot | n | model P | actual | ratio | calib. slope (SE) |
|---|---:|---:|---:|---:|---:|
| RB1 | 1140 | 0.408 | 0.424 | 1.04 | 1.09 (0.15) |
| RB2 | 1137 | 0.208 | 0.178 | 0.85 | 0.99 (0.16) |
| WR1 | 1139 | 0.305 | 0.315 | 1.03 | 0.68 (0.15) |
| WR2 | 1139 | 0.228 | 0.252 | 1.11 | 0.76 (0.13) |
| WR3 | 1139 | 0.151 | 0.138 | 0.91 | 0.71 (0.16) |
| TE1 | 1140 | 0.196 | 0.217 | 1.11 | 0.85 (0.14) |
| TE2+ | 2210 | 0.063 | 0.064 | 1.02 | 0.81 (0.11) |
| other backups | 4763 | 0.060 | 0.049 | 0.82 | 0.54 (0.07) |
| QB1 | 1140 | 0.152 | 0.163 | 1.07 | 1.14 (0.13) |
| all slots | 14947 | 0.154 | 0.154 | 1.00 | 0.96 (0.03) |

### 2024

| slot | n | model P | actual | ratio | calib. slope (SE) |
|---|---:|---:|---:|---:|---:|
| RB1 | 570 | 0.427 | 0.439 | 1.03 | 1.23 (0.22) |
| RB2 | 567 | 0.202 | 0.183 | 0.91 | 1.05 (0.21) |
| WR1 | 570 | 0.310 | 0.332 | 1.07 | 0.67 (0.20) |
| WR2 | 570 | 0.237 | 0.268 | 1.13 | 0.61 (0.18) |
| WR3 | 570 | 0.156 | 0.144 | 0.92 | 0.65 (0.22) |
| TE1 | 570 | 0.186 | 0.200 | 1.07 | 0.75 (0.19) |
| TE2+ | 1093 | 0.061 | 0.055 | 0.90 | 0.83 (0.17) |
| other backups | 2279 | 0.052 | 0.045 | 0.85 | 0.80 (0.12) |
| QB1 | 570 | 0.156 | 0.170 | 1.09 | 1.26 (0.19) |
| all slots | 7359 | 0.155 | 0.156 | 1.01 | 1.01 (0.04) |

### 2025

| slot | n | model P | actual | ratio | calib. slope (SE) |
|---|---:|---:|---:|---:|---:|
| RB1 | 570 | 0.389 | 0.409 | 1.05 | 0.98 (0.21) |
| RB2 | 570 | 0.214 | 0.172 | 0.80 | 0.93 (0.24) |
| WR1 | 569 | 0.300 | 0.299 | 1.00 | 0.67 (0.21) |
| WR2 | 569 | 0.219 | 0.236 | 1.08 | 0.88 (0.19) |
| WR3 | 569 | 0.147 | 0.132 | 0.90 | 0.78 (0.24) |
| TE1 | 570 | 0.205 | 0.233 | 1.14 | 0.95 (0.21) |
| TE2+ | 1117 | 0.064 | 0.073 | 1.14 | 0.80 (0.16) |
| other backups | 2484 | 0.067 | 0.054 | 0.79 | 0.40 (0.07) |
| QB1 | 570 | 0.148 | 0.156 | 1.06 | 1.04 (0.18) |
| all slots | 7588 | 0.153 | 0.151 | 0.99 | 0.90 (0.04) |

### 2026 weeks 1-13

| slot | n | model P | actual | ratio | calib. slope (SE) |
|---|---:|---:|---:|---:|---:|
| RB1 | 360 | 0.445 | 0.458 | 1.03 | 1.68 (0.28) |
| RB2 | 355 | 0.208 | 0.189 | 0.91 | 1.42 (0.32) |
| WR1 | 360 | 0.313 | 0.292 | 0.93 | 0.85 (0.25) |
| WR2 | 360 | 0.246 | 0.222 | 0.90 | 0.72 (0.25) |
| WR3 | 360 | 0.152 | 0.133 | 0.88 | 1.13 (0.31) |
| TE1 | 360 | 0.220 | 0.219 | 1.00 | 1.04 (0.28) |
| TE2+ | 705 | 0.061 | 0.092 | 1.51 | 0.81 (0.18) |
| other backups | 1422 | 0.044 | 0.046 | 1.03 | 0.68 (0.14) |
| QB1 | 360 | 0.144 | 0.156 | 1.08 | 1.08 (0.31) |
| all slots | 4642 | 0.157 | 0.157 | 1.00 | 0.92 (0.05) |

### 2025 sensitivity: stored screen file

Today's 2025 rerun does not reproduce the stored 2025 test-season screen file that rule v2.4 Phase B used (2024 and 2026 reproduce up to worker-count noise). The pre-game slot labels differ on 6% of team-games and model RB1 carries average 12.2 vs 13.6 (actual 13.6 vs 14.3 under the two label sets): the stored run read another slot table than today's data/processed/wf/stage3_roles_2025.parquet (rebuilt 04:08, after the stored run at 03:53; J1 / J2 at 04:31 match the stored baseline, so the Phase B comparison itself is consistent). Cause not traced yet (report only). The stored file's 7 tracked slots:

| slot | n | model P | actual | calib. slope |
|---|---:|---:|---:|---:|
| RB1 | 570 | 0.427 | 0.428 | 0.82 |
| RB2 | 568 | 0.212 | 0.194 | 0.99 |
| WR1 | 569 | 0.323 | 0.299 | 0.70 |
| WR2 | 569 | 0.232 | 0.237 | 0.86 |
| WR3 | 567 | 0.146 | 0.141 | 0.89 |
| TE1 | 570 | 0.217 | 0.230 | 1.17 |

## 2. Calibration by probability bin (all 14 slots, player-games)

### 2024-25 pooled

| model P bin | n | model P | actual | actual - model (SE) | starters share of rows |
|---|---:|---:|---:|---:|---:|
| 0.00-0.05 | 3521 | 0.019 | 0.027 | +0.008 (0.003) | 1% |
| 0.05-0.10 | 2865 | 0.072 | 0.066 | -0.006 (0.005) | 6% |
| 0.10-0.15 | 2272 | 0.121 | 0.120 | -0.002 (0.007) | 18% |
| 0.15-0.20 | 1667 | 0.171 | 0.163 | -0.008 (0.009) | 38% |
| 0.20-0.30 | 2338 | 0.243 | 0.249 | +0.005 (0.009) | 58% |
| 0.30-0.40 | 1367 | 0.342 | 0.323 | -0.020 (0.013) | 80% |
| 0.40-0.50 | 649 | 0.442 | 0.455 | +0.013 (0.020) | 92% |
| 0.50-1.00 | 268 | 0.543 | 0.567 | +0.024 (0.030) | 97% |

### 2026 weeks 1-13

| model P bin | n | model P | actual | actual - model (SE) | starters share of rows |
|---|---:|---:|---:|---:|---:|
| 0.00-0.05 | 1232 | 0.020 | 0.027 | +0.007 (0.005) | 0% |
| 0.05-0.10 | 819 | 0.071 | 0.090 | +0.020 (0.010) | 3% |
| 0.10-0.15 | 615 | 0.122 | 0.127 | +0.005 (0.013) | 18% |
| 0.15-0.20 | 485 | 0.172 | 0.163 | -0.009 (0.017) | 35% |
| 0.20-0.30 | 736 | 0.241 | 0.224 | -0.017 (0.015) | 62% |
| 0.30-0.40 | 412 | 0.343 | 0.311 | -0.033 (0.023) | 83% |
| 0.40-0.50 | 212 | 0.440 | 0.401 | -0.039 (0.034) | 96% |
| 0.50-1.00 | 131 | 0.565 | 0.672 | +0.107 (0.041) | 100% |

## 3. Who scores: share of offensive TDs by slot

### 2024

Team-games 570; offensive TDs per team-game model 2.37, real 2.44.

| slot | model share of TDs | real share | model TDs / team-game | real |
|---|---:|---:|---:|---:|
| RB1 | 0.242 | 0.234 | 0.575 | 0.570 |
| RB2 | 0.100 | 0.087 | 0.237 | 0.212 |
| WR1 | 0.158 | 0.163 | 0.375 | 0.398 |
| WR2 | 0.116 | 0.128 | 0.276 | 0.312 |
| WR3 | 0.073 | 0.068 | 0.174 | 0.167 |
| TE1 | 0.088 | 0.089 | 0.209 | 0.218 |
| TE2+ | 0.053 | 0.048 | 0.125 | 0.118 |
| other backups | 0.097 | 0.097 | 0.230 | 0.237 |
| QB1 | 0.073 | 0.085 | 0.173 | 0.207 |

### 2025

Team-games 570; offensive TDs per team-game model 2.38, real 2.42.

| slot | model share of TDs | real share | model TDs / team-game | real |
|---|---:|---:|---:|---:|
| RB1 | 0.214 | 0.233 | 0.509 | 0.565 |
| RB2 | 0.106 | 0.086 | 0.252 | 0.209 |
| WR1 | 0.151 | 0.144 | 0.360 | 0.349 |
| WR2 | 0.106 | 0.109 | 0.252 | 0.265 |
| WR3 | 0.068 | 0.060 | 0.161 | 0.146 |
| TE1 | 0.097 | 0.115 | 0.232 | 0.279 |
| TE2+ | 0.055 | 0.061 | 0.132 | 0.147 |
| other backups | 0.135 | 0.111 | 0.321 | 0.268 |
| QB1 | 0.069 | 0.080 | 0.164 | 0.193 |

### 2026

Team-games 360; offensive TDs per team-game model 2.40, real 2.46.

| slot | model share of TDs | real share | model TDs / team-game | real |
|---|---:|---:|---:|---:|
| RB1 | 0.251 | 0.271 | 0.601 | 0.667 |
| RB2 | 0.099 | 0.085 | 0.238 | 0.208 |
| WR1 | 0.159 | 0.137 | 0.380 | 0.336 |
| WR2 | 0.120 | 0.105 | 0.287 | 0.258 |
| WR3 | 0.070 | 0.061 | 0.169 | 0.150 |
| TE1 | 0.104 | 0.102 | 0.249 | 0.250 |
| TE2+ | 0.052 | 0.084 | 0.126 | 0.206 |
| other backups | 0.080 | 0.084 | 0.192 | 0.206 |
| QB1 | 0.065 | 0.071 | 0.157 | 0.175 |

## 4. Inside the 10: share of the team's carries and targets by slot, vs overall share

Model = the sims' play log; overall shares from the sims' box scores (QB1 carries include scrambles on both sides). A slot whose real inside-10 share is well above its overall share is a goal-line role the model lacks (the model's inside-10 shares are its overall shares times one multiplier per slot class).

### 2024

| slot | carries inside 10: model | real | overall carries: model | real | targets inside 10: model | real | overall targets: model | real |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RB1 | 0.565 | 0.566 | 0.507 | 0.508 | 0.102 | 0.078 | 0.105 | 0.100 |
| RB2 | 0.215 | 0.208 | 0.211 | 0.206 | 0.051 | 0.029 | 0.052 | 0.050 |
| WR1 | 0.008 | 0.004 | 0.009 | 0.007 | 0.212 | 0.223 | 0.217 | 0.219 |
| WR2 | 0.010 | 0.006 | 0.010 | 0.009 | 0.167 | 0.176 | 0.172 | 0.174 |
| WR3 | 0.006 | 0.004 | 0.007 | 0.004 | 0.111 | 0.115 | 0.119 | 0.116 |
| TE1 | 0.002 | 0.004 | 0.002 | 0.002 | 0.161 | 0.180 | 0.147 | 0.147 |
| TE2+ | 0.002 | 0.002 | 0.002 | 0.002 | 0.102 | 0.077 | 0.083 | 0.075 |
| other backups | 0.092 | 0.088 | 0.100 | 0.109 | 0.095 | 0.119 | 0.105 | 0.119 |
| QB1 | 0.100 | 0.117 | 0.153 | 0.154 | 0.000 | 0.003 | 0.000 | 0.000 |

### 2025

| slot | carries inside 10: model | real | overall carries: model | real | targets inside 10: model | real | overall targets: model | real |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RB1 | 0.518 | 0.518 | 0.465 | 0.507 | 0.089 | 0.085 | 0.093 | 0.104 |
| RB2 | 0.236 | 0.213 | 0.228 | 0.188 | 0.054 | 0.031 | 0.057 | 0.044 |
| WR1 | 0.005 | 0.007 | 0.006 | 0.005 | 0.204 | 0.207 | 0.205 | 0.219 |
| WR2 | 0.007 | 0.005 | 0.007 | 0.006 | 0.148 | 0.168 | 0.151 | 0.160 |
| WR3 | 0.004 | 0.002 | 0.005 | 0.005 | 0.101 | 0.108 | 0.106 | 0.097 |
| TE1 | 0.003 | 0.009 | 0.003 | 0.003 | 0.161 | 0.175 | 0.147 | 0.148 |
| TE2+ | 0.002 | 0.003 | 0.003 | 0.002 | 0.106 | 0.114 | 0.094 | 0.088 |
| other backups | 0.128 | 0.142 | 0.145 | 0.143 | 0.136 | 0.110 | 0.147 | 0.139 |
| QB1 | 0.096 | 0.101 | 0.138 | 0.142 | 0.000 | 0.003 | 0.000 | 0.001 |

### 2026

| slot | carries inside 10: model | real | overall carries: model | real | targets inside 10: model | real | overall targets: model | real |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RB1 | 0.599 | 0.608 | 0.546 | 0.542 | 0.104 | 0.076 | 0.106 | 0.107 |
| RB2 | 0.226 | 0.200 | 0.213 | 0.222 | 0.051 | 0.030 | 0.053 | 0.054 |
| WR1 | 0.005 | 0.005 | 0.007 | 0.007 | 0.211 | 0.227 | 0.217 | 0.220 |
| WR2 | 0.005 | 0.005 | 0.006 | 0.006 | 0.167 | 0.167 | 0.171 | 0.175 |
| WR3 | 0.004 | 0.003 | 0.005 | 0.005 | 0.101 | 0.110 | 0.107 | 0.112 |
| TE1 | 0.002 | 0.007 | 0.003 | 0.003 | 0.185 | 0.191 | 0.168 | 0.151 |
| TE2+ | 0.002 | 0.006 | 0.002 | 0.002 | 0.102 | 0.121 | 0.089 | 0.084 |
| other backups | 0.066 | 0.065 | 0.080 | 0.083 | 0.080 | 0.076 | 0.089 | 0.097 |
| QB1 | 0.092 | 0.102 | 0.139 | 0.130 | 0.000 | 0.003 | 0.000 | 0.000 |

## 5. Slot labels vs the real lead player

How often the pre-game label puts the real lead in a backup slot (real carries / targets that game). Those games put a main scorer on backup-slot shares (and RB2 also gets the post-hoc RB2 TD layer).

| split | RB2 more carries than RB1 | WR2 or WR3 more targets than WR1 | TE2 more targets than TE1 |
|---|---:|---:|---:|
| 2024 | 17.5% | 43.3% | 17.2% |
| 2025 | 14.6% | 38.3% | 18.6% |
| 2026 | 15.8% | 42.2% | 16.9% |

| split | RB2 rows | RB2 had more real carries than RB1 | those rows: actual | raw P | calibrated P |
|---|---:|---:|---:|---:|---:|
| 2024 | 567 | 17.6% | 0.400 | 0.268 | 0.218 |
| 2025 | 570 | 14.6% | 0.398 | 0.252 | 0.204 |
| 2026 | 355 | 16.1% | 0.421 | 0.261 | 0.211 |

## 6. [td_calibration] (post-hoc layer, forward outputs only)

Live: RB2 a -0.3472, b 0.9349 (fit 2019-22). RB1 layer a -0.178, b 1.073 was not adopted (2026-12-05); shown for reference.

| split | slot | n | actual | model P raw | calibrated | Brier raw | calibrated | diff (SE) | slope raw | calibrated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2024 | RB2 (live layer) | 567 | 0.183 | 0.202 | 0.164 | 0.1417 | 0.1421 | +0.0004 (0.0015) | 1.05 | 1.12 |
| 2024 | RB1 (not adopted layer) | 570 | 0.439 | 0.427 | 0.381 | 0.2321 | 0.2351 | +0.0030 (0.0018) | 1.23 | 1.15 |
| 2025 | RB2 (live layer) | 570 | 0.172 | 0.214 | 0.174 | 0.1406 | 0.1384 | -0.0021 (0.0015) | 0.93 | 0.99 |
| 2025 | RB1 (not adopted layer) | 570 | 0.409 | 0.389 | 0.343 | 0.2321 | 0.2360 | +0.0038 (0.0019) | 0.98 | 0.91 |
| 2026 wk 1-13 | RB2 (live layer) | 355 | 0.189 | 0.208 | 0.169 | 0.1447 | 0.1455 | +0.0008 (0.0019) | 1.42 | 1.52 |
| 2026 wk 1-13 | RB1 (not adopted layer) | 360 | 0.458 | 0.445 | 0.400 | 0.2248 | 0.2273 | +0.0025 (0.0023) | 1.68 | 1.57 |

## 7. Active-games fix (share history capped at 2024 snap rows = live v2.2.1, vs fixed)

Same sims, seeds and anchors; only the touch-share history differs. 2024 split: no effect by construction (games <= 2024 unchanged).

### 2025

| slot | n | actual | P capped (live v2.2.1) | P fixed | change | Brier capped | fixed |
|---|---:|---:|---:|---:|---:|---:|---:|
| RB1 | 570 | 0.409 | 0.375 | 0.389 | +0.014 | 0.2305 | 0.2321 |
| RB2 | 570 | 0.172 | 0.208 | 0.214 | +0.006 | 0.1412 | 0.1406 |
| WR1 | 569 | 0.299 | 0.287 | 0.300 | +0.013 | 0.2087 | 0.2069 |
| WR2 | 569 | 0.236 | 0.209 | 0.219 | +0.010 | 0.1718 | 0.1727 |
| WR3 | 569 | 0.132 | 0.147 | 0.147 | -0.000 | 0.1117 | 0.1120 |
| TE1 | 570 | 0.233 | 0.199 | 0.205 | +0.006 | 0.1744 | 0.1723 |
| TE2+ | 1117 | 0.073 | 0.073 | 0.064 | -0.009 | 0.0652 | 0.0657 |
| other backups | 2484 | 0.054 | 0.077 | 0.067 | -0.010 | 0.0522 | 0.0516 |
| QB1 | 570 | 0.156 | 0.150 | 0.148 | -0.002 | 0.1216 | 0.1236 |
| **starters (RB1, WR1, WR2, TE1)** | 2278 | 0.294 | 0.268 | 0.278 | +0.011 | 0.1964 | 0.1960 |
| **backups (RB2, WR3, TE2+, other)** | 4740 | 0.082 | 0.100 | 0.094 | -0.007 | 0.0731 | 0.0729 |

Calibration slope, all slots: capped 1.00, fixed 0.90.

### 2026

| slot | n | actual | P capped (live v2.2.1) | P fixed | change | Brier capped | fixed |
|---|---:|---:|---:|---:|---:|---:|---:|
| RB1 | 360 | 0.458 | 0.427 | 0.445 | +0.018 | 0.2273 | 0.2248 |
| RB2 | 355 | 0.189 | 0.204 | 0.208 | +0.004 | 0.1447 | 0.1447 |
| WR1 | 360 | 0.292 | 0.301 | 0.313 | +0.013 | 0.1979 | 0.1988 |
| WR2 | 360 | 0.222 | 0.236 | 0.246 | +0.010 | 0.1706 | 0.1712 |
| WR3 | 360 | 0.133 | 0.150 | 0.152 | +0.002 | 0.1094 | 0.1106 |
| TE1 | 360 | 0.219 | 0.209 | 0.220 | +0.011 | 0.1630 | 0.1635 |
| TE2+ | 705 | 0.092 | 0.075 | 0.061 | -0.014 | 0.0808 | 0.0815 |
| other backups | 1422 | 0.046 | 0.056 | 0.044 | -0.012 | 0.0431 | 0.0424 |
| QB1 | 360 | 0.156 | 0.148 | 0.144 | -0.004 | 0.1280 | 0.1260 |
| **starters (RB1, WR1, WR2, TE1)** | 1440 | 0.298 | 0.293 | 0.306 | +0.013 | 0.1897 | 0.1896 |
| **backups (RB2, WR3, TE2+, other)** | 2842 | 0.086 | 0.091 | 0.083 | -0.009 | 0.0735 | 0.0735 |

Calibration slope, all slots: capped 1.06, fixed 0.92.

## 8. Does a player's own goal-line role predict TDs beyond the model?

lift = the player's pre-game inside-10 touches (designed carries + targets; previous season + this season before the game) relative to what his overall touch share predicts, shrunk with 5 pseudo-touches (1 = no goal-line role beyond his share). The model has no such player term (slot-class multipliers only). If the model were complete, actual - model would be flat across terciles and the lift coefficient 0.

| seasons | players | lift tercile (range) | n | model P | actual | actual - model (SE) |
|---|---|---|---:|---:|---:|---:|
| 2024-25 | starters (RB1, WR1, WR2, TE1) | low (0.40-0.85) | 1520 | 0.264 | 0.274 | +0.010 (0.011) |
| 2024-25 | starters (RB1, WR1, WR2, TE1) | mid (0.85-1.05) | 1519 | 0.281 | 0.284 | +0.004 (0.012) |
| 2024-25 | starters (RB1, WR1, WR2, TE1) | high (1.05-1.87) | 1519 | 0.308 | 0.348 | +0.040 (0.012) |
| 2024-25 | backups (RB2, WR3, TE2+, other) | low (0.34-0.94) | 4251 | 0.114 | 0.093 | -0.021 (0.004) |
| 2024-25 | backups (RB2, WR3, TE2+, other) | mid (0.94-1.00) | 4418 | 0.067 | 0.047 | -0.020 (0.003) |
| 2024-25 | backups (RB2, WR3, TE2+, other) | high (1.00-2.06) | 4067 | 0.094 | 0.083 | -0.012 (0.004) |
| 2026 wk 1-13 | starters (RB1, WR1, WR2, TE1) | low (0.47-0.85) | 480 | 0.297 | 0.292 | -0.006 (0.021) |
| 2026 wk 1-13 | starters (RB1, WR1, WR2, TE1) | mid (0.85-1.05) | 480 | 0.284 | 0.281 | -0.003 (0.021) |
| 2026 wk 1-13 | starters (RB1, WR1, WR2, TE1) | high (1.05-1.71) | 480 | 0.336 | 0.321 | -0.015 (0.021) |
| 2026 wk 1-13 | backups (RB2, WR3, TE2+, other) | low (0.46-0.94) | 1041 | 0.100 | 0.102 | +0.002 (0.009) |
| 2026 wk 1-13 | backups (RB2, WR3, TE2+, other) | mid (0.94-1.00) | 1092 | 0.051 | 0.057 | +0.006 (0.007) |
| 2026 wk 1-13 | backups (RB2, WR3, TE2+, other) | high (1.00-1.90) | 989 | 0.096 | 0.105 | +0.009 (0.010) |

- 2024-25: y ~ logit(model P) + log(lift): lift coefficient +0.25 (SE 0.10), logit P coefficient 0.97 (SE 0.03); n 17294.
- 2026 wk 1-13: y ~ logit(model P) + log(lift): lift coefficient +0.11 (SE 0.19), logit P coefficient 0.90 (SE 0.04); n 4562.

