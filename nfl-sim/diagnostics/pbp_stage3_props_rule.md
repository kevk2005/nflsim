# Props rule, final (2026-12-05): re-judging every v2.2 change

A change (before -> after, same games) is judged per prop on bias (sim mean - actual), spread ratio and calibration slope (v22_eval._m), deviations |bias|, |slope - 1|. Screen ("worse"): bias further from zero by more than BIAS_TOL (1 yard; receptions 0.1; catch rate 0.01) or slope further from 1 by more than 0.03 -- on the pooled 2019-24 games. A screen hit FAILS if (a) the pooled worsening is > 2 bootstrap SE, or (b) it is worse by > 1 SE in each era (2019-22 and 2023-24) separately, or (c) it has a plausible mechanism (listed by hand in MECHANISM). SEs: bootstrap over games (300), paired. This module re-judges every v2.2 change: CU[12], the 4th-down table, catch-rate cr1-cr3. Writes diagnostics/pbp_stage3_props_rule.md. 

Previous verdicts: CU[12] adopted (passed the amended rule), 4th-down table dropped (user decision; WR2 catch-rate slope minor in both eras), cr1 / cr3 rejected (QB1 passing-yards slope > 2 SE), cr2 adopted (TE1 catch-rate slope minor in both eras).

## CU[12] catch-up (adopted): pass

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| (no screen hits) | | | | | | | |

## 4th-down table (dropped): pass

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| WR2_catch_rate | -0.002 | -0.002 | 0.70 | 0.66 | -0.000, +0.044 | 0.000, 0.039 | screen hit, not significant |
| WR3_catch_rate | -0.012 | -0.012 | 0.61 | 0.53 | -0.000, +0.084 | 0.000, 0.047 | screen hit, not significant |

## cr1 slot-group scaling (rejected): FAIL

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | -2.169 | -1.191 | 1.06 | 1.14 | -0.978, +0.080 | 0.673, 0.029 | **fail**: slope pooled +0.080 > 2 SE (0.029); slope: mechanism |
| WR2_catch_rate | -0.002 | -0.001 | 0.70 | 0.63 | -0.002, +0.076 | 0.001, 0.084 | screen hit, not significant |
| TE1_catch_rate | -0.007 | -0.001 | 0.26 | 0.10 | -0.006, +0.158 | 0.004, 0.242 | screen hit, not significant |

## cr2 intercepts (adopted): pass

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| WR1_catch_rate | -0.012 | -0.005 | 1.04 | 1.10 | -0.007, +0.060 | 0.002, 0.074 | screen hit, not significant |
| TE1_catch_rate | -0.007 | -0.003 | 0.26 | 0.12 | -0.004, +0.142 | 0.003, 0.077 | screen hit, not significant |

## cr3 scaling + intercepts (rejected): FAIL

| prop | bias before | after | slope before | after | pooled worsening (bias, slope) | SE | verdict |
|---|---:|---:|---:|---:|---|---|---|
| QB1_pass_yds | -2.169 | +1.459 | 1.06 | 1.14 | -0.710, +0.078 | 2.607, 0.036 | **fail**: slope pooled +0.078 > 2 SE (0.036); slope: mechanism |
| WR1_catch_rate | -0.012 | -0.003 | 1.04 | 1.19 | -0.009, +0.151 | 0.003, 0.122 | screen hit, not significant |
| WR2_catch_rate | -0.002 | +0.007 | 0.70 | 0.67 | +0.005, +0.032 | 0.006, 0.100 | screen hit, not significant |
| TE1_catch_rate | -0.007 | +0.003 | 0.26 | -0.20 | -0.004, +0.466 | 0.007, 0.270 | screen hit, not significant |

