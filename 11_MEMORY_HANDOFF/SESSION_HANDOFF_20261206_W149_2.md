# Session Handoff — 2026-12-06T22:20Z (W149.2)

<!-- session-meta
task_id: W149.2
tier: STANDARD
timestamp: 2026-12-06T22:20:00Z
commit: 2c844cc
one_line_summary: W149.2: PM_NFL_PER_LEAF_SCOPE (withhold_all | earned_leaf | lift_all) so the 12-08 flip is two env lines, not a code edit; ships commented/OFF; no order placed (PR #745 merged)
gg_touched: GG-2063 (fixed in code; flip pending 12-08)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1/E2 on the earned leaf (order path now switchable; E1 stays 0 until the window flips it after Look 2)
gap_delta: none (built OFF, no fill)
pattern_sweep: grep is_nfl_per_leaf / PM_NFL_PER_LEAF over src scripts tests deploy: only arm_orders.py and arm_funnel_read.py (reads the reason string, unchanged)
surface_delta: 0 (one commented env line, one reader script)
-->

## Strategic Decisions This Session
None — implementation of operator D13 (leaf only) and D14 (taker out of H-EXEC-4), both already logged by the window.

## What changed
- arm_orders.nfl_per_leaf_withheld + PM_NFL_PER_LEAF_SCOPE: unset = byte-identical to W148.1 golden; earned_leaf releases only the leaf's RIDE row and only with the taker on; lift_all = D3 as written, leaf still taker-only; all values = withhold_all before 2026-12-08T10:00Z.
- Files: arm_orders.py, deploy/demo_fill.env (commented), scripts/w149_2_scope_replay.py, tests/test_w149_2_nfl_scope.py, 12_EXPLORATORY/earned_leaf/FLIP_W149_2.md.
- Tests: 1,438 passed locally (selection); CI green. 2 local collection errors = tomllib missing on Python 3.9, pre-existing.
- Look 2 closure: arm_orders not imported by any reader (test pins it). deploy_truth_read: box HEAD = origin/main.

## NOT verified
No live/demo order (fake client/book); pol.decide mid-gap skip, caps, real book unexercised; 20 s taker lifetime still W148.1's flagged parameter.

## One thing pending
12-08 11:40Z window run per FLIP_W149_2.md (Look 2 read -> deploy -> deploy_truth_read -> both switches one step -> first-order readback). B-196 (code exclusion of taker orders from H-EXEC-4) must land before Look 3 (12-15).

## Resume
Read 12_EXPLORATORY/earned_leaf/FLIP_W149_2.md; stray-branch sweep named below if any.
