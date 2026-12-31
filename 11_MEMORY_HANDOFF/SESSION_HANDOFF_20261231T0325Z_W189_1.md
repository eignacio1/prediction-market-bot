# Session Handoff — 2026-12-31T03:25Z

<!-- session-meta
task_id: W189.1
tier: STANDARD
timestamp: 2026-12-31T03:25:00Z
commit: 18380fe1
one_line_summary: W189.1: 30 line cells log the shared game's lean and age (PM_GAME_PATH off); no pick or order changed
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6
gap_delta: none - built and off; 30 cells have the game path, no held-out net (12_EXPLORATORY/path_lines_189/RESULT_W189_1.md)
travelled: NBA, NFL, NHL line cells T1-T3 log one lean from one game; no tree, pick or order decides differently; baseball and nfl_game_total next need the socket to carry a reason
pattern_sweep: grep "our_price" src/ scripts/ tests/ for the team-total refusal -> one more consumer, scripts/results_back.py, now fills our price on NFL team totals
surface_delta: 0
-->

## RESULT
Part on, one saved night a sport (`run.py`): answered 1224/1224 NBA, 2292/2292 NFL, 312/312 NHL covered rows. 3c push moves the lean 41% / 46% / 81%. Game push (1 pt, 1 pt, 0.25 goal) 13% / 15% / 66%, 27 of 30 cells; NBA moneyline moved price only. **Picks moved 0** (leaves fixed at no bet). 0 contradictions; 20 of 20 by hand a sport. Today's fields identical over 4,626 rows; peak 92.7 MB off, 92.9 on. Out: nfl_game_total T1-T3 (total is Kalshi's). Age limit T1 9 h, T2/T3 12 h (`age.py`).
Shadow decisions changed: none.

## METHODS
M2: price from the shared draws, `quant.money.fee_rate` by series. M10: by-hand rows from raw arrays, ladder and winner identities, tests fail when the age limit or team-total change is undone. M9: age limit read from the archive, rule written first (SPEC). Failure modes checked: stale game answering silently; a covered cell no real row answers; our price moving with no lean.
LIBRARY: M2 - a lean can move while every pick stays fixed; count the two apart.

## TO RUN
1. `path_lines_dry_read`, outside 16Z-04Z: writes nothing. Proves answered rows, reasons, oldest game and peak memory on the server.

## OPEN FOR THE WINDOW
- With producers at 07:05Z and 14:30Z only, T1 rows after 23:30Z and T2/T3 rows after 02:30Z are refused as too old. The lead switch (188.1) or a later run fixes it.
- The socket calls covered cells only, so nfl_game_total and baseball rows carry no reason (798 NFL rows). `game_path/__init__.py` was not mine.
- `results_back` (running) picks up the NFL team-total price on its next run.

## NOT VERIFIED
- Nothing ran on the server; server age and memory unmeasured. Nothing graded on results.
- T3 age read from weekday 17:00-23:00Z; NFL T3 not measured. The night reuses one set of quotes for all bands, row time = game time + 1 h.
- I copied 507 MB of NFL play data into my `_raw/`, over the 300 MB limit, then removed my copy and linked it read-only.
