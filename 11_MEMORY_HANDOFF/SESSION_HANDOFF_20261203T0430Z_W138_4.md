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
**Strategic decisions this session:** None — plumbing only.
**Changed (PR #668, c33af1b):** `demo_fill_forward_report.py` cuts each ledger row to the keys it reads and frees the policy rows before the arm-order log loads; names, signatures and flags kept; allowlist `build_report::read_text` removed. `mem_sample_read.py` prints the top process per hourly minimum. Tests added in `test_demo_fill_forward_report.py`, `test_w134_6_mem_sample.py`.
**Peak (`/usr/bin/time -l`, fake demo client, synthetic ledgers 114 MB policy + 190 MB arm):** 1703 MB -> 413/423 MB; report JSON and fills cache byte-identical.
**17-23Z process:** unnamed `python` (no `.py` in argv), tops 236-478 MB, hourly minima 35-105 MB. Naming fix is in `mem_sample.py`. Other offenders in GG-2030: capacity_read 574 MB, calibration_engine 409/311 MB.
**Deploy:** `20261203T0420Z_deploy_truth_read`, box HEAD c33af1bf. **mem_sample:** `20261203T0421Z_b_mem_sample_read`; no post-deploy slate hour yet; NOT GREEN.
**Not verified:** real box peak (fixture rows fatter; read the ratio); the 11:25Z cron on the fix; live join path; session claim (refused, unpushed branch).
**One thing pending:** window GREEN read after the next slate, then fix `mem_sample.py` naming.
**Resume:** read the latest `mem_sample_read` result, then GG-2030.
