<!-- session-meta
task_id: W140.4
tier: STANDARD
timestamp: 2026-12-04T03:30:00Z
commit: dce1d78
one_line_summary: W140.4: whole-file-read detector now sees parameterized readers (309 found, 94 recurring); 2 ledger readers streamed, 31 marked bounded; recurring 94 -> 61; not deployed, box not read
gg_touched: GG-2034, GG-2014, GG-2030
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (B-149): recurring whole-log readers seen by the new detector
gap_delta: recurring entries 94 -> 61 (55 enforced, 6 exempt W140.1-3); box hourly minima after deploy: not read
pattern_sweep: whole-file read behind a path parameter; AST scan of src/ scripts/ (tests/test_no_param_ledger_reads.py) -> 309 entries, classified recurring / one-off by registry closure
surface_delta: 0
-->

# W140.4 handoff - the detector sees parameterized readers (PLUMBING, GG-2034, B-149)

## Detector change
`tests/test_no_param_ledger_reads.py` (new) + `tests/ledger_read_param_baseline.txt` (shrink-only, own growth test vs origin/main, every entry marked recurring / one-off). Flags whole-file reads behind a parameter, variable, glob loop, attribute or config subscript: `read_text/read_bytes/readlines/read()`, `json.load`, `pd.read_*`, `np.load*`, `list(f)`, unconditional listcomp over a file. Seek-then-read tails and `json.load(urlopen())` are not flagged. `EXEMPT` holds the files W140.1-3 own (15 paths): listed in the baseline, not enforced; remove them next batch. `tests/test_no_whole_file_ledger_reads.py` gained `flagged_calls` (behaviour unchanged) so hits are not counted twice.

## New hits, converted, before / after
309 entries / 354 reads found, **94 recurring**. After: 276 / 312, **61 recurring** (55 enforced). Converted (streamed, old-vs-new tests): `combo_rfq_demo.nightly_remaining` (daily RFQ ledger), `run_band_monitor.load_t4_ledger` (weekly). Marked `# ledger-read-ok: <why>` (31 entries): frozen models / maps / tables / schedule in git, /proc, PEM key, .env. Allowlist pruned: 0 (neither converted reader was on it). Details and the remaining 55 by class: BURN_DOWN.md W140.4.

## Largest left
Paper-portfolio JSON readers (9.6 MB local cache copy of the box's MLB T4 portfolio; weekly / MLB season): incremental state or an index, not streaming. Skipped as owned by 140.1-3: props shadow `load_tips`/`refresh`, `nba_ingest`, `nba_player_ingest`, `run_nfl_inplay_shadow.load_prev`, `coverage.d6_layers`.

## What I did NOT verify
- Step 3 (`mem_sample_read` after deploy) and `deploy_truth_read`: **not done** here; nothing merged or deployed by this session, so no per-hour minima since a deploy exist. Do not call the box GREEN.
- Nothing ran on the box; sizes are from a local cache copy or arithmetic. Static closure misses dynamic imports.
- Marked entries assume the path is the committed file.
- Local Python 3.11 env cannot collect some tests (pyarrow / numpy mismatch); the full suite result is in the PR's CI.
- The session claim push was rejected (concurrent push); the claim commit rides with this branch.

## Strategic Decisions This Session
None — implementation-only session.

## Pending / resume
CI: Test Suite run 47276137143 success (workflow_dispatch). After merge of PR #680: `deploy_truth_read`, then `mem_sample_read` after a slate (not done this session). Resume: read BURN_DOWN.md W140.4; batch 4 = paper-portfolio JSON readers, and un-exempt the W140.1-3 files.
