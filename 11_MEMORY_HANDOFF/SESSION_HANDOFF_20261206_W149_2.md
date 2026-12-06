---
session: W149.2
date: 2026-12-06
one_line_summary: W149.2: PM_NFL_PER_LEAF_SCOPE (withhold_all | earned_leaf | lift_all) so the 12-08 flip is two env lines, not a code edit; ships commented/OFF; no order placed
vision_pillar: EXECUTION (E1/E2 on the earned leaf from 12-08)
gap_measure: GG-2063 (NFL per-leaf withholding had no switch)
surface_delta: 0 (one commented env line, one reader script)
pattern_sweep: grep PM_NFL_PER_LEAF / is_nfl_per_leaf over src scripts tests deploy: only arm_orders.py and arm_funnel_read.py (reads the reason string, unchanged)
---
**Done:** switch in `arm_orders.nfl_per_leaf_withheld`; unset = byte-identical to W148.1 golden; `earned_leaf` releases only the leaf's RIDE row and only with the taker on; `lift_all` = D3 as written, leaf still taker-only; every value = withhold_all before 2026-12-08T10:00Z (same reason, one refusal field). Operator D13 = leaf only → `earned_leaf`.
**Files:** arm_orders.py, deploy/demo_fill.env (commented line), scripts/w149_2_scope_replay.py, tests/test_w149_2_nfl_scope.py, 12_EXPLORATORY/earned_leaf/FLIP_W149_2.md (order, env lines, rollback, replay table, H-EXEC-4 population).
**Look 2 closure:** arm_orders is not imported by look_3_cut, ab_read, exec_fills_export, placement join / ab_read / fill_join, demo_fill_policy (test pins it).
**Tests:** 1,438 passed (arm / order / leaf / placement / demo / router / w14x selection). 2 collection errors (silent_arms_coverage, w143_5_disk_rate): `tomllib` missing on the local Python 3.9; same without this change; CI runs 3.11+.
**NOT verified:** no live/demo order placed (fake client and book); `pol.decide` mid-gap skip, exposure/day caps and a real book unexercised; taker lifetime 20 s is still W148.1's flagged parameter.
**Open for the window:** D14's code exclusion of taker orders from H-EXEC-4 (B-196) must land before Look 3 (12-15); until then taker orders placed from 12-08 would count in that read. Nav files (ACTIVE_QUEUE etc.) not edited here.
