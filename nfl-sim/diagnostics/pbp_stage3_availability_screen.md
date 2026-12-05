# Stage 3 next item 1: non-QB availability, screen re-measure (2026-12-05)

plain = the current Stage 3 model; plain_av_prop = plain + availability with proportional redistribution; plain_av = availability with replacement redistribution (the candidate). Both availability variants use the COVID-out rates and [usage_calibration_av]. Control + QB-change team-games (QB-change group: the changed side only), 200 sims per game, common seeds, cached screen anchors. Runtime plain 5 min 3 s (earlier, cached); plain_av_prop + plain_av 5 min 4 s.

## Fit (2019-22; 2023-24 check)

COVID-list player-games (weekly rosters R59, that week or the next) left out of the fits: 161 in 2019-22 (89 inactive, 2 exits), none in 2023-24. P(exit) per game at 63 team plays.

| group | exit hazard x 1e4: 2019-22 all -> COVID out | 2023-24 | live (2019-24 w/o 2021) | P(exit) per game | P(inactive / no status): 2019-22 all -> COVID out | 2023-24 | live |
|---|---|---:|---:|---|---|---:|---:|
| RB | 5.49 -> 5.42 | 4.60 | 5.16 | 0.034 -> 0.034 (live 0.032) | 0.0449 -> 0.0382 | 0.0282 | 0.0324 |
| WR | 4.52 -> 4.54 | 3.47 | 3.99 | 0.028 -> 0.028 (live 0.025) | 0.0370 -> 0.0310 | 0.0201 | 0.0258 |
| TE | 4.05 -> 4.07 | 2.78 | 3.59 | 0.025 -> 0.025 (live 0.022) | 0.0241 -> 0.0171 | 0.0101 | 0.0142 |

## Replacement redistribution (fit 2019-22, check 2023-24)

An out player's share x r goes to the next man up (RB -> RB3, WR -> WR4, TE -> TE2), the rest to everyone in proportion (his on-field weight the same way). r per group fit so the depth share of non-QB touches (all slots outside the QBs and RB1-2 / WR1-3 / TE1; carries + targets, touch weighted) in team-games with one slot player inactive at kickoff matches; r capped at 1.

| out | r | rows fit / check | depth share 2019-22: proportional / with r / actual | 2023-24: proportional / with r / actual |
|---|---:|---|---|---|
| RB1 | 0.179 | 134 / 50 | 0.254 / 0.316 / 0.316 | 0.250 / 0.322 / 0.299 |
| RB2 | 0.475 | 238 / 120 | 0.199 / 0.256 / 0.256 | 0.194 / 0.258 / 0.240 |
| WR | 0.629 | 424 / 210 | 0.179 / 0.224 / 0.224 | 0.175 / 0.221 / 0.204 |
| TE | 1.000 | 88 / 28 | 0.171 / 0.225 / 0.233 | 0.174 / 0.255 / 0.275 |
| RB (one r, not used) | 0.309 | 372 / 170 | 0.220 / 0.278 / 0.278 | 0.211 / 0.273 / 0.258 |

Questionable players: [q_active]. In-game exits about evenly spread over the first 60% of team plays. The backtests use [availability] (2019-22); [availability_live] is for a future forward tag only.

## Props and shares (plain -> plain_av_prop -> plain_av)

CRPS diff = mean per team-game of plain_av minus the other (negative = plain_av better), with its SE.

| stat | seasons | n | bias | VR | calib. slope | CRPS plain_av - plain (SE) | CRPS plain_av - plain_av_prop (SE) |
|---|---|---:|---|---|---|---|---|
| RB1_rush_att | 2019-22 | 983 | +0.172 -> +0.0247 -> -0.179 | 2.05 -> 1.16 -> 1.23 | 0.91 -> 0.95 -> 0.94 | -0.1049 (0.0407) | +0.0002 (0.0086) |
| RB1_rush_att | 2023-24 | 492 | -0.435 -> -0.52 -> -0.751 | 1.99 -> 1.15 -> 1.24 | 0.94 -> 0.91 -> 0.92 | -0.0220 (0.0496) | +0.0115 (0.0155) |
| RB1_rush_yds | 2019-22 | 983 | +0.0345 -> -0.574 -> -1.43 | 1.57 -> 1.20 -> 1.25 | 0.97 -> 1.03 -> 1.02 | -0.3352 (0.1570) | +0.0469 (0.0497) |
| RB1_rush_yds | 2023-24 | 492 | -2.62 -> -2.93 -> -3.87 | 1.58 -> 1.22 -> 1.27 | 0.98 -> 0.98 -> 1.00 | -0.1479 (0.1954) | -0.0135 (0.0706) |
| RB1_targets | 2019-22 | 983 | -0.0107 -> +0.0204 -> -0.103 | 1.75 -> 1.33 -> 1.43 | 1.01 -> 0.96 -> 0.99 | -0.0156 (0.0099) | -0.0028 (0.0037) |
| RB1_targets | 2023-24 | 492 | +0.128 -> +0.169 -> +0.0455 | 1.55 -> 1.15 -> 1.24 | 0.91 -> 0.92 -> 0.93 | -0.0243 (0.0142) | +0.0012 (0.0049) |
| RB2_rush_att | 2019-22 | 981 | +0.138 -> +0.416 -> +0.167 | 3.15 -> 1.46 -> 1.83 | 1.06 -> 1.09 -> 1.11 | -0.1039 (0.0239) | -0.0009 (0.0087) |
| RB2_rush_att | 2023-24 | 488 | +0.252 -> +0.532 -> +0.274 | 2.92 -> 1.27 -> 1.60 | 0.86 -> 0.92 -> 0.97 | -0.1701 (0.0449) | -0.0027 (0.0124) |
| RB2_rush_yds | 2019-22 | 981 | +0.132 -> +1.25 -> +0.203 | 2.00 -> 1.39 -> 1.60 | 1.13 -> 1.14 -> 1.16 | -0.2382 (0.0985) | -0.0123 (0.0401) |
| RB2_rush_yds | 2023-24 | 488 | +1.54 -> +2.68 -> +1.67 | 1.84 -> 1.25 -> 1.42 | 0.87 -> 0.89 -> 0.93 | -0.4258 (0.1703) | -0.0767 (0.0472) |
| WR1_targets | 2019-22 | 983 | -0.113 -> -0.0901 -> -0.279 | 1.65 -> 1.13 -> 1.20 | 0.80 -> 0.77 -> 0.80 | -0.0149 (0.0155) | -0.0037 (0.0052) |
| WR1_targets | 2023-24 | 492 | +0.0558 -> +0.0907 -> -0.11 | 1.60 -> 1.07 -> 1.15 | 0.98 -> 0.97 -> 0.98 | -0.0426 (0.0236) | -0.0022 (0.0078) |
| WR1_rec_yds | 2019-22 | 983 | +0.37 -> +0.5 -> -0.992 | 1.22 -> 1.03 -> 1.08 | 0.96 -> 0.92 -> 0.94 | -0.0934 (0.1151) | -0.0532 (0.0472) |
| WR1_rec_yds | 2023-24 | 492 | +0.918 -> +1.23 -> -0.399 | 1.28 -> 1.06 -> 1.11 | 0.95 -> 0.99 -> 1.00 | -0.2685 (0.1738) | +0.0053 (0.0723) |
| WR2_targets | 2019-22 | 983 | -0.0474 -> +0.0587 -> -0.108 | 1.71 -> 1.20 -> 1.29 | 0.97 -> 0.93 -> 0.96 | -0.0247 (0.0129) | -0.0034 (0.0047) |
| WR2_targets | 2023-24 | 492 | +0.336 -> +0.469 -> +0.295 | 1.64 -> 1.13 -> 1.19 | 1.00 -> 1.00 -> 1.02 | -0.0505 (0.0220) | -0.0140 (0.0069) |
| WR2_rec_yds | 2019-22 | 983 | +0.114 -> +0.926 -> -0.433 | 1.28 -> 1.08 -> 1.13 | 1.01 -> 1.02 -> 1.03 | -0.2142 (0.0972) | -0.0200 (0.0449) |
| WR2_rec_yds | 2023-24 | 492 | +2.54 -> +3.5 -> +2.14 | 1.32 -> 1.09 -> 1.16 | 1.05 -> 1.07 -> 1.07 | -0.2963 (0.1703) | -0.0113 (0.0689) |
| WR3_targets | 2019-22 | 983 | -0.0647 -> +0.12 -> -0.0104 | 2.27 -> 1.62 -> 1.73 | 0.94 -> 0.94 -> 0.98 | -0.0503 (0.0111) | -0.0039 (0.0042) |
| WR3_targets | 2023-24 | 492 | +0.151 -> +0.382 -> +0.24 | 1.83 -> 1.32 -> 1.40 | 1.05 -> 1.02 -> 1.06 | -0.0422 (0.0141) | -0.0085 (0.0058) |
| WR3_rec_yds | 2019-22 | 983 | -0.509 -> +0.876 -> -0.163 | 1.55 -> 1.31 -> 1.38 | 0.98 -> 1.01 -> 1.04 | -0.3164 (0.0747) | -0.0114 (0.0357) |
| WR3_rec_yds | 2023-24 | 492 | -0.51 -> +1.22 -> +0.219 | 1.55 -> 1.32 -> 1.37 | 1.25 -> 1.16 -> 1.22 | -0.1512 (0.0955) | -0.0938 (0.0466) |
| TE1_targets | 2019-22 | 982 | +0.195 -> +0.35 -> +0.198 | 1.56 -> 1.20 -> 1.27 | 0.91 -> 0.90 -> 0.93 | -0.0324 (0.0101) | -0.0061 (0.0045) |
| TE1_targets | 2023-24 | 492 | +0.201 -> +0.376 -> +0.209 | 1.79 -> 1.36 -> 1.46 | 0.90 -> 0.87 -> 0.89 | -0.0197 (0.0162) | -0.0050 (0.0072) |
| TE1_rec_yds | 2019-22 | 982 | -0.102 -> +1.06 -> -0.0603 | 1.32 -> 1.14 -> 1.21 | 1.11 -> 1.08 -> 1.12 | -0.1594 (0.0697) | +0.0181 (0.0366) |
| TE1_rec_yds | 2023-24 | 492 | -1.9 -> -0.69 -> -1.84 | 1.43 -> 1.22 -> 1.31 | 0.96 -> 0.92 -> 0.94 | -0.0506 (0.1118) | +0.0246 (0.0530) |
| RB1_carry_share | 2019-22 | 983 | -0.00175 -> -0.00762 -> -0.0157 | 4.44 -> 1.41 -> 1.52 | 0.95 -> 0.98 -> 0.98 | -0.0070 (0.0018) | +0.0004 (0.0003) |
| RB1_carry_share | 2023-24 | 492 | -0.0222 -> -0.0253 -> -0.0348 | 3.74 -> 1.18 -> 1.31 | 0.91 -> 0.92 -> 0.91 | -0.0046 (0.0021) | +0.0014 (0.0007) |
| RB2_carry_share | 2019-22 | 981 | +0.00843 -> +0.0201 -> +0.01 | 3.99 -> 1.53 -> 1.97 | 1.03 -> 1.05 -> 1.08 | -0.0050 (0.0010) | -0.0003 (0.0004) |
| RB2_carry_share | 2023-24 | 488 | +0.0102 -> +0.0217 -> +0.011 | 3.93 -> 1.37 -> 1.77 | 0.84 -> 0.92 -> 0.96 | -0.0081 (0.0019) | -0.0005 (0.0005) |
| WR1_target_share | 2019-22 | 983 | -0.00313 -> -0.00223 -> -0.00812 | 1.77 -> 1.14 -> 1.21 | 0.89 -> 0.83 -> 0.86 | -0.0005 (0.0005) | +0.0000 (0.0002) |
| WR1_target_share | 2023-24 | 492 | -0.00772 -> -0.00671 -> -0.0127 | 1.83 -> 1.12 -> 1.22 | 0.98 -> 1.01 -> 1.02 | -0.0017 (0.0007) | +0.0005 (0.0002) |
| TE1_target_share | 2019-22 | 982 | +0.00566 -> +0.0104 -> +0.00572 | 1.62 -> 1.21 -> 1.29 | 0.97 -> 0.96 -> 0.99 | -0.0010 (0.0003) | -0.0002 (0.0001) |
| TE1_target_share | 2023-24 | 492 | +0.00142 -> +0.00676 -> +0.00174 | 1.81 -> 1.36 -> 1.46 | 0.89 -> 0.86 -> 0.88 | -0.0004 (0.0005) | +0.0000 (0.0002) |
| team_points | 2019-22 | 983 | +0.557 -> +0.585 -> +0.541 | 0.96 -> 0.96 -> 0.97 | 1.03 -> 1.02 -> 1.01 | +0.0098 (0.0117) | +0.0067 (0.0100) |
| team_points | 2023-24 | 492 | +0.803 -> +0.845 -> +0.808 | 0.93 -> 0.92 -> 0.92 | 0.92 -> 0.94 -> 0.95 | -0.0154 (0.0168) | -0.0008 (0.0129) |
| team_plays | 2019-22 | 983 | -0.774 -> -0.783 -> -0.78 | 1.15 -> 1.15 -> 1.16 | 0.89 -> 0.86 -> 0.84 | +0.0171 (0.0103) | -0.0006 (0.0081) |
| team_plays | 2023-24 | 492 | +0.101 -> +0.105 -> +0.108 | 1.20 -> 1.20 -> 1.21 | 0.49 -> 0.66 -> 0.58 | -0.0250 (0.0135) | +0.0269 (0.0124) |
| team_dropbacks | 2019-22 | 983 | -0.948 -> -0.958 -> -0.951 | 1.58 -> 1.59 -> 1.59 | 0.95 -> 0.93 -> 0.93 | +0.0105 (0.0098) | -0.0014 (0.0078) |
| team_dropbacks | 2023-24 | 492 | +0.0987 -> +0.0953 -> +0.0991 | 1.48 -> 1.47 -> 1.47 | 0.57 -> 0.59 -> 0.58 | -0.0042 (0.0138) | +0.0055 (0.0104) |
| team_designed_runs | 2019-22 | 983 | +0.174 -> +0.175 -> +0.171 | 1.15 -> 1.15 -> 1.15 | 0.94 -> 0.97 -> 0.95 | -0.0080 (0.0082) | +0.0098 (0.0063) |
| team_designed_runs | 2023-24 | 492 | +0.00274 -> +0.00995 -> +0.00886 | 1.11 -> 1.11 -> 1.10 | 0.89 -> 0.90 -> 0.92 | -0.0207 (0.0113) | -0.0043 (0.0100) |
| team_pass_yds | 2019-22 | 983 | -2.16 -> -2.14 -> -2.22 | 1.37 -> 1.35 -> 1.36 | 1.06 -> 1.08 -> 1.07 | -0.1026 (0.0820) | +0.0663 (0.0639) |
| team_pass_yds | 2023-24 | 492 | +4.5 -> +4.68 -> +4.51 | 1.27 -> 1.26 -> 1.27 | 0.80 -> 0.80 -> 0.79 | -0.0503 (0.1110) | +0.0289 (0.0905) |
| QB1_pass_yds | 2019-22 | 983 | -1.14 -> -1.1 -> -1.15 | 1.29 -> 1.28 -> 1.28 | 1.09 -> 1.11 -> 1.11 | -0.0571 (0.0862) | +0.0760 (0.0666) |
| QB1_pass_yds | 2023-24 | 492 | +3.52 -> +3.72 -> +3.57 | 1.20 -> 1.19 -> 1.19 | 0.89 -> 0.88 -> 0.90 | -0.0805 (0.1142) | -0.0569 (0.0952) |

Calibration slopes below 0.85 (plain_av): WR1_targets 2019-22 0.80

## Report item 3: availability and the RB carry-share gap (2019-24)

Affected = RB1 (walk-forward snap slot) was inactive or played under 35% of the snaps (most a teammate played: left early or lost the role), or RB2 was inactive (a normal RB2 often plays under 35%). Share of excess = the affected games' part of the total squared error beyond the sim variance.

| group | variant | stat | affected share of team-games | VR affected | VR normal | VR all | share of excess from affected |
|---|---|---|---:|---:|---:|---:|---:|
| control | plain | RB1_carry_share | 0.18 | 9.01 | 2.88 | 4.00 | 0.49 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.42 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.07 |
| control | plain | RB2_carry_share | 0.18 | 9.32 | 2.56 | 3.90 | 0.57 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.39 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.17 |
| control | plain | RB1_rush_att | 0.18 | 3.67 | 1.65 | 1.96 | 0.43 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.37 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.06 |
| control | plain | RB1_rush_yds | 0.18 | 2.09 | 1.53 | 1.62 | 0.28 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.18 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.10 |
| control | plain_av_prop | RB1_carry_share | 0.18 | 2.33 | 1.01 | 1.26 | 0.98 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.91 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.07 |
| control | plain_av_prop | RB2_carry_share | 0.18 | 2.83 | 1.10 | 1.47 | 0.83 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.61 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.22 |
| control | plain_av_prop | RB1_rush_att | 0.18 | 1.62 | 1.01 | 1.12 | 0.90 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.95 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | -0.05 |
| control | plain_av_prop | RB1_rush_yds | 0.18 | 1.35 | 1.21 | 1.23 | 0.25 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.15 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.09 |
| control | plain_av | RB1_carry_share | 0.18 | 2.55 | 1.09 | 1.36 | 0.78 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.68 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.10 |
| control | plain_av | RB2_carry_share | 0.18 | 3.65 | 1.41 | 1.91 | 0.65 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.50 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.15 |
| control | plain_av | RB1_rush_att | 0.18 | 1.76 | 1.08 | 1.19 | 0.65 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.61 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.04 |
| control | plain_av | RB1_rush_yds | 0.18 | 1.45 | 1.26 | 1.29 | 0.25 |
| | | of which RB1 out / < 35% | 0.12 | | | | 0.13 |
| | | of which RB2 inactive (RB1 played) | 0.06 | | | | 0.12 |
| QB-change | plain | RB1_carry_share | 0.24 | 10.34 | 2.54 | 4.45 | 0.66 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.55 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.11 |
| QB-change | plain | RB2_carry_share | 0.24 | 7.84 | 2.77 | 4.06 | 0.57 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.37 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.19 |
| QB-change | plain | RB1_rush_att | 0.24 | 4.23 | 1.54 | 2.10 | 0.61 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.51 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.10 |
| QB-change | plain | RB1_rush_yds | 0.24 | 2.16 | 1.33 | 1.51 | 0.48 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.30 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.18 |
| QB-change | plain_av_prop | RB1_carry_share | 0.24 | 3.03 | 0.90 | 1.43 | 1.17 |
| | | of which RB1 out / < 35% | 0.17 | | | | 1.04 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.14 |
| QB-change | plain_av_prop | RB2_carry_share | 0.24 | 2.51 | 1.12 | 1.48 | 0.82 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.53 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.28 |
| QB-change | plain_av_prop | RB1_rush_att | 0.24 | 2.10 | 0.94 | 1.20 | 1.24 |
| | | of which RB1 out / < 35% | 0.17 | | | | 1.11 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.13 |
| QB-change | plain_av_prop | RB1_rush_yds | 0.24 | 1.53 | 1.07 | 1.17 | 0.69 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.40 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.29 |
| QB-change | plain_av | RB1_carry_share | 0.24 | 3.32 | 1.00 | 1.56 | 1.00 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.83 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.16 |
| QB-change | plain_av | RB2_carry_share | 0.24 | 3.13 | 1.44 | 1.90 | 0.65 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.45 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.20 |
| QB-change | plain_av | RB1_rush_att | 0.24 | 2.25 | 1.01 | 1.28 | 0.97 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.82 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.15 |
| QB-change | plain_av | RB1_rush_yds | 0.24 | 1.61 | 1.11 | 1.22 | 0.60 |
| | | of which RB1 out / < 35% | 0.17 | | | | 0.31 |
| | | of which RB2 inactive (RB1 played) | 0.07 | | | | 0.28 |

## Teammates when a slot player was inactive (2019-24, team-games in the samples)

Mean of the teammate's stat: actual vs sim means. plain_av_prop = proportional, plain_av = replacement.

| out | teammate stat | n | actual | plain | plain_av_prop | plain_av |
|---|---|---:|---:|---:|---:|---:|
| RB1 | RB2_rush_att | 52 | 9.808 | 5.706 | 7.155 | 6.513 |
| RB1 | RB2_carry_share | 52 | 0.423 | 0.233 | 0.294 | 0.266 |
| RB1 | RB1_targets | 52 | 0.000 | 3.248 | 2.728 | 2.606 |
| RB2 | RB1_rush_att | 111 | 13.541 | 12.179 | 12.727 | 12.213 |
| RB2 | RB1_carry_share | 111 | 0.584 | 0.506 | 0.527 | 0.506 |
| WR1 | WR2_targets | 43 | 4.372 | 4.954 | 5.205 | 4.882 |
| WR1 | WR3_targets | 43 | 4.558 | 3.372 | 3.716 | 3.458 |
| WR1 | TE1_targets | 43 | 5.186 | 4.944 | 5.383 | 5.071 |
| WR2 | WR1_targets | 62 | 6.500 | 7.072 | 7.071 | 6.743 |
| WR2 | WR3_targets | 62 | 3.968 | 3.889 | 4.266 | 3.997 |
| WR3 | WR1_targets | 126 | 7.127 | 6.579 | 6.634 | 6.414 |
| WR3 | WR2_targets | 126 | 5.468 | 5.335 | 5.598 | 5.384 |
| TE1 | WR1_targets | 52 | 6.596 | 6.882 | 6.937 | 6.616 |
| TE1 | WR2_targets | 52 | 4.346 | 5.450 | 5.701 | 5.419 |
| TE1 | WR3_targets | 52 | 4.212 | 3.754 | 4.016 | 3.784 |

## Anytime TD (predicted vs actual by bin; * = beyond 1 SE)

- RB1 2019-22 plain: Brier 0.2250, mean 0.419 vs 0.377; 0.1: 0.17/0.15, 0.2: 0.26/0.15*, 0.3: 0.35/0.32*, 0.4: 0.44/0.42, 0.5: 0.54/0.52, 0.6: 0.63/0.42*
  - RB1 2019-22 plain_av: Brier 0.2245, mean 0.402 vs 0.377; 0.1: 0.18/0.14, 0.2: 0.26/0.21*, 0.3: 0.35/0.32*, 0.4: 0.44/0.43, 0.5: 0.53/0.52, 0.6: 0.62/0.53
- RB1 2023-24 plain: Brier 0.2327, mean 0.407 vs 0.404; 0.2: 0.26/0.25, 0.3: 0.35/0.34, 0.4: 0.45/0.46, 0.5: 0.53/0.54
  - RB1 2023-24 plain_av: Brier 0.2303, mean 0.390 vs 0.404; 0.1: 0.15/0.07, 0.2: 0.26/0.29, 0.3: 0.35/0.37, 0.4: 0.44/0.44, 0.5: 0.54/0.60
- RB2 2019-22 plain: Brier 0.1429, mean 0.219 vs 0.180; 0.0: 0.07/0.07, 0.1: 0.15/0.12*, 0.2: 0.24/0.21*, 0.3: 0.34/0.25*, 0.4: 0.43/0.44
  - RB2 2019-22 plain_av: Brier 0.1426, mean 0.216 vs 0.180; 0.0: 0.07/0.08, 0.1: 0.15/0.12*, 0.2: 0.25/0.19*, 0.3: 0.34/0.31, 0.4: 0.43/0.38
- RB2 2023-24 plain: Brier 0.1204, mean 0.201 vs 0.145; 0.0: 0.07/0.05, 0.1: 0.15/0.07*, 0.2: 0.24/0.22, 0.3: 0.34/0.20*
  - RB2 2023-24 plain_av: Brier 0.1202, mean 0.200 vs 0.145; 0.0: 0.07/0.06, 0.1: 0.15/0.08*, 0.2: 0.24/0.17*, 0.3: 0.34/0.31
- WR1 2019-22 plain: Brier 0.2014, mean 0.301 vs 0.300; 0.1: 0.17/0.15, 0.2: 0.25/0.25, 0.3: 0.34/0.35, 0.4: 0.44/0.45, 0.5: 0.54/0.48
  - WR1 2019-22 plain_av: Brier 0.2007, mean 0.292 vs 0.300; 0.1: 0.17/0.17, 0.2: 0.25/0.26, 0.3: 0.34/0.35, 0.4: 0.44/0.47, 0.5: 0.54/0.52
- WR1 2023-24 plain: Brier 0.1981, mean 0.285 vs 0.289; 0.1: 0.17/0.21, 0.2: 0.25/0.24, 0.3: 0.34/0.35, 0.4: 0.43/0.37
  - WR1 2023-24 plain_av: Brier 0.1975, mean 0.274 vs 0.289; 0.1: 0.16/0.18, 0.2: 0.25/0.25, 0.3: 0.34/0.38, 0.4: 0.43/0.43
- TE1 2019-22 plain: Brier 0.1515, mean 0.183 vs 0.198; 0.0: 0.07/0.09, 0.1: 0.15/0.16, 0.2: 0.24/0.26, 0.3: 0.34/0.31, 0.4: 0.44/0.50
  - TE1 2019-22 plain_av: Brier 0.1511, mean 0.183 vs 0.198; 0.0: 0.07/0.08, 0.1: 0.15/0.15, 0.2: 0.24/0.29*, 0.3: 0.34/0.33, 0.4: 0.43/0.39
- TE1 2023-24 plain: Brier 0.1473, mean 0.179 vs 0.183; 0.0: 0.08/0.12*, 0.1: 0.15/0.17, 0.2: 0.24/0.22, 0.3: 0.33/0.19*
  - TE1 2023-24 plain_av: Brier 0.1462, mean 0.177 vs 0.183; 0.0: 0.07/0.14*, 0.1: 0.15/0.14, 0.2: 0.24/0.26, 0.3: 0.34/0.27
