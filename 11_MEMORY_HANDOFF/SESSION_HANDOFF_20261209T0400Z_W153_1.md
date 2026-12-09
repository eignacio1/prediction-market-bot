# Session Handoff - 2026-12-09

<!-- session-meta
task_id: W153.1
tier: STANDARD
timestamp: 2026-12-09T04:00:00Z
commit: see PR
one_line_summary: W153.1: #760 rebased and landed; demo_cancel_sweeper read path 162.7 -> 37.7 MB, live_v2 103.1 -> 91.5 MB, same output on fixtures
gg_touched: GG-2060
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (memory gate: evening hourly minimum >= 250 MB)
gap_delta: GG-2060 stays OPEN (Mac fixture only; closes on box evidence from mem_sample_read)
pattern_sweep: every caller of pending_cancels / sweep_overdue enumerated (sweeper, shadow_flat_stake, run_props_arm_orders, tests); all get the same dict
surface_delta: 0 (no cron, service, install or switch)
-->

# W153.1 handoff - memory gate: #760, demo_cancel_sweeper, live_v2

**Built ON by default, with fallbacks; no flag.** Mac fixtures, py3.9, ru_maxrss. Box RSS NOT verified.

## 1. #760 (W152.1)
Rebased onto main (conflict only in DECISION_LOG: kept both rows, no marker left), pushed, marked ready. Main's guard tests (D13 flip, 02dbd70) came with the rebase. Equality gates re-run after the rebase: tests/test_w152_1_nhl_precompute.py + test_w152_1_live_v2_frozen.py, 11 passed (order replay golden, precomputed == computed, rows/status digests). The single-instance lock (`run_nhl_shadow_staked`, flock on /tmp/run_nhl_shadow_staked.lock) is in the branch.

## 2. demo_cancel_sweeper (GG-2060)
Cause: `demo_fill_policy.pending_cancels` (called every 10 s by the sweeper, and by shadow_flat_stake / run_props_arm_orders) kept the full `cancel_scheduled` record of every order ever logged and filtered at the end. Fix: drop a record when its order is done, never keep one already done, and skip json.loads on lines with no `"cancel_` (cannot be a cancel event). Same set of records for any row order.
| | before | after |
|---|---|---|
| pending_cancels peak RSS, 116 MB log, 87,813 orders | 162.7 MB | **37.7 MB** |
| heap peak (tracemalloc) | 120.7 MB | 12.5 MB |
| import floor of the sweeper script | 23.7 | 23.7 |
Equality: returned dict sha256 identical before/after on the box-sized fixture (b25f770b...); tests/test_w153_1_pending_cancels.py compares to the pre-change reader (kept as tests/fixtures/mem_w151_1/pending_cancels_reference.py) on 25 shuffled logs (done before scheduled, scheduled twice, transient failures, torn lines). tests/test_demo_fill_policy.py + test_w131_2_box_memory.py pass. The cancels issued are the same orders in the same order (sweep_overdue iterates the same dict). Fixture: tests/fixtures/mem_w151_1/build_sweeper_fixture.py (synthetic rows, size from the box, 116.2 MB; the real share of cancel rows is not verified).
Files touched outside the block's list: `c5_execution/demo_fill_policy.py` (the cause lives there, not in the script). Not a rule-2 file (look_3_cut*, ab_read, exec_fills, look_1_run, exec_fills_export*, H-EXEC-4 PREREG untouched). The sweeper script itself is unchanged.

## 3. live_v2
Cause of the remaining memory: pandas floor 71 MB (not removable without rewriting live.py / ratings.py, not mine) plus `load_history` decoding the season-long box store every run (+27 MB). Fix: `window_history(raw)` persists the ~2,500-row table the prices read (parquet + stamp sidecar, same stamp as the frozen fit), loads it when the stamp matches, falls back to `load_history` otherwise (stale, corrupt, read-only store).
| | before | after |
|---|---|---|
| live_v2 run, season-sized fixture, file present | 103.1 MB | **91.5 MB** |
| rows.jsonl sha | fb25ea90... | fb25ea90... (identical, fit+write run and load runs) |
Target <= 90 MB: MISSED by 1.5 MB. Floor: pandas 71.1 + imports 3.4. tests/test_w153_1_live_v2_window.py (frame equality, stale store, corrupt file) + test_w152_1_live_v2_frozen.py pass.

## TO RUN (window)
- `mem_sample_read` after two evening slates (window): per-process minima for run_nhl_shadow_staked, nba_engine.live_v2, demo_cancel_sweeper; the gate is every hourly minimum >= 250 MB (>= 280 MB for logging keys).
- After deploy, first live_v2 run writes `history_v2_window.parquet` beside the raw store; check `logs` for it once.
## Not verified
Box evening minima; box RSS of any of the three (Mac numbers); the box log's mix of event rows (fixture is synthetic); that nothing writes into the NBA store between runs (a changing stamp rebuilds each run and loses the live_v2 saving). The memory gate is not shown met.

## Strategic Decisions This Session
None — implementation-only session (no operator decision). Judgment call logged in DECISION_LOG: GG-2060 left OPEN on Mac-fixture evidence.

## One thing pending
Window: `mem_sample_read` after two evening slates; compare the three processes' minima to the 250 / 280 MB gate. Paper bet count vs G6: not re-checked this close-out (see live governance scan).
## Resume
`git fetch origin && git log origin/main --oneline -5`; read this file, then `04_EXECUTION/BOX_TASKS/results/` newest `mem_sample_read`.
