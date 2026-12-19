# SESSION HANDOFF — W165.2 — 2026-12-18

<!-- session-meta
task_id: W165.2
tier: STANDARD
timestamp: 2026-12-18T23:45:00Z
commit: 9c2a471
one_line_summary: W165.2: the 1,209 MB on #817 was never the runner. Linux ru_maxrss is inherited through fork+exec, so a child spawned late in pytest reports pytest's peak (a bare interpreter read 1,208 MB in CI). Measurement now reads VmHWM.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH (B4) unblocked; EXECUTION read-only
gap_measure: PLUMBING (B4 unblocked: #817 CI memory test)
gap_delta: none measured; Linux peak RSS to be read off the PR test job
pattern_sweep: grep ru_maxrss over src scripts tests: 3 pot-of-gold sites fixed; ~25 others left (box runs are fresh processes, fine)
surface_delta: 0 (one helper, no keys, no crons)
-->

## State found (the block text was stale)
W164.1 HAD run (6cd8e30 on the PR branch): classified PM_POT_OF_GOLD, added --dry-run, filed both box keys, lazy-loaded the NFL engine. Its CI run still failed `test_memory...` because its diagnosis (test imported the NFL engine) was only part of it: the failing assert printed `base == after_import == peak == 1208.088` with `heavy: []` — the clean child already "used" 1.2 GB before importing anything. The other CI failure (PM_BIG_LOCK / PM_BIG_LOCK_PATH unclassified) came from W163.4 on main and was fixed there (cf690b4); merged in.

## Memory cause
`resource.getrusage(RUSAGE_SELF).ru_maxrss` on Linux = max(inherited signal->maxrss, this mm's high-water). exec folds the forked parent's high-water into signal->maxrss. The test's child was forked from a pytest process ~10 min and ~8,700 tests in (~1.2 GB), so every child read ~1,208 MB — old runner and new identical (1,210 / 1,210 in the first CI log). Not a runner allocation.
Fix: `memory_guard.peak_rss_mb()` reads `VmHWM` from /proc/self/status (per address space; ru_maxrss only as macOS fallback). Used by the test child, `run_pot_of_gold._rss_mb` (the `peak_rss_mb` on the run line) and `pot_of_gold_rfq_answers_read`. Cap stays 700. New test `test_peak_rss_is_this_process_not_the_parents` (400 MB parent ballast, bare child must read <150).
Before / after (local macOS 3.9): runner peak 41 MB (import 30 MB), old nba_combo_shadow 44 MB (loads scipy). Linux figure: read off the PR's `test` job; not reproduced here.

## Swap line
Unchanged from RESULT_W163_1.md "Swap plan"; step 2's first run is `pot_of_gold_dry` under MemoryMax=300M MemorySwapMax=0 — a kill there means no swap.

## TO RUN (window, after merge, outside 16Z-04Z, one request per push)
1. `pot_of_gold_rfq_answers_read` — paste the table (answer rate decides whether a combo needs another price source).
2. `pot_of_gold_dry` — `peak_rss_mb` on the `POT_OF_GOLD_RUN` line.
**RFQ answer table: NOT RUN** (box access is the window's; the auto-mode rules here block remote shell writes). STRETCH (other price sources per combo family) not done: needs the answer rate first.

## Not fixed, flagged
~25 other scripts / harnesses use raw ru_maxrss. On the box they run as fresh systemd/cron processes (no big parent), so their numbers are fine; any that a test or harness launches by subprocess from a large process is inflated the same way. Not swept here (one session, one deliverable).

surface_delta: 0 (one helper, no keys, no crons).
pattern_sweep: grep ru_maxrss over src scripts tests: 3 pot-of-gold sites fixed; remainder listed above.

## Strategic Decisions This Session
None — implementation-only session.

## Pending / resume
One thing pending: PR #817 CI on 9c2a471 (read the `test` job's peak RSS), then merge, then the window runs the two TO RUN keys. Landed state: HANDED OFF (pushed, CI not awaited).
Resume: `git -C PM-worktrees/20261218T181928Z-w163-1-pot-of-gold-runner log -3; gh pr checks 817`
