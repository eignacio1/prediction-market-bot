# Session Handoff — 2026-12-30T18:00:14Z

<!-- session-meta
task_id: W187.4
tier: STANDARD
timestamp: 2026-12-30T18:00:14Z
commit: e66bea58
one_line_summary: W187.4: 24 game-line cells can learn nightly (OFF, PR #982); replay not tested; planted-loser noise bar fails
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1
gap_delta: none (no cell reached a scored look; 24 game-line cells joined to the nightly lesson, OFF; RESULT_W187_4.md)
pattern_sweep: "file se read as per-game noise": checked the player choices files (median about 0.22 a game implied) - not verified against their rows, unchanged. Exploratory write outside the fence (memory.py) fixed; test_exploratory_isolation covers the rest.
surface_delta: 0
travelled: down to every non-sealed game-line row in four sports; across by the family pooling player cells use; back up into the same nightly file; should next go to the player cells' own noise figure
-->

PR #982. Result: `12_EXPLORATORY/lines_learn_187/RESULT_W187_4.md`.

## RESULT
- 24 game-line cells join the 23 player cells in one nightly file. OFF behind `PM_FRESH_WORTH`.
- Replay, night by night from 2026-01-01 (`replay.json`): NBA 0 changed bets; NHL 12 changed bets, 1 answer, -$0.82 (90% -$3.21 to +$1.75). **Not tested.** Football not replayed (64 nights).
- Before / after, one row: BOS at TB 04-04, no bet to FADE; it lost $0.41.
- Noise (`noise.json`): honest 2c winner stays on 100%. **2c loser switched off within 60 nights: 0-2%, bar 90%, fails.** It stops being bet in 53-69%.
- As built, before A1, NHL looked "no worse" (+$11.86 on 184 bets) only because the error bar was several times too small.
- Memory, made-up 30,272-row ledger: 38.8 MB; estimate about 145 MB on the server, limit 250.

## METHODS
M4, M5, M10. Answers as of each row; starting worths refitted before the cut; game means, not rows; spread cells excluded by name and seal; three bets followed by hand (`hand.py`).
LIBRARY: M5 - a pooled or shrunk standard error is not per-observation noise; check se times root n against the rows before feeding a sequential test.

## TO RUN
1. `results_back_run` after the merge is on the box: proves peak memory under 250 MB and prints `line_rows_unanswered` by reason. No order.
No install. Switching `PM_FRESH_WORTH` on is not asked for here.

## OPEN FOR THE WINDOW
- A 2c leak on a line arm is not caught by the off switch. What protects the cell is the worth falling to zero. Decide whether that is enough before the switch goes on.
- Whether `PM_ONE_MACHINE` is on at the box decides how many line rows can be answered.
- Player cells' file noise may be understated too; a small block could check it.

## NOT VERIFIED
- No server ledger read; answerable share and server memory unmeasured.
- Six football cells have no past rows.
- Live momentum follows any price move; the past table needed the flat band.
- `test_asset_registry::test_off_is_written_as_false` is PRE-EXISTING: prepush says it fails on origin/main on this machine too; cause not checked (it passed when run directly under Python 3.11). prepush was run with `PYTHONDONTWRITEBYTECODE=1`: `test_copies` python-cache test fails on this Mac without it.
