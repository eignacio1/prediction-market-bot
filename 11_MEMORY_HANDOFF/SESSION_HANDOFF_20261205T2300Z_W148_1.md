# Session Handoff — 2026-12-05T23:00Z (W148.1)

<!-- session-meta
task_id: W148.1
tier: STANDARD
timestamp: 2026-12-05T23:00:00Z
commit: e0b8f61
one_line_summary: W148.1: earned-leaf taker demo orders (cross to the far touch) built OFF behind PM_EARNED_LEAF_TAKER; refuses before Look 2; ab_read drops them; no live order placed (PR #739 merged)
gg_touched: GG-2061, GG-2062, GG-2063 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1/E2 on the earned leaf (order path exists; E1 stays 0 until the window turns it on after Look 2)
gap_delta: none (built OFF, no fill)
pattern_sweep: placement-tag drop checked in both A/B consumers (ab_read.look_3_cut, read_ab); other pooling reader is join.model_records (GG-2061, Look 2 closure, not edited)
surface_delta: 0 (one module, no cron/service/box task)
-->

## Strategic Decisions This Session
None by the operator. Build parameter flagged: 20 s taker order lifetime (PREREG silent; alternative 60 s). Logged in DECISION_LOG.

## What changed
- `decision_trees/earned_leaf_taker.py`, one guarded call in `arm_orders.act`, `ab_read` exclusion, commented switch in `deploy/demo_fill.env`, `TAKER_W148_1.md`, 39 tests.
- OFF proof: 40-row replay byte-identical to a golden recorded on origin/main's old code. ON: only the leaf's 4 RIDE rows change.
- **ON alone places nothing:** the NFL per-leaf withholding has no switch and returns first (GG-2063). The 12-08 flip needs a leaf-scoped lift, the switch, a deploy.
- Refuses before 2026-12-08T10:00Z in code. GG-2061 join.py `cancel_60s` mislabel (after Look 2). GG-2062 CLV-at-fill not wired.

## NOT verified
No live order: fills, fee charged, touch depth, and the real mid-gap rule on leaf rows are unmeasured. `box deploy_truth_read` not yet run for the merge.

## One thing pending
Window: after Look 2 (12-08 10:00Z) leaf-scope the withholding lift, enable the switch, deploy, run `deploy_truth_read` and `arm_funnel_read`.

Resume: read `12_EXPLORATORY/earned_leaf/TAKER_W148_1.md`.
