# TD fix variant A: player goal-line lift (plan, written before any run; report only)

User 2026-12-09, decision 2: build variant A, report only; B on hold. Judged under props rule v2.4 (locked; not changed).
Evidence it rests on: `diagnostics/pbp_td_diagnosis.md` section 8. A player's pre-game goal-line lift predicts anytime TD
beyond the model: coefficient +0.25 (SE 0.10) on 2024-25, +0.11 (SE 0.19) on 2026 weeks 1-13.

## Change (variant token `_gla`, on top of the rule baseline `plain_av_dir_pm_gs4_cu12_tf`)
- **lift** per player and team-game, pre-game only: (inside-10 touches + 5) / (overall touch share x team inside-10
  touches + 5). The window is the previous season plus this season before the game, so lift = 1 with no history.
  Same definition as the diagnosis (`td_diag_report.lift_rows`); slots from the run's own snap-slot table.
- **multiplier** m = lift^beta on that player's slot share, for carries and targets, in the engine's two
  scoring-area buckets (2: inside the 5 or short yardage; 3: inside the 20). Each bucket row is then rescaled to its
  old total, so team totals and the untracked-slot rate don't move. The other buckets are untouched.
- **beta** is fit per split on that split's fit seasons only (F = s-3 .. s-1), from the baseline's F screens (QB-change
  and control games). It is the coefficient of log(lift) in a logistic regression of anytime TD (0/1) with the
  baseline's logit P as an offset. One number per split, written to `diagnostics/stage3/wf/<s>/fit/td_gla.json`.
  Nothing from season s or later enters it. The share multiplier uses beta as fitted; that maps a TD-odds effect onto
  a share effect (an approximation, stated).
- The variant's plan text mentioned a refit of the slot-class multiplier table. That isn't done here: it would be a
  second change, and one change at a time.

## Judged by
1. Props rule v2.4: baseline vs `_gla`, pooled 2024-25 plus each season, unchanged thresholds.
   **Plausible mechanisms, entered now, before the runs:** goal-line carries and targets move between slots, so
   RB1_rush_yds, RB2_rush_yds, TE1_rec and TE1_rec_yds. A screen hit on any of these fails.
2. Anytime-TD calibration by slot (report only): model P vs actual, and log loss, baseline vs `_gla`, on 2024-25.
3. 2026 weeks 1-13 split (fit 2023-25): final look only, never used to accept or reject.

## Runs (estimate)
Per split: the beta fit (seconds) plus one screen run (about 4-5 min; 285 games, 200 sims). 2024, 2025 and 2026: about
15 min in total. No server use; nothing live changes; no config file the live jobs read is touched.
