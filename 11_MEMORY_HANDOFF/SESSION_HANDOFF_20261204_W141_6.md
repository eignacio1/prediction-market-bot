<!-- session-meta
task_id: W141.6
tier: STANDARD
timestamp: 2026-12-04T08:00:00Z
commit: see PR #686 head
one_line_summary: W141.6: box sizes measured (state_sizes_read, merged #681); forward-report fill cache -> keyed store (fixture peak 0.12x), PARKED as draft PR #686; recurring baseline 61 -> 61; memory not read after a deploy; NOT GREEN
gg_touched: GG-2014, GG-2034, GG-2043
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (B-149): recurring whole-log readers; old allowlist 80 -> 79 entries; param baseline recurring 61 -> 61
gap_delta: allowlist -1 (demo_fill_forward_report::main); baseline 0; new box task state_sizes_read; GG-2043 opened
pattern_sweep: whole-document cache read + dumped every run; grep of src/ scripts/ tests/ deploy/ found one consumer of demo_fill_forward_cache.json (the report itself); thin_capture state has the same shape (GG-2043)
surface_delta: 0 (one read-only box task, one library module; no cron or service)
-->

# W141.6 handoff - box readers: measure first, convert the one the data points at (PLUMBING, B-149)

## Before / after
- Recurring readers, parametric baseline (W140.4's 61): **61 -> 61.** Old allowlist: 80 -> 79 entries (124 -> 123 reads). One reader converted, and it was not on the baseline.
- Per-hour minima since the W140.4 deploy: **not readable** (box HEAD 310097bb contains ea02270 per `deploy_truth_read` 07:23Z, but only ~20 min of samples post-date the 06:49Z restart). Pre-deploy picture is in BURN_DOWN.md W141.6. 12-04 01Z-04Z hours all >= 288 MB (one night).

## Done
1. Deploy check, `mem_sample_read` (07:09Z), new read-only box task `state_sizes_read` (PR #681, merged, deployed, run 07:25Z).
2. `demo_fill_forward_report` fill cache (30.7 MB, parsed and dumped whole daily; the top process in the 11Z minima: 670 / 562 / 334 MB) -> `src/prediction_market_bot/kv_jsonl.py`. Fixture peak 42.1 MB -> 5.2 MB. Old-vs-new tests in `tests/test_w141_6_kv_cache.py`.
3. BURN_DOWN.md W141.6: box sizes per recurring reader with a verdict each. GG-2043 registered (thin-capture state 30.7 MB, queue drains <= 24 markets a run).

## Parked, and why
Draft PR #686 (branch `session/w141-6-kv-cache-parked`): **not merged, not deployed.** The first run after deploy migrates the legacy cache once, and a revert after that re-fetches settled orders from the venue, so it should merge with a deploy plan: merge, `deploy_truth_read`, read the 11:25Z run's hour the next day.
Skipped as owned by W141.1-5: `evidence/weekly.load_state`, `filter_supply`, `run_pregame_shadow`. Left for the W140.1-3 batch: `box.json` (8.0 MB, not 1.8) readers; the files are still `EXEMPT`.

## What I did NOT verify
- The converted report has not run on the box; peaks are from a synthetic fixture. `main()` not run end to end with a venue client.
- No memory read after any deploy of this work. **Do not call the box GREEN.**
- Thin-capture ticker count is inferred from file size. `load_games` (7,007 files, I/O not RSS) and the paper-portfolio JSON were not changed.
- Full test suite not run locally (related set: 118 passed before the rebase, 62 after); CI on #686 not yet run.
- Concurrency: the report runs once a day; two simultaneous runs would interleave appends (safer than the old last-writer-wins, not locked).
- A GG-2042 id collision with another session was found and fixed by renumbering mine to GG-2043; ids from unmerged branches could still collide.

## Strategic Decisions This Session
None.

## Pending / resume
Merge #686 (needs green CI and a go on the deploy plan), then read `mem_sample_read` after 11:25Z and after the next NBA game night. Next batch: GG-2043 (needs a decision on the candle drain rate), `box.json` layout with W140.1-3, paper-portfolio incremental state (its own block).
