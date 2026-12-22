# Session Handoff — 2026-12-22T19:16:29Z

<!-- session-meta
task_id: W170.2
tier: MICRO
timestamp: 2026-12-22T19:16:29Z
commit: d8670b0
one_line_summary: W170.2: after fees Kalshi ladders gave 1 contradiction in 761 games, gone next snapshot; no arm
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: none
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT (EXPLORATORY)
761 games (NBA 317, NFL 103, NHL 341), 11-06 to 12-22, snapshots inside 24 h.
- After fees: 1 violation, NFL ml_spread (PIT at PHI, 11-22 event), +1.18c, depth unknown, re-priced -4.7c at the next snapshot. BH p=1.0.
- All other family pairs: zero net violations.
- Before fees: about 1c overlaps. NHL excl_ml 187 game-snapshots/37 games (132 of 161 persist to next, longest 400 min); NBA excl_ml 83/46 (27 of 72, 120 min).

Routing result: no candidate arm, no DESK entry. Hypothesis closed (W170.2, parked for R&D).
Per-pair table: `12_EXPLORATORY/structural_consistency/RESULT_W170_2.md`.

## METHODS
M6 (joint score implies each portfolio's floor, margin x total included), M3 (buy at ask, same run_ts, backfill fee), M4 (BH q=0.10, game-clustered sign-flip). A timing placebo shows the checker does fire when quotes come from different snapshots. Failure modes: sparse snapshots, thin NFL coverage.

## TO RUN
None.

## OPEN FOR THE WINDOW
Seals reading (DECISION_LOG 12-22): price-only check counted as outside the seals.

## NOT VERIFIED
Quote skew inside one run; depth for any violation; anything between 20-minute snapshots; NHL shootout goals in totals.
