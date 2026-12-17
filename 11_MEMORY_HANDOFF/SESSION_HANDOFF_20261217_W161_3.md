<!-- session-meta
task_id: W161.3
tier: STANDARD
timestamp: 2026-12-17T04:35:00Z
commit: 1120b36
one_line_summary: W161.3: board-draws producer + store prune + challenger ledger v2/board mode built and CI-green (PR #803); box runs pending merge
gg_touched: GG-2090
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, BREADTH
gap_measure: D6, B4
gap_delta: none (nothing installed or run on the box; D6 and B4 move only after the window installs)
pattern_sweep: as_of datetime vs str and mixed int/str period-key sort checked across store.py, NHL and NFL adapters -> store.save fixed; two whole-file reads annotated ledger-read-ok
surface_delta: 0 running (+2 paused registry entries, +5 box allowlist keys)
-->
# W161.3 handoff: the one board-draws producer

**Trigger:** operator close. **PR #803** (CI green, mergeable, NOT merged: the window merges). Branch `session/20261217T013314Z-w161-3-board-producer`.

## Strategic Decisions This Session
None — implementation-only. (Added `box_sources.py` to the allowed readers in `tests/test_w142_3_matchup_book_v3.py`; window to confirm.)

## What changed
- `board_draws/producers.py` (NBA/NHL/NFL, MLB idle), `box_sources.py` (NBA/NFL loaders; NHL skips `nhl_inputs_not_on_box`), `scripts/board_draws_produce.py`, `store.py` (prune, 3-day retention, ISO as_of, period-key sort fix), `challenger.py` v2 + board mode (cap 4000 rows/run), `run_board_challenger.py --board`, 5 box keys, 2 paused registry entries, GG-2090. 28 new tests; CI green.
- Fixture bytes/game: NBA 139 KB, NFL 849 KB, NHL 58 KB. Box RSS/seconds: not measured.

## One thing pending
Window merges #803, then files the TO RUN tasks (outside 16Z-04Z, one per push): `board_draws_nba_dry`, `board_draws_nfl_dry`, `board_draws_nhl_dry`, `board_draws_scratch_run`, `board_draws_scratch_challenger`. Then install (one green evening): cron 21:20Z producer `--sport nba --prune`, 21:50Z challenger `--board --sport nba` (PM_BOARD_CHALLENGER=on).

## Not verified
NBA/NFL box loaders on real data, archive row field names, Kalshi `/events` shape, box memory, 161.2 anchor integration (absent), Kalshi tie/OT rules. No session claim row was made at start (no claim_session.sh run).

**Resume:** `git fetch && git log origin/main --oneline | grep W161.3`; read this file; start at GG-2090 for the NHL input build.
