<!-- session-meta
task_id: W137.4
tier: STANDARD
timestamp: 2026-12-03T01:12:00Z
commit: f62c380
one_line_summary: W137.4 cut peak memory of settle (1.17 GiB to 183 MiB) and evidence weekly (1.13 GiB to 406 MiB) on fixtures; fix deployed, box not yet GREEN.
gg_touched: GG-2029, GG-2030
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: none
pattern_sweep: grep whole-file ledger reads in the two scripts (tests/test_no_whole_file_ledger_reads.py); only these two allowlist entries were in scope; demo_fill_forward_report.py (562 MB) seen, not fixed, needs its own block
surface_delta: 0
-->

# W137.4 handoff — box memory (GG-2014)
**Changed (PR #660, f62c380):** `run_nba_pregame_shadow_settle.py` streams cell files; `evidence/weekly.py` slims rows on load. 2 allowlist entries removed (settle `main` / `settle` read_text, 103 -> 101). Tests: `tests/test_w137_4_stream_memory.py`.
**Peak RSS (`/usr/bin/time -l`, synthetic fixtures: settle 233 MB of cell files, weekly 161 MB / 100k rows):** settle 1.17 GiB -> 183 MiB; weekly 1.13 GiB -> 406 MiB. Outputs byte-identical (weekly `state.json` at the same PYTHONHASHSEED; GG-2029).
**Deploy proof:** `deploy_truth_read` 20261203T0106Z showed box on fc5ad52b (predates merge); 20261203T0108Z shows f535e023 = origin/main, contains f62c380, deployed 01:08:59Z. CI was red on a pre-existing test (GG-2028, fixed in #661); merged on operator's go.
**mem_sample:** stem `20261203T0109Z_mem_sample_read`. No usable min since deploy (1-2 samples). Whole window min 23 MB (pre-fix). Not GREEN.
**Not verified:** real box peaks; whether the two scripts stay above the floor after a slate; weekly still ~406 MB on fixture. Open: GG-2029, GG-2030 (demo_fill_forward_report.py).
**Pending:** window does the GREEN read after the next slate. Resume: read `mem_sample_read` result, then GG-2030.
