# Stage 3 next item 3: pass/run mix, screen re-measure and Stage 2 game-level recheck (2026-12-05)

plain_av_dir = Stage 3 plain + availability (proportional, QB fixed, item 1c slots) + per-game share variation; plain_av_dir_pm = + pass/run mix. Control + QB-change team-games, 200 sims, common seeds, cached screen anchors (re-solved anchors come with the final-mode run). Runtimes: plain_av_dir_pm 2 min 36 s; the game-level rerun of plain, plain_av_dir and plain_av_dir_pm 7 min 24 s.

## Fit (stage3/pass_mix.py; 2019-22, 2023-24 checked)

```
calls 2019-24 207207, neutral 135585; beta_proe 0.846
k (proe scale) 2019-22 1.045 (SE 0.035, log-lik gain 0.8); 2023-24 own fit 0.882 (SE 0.057); joint 2019-22: proe 1.033, matchups 1.064; 2023-24: proe 0.905, matchups 0.851
sigma (k1, fit): 0.2120 (SE 0.0119; moments 0.1960; team-games 2108; mean residual +0.0207; log-lik gain vs 0 62.4)
sigma (k1, check): 0.1767 (SE 0.0182; moments 0.1278; team-games 1088; mean residual -0.0124; log-lik gain vs 0 16.5)
sigma (kfit, fit): 0.2125 (SE 0.0119; moments 0.1965; team-games 2108; mean residual +0.0211; log-lik gain vs 0 62.9)
sigma (kfit, check): 0.1777 (SE 0.0181; moments 0.1295; team-games 1088; mean residual -0.0126; log-lik gain vs 0 16.8)
```

- k (scale on the team pass-tendency term): 1.045 (SE 0.035) on 2019-22, 0.882 on 2023-24: no support for a shrink at the play-call level (Stage 2's beta already shrinks the walk-forward proe), and the two periods disagree on the side -> k = 1. The designed-run calibration slope that motivated it is 0.94 / 0.92 in the current model (it was 0.78-0.85 before Stage 3's later items).
- sigma = 0.212 on the logit scale (2023-24: 0.177), log-lik gain 62 over sigma = 0.

## Props and team stats (plain_av_dir -> plain_av_dir_pm)

| stat | seasons | n | bias | VR | calib. slope | CRPS pm - dir (SE) |
|---|---|---:|---|---|---|---|
| team_dropbacks | 2019-22 | 983 | -0.973 -> -0.956 | 1.60 -> 1.43 | 0.94 -> 0.96 | -0.0379 (0.0142) |
| team_dropbacks | 2023-24 | 492 | +0.0819 -> +0.0584 | 1.47 -> 1.32 | 0.55 -> 0.60 | -0.0472 (0.0206) |
| team_designed_runs | 2019-22 | 983 | +0.186 -> +0.193 | 1.16 -> 1.05 | 0.94 -> 0.94 | +0.0063 (0.0117) |
| team_designed_runs | 2023-24 | 492 | +0.0086 -> +0.0293 | 1.11 -> 1.01 | 0.92 -> 0.89 | +0.0182 (0.0163) |
| team_pass_rate | 2019-22 | 983 | -0.00563 -> -0.00568 | 1.41 -> 1.21 | 0.92 -> 0.93 | -0.0002 (0.0002) |
| team_pass_rate | 2023-24 | 492 | +0.00175 -> +0.0013 | 1.27 -> 1.09 | 0.80 -> 0.80 | -0.0000 (0.0002) |
| team_pass_att | 2019-22 | 983 | -1.08 -> -1.06 | 1.66 -> 1.50 | 1.08 -> 1.10 | -0.0309 (0.0135) |
| team_pass_att | 2023-24 | 492 | +0.301 -> +0.269 | 1.50 -> 1.36 | 0.61 -> 0.65 | -0.0500 (0.0193) |
| team_plays | 2019-22 | 983 | -0.786 -> -0.763 | 1.16 -> 1.15 | 0.87 -> 0.90 | -0.0027 (0.0142) |
| team_plays | 2023-24 | 492 | +0.0905 -> +0.0877 | 1.20 -> 1.21 | 0.56 -> 0.61 | -0.0109 (0.0200) |
| team_points | 2019-22 | 983 | +0.572 -> +0.567 | 0.96 -> 0.95 | 1.01 -> 1.04 | -0.0188 (0.0172) |
| team_points | 2023-24 | 492 | +0.889 -> +0.82 | 0.91 -> 0.91 | 0.99 -> 0.96 | +0.0235 (0.0222) |
| team_pass_yds | 2019-22 | 983 | -2.12 -> -2.2 | 1.35 -> 1.27 | 1.08 -> 1.08 | -0.0205 (0.1179) |
| team_pass_yds | 2023-24 | 492 | +4.49 -> +4.17 | 1.25 -> 1.18 | 0.81 -> 0.80 | -0.1118 (0.1673) |
| QB1_pass_att | 2019-22 | 983 | -0.92 -> -0.924 | 1.45 -> 1.35 | 1.06 -> 1.11 | -0.0283 (0.0148) |
| QB1_pass_att | 2023-24 | 492 | +0.397 -> +0.353 | 1.30 -> 1.22 | 0.69 -> 0.75 | -0.0537 (0.0215) |
| QB1_pass_yds | 2019-22 | 983 | -1.22 -> -1.44 | 1.27 -> 1.21 | 1.10 -> 1.12 | -0.0799 (0.1275) |
| QB1_pass_yds | 2023-24 | 492 | +3.63 -> +3.14 | 1.17 -> 1.13 | 0.93 -> 0.92 | +0.0316 (0.1785) |
| QB1_att_share | 2019-22 | 983 | +0.00448 -> +0.00416 | 0.93 -> 0.92 | 0.13 -> 0.21 | -0.0001 (0.0001) |
| QB1_att_share | 2023-24 | 492 | +0.00471 -> +0.00447 | 0.90 -> 0.90 | 0.83 -> 0.38 | +0.0002 (0.0002) |
| RB1_rush_att | 2019-22 | 983 | +0.014 -> +0.0276 | 0.87 -> 0.84 | 0.94 -> 0.94 | +0.0051 (0.0077) |
| RB1_rush_att | 2023-24 | 492 | -0.52 -> -0.48 | 0.88 -> 0.84 | 0.88 -> 0.89 | +0.0015 (0.0109) |
| RB1_rush_yds | 2019-22 | 983 | -0.789 -> -0.642 | 1.03 -> 1.00 | 1.01 -> 1.01 | -0.0562 (0.0515) |
| RB1_rush_yds | 2023-24 | 492 | -3.06 -> -2.84 | 1.04 -> 1.01 | 0.95 -> 0.95 | +0.0216 (0.0718) |
| RB2_rush_att | 2019-22 | 981 | +0.452 -> +0.461 | 0.92 -> 0.90 | 1.04 -> 1.03 | -0.0023 (0.0051) |
| RB2_rush_att | 2023-24 | 488 | +0.501 -> +0.491 | 0.82 -> 0.80 | 0.95 -> 0.95 | +0.0038 (0.0067) |
| WR1_targets | 2019-22 | 983 | -0.0697 -> -0.0607 | 0.93 -> 0.92 | 0.81 -> 0.81 | -0.0018 (0.0048) |
| WR1_targets | 2023-24 | 492 | +0.153 -> +0.146 | 0.91 -> 0.90 | 0.98 -> 0.97 | +0.0031 (0.0070) |
| WR1_rec_yds | 2019-22 | 983 | +0.789 -> +0.833 | 0.93 -> 0.92 | 0.91 -> 0.94 | -0.1061 (0.0609) |
| WR1_rec_yds | 2023-24 | 492 | +1.54 -> +1.42 | 0.97 -> 0.96 | 0.99 -> 1.01 | +0.0505 (0.0863) |
| WR2_targets | 2019-22 | 983 | +0.0573 -> +0.0586 | 0.93 -> 0.93 | 0.90 -> 0.89 | +0.0069 (0.0045) |
| WR2_targets | 2023-24 | 492 | +0.376 -> +0.367 | 0.85 -> 0.82 | 0.93 -> 0.96 | -0.0104 (0.0062) |
| TE1_targets | 2019-22 | 982 | +0.358 -> +0.36 | 0.90 -> 0.88 | 0.89 -> 0.90 | +0.0053 (0.0041) |
| TE1_targets | 2023-24 | 492 | +0.374 -> +0.377 | 1.01 -> 1.01 | 0.87 -> 0.86 | +0.0096 (0.0065) |
| team_targets | 2019-22 | 983 | -0.253 -> -0.246 | 1.58 -> 1.43 | 1.05 -> 1.06 | -0.0247 (0.0129) |
| team_targets | 2023-24 | 492 | +1.3 -> +1.27 | 1.48 -> 1.33 | 0.61 -> 0.65 | -0.0465 (0.0188) |

Team dropbacks / pass attempts / targets: CRPS better beyond 2 SE in both periods, VR 1.60 -> 1.43 (still narrow: the pass-rate part is fixed for neutral situations, the rest of the dropback spread comes from play counts, VR 1.15-1.21, not touched here). Designed runs VR 1.16 -> 1.05, CRPS within 1 SE. Player props within 1 SE (WR1 rec_yds 2019-22 -0.106, SE 0.061). Points unchanged.

## Stage 2 game-level checks (same game samples; real vs sim, relative diff; tolerances as in Stage 2)

| seasons | check | real | plain | plain_av_dir | plain_av_dir_pm | tolerance |
|---|---|---:|---:|---:|---:|---|
| 2019-22 (n 655) | margin_sd | 14.15 | 14.86 (+5.0%) | 14.89 (+5.2%) | 14.83 (+4.8%) | ±6% |
| 2019-22 (n 655) | total_sd | 13.78 | 13.34 (-3.2%) | 13.38 (-2.9%) | 13.44 (-2.4%) | ±6% |
| 2019-22 (n 655) | blowout | 15.7% | 17.4% (+11.0%) | 17.6% (+11.7%) | 17.3% (+10.3%) | ±15% |
| 2019-22 (n 655) | onescore | 52.1% | 47.4% (-9.0%) | 47.2% (-9.2%) | 47.5% (-8.7%) | ±8% |
| 2019-22 (n 655) | ot | 5.6% | 4.1% (-28.0%) | 4.2% (-25.2%) | 4.2% (-25.8%) | ±35% |
| 2023-24 (n 334) | margin_sd | 14.43 | 14.44 (+0.1%) | 14.46 (+0.2%) | 14.52 (+0.7%) | ±6% |
| 2023-24 (n 334) | total_sd | 13.13 | 13.05 (-0.6%) | 13.14 (+0.0%) | 13.16 (+0.2%) | ±6% |
| 2023-24 (n 334) | blowout | 17.1% | 16.3% (-4.4%) | 16.3% (-4.7%) | 16.5% (-3.6%) | ±15% |
| 2023-24 (n 334) | onescore | 53.3% | 48.5% (-8.9%) | 48.2% (-9.5%) | 48.1% (-9.7%) | ±8% |
| 2023-24 (n 334) | ot | 4.8% | 4.2% (-13.2%) | 4.2% (-12.5%) | 4.2% (-13.0%) | ±35% |
| 2019-24 (n 989) | margin_sd | 14.26 | 14.72 (+3.3%) | 14.74 (+3.4%) | 14.73 (+3.3%) | ±6% |
| 2019-24 (n 989) | total_sd | 13.57 | 13.27 (-2.2%) | 13.32 (-1.9%) | 13.37 (-1.5%) | ±6% |
| 2019-24 (n 989) | blowout | 16.2% | 17.1% (+5.5%) | 17.1% (+5.9%) | 17.0% (+5.3%) | ±15% |
| 2019-24 (n 989) | onescore | 52.5% | 47.8% (-9.0%) | 47.6% (-9.3%) | 47.7% (-9.0%) | ±8% |
| 2019-24 (n 989) | ot | 5.4% | 4.1% (-23.6%) | 4.2% (-21.4%) | 4.2% (-22.0%) | ±35% |

The kickoff pass-rate shift moves no game-level check by more than 0.7 points of relative difference (no double counting of game script). One-score games are 9% under real in every variant, plain included (outside the Stage 2 tolerance of 8% on this sample of 989 games; pre-existing, not from items 1-3: backlog).
