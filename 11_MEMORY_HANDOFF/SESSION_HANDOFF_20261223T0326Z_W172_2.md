# Session Handoff — 2026-12-23T03:26Z — W172.2

<!-- session-meta
task_id: W172.2
tier: MICRO
timestamp: 2026-12-23T03:26:00Z
commit: b9c91d4
one_line_summary: W172.2 posted-price replay on real prints: undecided, 0 survivors; join about 0 a fill, about 2c better than taking
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2, E3
gap_delta: none
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
**undecided** (H-POST-1), `12_EXPLORATORY/posted_price/RESULT_W172_2.md`. 1,032 markets, 6,938 posts. Join, judge period, per fill: best
+0.6c [-0.9, +2.1] (fill 33%), worst -0.3c [-4.8, +4.4] (fill 7%). Post minus take per post +2.2c / +2.0c, with no signal. Worst-case
fills: mid 0.5c below our price after 5 minutes (picked off). Filled minus unfilled 0.0c best, -1.0c worst; fit worst -7.3c. Expected
filled one-contract posts a night: 420 worst to 1,379 best.

## METHODS
M3 (queue bounds, markouts), M5 (replay on prints), M4 (game-clustered 90%, BH 0.10). Checked: look-ahead (posts use only the quote at
posting; SPEC committed before the pull), taker direction against quotes (99% agree), one look, fit and judge split by date.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- DESK-HOW is the follow-up: post against take on trades an arm already wants. This block had no signal.
- Settling the pooled per-fill number needs months of new games; recording resting orders would show real queue position. Not proposed.
- 172.6: the fee table fix applies to every taker replay, MLB most.

## NOT VERIFIED
Real queue position and cancels; fee round-up to the cent; start times against actual tips; agreement with H-EDGE-4 market by market;
sample short of target (call cap); web sources read as search summaries.
