# SESSION HANDOFF W166.3 (2026-12-19T09:30Z) — execution backfill run + arm-cost table

<!-- session-meta
task_id: W166.3
tier: STANDARD
timestamp: 2026-12-19T09:30:00Z
commit: b44a196
one_line_summary: W166.3: calibrate key ran (22 of 13,677 orders decidable), net key died on memory and is fixed in PR #831 (to run after merge); arm-cost table built OFF with 0 rows.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION, PROOF
gap_measure: E1-E3 (calibration of the backfill against demo fills)
gap_delta: none (net key not yet run; calibration decidable n = 22; box_tasks results 20261219T090557Z_exec_backfill_calibrate_read)
pattern_sweep: net_read per-decision dict memory: searched 12_EXPLORATORY/exec_backfill and scripts/box_tasks.py caps; only exec_backfill_net_read held per-decision dicts; found nothing else
surface_delta: +1 PM_* switch (PM_ARM_COST_TABLE, OFF, classified), 0 crons/services/workflows
-->

## Strategic Decisions This Session
| Decision | Rationale | Canonical Reference | Owner |
|---|---|---|---|
| None — implementation-only. Arm-cost table is annotation-only; letting a measured cost change an arm is left to the operator / a pre-registration. | A cost-driven arm change is a routing rule change. | RESULT_W166_3.md | operator |
**Measure moved:** EXECUTION E1-E3 / PROOF (calibration measured; net NOT yet). Result file: `12_EXPLORATORY/exec_backfill/RESULT_W166_3.md`.
- Calibrate key ran (box 12-19 09:13Z): 22 of 13,677 orders decidable; no_book 73-90%; tape 0 everywhere; resting side untestable.
- Net key ran once, exit 255 no output (memory); fix in this PR (compact records, peak-RSS print, cap 400M). **TO RUN after merge:** `exec_backfill_net_read`, one push, outside 16Z-04Z; record the sealed sha256 in RESULT_W166_3.md.
- Arm-cost table + `PM_ARM_COST_TABLE` (default OFF, annotation only, 0 rows) + golden test. Fill the rows only from the net key's table with its evidence id.
- Not done: PREREG_DRAFT_DEMO_BOOK_EXEC_1 power numbers (need the net key and usable calibrated rates); session claim row (Step 0) not written.

**One thing pending:** merge PR #831 (CI was pending), then send one `exec_backfill_net_read` request outside 16Z-04Z; fill RESULT section 3, the PREREG power numbers and the cost table.
**Resume:** `cd ../PM-worktrees/w166-3` (branch session/20261219T064150Z-w166-3-exec-costs); G6: no real capital, Kelly 0.
