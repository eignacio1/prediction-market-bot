# Session Handoff — 2026-12-25T00:28:08Z — W178.1

<!-- session-meta
task_id: W178.1
tier: STANDARD
timestamp: 2026-12-25T00:28:08Z
commit: 880b3ed
one_line_summary: W178.1: moving NBA team rating passes (-2.11 vs l25 -1.37 squared error); team_form.py ships OFF.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: NBA engine gains a tested in-season rating, not switched on: margin squared error -2.11 [-3.65, -0.64], 3,642 games (RESULT_W178_1.md)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
**Pass rule: PASS.** F-all -2.11 [-3.65, -0.64] on 3,642 games, below zero in 3/3 seasons; pilot `l25` -1.37. F-all ships, OFF. Paired against `l25`: -0.75 [-2.00, +0.51], not shown better. Luck-only -2.46 (not declared). Totals -16.46. **5-point change:** the rating reaches half in 14 games / 26.5 days, 7 games / 12 days with a trade jump; the applied shift (x0.445) tops out near 2.2 and never reaches 2.5. Source: `12_EXPLORATORY/nba_team_form/RESULT_W178_1.md`.

## METHODS
Scalar Kalman per team offence and defence on the engine residual, leave-one-season-out, one declared version (SPEC committed first). Checked M2 look-ahead and double counting, M10 reproduce first (both pilot numbers came back). Date-clustered bootstrap is written in run.py; the toolbox `cluster_bootstrap` agrees (-3.64, -0.55).

LIBRARY: M2 - a moving rating alone did not beat last-25 residuals; removing three-point luck is what added (about 1.3 of squared error). Fit coefficients here shrink a rating by about half.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- 178.4: use `team_form.shift` / `shift.csv.gz`; residual rows need the US game date.
- Luck-only against F-all would need a new pre-registration.

## NOT VERIFIED
- Live equality used event-store inputs in parser shape, not a 2025-26 ESPN payload (max gap 0.0003).
- Inferred trade dates not checked against a transaction list.
- Settings differ on the 2024-25 fold (coefficient 1.24 vs ~0.45) and sit at grid edges.
- No forward evidence.
