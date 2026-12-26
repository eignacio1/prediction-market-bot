# Session Handoff — 2026-12-26T10:22Z

<!-- session-meta
task_id: W183.2
tier: STANDARD
timestamp: 2026-12-26T10:22:00Z
commit: 4a5bf74
one_line_summary: W183.2: 33 game-line cells learn together, logged OFF; bar not met, sharing beats no-bet prior in NHL only
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6 (cells wired end to end); choices that answer to our price
gap_delta: none. connection_map 20 of 365 before and after (scripts/connection_map.py); 0 of 200 choices change on a 3-point price move (RESULT_W183_2.md)
travelled: no cell, tree or sport decides differently; orders read the old router. 33 NBA/NFL/NHL game-line cells can log a second choice behind PM_ONE_MACHINE. Next: the thin cells named in the result, filled by 183.4's lessons.
pattern_sweep: three study scripts wrote outside safe_out(); tests/test_exploratory_isolation.py scans every 12_EXPLORATORY .py and passes
surface_delta: 0 (one switch, default OFF; no cron, service or workflow)
-->

## RESULT
Miss in cents on held-out whole games, sharing / alone / assume nothing (`12_EXPLORATORY/line_choices_183/judge.json`, `halves.json`): NBA 5.17 / 7.35 / 4.98, NFL 6.21 / 8.21 / 6.13, NHL 4.12 / 5.47 / 4.17. Sharing beat alone 40 of 40 halves in each; it beat nothing only in NHL, by 0.05c. Picks: 327 no bet, 3 ride (NHL totals T1-T3, a leaf that is all playoff games). Bar of 15% listening: **not met** (0 changed). Arm counts and one game a sport: `RESULT_W183_2.md`. Commit 4a5bf74, PR #959.

## METHODS
M4 partial pooling across sport, market, band and line, clustered by game; leaves and movement rule declared before scoring (`SPEC.md`). Checked: cells sharing games, leaves picked for their best arm, arms dropped from the table. Judged twice: the first run had 177 hockey games while the pull ran and kept no sport; the final run used 1,283 with the same design.

LIBRARY: M4 - score shared estimates against assuming nothing as well as against learning alone; here sharing always beat alone and mostly lost to nothing.

## TO RUN
None. No box key, no install. Turning `PM_ONE_MACHINE` on would only add log rows.

## OPEN FOR THE WINDOW
The NHL "no price of ours" leaf mixes playoffs with "no saved game"; live it would log ride on any such total. It should not carry a bet.

## NOT VERIFIED
Nothing run on the server; no live row with a real saved game; log-tail lookup on server-sized files; that the NBA margin price excluded its own game beyond reading its build; `gap_se` is declared, not measured. CI not read.
