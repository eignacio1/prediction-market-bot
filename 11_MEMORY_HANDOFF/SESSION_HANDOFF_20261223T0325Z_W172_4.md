# Session Handoff — 2026-12-23T03:25Z

<!-- session-meta
task_id: W172.4
tier: MICRO
timestamp: 2026-12-23T03:25:00Z
commit: 01e6ce3
one_line_summary: W172.4: 64 live tests sorted (28 reach, 1 history, 27 need our rows, 8 park); late-entry saving is spread narrowing
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3
gap_delta: none
pattern_sweep: in-game quotes from the 3h start rule fixed in late_entry.py with /milestones; grep of src/ scripts/ 12_EXPLORATORY/*.py for expected_expiration with a 3h offset on one line found no other hit (multi-line uses not checked)
surface_delta: 0
-->

## RESULT
`12_EXPLORATORY/evidence_budget/` (BUDGET.md, RESULT_W172_4.md, late_entry.json). EXPLORATORY.
- Calls: REACHES 28, HISTORY 1 (EXP-043), NEEDS OUR ROWS 27, PARK 8 = 64.
- Recommend parking: H-INPLAY-NFL-1, EXP-NFLD1-001, EXP-041, H-DEPTH-NFL-COV-1, H-DEPTH-PAM-8, H-DEPTH-PAM-WR-1, H-DEPTH-NBA-S6, H-DEPTH-PAM-6. E12 marginal.
- Waiting saves (cents, favoured / other side):

| Hours to start | NBA | MLB |
|---|---|---|
| 24 to 6 | 8.68 / 7.60 (139 games) | 14.90 / 13.69 (235) |
| 6 to 2 | 2.36 / 1.71 (444) | 0.33 / 0.20 (441) |
| 2 to last | 1.70 / 1.72 (452) | 0.12 / 0.18 (461) |
| 6 to last | 4.02 / 3.52 (454) | 0.31 / 0.35 (447) |

Almost all of it is spread narrowing; price drift is near zero.
- Proposed (DRAFT): Q-A tight-book entry gate; Q-B does the mid move toward the engine. MLB 2027: M1-M3 in RESULT §4.

## METHODS
M4 and M5, game-clustered; M3 for spread by hours. Checked: rungs not counted as games, no assumed resting fills, frozen rows and outcomes unread. Not handled: 24h selection, no family correction.

## TO RUN
Nothing. No install.

## OPEN FOR THE WINDOW
- Freeze or drop Q-A / Q-B; check Q-B against router-v2 / LEAF-MAP-FWD frozen arms.
- "Expiration minus 3h" is wrong on many early-season NBA games; 172.1-172.3 should use milestones. `market_calibration/rows.parquet` agrees with milestones.
- EXP-045: ledger counts NBA games, its file says NFL.

## NOT VERIFIED
Box rows (none counted); ledger counts are ceilings; NHL/NFL late entry; 465/470 games, not 500 (call cap); proxy does not replace the H-DESK looks.
