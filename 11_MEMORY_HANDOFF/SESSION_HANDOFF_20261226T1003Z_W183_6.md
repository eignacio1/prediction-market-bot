# Session Handoff — 2026-12-26T10:03Z

<!-- session-meta
task_id: W183.6
tier: STANDARD
timestamp: 2026-12-26T10:03:00Z
commit: 68d053d
one_line_summary: W183.6: cost and fill by kind of bet measured; no good take changes; picks add only tiny resting bids; OFF (PR #956)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1
gap_delta: none - 0 of 5 order streams still change what a tree reads; cost and fill lessons now exist, nothing live reads them (12_EXPLORATORY/fills_back_183/RESULT_W183_6.md)
travelled: down - take cost, rest cost and fill for every sport, market and band the old map bets; across - 663 of 1,011 rows borrowed from neighbouring kinds; back up - not closed, a fill of ours changes no tree
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0 running (1 paused registry entry, fills_back nightly, not installed)
-->

**PR:** #956 (branch session/20261226T081916Z-w183-6-fills). Nothing switched on, installed or run on the box.

## RESULT
Taking cost, cents over mid after fee: NBA lines 1.9-2.9 (team total 4.7), NBA props 3.6-4.0, NFL 1.7-2.4, NHL 1.9-2.4. A bid resting 30 min fills 2-22% at the worst place in line (up to 92% best, NBA moneyline); demo fill: NBA 5.8%, NHL 1.3%, NFL 25.4%. Old map: no good take changes; NBA 12, NFL 10, NHL 12 "no bet" leaves become resting bids, plus 3 take->rest; NBA/NFL worth 0.04-0.06c an order on average, inside fit noise, so not a reason to bet. One NBA slate: bets 74 -> 99. Replaces W106.2's take cost and W174.1's flat 2.5c and +0.50c. Source: `results.json`, `picks.json`, `COSTS_ONE_PAGE.md`.

## METHODS
Game-clustered means with partial pooling to the parent kind (M3, M4); M5 on public trades. Checked: one-sided and wide books dropped and counted, demo kept apart, no outcome column loaded, thin kinds never stand alone.
LIBRARY: M5 - a resting order only scales value by fill, so a poor fill rate never removes a positive take; report what it adds in cents, not the count of changed picks.

## TO RUN
1. `fills_back_nightly_run`: one pass, writes nothing, gives peak memory.
2. `fills_back_install`: needs the operator's approval by name, after 1.

## OPEN FOR THE WINDOW
- The shared choices format has no take/rest field; `reprice` returns it beside the file.
- `.gitignore` ignores `*.jsonl`, so lessons files need `git add -f`; other blocks may have lost theirs silently.
- `tests/test_box_tasks.py` (not in my ownership) has two names added.

## NOT VERIFIED
The join against the exchange's counts was not re-run (demo rates copied from the 12-09 box read). Nightly job memory not measured. Queue position unobserved. MLB quotes thin. Prepush CLEAN (2267 passed); two files cannot collect on local Python and 121 tests were cut by prepush.
