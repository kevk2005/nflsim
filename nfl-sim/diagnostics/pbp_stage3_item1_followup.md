# Item 1 follow-up: known-out test of the replacement shares, item 1c (2026-12-05)

Supersedes the redistribution part of diagnostics/pbp_stage3_availability_screen.md (that report used the replacement shares).

## Replacement vs proportional (QB fixed) on known-out games

>     python -m nflsim.pbp_stage3.known_out
> 
> Games where a slot player was ruled Out / Doubtful on the final injury report and did not play. The backtests
> take such players out of the slots before ranking (processed/roles.parquet), so the redistribution rule never
> acts on them there. Here they are put back: roles.parquet + the ruled-out players, re-ranked by the walk-forward
> snap estimate (slots.build into a scratch folder), so he has the slot he would have had. Team-games kept: exactly
> one modelled slot player (RB1-2, WR1-3, TE1) inactive, and he is the ruled-out one; no in-game exits.
> 
> For the remaining players: predicted shares under (a) proportional with the QB share held fixed and (b) the
> replacement shares in [availability], scored on their actual touch counts given the team's actual total N with
> the item 2 predictive distribution, BetaBinomial(N, a s, a (1 - s)) ([share_noise] a per class; binomial where
> no a). This isolates the redistribution rule from game-script noise (the same in both). Per out type: log-lik and
> CRPS (touches) summed over the remaining players per team-game, difference (b) - (a) with its SE over
> team-games; mean share error of the main teammates. 2019-22 and 2023-24 apart (r fit on 2019-22 surprise
> inactives; these games were not used in that fit).
> """

Run on the item-1c slots (24 s). Two runs differ slightly in the RB rows (tie order in the augmented slot ranking: RB1 2019-22 CRPS +1.16 vs +1.17); the conclusion is the same.

| out | seasons | team-games | log-lik repl - prop (SE) | CRPS repl - prop, touches per team-game (SE) | main teammate share: actual / prop / repl |
|---|---|---:|---|---|---|
| RB1 | 2019-22 | 55 | -0.217 (0.373) | +1.1724 (0.5882) | RB2 carries: 0.508 / 0.560 / 0.432 |
| RB1 | 2023-24 | 34 | -0.204 (0.415) | +0.3174 (0.7723) | RB2 carries: 0.541 / 0.603 / 0.468 |
| RB2 | 2019-22 | 53 | -0.262 (0.328) | +0.4523 (0.5380) | RB1 carries: 0.625 / 0.675 / 0.575 |
| RB2 | 2023-24 | 31 | +0.035 (0.449) | +0.4309 (0.6170) | RB1 carries: 0.683 / 0.734 / 0.615 |
| WR | 2019-22 | 210 | -0.289 (0.113) | +0.2974 (0.1526) | WR1 targets: 0.242 / 0.248 / 0.225 |
| WR | 2023-24 | 104 | -0.093 (0.126) | +0.0899 (0.1782) | WR1 targets: 0.235 / 0.237 / 0.217 |
| TE | 2019-22 | 53 | -1.024 (0.244) | +1.2997 (0.3202) | WR1 targets: 0.219 / 0.231 / 0.205 |
| TE | 2023-24 | 40 | -0.037 (0.266) | +0.1462 (0.3832) | WR1 targets: 0.250 / 0.255 / 0.221 |

Rule (user 2026-12-05): keep r only if it beats proportional by more than 1 SE. RB1 / RB2: no win (CRPS worse, within 2 SE) -> proportional. WR / TE: replacement loses (2019-22 CRPS +0.30, SE 0.15; +1.30, SE 0.32) -> proportional as well. Config [availability] replace_used = false; the fitted r stay as a record. The main teammate gets less than proportional in reality too (RB2 0.51 vs 0.56 when RB1 is out), but replacement overshoots further.

## Item 1c: injury-exit games out of the snap history

Returning starters: players in RB1, WR1-3 or TE1 when they had an injury exit (2019-24) and their next active game the same season (203 return games). Rank = within his position. Mis-slotted = walk-forward rank differs from his actual snap rank in the return game.

| seasons | return games | mis-slotted before | after | demoted below his pre-exit rank: before | after | snap-share RMSE before | after |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-22 | 142 | 90 | 70 | 104 | 48 | 0.2491 | 0.2317 |
| 2023-24 | 61 | 41 | 36 | 51 | 18 | 0.2502 | 0.2610 |
| 2019-24 | 203 | 131 | 106 | 155 | 66 | 0.2494 | 0.2409 |

| seasons | active player-games | snap-share RMSE before | after | rank changed |
|---|---:|---:|---:|---:|
| 2019-22 | 24424 | 0.1678 | 0.1672 | 671 |
| 2023-24 | 12607 | 0.1589 | 0.1587 | 304 |

Adopted ([snap_slots] exits_out = true); stage3_roles rebuilt; [availability], [usage_calibration_av], [share_noise] refit on the new slots. The touch-share history (usage.Data) still includes exit games (backlog).

## Full model before vs after (plain_av_dir: availability + share noise; screen, 5 min 0 s for plain_av + plain_av_dir)

pre = replacement shares, old slots; now = proportional (QB fixed) + item-1c slots. The slot-based actuals change with the slots, so the comparison is not on identical targets.

| stat | seasons | bias plain / pre / now | VR | slope | CRPS now - pre (SE) |
|---|---|---|---|---|---|
| RB1_rush_att | 2019-22 | +0.17 / -0.18 / +0.01 | 2.05 / 0.92 / 0.87 | 0.91 / 0.94 / 0.94 | +0.0085 (0.0159) |
| RB1_rush_att | 2023-24 | -0.43 / -0.78 / -0.52 | 1.99 / 0.95 / 0.88 | 0.94 / 0.90 / 0.88 | -0.0066 (0.0365) |
| RB1_rush_yds | 2019-22 | +0.03 / -1.46 / -0.79 | 1.57 / 1.07 / 1.03 | 0.97 / 1.02 / 1.01 | +0.1001 (0.1057) |
| RB1_rush_yds | 2023-24 | -2.62 / -4.04 / -3.06 | 1.58 / 1.11 / 1.04 | 0.98 / 0.96 / 0.95 | -0.0981 (0.2897) |
| RB1_targets | 2019-22 | -0.01 / -0.11 / +0.02 | 1.75 / 1.07 / 0.99 | 1.01 / 0.99 / 0.95 | +0.0081 (0.0058) |
| RB1_targets | 2023-24 | +0.13 / +0.05 / +0.17 | 1.55 / 0.92 / 0.85 | 0.91 / 0.92 / 0.91 | +0.0048 (0.0069) |
| RB2_rush_att | 2019-22 | +0.14 / +0.13 / +0.45 | 3.15 / 1.06 / 0.92 | 1.06 / 1.10 / 1.04 | +0.0445 (0.0275) |
| RB2_rush_att | 2023-24 | +0.25 / +0.25 / +0.50 | 2.92 / 0.93 / 0.82 | 0.86 / 0.96 / 0.95 | +0.0232 (0.0352) |
| RB2_rush_yds | 2019-22 | +0.13 / +0.00 / +1.35 | 2.00 / 1.18 / 1.04 | 1.13 / 1.15 / 1.08 | +0.1113 (0.1240) |
| RB2_rush_yds | 2023-24 | +1.54 / +1.44 / +2.68 | 1.84 / 1.06 / 0.94 | 0.87 / 0.94 / 0.92 | +0.0310 (0.2881) |
| WR1_targets | 2019-22 | -0.11 / -0.28 / -0.07 | 1.65 / 0.99 / 0.93 | 0.80 / 0.79 / 0.81 | +0.0107 (0.0128) |
| WR1_targets | 2023-24 | +0.06 / -0.12 / +0.15 | 1.60 / 0.96 / 0.91 | 0.98 / 0.98 / 0.98 | +0.0386 (0.0250) |
| WR1_rec_yds | 2019-22 | +0.37 / -0.91 / +0.79 | 1.22 / 0.97 / 0.93 | 0.96 / 0.95 / 0.91 | +0.0418 (0.1320) |
| WR1_rec_yds | 2023-24 | +0.92 / -0.33 / +1.54 | 1.28 / 1.01 / 0.97 | 0.95 / 0.99 / 0.99 | +0.1164 (0.1696) |
| WR2_targets | 2019-22 | -0.05 / -0.12 / +0.06 | 1.71 / 1.00 / 0.93 | 0.97 / 0.95 / 0.90 | +0.0260 (0.0203) |
| WR2_targets | 2023-24 | +0.34 / +0.33 / +0.38 | 1.64 / 0.91 / 0.85 | 1.00 / 1.01 / 0.93 | +0.0070 (0.0213) |
| WR2_rec_yds | 2019-22 | +0.11 / -0.48 / +1.12 | 1.28 / 0.99 / 0.95 | 1.01 / 1.04 / 1.02 | +0.1477 (0.1852) |
| WR2_rec_yds | 2023-24 | +2.54 / +2.49 / +3.51 | 1.32 / 1.00 / 0.94 | 1.05 / 1.08 / 1.01 | -0.0606 (0.2785) |
| WR3_targets | 2019-22 | -0.06 / -0.00 / +0.05 | 2.27 / 1.17 / 1.06 | 0.94 / 0.97 / 1.03 | -0.0159 (0.0202) |
| WR3_targets | 2023-24 | +0.15 / +0.24 / +0.39 | 1.83 / 0.96 / 0.86 | 1.05 / 1.05 / 1.04 | -0.0066 (0.0258) |
| WR3_rec_yds | 2019-22 | -0.51 / -0.06 / +0.28 | 1.55 / 1.14 / 1.05 | 0.98 / 1.03 / 1.10 | -0.0251 (0.2500) |
| WR3_rec_yds | 2023-24 | -0.51 / +0.25 / +0.74 | 1.55 / 1.14 / 1.06 | 1.25 / 1.26 / 1.29 | +0.0191 (0.2383) |
| TE1_targets | 2019-22 | +0.20 / +0.20 / +0.36 | 1.56 / 0.96 / 0.90 | 0.91 / 0.92 / 0.89 | +0.0089 (0.0073) |
| TE1_targets | 2023-24 | +0.20 / +0.20 / +0.37 | 1.79 / 1.11 / 1.01 | 0.90 / 0.89 / 0.87 | -0.0064 (0.0175) |
| TE1_rec_yds | 2019-22 | -0.10 / -0.05 / +1.10 | 1.32 / 1.04 / 0.98 | 1.11 / 1.10 / 1.07 | +0.0117 (0.0609) |
| TE1_rec_yds | 2023-24 | -1.90 / -1.92 / -0.49 | 1.43 / 1.13 / 1.03 | 0.96 / 0.96 / 0.93 | -0.1604 (0.1556) |
| RB1_carry_share | 2019-22 | -0.00 / -0.02 / -0.01 | 4.44 / 0.99 / 0.93 | 0.95 / 0.97 / 0.97 | +0.0003 (0.0006) |
| RB1_carry_share | 2023-24 | -0.02 / -0.04 / -0.03 | 3.74 / 0.87 / 0.81 | 0.91 / 0.90 / 0.90 | +0.0006 (0.0011) |
| RB2_carry_share | 2019-22 | +0.01 / +0.01 / +0.02 | 3.99 / 1.04 / 0.89 | 1.03 / 1.06 / 1.01 | +0.0014 (0.0008) |
| RB2_carry_share | 2023-24 | +0.01 / +0.01 / +0.02 | 3.93 / 0.95 / 0.81 | 0.84 / 0.95 / 0.92 | +0.0009 (0.0010) |
| WR1_target_share | 2019-22 | -0.00 / -0.01 / -0.00 | 1.77 / 0.97 / 0.91 | 0.89 / 0.86 / 0.86 | +0.0003 (0.0004) |
| WR1_target_share | 2023-24 | -0.01 / -0.01 / -0.00 | 1.83 / 0.97 / 0.90 | 0.98 / 1.03 / 1.04 | +0.0003 (0.0006) |
| TE1_target_share | 2019-22 | +0.01 / +0.01 / +0.01 | 1.62 / 0.94 / 0.89 | 0.97 / 0.98 / 0.95 | +0.0004 (0.0002) |
| TE1_target_share | 2023-24 | +0.00 / +0.00 / +0.01 | 1.81 / 1.07 / 0.99 | 0.89 / 0.88 / 0.86 | -0.0001 (0.0005) |
| team_points | 2019-22 | +0.56 / +0.54 / +0.57 | 0.96 / 0.96 / 0.96 | 1.03 / 1.03 / 1.01 | +0.0133 (0.0177) |
| team_points | 2023-24 | +0.80 / +0.82 / +0.89 | 0.93 / 0.92 / 0.91 | 0.92 / 0.92 / 0.99 | +0.0010 (0.0238) |
| team_plays | 2019-22 | -0.77 / -0.77 / -0.79 | 1.15 / 1.15 / 1.16 | 0.89 / 0.87 / 0.87 | -0.0009 (0.0150) |
| team_plays | 2023-24 | +0.10 / +0.11 / +0.09 | 1.20 / 1.19 / 1.20 | 0.49 / 0.78 / 0.56 | +0.0461 (0.0233) |

CRPS now - pre: all within 1.5 SE except TE1 target share 2019-22 (+0.0004, SE 0.0002). Means move up for the modelled teammates (proportional gives them the out player's share): RB2 rush_att bias +0.45 / +0.50, TE1 targets +0.36 / +0.37, WR2 rec_yds +1.1 / +3.5. VRs 0.81-1.06 (slightly wide in places).
