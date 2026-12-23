# Session Handoff — 2026-12-23T04:06Z — W172.6

<!-- session-meta
task_id: W172.6
tier: STANDARD
timestamp: 2026-12-23T04:06:00Z
commit: aa9c5ba
one_line_summary: W172.6: Kalshi fees dated from the exchange, one fee in src/, order-log failures loud; 6 gaps resolved
gg_touched: GG-2167, GG-755, GG-402, GG-675, GG-2024, GG-2065
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1, E2 inputs (fee and order record)
gap_delta: none measured; fee_multiplier now matches Kalshi's endpoint (280-series table, fetched 2026-12-23T02:45Z, RESULT_W172_6.md)
pattern_sweep: inline fee formulas in src/ all moved to quant/money.py (AST test); about 20 hand-written formulas left in scripts/, mostly one-off studies (RESULT_W172_6.md)
surface_delta: 0
-->

## RESULT
`12_EXPLORATORY/fees_exact/RESULT_W172_6.md`, commit aa9c5ba.
- Maker fee we charged 0: 107 series (NBA/NFL/NHL game lines, multi-game combos), 0.44c a contract at 50c.
- MLB: 13 series taker 0.875c to 1.75c; KXMLBGAME maker also 0.22c to 0.44c. The 0.5 rate applied only 08-07 to 12-14.
- KXNEXTIRANLEADER taker 1.75c to 0.
- To restate if relied on: placement brief "today net / fill" (All +0.075, NBA +0.081; lower bounds can cross zero). No other checked conclusion changes.
- Frozen/registered tests unchanged: fixtures in `tests/test_w172_6_fees.py`, `tests/test_longshot_bias.py`.
- Gaps resolved: the six above.

## METHODS
M3: table rebuilt from the exchange endpoint, dated by trade time; unlisted series counted, never zero. M9: a test per failure (write, cancel, partial read). COMMON_RULES 7 search: SEC fee-pilot spec supports effective-dated rows; audit-log write sources (vendor docs) support loud failure and bounded retry; nothing found on pagination.

## TO RUN
1. `fill_join_read`: fill join with the dated fee.
2. `d6_read`: end-to-end trace counts from the complete fill join.
No installs.

## OPEN FOR THE WINDOW
- Pinned scorers charge MLB 0.5; pre-registrations say "exact taker fee". Decide pin or dated amendment before the first 2027 MLB forward row (H-DESK-LATE-MLB-1, MLB leaves in retro_route and pot-of-gold).
- H-EXEC-4: a game-line maker fill with no reported fee is charged 0, not 0.44c.
- Run `scripts/refresh_kalshi_fees.py --check` at wave close.
- `tests/test_placement_join.py` and `tests/test_placement_model.py` expectations changed on purpose (NBA maker fee).

## NOT VERIFIED
- Demo fills' charged fee against the table; in-play overrides; the combo maker formula.
- Dashboard page not viewed; the box cancel retry not seen on the box.
- Trade dates behind the MLB rows of line_moves / market_calibration.
- `forward_entry_cost` maker column is not pinned.
- Pre-existing on main: `test_generate_project_state` cached case (socket timeout) and `test_distance_to_optimum::test_other_rows_are_unchanged_by_the_prize_row`.
