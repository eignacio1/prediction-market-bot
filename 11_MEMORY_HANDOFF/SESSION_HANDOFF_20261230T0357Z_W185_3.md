# Session Handoff — 2026-12-30T03:57Z

<!-- session-meta
task_id: W185.3
tier: STANDARD
timestamp: 2026-12-30T03:57:00Z
commit: c7d17a48
one_line_summary: W185.3: resting arm in NFL/NHL props and NBA totals - 0 of 20 kind-sides pass; lesson rows added, all passed false
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2
gap_delta: none (no kind passed; RESULT_W185_3.md)
travelled: down - no cell, tree or structure decides differently; across - this is the NBA-props test carried to NFL, NHL, NBA totals; back up - 76 rows in lessons/resting_other.jsonl
pattern_sweep: exploratory scripts writing outside safe_out - tests/test_exploratory_isolation.py over all of 12_EXPLORATORY passes; fixed 4 of this block's scripts
surface_delta: 0
-->

## RESULT
0 pass, 13 fail, 7 short of 20 kind-sides, 22,856 orders (`12_EXPLORATORY/resting_everywhere_185/RESULT_W185_3.md`, PR #972).
Closest: NFL receptions under +2.08c an order, lower bound +0.78c, corrected p 0.41, 145 games of 169 needed (24 short).
Short, games more needed: rushing under 123, passing under 928, passing over 378, NHL goals under 58, NBA total under 1,089, over 843.
Where people overpay: not found at the middle price (NFL yards and touchdown overs hit above it; receptions 2.1 points below). Buying at the ask lost everywhere.

## METHODS
M3, M4, M9, M10: 184.3's rule unchanged, declared and power stated before scoring, Holm over 20, date halves, settlement checked against box scores (592 of 592 agree).
LIBRARY: M4 - state power from games with a quote at the decision minute, not games listed (hockey props: about a third).

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- Receptions unders needs its own pre-registered look to read more games.
- Nothing calls `with_rest` yet (`board_draws/challenger.py`), as in 184.3.
- `scripts/prepush_check.py` calls `python3`; on this Mac that is 3.9, which fails `test_off_is_written_as_false` (no tomllib). Run it with `.venv311/bin` first on PATH.

## NOT VERIFIED
One season, one strike a player, team or game. No depth, queue or direction data. No 2026-27 game or order. 69 tests were cut by prepush's 60-file cap. CI not read.
