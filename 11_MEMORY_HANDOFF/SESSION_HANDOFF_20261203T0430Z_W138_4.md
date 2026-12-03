<!-- session-meta
task_id: W138.4
tier: STANDARD
timestamp: 2026-12-03T04:30:00Z
commit: c33af1b
one_line_summary: W138.4 cut demo_fill_forward_report.py peak ~4x on fixtures with byte-identical output; deployed; mem_sample_read now names the top process per hour; 12-02 17-23Z process is an unnamed python; box not GREEN.
gg_touched: GG-2030
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: none
pattern_sweep: slimmed-at-load applies to the two ledgers this script reads (policy log, arm-order log); other whole-log readers are W138.5 (B-149); consumers of the kept names grep-checked (arm_orders_read, quant_reconcile, demo_fill_timing_audit, demo_fill_rearm, box_tasks) and their tests pass
surface_delta: 0
-->

# W138.4 handoff — box memory, demo_fill_forward_report (GG-2030)
**Changed (PR #668, c33af1b):** `scripts/demo_fill_forward_report.py` cuts each ledger row to the keys the report reads (`slim_policy_event`, `slim_arm_event`, `load_events(keep=)`; `keep=None` is the old behaviour) and `del events` before the arm log loads. Names and signatures kept: `lookup_fill`, `_clustered`, `normalize_timing_rows`, `effective_side`; flags `--out --no-act --print-json`. Allowlist `build_report::read_text` removed (EPOCH.json, marked ledger-read-ok); `main::read_text` (fills cache JSON, 25 MB on fixture) still allowlisted. `scripts/mem_sample_read.py` prints the top process at each hourly minimum (`--since/--until` already existed; `box_tasks.py` untouched, its fixed 12-01 window already covers 12-02 17-23Z). Tests: `tests/test_demo_fill_forward_report.py` (slim vs full on build_report, arm report, join records; names/flags), `tests/test_w134_6_mem_sample.py`.
**Peak, how measured:** `/usr/bin/time -l` / ru_maxrss, `main()` with fake demo client (orders + markets), pinned clock, `--no-act`, on synthetic ledgers at the box's recorded sizes: policy log 114 MB (343k rows), arm-order log 190 MB (193k rows). Before 1703 MB (first run 1630); after 413 / 423 MB. Phases after: policy load ~200, build_report ~255, arm load ~288, join ~391. Report JSON and fills cache `cmp` byte-identical, including `arm_orders_join`.
**12-02 17-23Z process:** an unnamed `python` (no `.py` in argv): hourly minima 51/37/35/94/105/51/63 MB, top 286/464/236/390/413/415/478 MB. Not nameable from this log; fix is in `mem_sample.py` (log `-m` module / cmdline head). In GG-2030 with the other offenders (capacity_read 574 MB, calibration_engine 409/311 MB).
**Deploy proof:** `20261203T0420Z_deploy_truth_read`: box HEAD c33af1bf = origin/main. **mem_sample stem:** `20261203T0421Z_b_mem_sample_read`. Post-deploy hours: 04Z min 373 MB at 04:00 (before the 04:18Z deploy); no slate hour after deploy yet. NOT GREEN, not called GREEN.
**Not verified:** the real box peak of the script (fixture rows are fatter than the box's: the fixture baseline was 1703 MB vs the box's 562 MB sample, so read the ratio, not 415 MB); the 11:25Z cron run on the fix; the join's live network path (fake client); my session claim (refused: branch had unpushed commits; claim not made).
**Resume:** window GREEN read after the next slate; then `mem_sample.py` naming fix and the unnamed `python`.
