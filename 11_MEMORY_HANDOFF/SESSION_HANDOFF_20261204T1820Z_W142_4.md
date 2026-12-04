# Session Handoff — 2026-12-04T18:20Z

<!-- session-meta
task_id: W142.4
tier: STANDARD
timestamp: 2026-12-04T18:20:00Z
commit: 0fdbd2f
one_line_summary: W142.4: silent-arm windows follow cron (GG-2042 resolved, live on box) + DATA_SOURCES.toml registry with CI check
gg_touched: GG-2042
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (false SILENT alarms were refusing installs)
gap_delta: silent probes disagreeing with their schedule 3/26 -> 0/26 (window_sweep @ 0fdbd2f); box read 18:17Z combo RFQ OK
pattern_sweep: window shorter than the longest gap between a job's scheduled runs, swept over all 26 SPECS vs deploy/cron*: found combo_rfq_demo (24h gap) and both in-play pollers (10h gap); all fixed; test_silent_arm_windows fails on any new one.
surface_delta: 0 (no cron, service or workflow; 15-entry registry file + a test)
-->

**Trigger:** clean cutover · **Last commit:** `0fdbd2f` (main, on the box at 1abe48b6) · PR #698

## Strategic Decisions This Session
None — implementation-only. (Operator pre-ruled: no routing around the ESPN block.)

## What changed
- `cron_schedule.py` + `silent_arms.py`: combo RFQ judged per scheduled run; in-play pollers run-gated; `window_sweep`.
- `DATA_SOURCES.toml` (15 entries) + `scripts/data_sources.py --check` in CI.
- GG-2042 RESOLVED with live box proof.

## SPOFs (plain English)
Kalshi (only venue); ESPN and NBA official sites (blocked for the box); API-Sports (100 calls/day); NHL API; GitHub (NFL store, injuries, NBA schedule); Savant, MoneyPuck, Sharp Football, Open-Meteo. MLB Stats API's "second route" reads the same host.

## NOT verified
Box's installed crontab (read repo deploy/cron*); missed-run SILENT path live; provider terms ("not read" = unread, not permitted); calls_per_run; indirect callers; local full suite (151 failed, 36 import errors on this Mac; CI green is the authority).

## One thing pending / resume
Watch tonight's 12-05 18:17Z read stays OK. `props_arm_orders_install` and `nhl_inplay_install` are no longer blocked by this false SILENT; Earl still approves each by name.
Lesson: run the full suite locally before pushing (two CI rounds lost). One unscoped `git stash -u` ran in my own worktree; restored, others' stashes untouched.
