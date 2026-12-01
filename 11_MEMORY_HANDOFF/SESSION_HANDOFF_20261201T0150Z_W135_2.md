# W135.2 handoff — PAM archetypes as candidate router splits (flag OFF)

<!-- session-meta
task_id: W135.2
tier: STANDARD
timestamp: 2026-12-01T05:35:00Z
commit: e113d34
one_line_summary: W135.2 merged (PR #649): PAM archetypes as candidate router splits for NBA, flag PM_PAM_SPLITS off, PREREG H-DEPTH-PAM-7.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) NBA, D6 layer 3
gap_delta: none (D5b NBA 2 agg/3 interp/11 applied of 17 before and after; distance_to_optimum.py on main vs branch, 2026-12-01)
pattern_sweep: grep read_text on ledger-like jsonl in new code -> load_pit tripped test_no_whole_file_ledger_reads; fixed (streamed), no other new hits
surface_delta: 0
-->
vision_pillar: DEPTH D5(b) NBA + D6 layer 3 (PAM as a candidate split, unjudged). surface_delta: +0 runtime (library + flag, default off). pattern_sweep: filter_supply only; no other adapter touched.

## Built
- `decision_trees/pam_splits.py`: one point-in-time adapter for any `pam/schema.py` record set. `filter_supply.py` calls it only under `PM_PAM_SPLITS` (default off).
- Candidates: SPREAD/GAME side mix, TOTAL/TEAMTOTAL total mix, PTS/REB/AST player x opponent. Registered in code, not `filter_splits.json`, so leaves are `untested` and move no arm.
- PREREG `12_EXPLORATORY/pam_splits/PREREG.md`, H-DEPTH-PAM-7. Judged n at 3c: 1,717 / 1,073 / 716 per leaf. Modal: NOT YET JUDGED through 2026-27.
- To let a leaf move an arm (W135.3): score it, add kept entries to `filter_splits.json`.

## Strategic Decisions This Session
None — implementation-only session (pre-registration H-DEPTH-PAM-7 committed, forward rows only).

## Closed at merge
- PR #649 merged on green CI (test + guard). Full local suite: 6547 passed, 2 failed; one was my load_pit whole-file read (fixed, CI green after), the other `test_generate_project_state` passed in isolation on branch and main (flaky under full run).
- D5(b) NBA unchanged (11 applied of 17): untested leaves are not "applied" until a scored kept entry exists. Expected.

## NOT verified
- No real NBA PIT records or roster/minutes provider exercised (synthetic only); every real leaf is `unknown` until wired. Judged-n rows/game and ICC are assumed grids.
- `tests/test_silent_arms_coverage.py` fails at collection (pre-existing, excluded from the full run).
- No VPS action.

## One thing pending
Wire a PIT roster/minutes provider into `FilterSupply(pam_inputs=)` and ship NBA PIT records to the box (window / W135.3).

## Resume
`scripts/new_session_worktree.sh "<slug>"` then read this file.
