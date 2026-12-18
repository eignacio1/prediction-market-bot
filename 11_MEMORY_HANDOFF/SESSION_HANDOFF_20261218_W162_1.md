<!-- session-meta
task_id: W162.1
tier: STANDARD
timestamp: 2026-12-18T17:00:00Z
one_line_summary: W162.1: all five Wave 161 PRs conflict-free and CI-green or running (#803 #805 #806 #807 + new #812 for 161.2); engine-acceptance code and box keys built; NO box run yet (needs the merges), so no engine table.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1 (nothing scored)
gap_delta: none; the engine acceptance has not run
pattern_sweep: PRICE_ARCHIVE readers not on io_jsonl: quotes.py, coverage.py fixed (tests/test_w119_4_readers.py); exploratory writes through safe_out / no subprocess / no __import__: joint_structure/*, board_anchor/* fixed (tests/test_exploratory_isolation.py)
surface_delta: 0 running (+2 box allowlist keys, report-only)
-->
# W162.1 handoff — Wave 161 landed-ready, engine acceptance staged

**Last reviewed:** 2026-12-18. Kelly 0, challenger only, nothing installed.

## PRs (the window merges; a merge to main is also what triggers a box request)
| PR | block | state | what I fixed |
|---|---|---|---|
| #805 | 161.1 | green | main merged in (DECISION_LOG: kept both rows). **Merge first.** |
| #803 | 161.3 | green | guard failure was a stale GG arm index: regenerated |
| #806 | 161.4 | green | 10 exploratory-isolation test failures (writes not through `safe_out`, `__import__`) + stale index. Merge after #805 (both edit `board_draws_nba.py`); if main then conflicts, merge main in |
| #807 | 161.5 | CI running at write time | was CONFLICTING twice: took W162.4's FINAL anchored PREREGs over the 161.5 drafts, kept the H-BOARD-FAM-1 row beside W162.4's rows |
| #812 | 161.2 + 162.1 | CI re-running | new PR for 161.2 (had none). First CI failed: `quotes.py` / `coverage.py` read PRICE_ARCHIVE off `io_jsonl`; fixed |
Local full suite: NOT completed on any branch (Python 3.9 here: `tomllib` collection errors, one network-timeout test, and a 26 min run I stopped); targeted suites per branch passed, CI is the full-suite evidence.

## Built for the box run (on #812)
- `12_EXPLORATORY/board_anchor/engine_draws.py`: engine draws = W161.3 `producers.produce` over `box_sources` at decision = tip - 1 h; a producer skip is COUNTED (`skip_reasons`), never replaced by the stand-in.
- `acceptance.py`: `--draws engine --sport nba|nfl`, `--corr w161_4_nba_a` adds the corrected-joint draws as a second column (anchored_corr vs mid / vs anchored), per-day quote-cache clear, `maxrss_mb` fixed for Linux (was KB/1e6), `main(argv)`.
- `run_accept.py nba|nfl` (no subprocess: the fence forbids it) writes only `12_EXPLORATORY/board_anchor/box_out/`.
- Box keys `board_anchor_accept_nba`, `board_anchor_accept_nfl`: MemoryMax 400M (a cap from the stand-in's 466 MB; set the real one from the first measured `maxrss_mb`). 161.3's five keys were already in #803.

## TO RUN (window), in order, one request per push, outside 16Z-04Z, after #805 -> #803 -> #806 -> #807 -> #812 are on main and deployed
1. `board_draws_nba_dry`  2. `board_draws_nhl_dry`  3. `board_draws_nfl_dry`  4. `board_draws_scratch_run`  5. `board_draws_scratch_challenger`
6. `board_anchor_accept_nba`  7. `board_anchor_accept_nfl`
Then I (or the next block) write `12_EXPLORATORY/board_anchor/RESULT_W162_1.md`: engine table (anchored engine vs anchored stand-in vs mid vs raw) beside RESULT_W161_2's stand-in table. Expected: the engine shape does not beat a generic shape on liquid ladders; that routes the liquid ladders to the generic shape and closes nothing.
Install line (from #803's handoff, one green evening, memory gate >= 280 MB 00Z-07Z): cron 21:20Z producer `--sport nba --prune`, 21:50Z challenger `--board --sport nba` with `PM_BOARD_CHALLENGER=on`. Only after dry-run peak RSS is known.

## Not verified
Everything box-side: engine_draws against the real loaders (NBA rosters for pre-floor dates come from today's `box.json`, so expect many `no_roster` skips: the engine table may cover far fewer than 65 NBA games; that count is the first number to read), peak RSS, seconds, rows, the NHL event store start times (STRETCH not attempted: needs the store on the box). `acceptance.py` and `run_accept.py` were import-checked only, not run end to end (no archive locally). The 400M cap is a guess to be replaced by a measurement.
