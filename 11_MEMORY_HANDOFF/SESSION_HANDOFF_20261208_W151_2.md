# Session Handoff — 2026-12-08 (W151.2)

<!-- session-meta
task_id: W151.2
tier: STANDARD
timestamp: 2026-12-08T02:30:00Z
commit: see PR
one_line_summary: W151.2: paged twin + count-only read for H-EXEC-4 Look 3 (look_3_cut), 5 read-only box tasks, proved row for row (17 tests); B-201
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3 (H-EXEC-4 Look 3, 12-15, scorable: cut export never scored)
gap_delta: B-201 built; Look 3 real size still unmeasured
pattern_sweep: grep look_3_cut / fits_bridge_cap over src scripts tests -> only look_3_cut.py, exec_fills_export.py and their twins use the 52,000 cap; Look 2 closure imports none of the new files (test)
surface_delta: +5 read-only box tasks (look_3_count_read, look_3_cut_paged_p1..p4); nothing runs until filed
-->

## Strategic Decisions This Session
None.

## What was built
See `12_EXPLORATORY/edge_location/exec_fills/B201_W151_2.md`. look_3_cut.py exposes `cut_rows` / `pull` / `compose_header` (rows unchanged; header gains `use`). look_3_cut_paged.py pages the same rows (contiguous, 45 KB, sha256 per page, `plan_sha`); `--assemble` refuses on any missing, doubled, truncated, altered or mixed-plan page. look_3_count_read.py is counts and bytes only.

## TO RUN
- `look_3_count_read` after 2026-12-13 (window; outside 16Z-04Z). Its `use` / `run` fields name the tasks. If paged: run `look_3_cut_paged_p1..pN` back to back, score only through `scripts/look_3_cut_paged.py --assemble`.

## Notes
- Session claim not made: claim_session.sh refuses with unpushed commits (GG-419); no claim row exists for W151.2.
- Look 2 closure: no file in COMMON_RULES_W151 rule 2's list was changed; test_nothing_in_look_2s_closure_imports_the_look_3_scripts.
- Full local suite: 7,632 passed; 2 failures: one mine (ledger-read guard, fixed with a bounded-file marker), one flaky unrelated (test_generate_project_state, passes on rerun). 2 files uncollectable locally (tomllib on Python 3.9).

## NOT verified
Look 3's real size (only the box can say); the real venue pull; that the new scripts are deployed on the box.
