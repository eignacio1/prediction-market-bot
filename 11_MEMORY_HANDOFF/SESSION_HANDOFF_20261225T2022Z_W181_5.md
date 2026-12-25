# Session Handoff — 2026-12-25T20:22Z — W181.5

<!-- session-meta
task_id: W181.5
tier: STANDARD
timestamp: 2026-12-25T20:22:00Z
commit: 056ec78
one_line_summary: W181.5: near-start runner for T2 and T3 built and replayed on NBA (challenger only, not installed); box unmeasured
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1H, B3, RUNNING
gap_delta: none (nothing installed; T3 reachable cells still 0 of 17, RESULT_W181_5.md)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running (+1 registry entry, PAUSED)
-->

## RESULT
`12_EXPLORATORY/near_start_181/RESULT_W181_5.md`. The block's "challenge about 135 MB" does not reproduce: box read 176-180 MB on 12-25
(136.5-137.1 on 12-24).
- Replay of 12-23 (15 NBA games, real quotes, synthetic draws): 76 firings, 8,039 rows, 0 errors, nothing left in temp. Every game has a
  T2 row; 11 have T3 rows, 4 a written reason (3 full machine, 1 missing file, both thrown in).
- One-game challenge: 145 MB on the Mac against 211 MB reading the whole day's quotes; rows byte-identical (`scripts/w181_5_near_start_measure.py`). Under 100 MB was
  not reached. Runner itself 18 MB.
- NBA with a changed report re-simulates: 232-252 MB expected (box produce steps), over the 200 MB bar.

## METHODS
M9: measure by step, filter the quote file to one game, one sport and one game at a time, nothing starts under 280 MB. M12: one row end to
end, then thrown failures (torn file, lost file, failed quote pass, full machine). M3: news status on every row; never "none" unless a
source was read. Checked beyond that: a shared `flock -n` lock would have skipped the morning run silently, hence a 15-minute quiet window
and an 8-minute budget.
LIBRARY: M9 - a new job on a `flock -n` lock can starve the job it shares it with; lay out the start minutes against it before choosing a lock.

## TO RUN
1. `board_near_start_install` (operator approval by name; refuses if any minute of the last 24h was under 280 MB; 12-23 low was 185).
   Proves box memory and T2/T3 rows on live quotes. Then `board_near_start_install_readback`. Undo: `board_near_start_uninstall`.

## OPEN FOR THE WINDOW
- The install.
- `PM_BOARD_GAME_QUOTES=on` on the morning lines (default OFF): without it T2 has no move since the morning.
- Whether the NBA late reprice needs a gate above 280 MB.
- The same one-game quote filter would shrink the morning challenger; not applied.
- Shared test edited: `tests/test_box_tasks.py` (two new writer task names).

## NOT VERIFIED
Nothing ran on the box. No live Kalshi pass (0 of 60 calls). NFL and NHL not replayed. Late reprice not run as a real child. Box news feeds
not read. Prepush ran with its test time limit raised: this Mac's load average was 70-128 and the stock 1200 s ran out.
Replay and measure tools moved to `scripts/` after their runs (folder rule); not re-run since, nor after main's new switches.
