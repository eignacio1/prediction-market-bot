# Session Handoff — 2026-12-28T11:10Z

<!-- session-meta
task_id: W184.5
tier: STANDARD
timestamp: 2026-12-28T11:10:00Z
commit: 692e318f
one_line_summary: W184.5: market legs beat the sim on 2-3 leg NBA tickets, links add nothing measurable; log settles; switch OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B4 (parlay families logging)
gap_delta: none. B4 unchanged (no install); no connection metric raised
travelled: no cell, tree or sport decides differently with the switch OFF. NBA, NFL and NHL parlay log rows can carry buy/sell/pass from market legs and tested links (PM_PARLAY_LINKS_V2). Next: the demo quote path should save legs, and the same-ticket judge applies to NFL and NHL once a season of prop quotes exists.
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one switch, default OFF; no cron, service or workflow)
-->

## RESULT
Source: `12_EXPLORATORY/parlay_legs_184/RESULT_W184_5.md`, `score.json`.
- Log loss, multiplied / links / simulated game: 2 legs .56807 / .56797 / .57717 (26,995 tickets); 3 legs .48759 / .48758 / .49616 (18,280); 209 nights. Links beat the simulated game, **not** multiplying: bar not met.
- Public 4.2c: 2.0c (1.5 to 2.6) is those tickets' own legs priced low; 2.2c (-1.1 to 5.4) left. In-sample correction.
- Refit not accepted; links unchanged.
- Buy/sell, 2 legs, **modelled price**: sells +2.0c (0.3 to 3.7) on 1,884, all one suspect link; buys -0.5c (-3.6 to 2.7). Longshots 8+ (1,635 traded): sells -0.3c, buys 3 only.
- One night (02-01, 183 tickets): picks changed on 109. Claxton under rebounds + assists: buy before, sell after.

## METHODS
M6/M10: same tickets priced every way, built by a fixed rule, night as the unit; M4 pooling in the refit, fit to 01-31, judged after. Checked: power stated first, links from tickets people chose (tickets only check), late news, side choice, repeated players, leg error inside link gaps.

LIBRARY: M6 - split a joint-price gap into leg miss and link miss before refitting any link.

## TO RUN
None. `parlay_log_install` (operator approval by name, disk gate) is what would start collecting.

## OPEN FOR THE WINDOW
`combo_rfq_demo.py` should save legs and both prices (the only source of real 2-3 leg prices). Whether `PM_ONE_MACHINE_PLAYERS` goes on: market legs beat the sim here.

## NOT VERIFIED
Combo fee; any offered 2-3 leg price; settle and memory on the server; football and hockey links. Public results of the replayed night's tickets (after 11-01) were read to check settling; nothing fitted; public 8+ tickets read a second time. `test_asset_registry.py::test_off_is_written_as_false` fails on origin/main too.
