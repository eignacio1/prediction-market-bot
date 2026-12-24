# Session Handoff — 2026-12-24T01:02Z

<!-- session-meta
task_id: W176.6
tier: STANDARD
timestamp: 2026-12-24T01:02:43Z
commit: 67c58ca
one_line_summary: W176.6: one permit per demo order behind PM_ORDER_PERMIT (default off), props in exposure model, box replay
gg_touched: GG-2171
adr_touched: ADR-0081
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2 (and the C4 risk layer)
gap_delta: none (nothing runs on the box yet)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one read-only box task key; one switch, default off)
-->

## RESULT
Every wired order can carry PROVEN, MEASURING(test) or NONE (`12_EXPLORATORY/order_permit/RESULT_W176_6.md`; 22 tests in `tests/test_order_permit_w176.py`). Day one: no leaf is PROVEN (W173.7). The $5 per-game limit changes **no arm order**, because exempt LEAF-MAP-FWD covers them all.

Order paths: arm, props_arm, props_shape, engine_arm, ride wired (ride places nothing under `on`; GG-2008 stays open). scorer_rest: entry only, call pending (176.5's file). **Ungated:** `shadow_flat_stake`, `paper_trader` (GG-2171). Cancel canary: hand-run check, none.

## METHODS
Pure decide function, fail closed on bad input (M12); worst-1% dollars per game from measured links, unmeasured pairs fully linked against us (M8, M11); PROVEN only through the existing evidence gate (M4). Off is byte-identical by test.
LIBRARY: M8 - a ticket-count limit misses same-game links; cap the game's simulated worst 1%.

## TO RUN
1. `order_permit_replay_read` (read-only, outside 16Z-04Z): orders by permit and stream, worst 1% before/after, with and without the LEAF-MAP-FWD exemption.
2. Then set `PM_ORDER_PERMIT=log` in the demo override. No install.

## OPEN FOR THE WINDOW
- Remove LEAF-MAP-FWD's exemption? It would let the limit bite; H-EXEC-4 reads demo fills.
- Confirm the two block-set end dates (DECISION_LOG).
- Add the scorer_rest call; do not set `on` before it and a ruling on the ungated paths.
- ADR-0081 (per-game limit in C4) is PROPOSED.

## NOT VERIFIED
- Nothing ran on the box: replay, memory, per-order time (`check` re-reads every order log).
- Replay proven on one constructed row per stream only.
- Cancelled or unfilled resting orders count as open (errs toward withholding).
- engine_arm and shadow_flat_stake: no test file by name.
- Fails on origin/main too: `test_project_served_with_back_link_and_cached`, `test_a_broken_data_file_or_a_leftover_marker_is_refused`.
