# Session Handoff — 2026-12-23T17:20Z (W174.1)

<!-- session-meta
task_id: W174.1
tier: STANDARD
timestamp: 2026-12-23T17:20:00Z
commit: 382c670
one_line_summary: W174.1: pooled 3-sport game lines, no leaf passes at touch, resting or mid; evidence gate written, unwired
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: one hypothesis verdict (DESK-POOLED-STATE closed, parked for R&D; 12_EXPLORATORY/one_tree/RESULT_W174_1.md)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/one_tree/RESULT_W174_1.md`, `results.json`.
- Games: NBA 1,305, MLB 1,032, NFL 388 (2,725; 36,765 rows). NHL left out: raw files gone with their worktree.
- **No leaf passes** BH 10% on fit and stays positive on judge, at touch, resting or mid. Hypothesis "a state-only rule on game lines pays a taker" closed, parked for R&D.
- Bias at mid, ride, 6 h / last hour, 50-92c: -0.8c to +0.6c. All rows: ride -3.11c touch, -0.57c mid; fade -2.03c touch; resting adds 0.50c.
- Sports: no leaf-arm shows disagreement.
- Smallest effect it could have missed: 4.5c floored / 2.2c unfloored on the largest leaves (median 5.1 / 3.8). The block expected 1.5c.
- Gate on serving map (176 leaves with figures; spread not stored, tried 0.5 / 0.3 / 0.2): 0 pass.
- For the operator: on price and time alone, game lines are not worth more effort at the asking price.

## METHODS
M1 / M4 / M5 / M10: 12 leaves named first, seeded fit/judge split by game, game-clustered SE, BH 10%, Cochran's Q before pooling, input hashes and seed stored. Failure modes checked: leaves chosen after results (named in SPEC first), strikes counted as independent (clustered), all-winners leaf with no spread (floor), unlike sports pooled (Q test), winner rows stored in a flipped frame (aligned). The floor binds on every leaf-arm, so both versions are reported.

LIBRARY: M1 - the sqrt(q(1-q)/games) floor binds on every leaf when a game holds many strikes that offset; it halved the power here, so report the clustered SE beside it.

## TO RUN
Nothing. No box key, install or switch.

## OPEN FOR THE WINDOW
`evidence_gate.py` is wired to nothing. Wiring it into the serving map is a route change and touches the frozen LEAF-MAP-FWD / H-EXEC-4 tests.

## NOT VERIFIED
NHL; source files against Kalshi (only pooled rows against source files, 30/30); resting fills (W173.4's average saving, not a fill model); the gate has no live caller. Time definitions differ by sport (NFL "6 h" is 7.75 h). The 90% upper-bound readings are post hoc.
