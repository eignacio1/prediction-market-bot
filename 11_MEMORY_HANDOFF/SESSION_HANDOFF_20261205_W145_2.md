# Session Handoff — 2026-12-05 (W145.2)

<!-- session-meta
task_id: W145.2
tier: STANDARD
timestamp: 2026-12-05T08:40:00Z
commit: a942c3b
one_line_summary: W145.2: Look 3 cut at T_switch + A/B reader by ab_arm, two read-only box tasks (ab_read, look_3_cut); Look 2 imports untouched
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1, E3
gap_delta: none (nothing placed differently; no A/B order exists yet)
pattern_sweep: grep ab_arm / T_switch / placed_before_switch in src scripts tests -> only arm_orders (writer), placement_branch, and the two new readers
surface_delta: +2 read-only box tasks (ab_read, look_3_cut); no cron, no service
-->

## What changed
New `placement/ab_read.py` + read-only box tasks `ab_read` and `look_3_cut` (the cut export; T_switch from orders AND `exec_placement/SWITCH_REQUEST.md`, refuses on any mismatch, exit 2). `ab_read` = PREREG_W144_3_AB s2 (n gates per half per cell, BH over cells at n, NBA MODEL_FADE 2-6 h crossed judged at 310 contracts / 30 games). Look 2 files unedited (golden-hash test). 23 new tests pass; full suite passed.

## Strategic Decisions This Session
None — implementation-only. Interpretation to confirm: n gates bind per reported cell.

## Switch request (Earl, after Look 2, Tue 12-08 10:00Z)
Approve `PM_PLACEMENT_BRANCH=on` + `PM_PLACEMENT_T_SWITCH=<UTC>`; half the games cross on FADE/MODEL_FADE; demo, Kelly 0; more fills, worse net per fill. Window commits `SWITCH_REQUEST.md` (`T_switch: <same>`) in the same push.

## NOT verified
Neither task run on the box / real fills; no A/B order exists. Two tasks not one (box tasks take no args). Look 3 reads `look_3_cut` rows in place of `exec_fills_export`'s.

## CI / merge
PR #720 NOT merged: only red is skip ceiling (19 vs 18) from `test_w128_5_data_offload::test_run_outside_window_does_nothing`, which skips 09-15Z. Needs a GG.

## One thing pending
After 15:00Z: re-run CI, merge #720, run `deploy_truth_read` (follow-up task: merge #720).

## Resume
`gh pr view 720`; read this file.
