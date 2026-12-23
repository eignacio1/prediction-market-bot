# Session Handoff — 2026-12-23T20:58Z

<!-- session-meta
task_id: W175.3
tier: STANDARD
timestamp: 2026-12-23T20:58:00Z
commit: 98fd7b7
one_line_summary: W175.3: three memory-heavy jobs shrunk and a what-fits table; bar not met, evening hours stay under 280 MB
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (RUNNING R1, R2)
gap_delta: none (nothing deployed or switched on)
pattern_sweep: grep "shadow_state(" src/ scripts/ -> 3 callers holding the whole order list, all now streaming (arm_orders, ride_orders, shadow_flat_stake)
surface_delta: 0 (flock and counted skip added to existing cron lines)
-->

## RESULT
- Worst hour, last 7 days: 64 MB measured (12-22 10Z) -> 128 MB in the replay (18Z, two NBA pregame processes). The replay is an estimate. 11 hours stay under 280 MB (00-02, 04, 17-23Z). **Bar not met.**
- Saved, Mac fixtures: weekly run 719 -> 149 MB; forward report 235 -> 155; pregame about 31 MB (90,000 rows). Outputs identical.
- Fits now, W171.3 order: board challenger at 07Z and 14Z (84 MB, Mac). Engine arm orders only 05, 07-08, 12-13Z (149, proxy). Multigame combo 03-09, 12-16Z. None of the six memory-gated switches fits as an all-day switch.
- Table and diagnoses for the other three jobs: `04_EXECUTION/MEMORY_FIT_W175_3.md`; script `scripts/job_memory_fit.py`.

## METHODS
M9 (read less: per-type loading, streamed history) then M12 (big_lock, counted skip). No caps, no timeouts, no bigger limit. Forward report on the box is estimated at 210-256 MB, so not shown under 200.
LIBRARY: M12 - a `big_lock` waiter that times out runs anyway, so a shared lock does not by itself keep two big jobs apart; count BIG_LOCK_TIMEOUT before trusting it.

## TO RUN
1. Deploy, then reinstall the two changed cron lines (`cron.evidence_weekly`, `cron.demo_fill_report`): installs need approval by name.
2. Peak RSS on the box for the weekly run, forward report and pregame pass.
3. A sampler read after the first 07:05Z and 14:30Z board-engine runs.

## OPEN FOR THE WINDOW
- Board engines installed today do not meet this block's 200 MB rule: NFL step 226 MB (Mac) would leave about 121 MB at 07Z and 97 at 14Z. Their own floor is 250 MB before each step. Watch the first runs.
- `c4_risk_engine/exposure_gate.py` and the three callers are outside the block's file list.
- Weekly run now waits up to 30 min for the lock.

## NOT VERIFIED
- Nothing measured on the box. Lock-timeout logs not read. Thin capture, combo and NBA live changes are proposals, unbuilt.
- No wave ownership table for 175 found in this tree, so file overlap with other terminals was not checked.
- Two `tests/nfl_real_store` tests fail on origin/main too (PRE-EXISTING).
