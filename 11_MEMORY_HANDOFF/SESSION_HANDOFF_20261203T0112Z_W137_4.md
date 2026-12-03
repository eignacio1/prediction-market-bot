<!-- session-meta
task_id: W137.4
tier: STANDARD
timestamp: 2026-12-03T01:12:00Z
commit: f62c380
one_line_summary: W137.4 cut peak memory of settle (1.17 GiB to 183 MiB) and evidence weekly (1.13 GiB to 406 MiB) on fixtures; fix deployed, box not yet GREEN.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: none
pattern_sweep: grep whole-file ledger reads in the two scripts (tests/test_no_whole_file_ledger_reads.py); only these two allowlist entries were in scope; demo_fill_forward_report.py (562 MB) seen, not fixed, needs its own block
surface_delta: 0
-->

# W137.4 handoff — cut peak memory of run_nba_pregame_shadow_settle.py and run_evidence_weekly.py (GG-2014)

Purpose: PLUMBING (box memory RED). No row or result change. Surface delta: 0 (no new component).

## What changed (PR #660, merge f62c380)
- `scripts/run_nba_pregame_shadow_settle.py`: streams each cell file and the settled file; keeps only the earliest row per (market_ticker, band) as a raw line (ties keep the earlier line, same order as `first_row_per_market`).
- `decision_trees/evidence/weekly.py`: `load_rows` keeps only the fields the look reads (`_slim`); feature blocks and reasons are dropped on load.
- Allowlist entries removed (2): `run_nba_pregame_shadow_settle.py::main::read_text`, `::settle::read_text` (103 -> 101 entries). The model-json read got `# ledger-read-ok`.
- Tests: `tests/test_w137_4_stream_memory.py` (4); ledger-read test passes.

## Peak before/after (`/usr/bin/time -l` max RSS, synthetic fixtures, same input both runs)
Inputs: settle = 3 NBA cell files of 90/70/58 MB (233 MB) + games and model JSON; weekly = 161 MB, 100k settled rows over 4 files + NHL raw/settled. Rows are ~1.2 KB.
| script | before | after |
|---|---|---|
| settle (first run) | 1.17 GiB | 183 MiB |
| settle (idempotent rerun) | 1.31 GiB | 176 MiB |
| weekly | 1.13 GiB | 406 MiB |
Byte-identity: settled output sha1 and stdout identical; weekly .json/.md identical; `state.json` identical at the same PYTHONHASHSEED (seed 0 6ab0b773.., seed 1 34691d83..).

## Deploy proof
- CI `test` on #660 was red on `test_w130_2_props_arm_orders::test_join_fill_partial_and_void_known_answer`, red on clean main too (fixed by GG-2028 / #661). Merged on operator's "finish up" after I reported it.
- `deploy_truth_read` 20261203T0106Z: box HEAD fc5ad52b, which predates the merge (deployed 01:04Z, merge 17:06 PT) — does NOT contain the fix.
- `deploy_truth_read` 20261203T0108Z: box HEAD f535e023 = origin/main, deployed 01:08:59Z, contains f62c380. t4-mlb and dashboard run HEAD code.

## mem_sample stem
`20261203T0109Z_mem_sample_read` (post-deploy). Min since the deploy: NOT a usable number — only 1-2 samples exist after 01:09Z (01:10Z hour min 174 MB). Whole-window min is still 23 MB at 12-02 11:28Z (pre-fix; top process then demo_fill_forward_report.py 562 MB), 127 samples under 250 MB. Not GREEN, not called GREEN. (A first mem_sample_read, 20261203T0107Z, ran before the box had the fix; ignore it.)

## What I did NOT verify
- Real box peaks: all numbers are synthetic fixtures; box data was not available locally.
- That the two scripts now stay under the floor on the box: no slate has run on the new code. The window does the GREEN read after the next slate.
- Weekly is still ~406 MB on the fixture; a further cut (build Obs per row / drop rows after dedupe) is untested.
- Other low-memory sources: demo_fill_forward_report.py (562 MB) was the top process at the 23 MB minimum, and hourly mins of 35-105 MB on 12-02 17-23Z are unexplained. Not in scope; needs its own block.
- Pre-existing: weekly `state.json` depends on PYTHONHASHSEED (last float digits). Not registered as a GG this session.
- Extra pushes: I used two deploy_truth_read and two mem_sample_read requests (the first of each predated the fix reaching the box), not one each.
