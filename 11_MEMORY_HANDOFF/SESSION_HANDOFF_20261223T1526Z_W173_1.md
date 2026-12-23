# Session Handoff — 2026-12-23T15:26Z — W173.1

<!-- session-meta
task_id: W173.1
tier: MICRO
timestamp: 2026-12-23T15:26:00Z
commit: 5225ee7
one_line_summary: W173.1: NBA tree refit on 2025-26 arms no leaf; 0 bets on 421 held-out games; no factor split cleared
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: none
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
- Fit 884 games (to 02-28), judge 421 (03-01 to end of playoffs). **All 183 leaves NO BET**; 0 bets on judge. Primary per contract is
  undefined, so no detectable effect applies (`12_EXPLORATORY/tree_refit_nba/RESULT_W173_1.md`, `result_w173_1.json`).
- One arm on every judge row, net per contract: RIDE -2.7c, FADE -2.6c, FOLLOW -1.2c (-2.6 to +0.2).
- Serving map on the same rows: -0.09c per contract (-2.2 to +2.0), 1,736 rows in 39 leaves; disagreement 24%, never opposite.
- Factors: 0 of 1,026 cells cleared the flip rule. Hypothesis closed (DESK-NBA-REFIT, parked for R&D).
- Post-hoc: serving spread follow-the-move +9.2c on judge, -5.0c on fit. Not evidence.
- Calls: 3,600 of 3,600.

## METHODS
M1 shrinkage down a fixed leaf grid, M4 one primary, M5 paired replay. Checked: leaf armed on few games (20-game floor, set before the
fit; it changed nothing, no leaf had a positive bound at any count), factor stamped after the quote (none found), selection on volume
(rungs picked from a pre-game expected score instead), winner's curse (held-out judge, one look).
LIBRARY: M5 - a fit tree that bets nowhere has no detectable effect; pre-state the yardstick of one arm on every row as well (about ±1.3c here).

## TO RUN
Nothing. No box key, no install, no switch.

## OPEN FOR THE WINDOW
- No change proposed to the serving map. LEAF-MAP-FWD (frozen) already scores its leaves forward; this result suggests most NBA leaves
  will not clear there.

## NOT VERIFIED
- Official tip time for 4 of 1,319 games.
- The call cap left no candles for 827 of 3,939 spread, 832 of 3,954 total, 142 of 2,088 team-total and 43 of 1,319 winner tickers.
- A 24 h row's rung choice can use a game that ended after its quote.
- Fills and posting.
- Team totals: 57 fit games only (first listed 02-09).
- `rows_w173_1.csv.gz` was not regenerated after the last write-path edit (same data call, different gzip writer).
