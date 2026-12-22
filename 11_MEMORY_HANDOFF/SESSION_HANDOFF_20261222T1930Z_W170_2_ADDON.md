# Session Handoff — 2026-12-22T19:30:27Z

<!-- session-meta
task_id: W170.2
tier: MICRO
timestamp: 2026-12-22T19:30:27Z
commit: 5da4fdf
one_line_summary: W170.2 add-on: the one ladder violation never traded on the tape; PROOF scoreboard lists 74 hypotheses
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3
gap_delta: none (the scoreboard reports P3; it does not change it)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running components; +1 on-demand read key (proof_scoreboard_read)
-->

## RESULT
- **Trade prints (EXPLORATORY):** the one net violation (NFL ml_spread, +1.18c) could not be traded on the tape. Both legs at 1+ contract, paying after fees, printed 15.5 s apart at closest. No survivor, so no CONFIRM pre-registration or forward key. Source: `structural_consistency/RESULT_W170_2.md`, "Trade prints".
- **Scoreboard:** `scripts/proof_scoreboard.py`, 74 live / frozen / CONFIRM rows; 34 carry a next-look date, 42 a modal outcome (local run 12-22). Some listed look dates have passed and are flagged.

## METHODS
M3: a fill counts only if a taker bought each leg's side at that price. The scoreboard reads rows and status from HYPOTHESIS_DOCTRINE on each run; population, n needed, next look and modal outcome are copied by hand into its `FACTS` table. Game counters test `y` for presence only and are upper bounds.

## TO RUN
1. `proof_scoreboard_read`: fills "n so far" from the box ledgers. No install.

## OPEN FOR THE WINDOW
- **DESK modal outcomes added** (operator, 12-22 ~20:15Z, dated addenda in the three H-DESK PREREGs; scoreboard now 42 rows with one). They count as written before the first row only if PR #857 reaches main before 2026-12-23T00:00Z.
- `FACTS` goes stale when a pre-registration is added; a row without an entry shows as dashes.

## NOT VERIFIED
- `FACTS` entries were copied from grepped pre-registration lines and the doctrine, not from a full read of each file; "—" means not carried, not absent.
- The box run: memory under the 400M cap and "n so far" are unseen (no local shadow ledgers).
- P1 and P2 per cell stay in `distance_to_optimum.py`; the table does not restate them.
