# Anytime-TD diagnosis, addendum (report only, 2026-12-09)

## Summary (pooled 2024-25 unless stated; 2026 is a final look only)
- **Slot-level rates are close on the standard slot table.** Actual / model ratios: RB1 1.02, RB2 0.91, WR1 1.00, WR2
  1.08, WR3 0.93, TE1 1.07, TE2+ 1.10, other backups 0.90. The all-slot slope is 0.96. The Dec 7 report's larger RB1 /
  RB2 / backup gaps came partly from the 2025 run on the wrong slot table.
- **[td_calibration] only moves RB2.** It brings RB2 from 0.207 down to 0.168 against an actual 0.189, which overshoots
  (ratio 0.91 -> 1.12). Every other slot is unchanged. In the bins it moves rows between bins but doesn't change the
  pattern. In 2026 it overshoots RB2 the same way (0.208 -> 0.169 vs 0.189).
- **Goal-line shares are mostly right.** Inside the 10 and inside the 5, the model matches real shares within about
  0.02 for every slot, with two exceptions:
  - RB inside-5 targets: model RB1 0.101 vs real 0.064, RB2 0.051 vs 0.024. The model throws to RBs at the goal line as
    often as anywhere; real teams don't.
  - QB1 inside-5 carries: model 0.097 vs real 0.124. QB sneaks / designed QB runs are missing.
  - The model also has slightly fewer inside-5 carries per team-game: 1.26 vs 1.35.
  - These are real but small, which is why a goal-line lift fit on prior seasons comes out small (variant A).
- **Where the flatness comes from: the player-share part of P, not team scoring.** Within a slot, the model's P varies
  with (a) the team's expected TDs and (b) the player's share of them.
  - Real outcomes follow (a) about as strongly as the model, or more: WRs 0.9x, RB1 1.6x, SEs about 0.3.
  - They follow (b) much less: WR1 0.57x (SE about 0.2), WR2 0.73x, WR3 0.79x, TE2+ 0.82x, other backups 0.76x
    (SE 0.09), RB1 0.64x.
  - So the model's game-to-game differences in a player's share are partly noise. When the model says this WR1 has
    an unusually big share today, he does score more, but only about 60% as much more as the model says. That makes the
    curve within WR slots flat (slopes 0.66-0.76).
  - A goal-line lift can't fix that: the goal-line share is the overall share times a class multiplier, so the noise
    sits upstream, in the overall share estimate.
  - The same pattern shows in the yards props: rule-table slopes of WR1 receiving yards are about 0.83.
- **What would address it (not built; any change judged under rule v2.4):** shrink each player's game share toward his
  slot's mean more strongly, mainly for WRs and backups, so P varies less within a slot. It's a share-model change
  that touches every prop, not just TDs. The small RB goal-line target and QB sneak gaps are a separate, smaller item.

Same runs and definitions as `pbp_td_diagnosis.md` (rule v2.4 baseline, walk-forward splits, 200 sims, every play logged), re-run 2026-12-09 with inside-5 tallies. **2025 now uses the rule's standard slot table** (`stage3_roles_status_ho_2025`); the Dec 7 report's 2025 run used the plain table, which caused its '6% of labels differ' flag (explained in `pbp_td_variant_a.md`). 2024 and 2026 reproduce Dec 7 exactly. [td_calibration] = the live post-hoc layer, RB2 only (a -0.3472, b 0.9349, fit 2019-22); every other slot is unchanged by it. Slope: logistic(a + b logit P) on the outcomes; above 1 = probabilities too compressed (too flat).

## 2024-25 pooled

### 1. Calibration by slot

| slot | n | actual | model P raw | with [td_calibration] | ratio actual / raw | ratio / calibrated | slope raw (SE) | slope calibrated |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| RB1 | 1140 | 0.433 | 0.427 | 0.427 | 1.02 | 1.02 | 1.02 (0.15) | 1.02 |
| RB2 | 1135 | 0.189 | 0.207 | 0.168 | 0.91 | 1.12 | 1.02 (0.14) | 1.09 |
| WR1 | 1139 | 0.319 | 0.320 | 0.320 | 1.00 | 1.00 | 0.66 (0.15) | 0.66 |
| WR2 | 1139 | 0.258 | 0.239 | 0.239 | 1.08 | 1.08 | 0.75 (0.13) | 0.75 |
| WR3 | 1137 | 0.143 | 0.155 | 0.155 | 0.93 | 0.93 | 0.76 (0.15) | 0.76 |
| TE1 | 1140 | 0.218 | 0.204 | 0.204 | 1.07 | 1.07 | 0.94 (0.14) | 0.94 |
| TE2+ | 2145 | 0.065 | 0.059 | 0.059 | 1.10 | 1.10 | 0.81 (0.11) | 0.81 |
| other backups | 4560 | 0.043 | 0.048 | 0.048 | 0.90 | 0.90 | 0.67 (0.08) | 0.67 |
| QB1 | 1140 | 0.163 | 0.152 | 0.152 | 1.07 | 1.07 | 1.17 (0.13) | 1.17 |
| all slots | 14675 | 0.157 | 0.156 | 0.153 | 1.00 | 1.02 | 0.96 (0.03) | 0.96 |

### 2. Calibration by probability bin (all 14 slots, player-games)

| P bin | n raw | model P raw | actual | actual - raw (SE) | n calibrated | calibrated P | actual | actual - calibrated (SE) |
|---|---:|---:|---:|---|---:|---:|---:|---|
| 0.00-0.05 | 3867 | 0.020 | 0.026 | +0.006 (0.003) | 3884 | 0.020 | 0.026 | +0.006 (0.003) |
| 0.05-0.10 | 2677 | 0.071 | 0.067 | -0.004 (0.005) | 2760 | 0.072 | 0.068 | -0.003 (0.005) |
| 0.10-0.15 | 2021 | 0.121 | 0.119 | -0.003 (0.007) | 2076 | 0.122 | 0.120 | -0.002 (0.007) |
| 0.15-0.20 | 1470 | 0.171 | 0.163 | -0.008 (0.010) | 1558 | 0.171 | 0.175 | +0.004 (0.010) |
| 0.20-0.30 | 2140 | 0.245 | 0.259 | +0.014 (0.009) | 2028 | 0.245 | 0.267 | +0.022 (0.010) |
| 0.30-0.40 | 1393 | 0.343 | 0.342 | -0.001 (0.013) | 1291 | 0.343 | 0.347 | +0.004 (0.013) |
| 0.40-0.50 | 759 | 0.440 | 0.427 | -0.013 (0.018) | 734 | 0.440 | 0.429 | -0.010 (0.018) |
| 0.50-1.00 | 348 | 0.545 | 0.532 | -0.014 (0.027) | 344 | 0.546 | 0.529 | -0.017 (0.027) |

### 3. Inside the 10 and inside the 5

Share of the team's designed carries / targets by slot (model = sims' play log; real = pbp, same slot labels).

| slot | carries all: model / real | inside 10 | inside 5 | targets all: model / real | inside 10 | inside 5 |
|---|---|---|---|---|---|---|
| RB1 | 0.514 / 0.519 | 0.572 / 0.558 | 0.572 / 0.550 | 0.105 / 0.104 | 0.102 / 0.083 | 0.101 / 0.064 |
| RB2 | 0.220 / 0.211 | 0.225 / 0.225 | 0.225 / 0.222 | 0.053 / 0.051 | 0.051 / 0.032 | 0.051 / 0.024 |
| WR1 | 0.008 / 0.006 | 0.007 / 0.005 | 0.007 / 0.004 | 0.224 / 0.223 | 0.221 / 0.221 | 0.220 / 0.235 |
| WR2 | 0.009 / 0.008 | 0.009 / 0.006 | 0.009 / 0.005 | 0.170 / 0.173 | 0.166 / 0.176 | 0.166 / 0.182 |
| WR3 | 0.006 / 0.005 | 0.006 / 0.003 | 0.006 / 0.001 | 0.114 / 0.110 | 0.108 / 0.110 | 0.109 / 0.111 |
| TE1 | 0.003 / 0.002 | 0.002 / 0.007 | 0.002 / 0.008 | 0.155 / 0.150 | 0.169 / 0.180 | 0.168 / 0.186 |
| TE2+ | 0.002 / 0.002 | 0.002 / 0.003 | 0.002 / 0.002 | 0.081 / 0.079 | 0.096 / 0.093 | 0.096 / 0.098 |
| other backups | 0.090 / 0.099 | 0.080 / 0.085 | 0.080 / 0.084 | 0.097 / 0.111 | 0.088 / 0.101 | 0.088 / 0.096 |
| QB1 | 0.148 / 0.148 | 0.097 / 0.109 | 0.097 / 0.124 | 0.000 / 0.000 | 0.000 / 0.003 | 0.000 / 0.004 |

Per team-game, model / real: carries inside 10 2.24 / 2.30, inside 5 1.26 / 1.35; targets inside 10 1.86 / 1.82, inside 5 0.88 / 0.87.

### 4. Where each slot's TDs come from

Per team-game, model / real. 'TDs from outside the 10' = all TDs minus TDs on plays snapped inside the 10.

| slot | TDs | touches inside 10 | TDs per inside-10 touch | TDs inside 10 | TDs from outside the 10 | touches inside 5 |
|---|---|---|---|---|---|---|
| RB1 | 0.572 / 0.581 | 1.469 / 1.433 | 0.284 / 0.276 | 0.417 / 0.396 | 0.155 / 0.185 | 0.809 / 0.797 |
| RB2 | 0.243 / 0.220 | 0.599 / 0.575 | 0.288 / 0.277 | 0.172 / 0.160 | 0.071 / 0.061 | 0.327 / 0.320 |
| WR1 | 0.389 / 0.378 | 0.426 / 0.415 | 0.393 / 0.368 | 0.167 / 0.153 | 0.222 / 0.225 | 0.203 / 0.210 |
| WR2 | 0.280 / 0.296 | 0.328 / 0.334 | 0.400 / 0.417 | 0.131 / 0.139 | 0.149 / 0.157 | 0.158 / 0.165 |
| WR3 | 0.172 / 0.161 | 0.213 / 0.206 | 0.377 / 0.345 | 0.080 / 0.071 | 0.092 / 0.089 | 0.103 / 0.097 |
| TE1 | 0.232 / 0.247 | 0.319 / 0.343 | 0.409 / 0.402 | 0.130 / 0.138 | 0.101 / 0.110 | 0.152 / 0.173 |
| TE2+ | 0.119 / 0.133 | 0.183 / 0.176 | 0.359 / 0.458 | 0.066 / 0.081 | 0.053 / 0.053 | 0.087 / 0.088 |
| other backups | 0.211 / 0.213 | 0.343 / 0.379 | 0.336 / 0.331 | 0.115 / 0.125 | 0.096 / 0.088 | 0.179 / 0.197 |
| QB1 | 0.169 / 0.200 | 0.217 / 0.256 | 0.455 / 0.435 | 0.099 / 0.111 | 0.070 / 0.089 | 0.122 / 0.171 |

### 5. Within-slot flatness: team scoring vs player share

| slot | n | SD of log team TDs / log share | team TDs: model / actual (SE) / ratio | share: model / actual (SE) / ratio |
|---|---:|---|---|---|
| RB1 | 1140 | 0.22 / 0.24 | 1.28 / 2.11 (0.30) / 1.64 | 1.33 / 0.86 (0.26) / 0.64 |
| RB2 | 1135 | 0.22 / 0.52 | 1.09 / 1.50 (0.38) / 1.37 | 1.11 / 1.10 (0.18) / 0.99 |
| WR1 | 1139 | 0.22 / 0.28 | 1.21 / 1.10 (0.30) / 0.91 | 1.23 / 0.70 (0.24) / 0.57 |
| WR2 | 1139 | 0.22 / 0.40 | 1.13 / 1.01 (0.33) / 0.89 | 1.14 / 0.83 (0.19) / 0.73 |
| WR3 | 1136 | 0.22 / 0.52 | 1.08 / 0.80 (0.40) / 0.74 | 1.08 / 0.86 (0.19) / 0.79 |
| TE1 | 1140 | 0.22 / 0.53 | 1.13 / 1.43 (0.35) / 1.26 | 1.10 / 1.06 (0.17) / 0.96 |
| TE2+ | 2096 | 0.22 / 0.87 | 1.02 / 0.72 (0.42) / 0.71 | 1.03 / 0.84 (0.12) / 0.82 |
| other backups | 4098 | 0.22 / 1.03 | 1.00 / 0.67 (0.36) / 0.67 | 1.02 / 0.77 (0.09) / 0.76 |

## 2026 weeks 1-13 (final look)

### 1. Calibration by slot

| slot | n | actual | model P raw | with [td_calibration] | ratio actual / raw | ratio / calibrated | slope raw (SE) | slope calibrated |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| RB1 | 360 | 0.458 | 0.445 | 0.445 | 1.03 | 1.03 | 1.68 (0.28) | 1.68 |
| RB2 | 355 | 0.189 | 0.208 | 0.169 | 0.91 | 1.12 | 1.42 (0.32) | 1.52 |
| WR1 | 360 | 0.292 | 0.313 | 0.313 | 0.93 | 0.93 | 0.85 (0.25) | 0.85 |
| WR2 | 360 | 0.222 | 0.246 | 0.246 | 0.90 | 0.90 | 0.72 (0.25) | 0.72 |
| WR3 | 360 | 0.133 | 0.152 | 0.152 | 0.88 | 0.88 | 1.13 (0.31) | 1.13 |
| TE1 | 360 | 0.219 | 0.220 | 0.220 | 1.00 | 1.00 | 1.04 (0.28) | 1.04 |
| TE2+ | 705 | 0.092 | 0.061 | 0.061 | 1.51 | 1.51 | 0.81 (0.18) | 0.81 |
| other backups | 1422 | 0.046 | 0.044 | 0.044 | 1.03 | 1.03 | 0.68 (0.14) | 0.68 |
| QB1 | 360 | 0.156 | 0.144 | 0.144 | 1.08 | 1.08 | 1.08 (0.31) | 1.08 |
| all slots | 4642 | 0.157 | 0.157 | 0.154 | 1.00 | 1.02 | 0.92 (0.05) | 0.92 |

### 2. Calibration by probability bin (all 14 slots, player-games)

| P bin | n raw | model P raw | actual | actual - raw (SE) | n calibrated | calibrated P | actual | actual - calibrated (SE) |
|---|---:|---:|---:|---|---:|---:|---:|---|
| 0.00-0.05 | 1232 | 0.020 | 0.027 | +0.007 (0.005) | 1234 | 0.020 | 0.027 | +0.007 (0.005) |
| 0.05-0.10 | 819 | 0.071 | 0.090 | +0.020 (0.010) | 847 | 0.071 | 0.090 | +0.019 (0.010) |
| 0.10-0.15 | 615 | 0.122 | 0.127 | +0.005 (0.013) | 641 | 0.122 | 0.123 | +0.001 (0.013) |
| 0.15-0.20 | 485 | 0.172 | 0.163 | -0.009 (0.017) | 514 | 0.172 | 0.177 | +0.005 (0.017) |
| 0.20-0.30 | 736 | 0.241 | 0.224 | -0.017 (0.015) | 699 | 0.242 | 0.236 | -0.006 (0.016) |
| 0.30-0.40 | 412 | 0.343 | 0.311 | -0.033 (0.023) | 369 | 0.345 | 0.306 | -0.039 (0.024) |
| 0.40-0.50 | 212 | 0.440 | 0.401 | -0.039 (0.034) | 207 | 0.441 | 0.411 | -0.030 (0.034) |
| 0.50-1.00 | 131 | 0.565 | 0.672 | +0.107 (0.041) | 131 | 0.565 | 0.672 | +0.107 (0.041) |

### 3. Inside the 10 and inside the 5

Share of the team's designed carries / targets by slot (model = sims' play log; real = pbp, same slot labels).

| slot | carries all: model / real | inside 10 | inside 5 | targets all: model / real | inside 10 | inside 5 |
|---|---|---|---|---|---|---|
| RB1 | 0.546 / 0.542 | 0.599 / 0.608 | 0.600 / 0.615 | 0.106 / 0.107 | 0.104 / 0.076 | 0.104 / 0.059 |
| RB2 | 0.213 / 0.222 | 0.226 / 0.200 | 0.225 / 0.187 | 0.053 / 0.054 | 0.051 / 0.030 | 0.052 / 0.024 |
| WR1 | 0.007 / 0.007 | 0.005 / 0.005 | 0.005 / 0.002 | 0.217 / 0.220 | 0.211 / 0.227 | 0.212 / 0.247 |
| WR2 | 0.006 / 0.006 | 0.005 / 0.005 | 0.005 / 0.002 | 0.171 / 0.175 | 0.167 / 0.167 | 0.167 / 0.163 |
| WR3 | 0.005 / 0.005 | 0.004 / 0.003 | 0.004 / 0.000 | 0.107 / 0.112 | 0.101 / 0.110 | 0.101 / 0.090 |
| TE1 | 0.003 / 0.003 | 0.002 / 0.007 | 0.002 / 0.009 | 0.168 / 0.151 | 0.185 / 0.191 | 0.186 / 0.188 |
| TE2+ | 0.002 / 0.002 | 0.002 / 0.006 | 0.002 / 0.009 | 0.089 / 0.084 | 0.102 / 0.121 | 0.100 / 0.146 |
| other backups | 0.080 / 0.083 | 0.066 / 0.065 | 0.066 / 0.053 | 0.089 / 0.097 | 0.080 / 0.076 | 0.078 / 0.083 |
| QB1 | 0.139 / 0.130 | 0.092 / 0.102 | 0.091 / 0.123 | 0.000 / 0.000 | 0.000 / 0.003 | 0.000 / 0.000 |

Per team-game, model / real: carries inside 10 2.26 / 2.39, inside 5 1.29 / 1.51; targets inside 10 1.85 / 1.76, inside 5 0.85 / 0.80.

### 4. Where each slot's TDs come from

Per team-game, model / real. 'TDs from outside the 10' = all TDs minus TDs on plays snapped inside the 10.

| slot | TDs | touches inside 10 | TDs per inside-10 touch | TDs inside 10 | TDs from outside the 10 | touches inside 5 |
|---|---|---|---|---|---|---|
| RB1 | 0.601 / 0.667 | 1.543 / 1.589 | 0.276 / 0.309 | 0.426 / 0.492 | 0.175 / 0.175 | 0.863 / 0.978 |
| RB2 | 0.238 / 0.208 | 0.603 / 0.531 | 0.278 / 0.283 | 0.168 / 0.150 | 0.070 / 0.058 | 0.334 / 0.303 |
| WR1 | 0.380 / 0.336 | 0.401 / 0.411 | 0.399 / 0.318 | 0.160 / 0.131 | 0.220 / 0.206 | 0.186 / 0.200 |
| WR2 | 0.287 / 0.258 | 0.320 / 0.306 | 0.408 / 0.364 | 0.130 / 0.111 | 0.157 / 0.147 | 0.148 / 0.133 |
| WR3 | 0.169 / 0.150 | 0.196 / 0.203 | 0.411 / 0.329 | 0.081 / 0.067 | 0.088 / 0.083 | 0.092 / 0.072 |
| TE1 | 0.249 / 0.250 | 0.346 / 0.353 | 0.415 / 0.378 | 0.144 / 0.133 | 0.105 / 0.117 | 0.160 / 0.164 |
| TE2+ | 0.126 / 0.206 | 0.192 / 0.228 | 0.374 / 0.537 | 0.072 / 0.122 | 0.054 / 0.083 | 0.087 / 0.131 |
| other backups | 0.192 / 0.206 | 0.295 / 0.289 | 0.342 / 0.298 | 0.101 / 0.086 | 0.091 / 0.119 | 0.152 / 0.147 |
| QB1 | 0.157 / 0.175 | 0.208 / 0.250 | 0.423 / 0.411 | 0.088 / 0.103 | 0.069 / 0.072 | 0.118 / 0.186 |

### 5. Within-slot flatness: team scoring vs player share

| slot | n | SD of log team TDs / log share | team TDs: model / actual (SE) / ratio | share: model / actual (SE) / ratio |
|---|---:|---|---|---|
| RB1 | 360 | 0.22 / 0.22 | 1.33 / 2.99 (0.56) / 2.25 | 1.37 / 1.81 (0.54) / 1.31 |
| RB2 | 355 | 0.22 / 0.43 | 1.11 / 0.59 (0.69) / 0.53 | 1.13 / 2.09 (0.43) / 1.86 |
| WR1 | 360 | 0.22 / 0.32 | 1.17 / 1.54 (0.57) / 1.31 | 1.21 / 0.80 (0.41) / 0.66 |
| WR2 | 360 | 0.22 / 0.35 | 1.17 / 0.76 (0.60) / 0.65 | 1.16 / 1.00 (0.40) / 0.86 |
| WR3 | 360 | 0.22 / 0.50 | 1.07 / 0.94 (0.74) / 0.88 | 1.07 / 1.32 (0.42) / 1.24 |
| TE1 | 360 | 0.22 / 0.43 | 1.13 / 2.25 (0.64) / 2.00 | 1.13 / 0.91 (0.34) / 0.80 |
| TE2+ | 688 | 0.22 / 0.87 | 1.02 / 0.96 (0.64) / 0.95 | 1.02 / 0.85 (0.19) / 0.83 |
| other backups | 1270 | 0.22 / 1.02 | 1.00 / -0.05 (0.60) / -0.05 | 1.01 / 1.13 (0.19) / 1.12 |

