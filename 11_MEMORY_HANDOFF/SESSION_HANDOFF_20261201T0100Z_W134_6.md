# SESSION HANDOFF — W134.6 (box RED part 2) — 2026-12-01
**Last reviewed:** 2026-12-01 · PURPOSE: PLUMBING (unblock B1/B3/B4, E1) · Result: NOT GREEN, slate-peak memory unmeasured. No install filed.

## Verdict
- **Combo RFQ: writing rows.** `20261201T0022Z_combo_rfq_demo_read`: both the 11-29 and 11-30 18:17Z runs wrote rows (12 created, 12 quoted, 6 executed each day). Cause (W134.1): OOM kill of the run; fixed by #617 + page size 250 (#633).
- **OOM kills since #633 (11-29 06:53Z): 0.** `20261201T0030Z_box_memory_read_w134` (fixed window, task added in #636). Box HEAD 6d29c231 then.
- **SURFACE BUDGET: GREEN**, 97 live, 0 unreviewed, 0 stale/down/behind (`20261201T0022Z_budget_read`).
- **MemAvailable at the slate peak: NOT MEASURED.** The box kept no memory history. Only a point read exists: 592 MB at 11-30 ~00:30Z (Dec 1 clock), idle. Swap is in use (1.7 of 2.0 GB free) and several processes are partly swapped (nba T3 58 MB, two src/prediction_* pythons 69 and 100 MB), so 0 kills is not proof of >= 250 MB. GREEN needs all four; this is one short.

## What shipped
- PR #636: `box_memory_read_w134` task (fixed window since 11-29 06:53Z).
- PR #639 (d4b2ee8): `scripts/mem_sample.py` (one /proc line a minute to `logs/mem_sample.log`), `scripts/mem_sample_read.py` (min per hour, minutes under floor, gaps, empty window = NOT GREEN), `scripts/mem_sample_install.py` (budget-gated, reversible), `deploy/cron.mem_sample`, box tasks `mem_sample_install|readback|uninstall|read`, registry entry **paused**, `tests/test_w134_6_mem_sample.py`. CI guard + test passed.
- **UPDATE 00:44Z: INSTALLED** (operator named `mem_sample_install`; box task failed exit 2 because the box had not pulled #639, so it was run by ssh once the box deployed 2538cc61; registry flipped live in #640; surface delta +1). Superseded text follows: **NOT installed.** CLAUDE.md: `*_install` runs only after the operator approves that exact task by name. Operator said "proceed with recommendation"; that did not name `mem_sample_install`, so I did not run it. Ask for it by name.

## TO RUN (next window, in order) — at close the log had only ~14 min (one sample 105 MB at 00:45Z, 0 OOM kills); read it after a full slate
1. DONE (see UPDATE above). Was: operator names `mem_sample_install` -> file `04_EXECUTION/BOX_TASKS/requests/<UTC>_mem_sample_install.toml`; then `mem_sample_readback` (expect BEGIN/END block, log growing); flip registry `mem_sample.py` paused -> live in one PR (registry check must stay 0 unreviewed).
2. After the next full NBA slate (evening ET, peak around 18:00-04:00Z): `mem_sample_read` (edit `--since` in box_tasks if the window moved; it is fixed at 2026-12-01 00:00) and `box_memory_read_w134` (or a new fixed-window task). GREEN = min MemAvailable >= 250 MB, 0 gaps worth explaining, 0 OOM kills, budget GREEN.
3. If GREEN: file the five installs one at a time with readbacks, order props_arm_orders -> nhl_inplay -> data_offload -> archive_dense -> mlb_board (must run by 2027-03-18), one registry-flip PR, strike each in Needs your decision, close GG-2014 with the GREEN stems. W134.2 memory gate firing = stop and report.
4. If NOT GREEN: fix the biggest hog by measured peak: `nba_player_points` T3 (~210 MB), `run_nba_pregame_shadow --bands T3` (227 MB peak), NHL staked T3, ride_orders readers, `state_of_the_bot` (197 MB), `demo_cancel_sweeper` (137 MB). Measure inputs first, no row or order change, derive any cap.

## Surface delta
+0 today (sampler is paused in the registry). +1 once installed (1/min cron, stdlib, ~1 KB/min log; no log rotation yet: ~1.4 MB/day, note for the install wave).

## NOT verified
- Memory at any slate peak (no history). The sampler is the fix for that.
- That the box pulled #639 (docs and registry plus scripts; vps_deploy pulls on any non-docs change, so expected within one 5-minute tick, not read back).
- `tests/test_silent_arms_coverage.py` collection error seen locally (unrelated, CI was green).
- Whether the 0-kill window is slate-representative (11-29 and 11-30 slates both fall inside it; per-slate game counts not checked).

## Window state
Claim in SESSION_CLAIMS closed. Worktree `PM-worktrees/w134-6`. The original checkout (branch w120-2-candidate-arms) is stale with unrelated uncommitted files; untouched.
