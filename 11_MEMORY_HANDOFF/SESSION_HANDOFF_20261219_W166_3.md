# SESSION HANDOFF W166.3 (2026-12-19) — execution backfill run + arm-cost table
**Measure moved:** EXECUTION E1-E3 / PROOF (calibration measured; net NOT yet). Result file: `12_EXPLORATORY/exec_backfill/RESULT_W166_3.md`.
- Calibrate key ran (box 12-19 09:13Z): 22 of 13,677 orders decidable; no_book 73-90%; tape 0 everywhere; resting side untestable.
- Net key ran once, exit 255 no output (memory); fix in this PR (compact records, peak-RSS print, cap 400M). **TO RUN after merge:** `exec_backfill_net_read`, one push, outside 16Z-04Z; record the sealed sha256 in RESULT_W166_3.md.
- Arm-cost table + `PM_ARM_COST_TABLE` (default OFF, annotation only, 0 rows) + golden test. Fill the rows only from the net key's table with its evidence id.
- Not done: PREREG_DRAFT_DEMO_BOOK_EXEC_1 power numbers (need the net key and usable calibrated rates); session claim row (Step 0) not written.
- surface_delta: +1 PM_* switch (OFF, classified), 0 crons. pattern_sweep: only `exec_backfill_net_read` held a per-decision dict; box_tasks cap raised for it only.
- Request commits to main: `20261219T090557Z_exec_backfill_calibrate_read`, `20261219T091341Z_exec_backfill_net_read`.
