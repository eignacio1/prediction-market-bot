# W169.2 — DESK candidates to CONFIRM

<!-- session-meta
task_id: W169.2
tier: STANDARD
timestamp: 2026-12-22T05:55:00Z
commit: 3d119ba
one_line_summary: W169.2: 3 DESK timing tests pre-registered (PR #849, awaiting window merge); backfill add-on found no survivor
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1; DESK theses at CONFIRM
gap_delta: DESK timing tests at CONFIRM 0 -> 3 (on branch, II.10); P1 unchanged until a first look
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (2 read-only box keys; no cron, service or router change)
-->

## Strategic decisions
Two judgment calls, in DECISION_LOG, for the window to rule on: gate 1 read as paired net; row overlap with LEAF-MAP-FWD.

## Result (detail: 12_EXPLORATORY/desk_confirm/GATE1_AUDIT.md)
- 7 DESK-WHEN cells pass, grouped into H-DESK-MID-1 (first look 01-05), H-DESK-LATE-1 (01-05) and H-DESK-LATE-MLB-1 (04-27). Dates projected.
- Some passing cells still lose after waiting.
- Backfill add-on: no survivor; NHL puck line RIDE parked for R&D.

## Not verified
Leaf cells past the box log cut; scorer only on synthetic rows; no fill or depth evidence at the later quote.

## One thing pending
T-3521: window merges PR #849, freezes the PREREGs before 12-23 00:00Z, runs `desk_confirm_gate1_read` and `desk_confirm_read`.

## Resume
`gh pr view 849`, then this file.
