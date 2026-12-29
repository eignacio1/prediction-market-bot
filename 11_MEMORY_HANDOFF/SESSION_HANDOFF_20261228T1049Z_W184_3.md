# Session Handoff — 20261228T1049Z — W184.3

<!-- session-meta
task_id: W184.3
tier: STANDARD
timestamp: 2026-12-28T10:49:56Z
commit: c3eb7c9a
one_line_summary: W184.3: resting a NO bid 4h out pays on NBA points and threes unders (+2.0c, +2.5c an order); switch OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2
gap_delta: none (replay on seen data: no order, no fill of ours; points unders +2.00c, threes unders +2.54c per order, RESULT_W184_3.md)
travelled: on the 12 April 2026 slate 60 of 122 NBA prop markets would rest a bid (points 38 of 39, threes 22 of 22) instead of no bet; nothing live changed; next: the board runner's shadow rows, then new games
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one default-OFF switch PM_RESTING_ARM; no cron, service or workflow)
-->

## RESULT
PR #962. `12_EXPLORATORY/resting_184/RESULT_W184_3.md`; inputs sha256 61752fab. NO bid 1c inside (spread 2c or more), 240 to 30 min before tip, per ORDER at worst place (unfilled = 0), held out by date:
- points under +2.00c [1.16, 2.86] (3,885 orders, 977 games, 74% fill); at the ask -6.04c.
- threes under +2.54c [1.42, 3.65] (2,099, 819, 63%); at the ask -5.19c.
- assists under +1.10c, rebounds under +0.72c: not passed (470, 422 games for 2c). Overs: nothing.
182.1's +1.59c a fill reproduces; it is +0.31c an order. 183.6's .04-.06c is consistent with join + 30 min. Both stand.
Answers changed: see travelled. LIVE: none.

## METHODS
M3, M5 (orders not sent), M4, M10. Unit is the order, so a low fill rate cannot hide. Checked: touch counted as fill, fills being the bad orders (they are worse, average still positive), setting chosen on scored games, many kinds (Holm), one half carrying it, thin prints (100+ contracts: +1.25c, +2.11c).

LIBRARY: M3 - score a resting order per order sent (unfilled = 0); a per-fill number can be five times the per-order one.

## TO RUN
Nothing on the box.

## OPEN FOR THE WINDOW
- `board_draws/challenger.py` (unowned this wave): wrap `prop_decision` with `arm_costs.resting.with_rest`; without it the switch does nothing.
- The shared choice format has no rest-at-price field.
- CONNECTION_MAP "proven gains switched on" is now 7 of 20 (new asset, off).

## NOT VERIFIED
2026-27 games, any live or demo order, queue place and fill size, price reaction to our bid. Only the strike nearest each player's season mean. Season already read. Points second half +0.91c, March -0.4c. Kinds do not borrow a neighbour's number; no fill feeds these rows back yet. `tests/test_asset_registry.py::test_off_is_written_as_false` fails on origin/main too (PRE-EXISTING).
