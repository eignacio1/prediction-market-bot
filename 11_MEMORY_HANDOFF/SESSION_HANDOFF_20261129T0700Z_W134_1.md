<!-- session-meta
task_id: W134.1
tier: STANDARD
timestamp: 2026-11-29T07:00:00Z
commit: 4eb65ea7
one_line_summary: W134.1: healthcheck fault named (false mlb_board_arm_date, fixed), combo RFQ OOM-killed twice (page size fix deployed), no full-slate read yet, NOT GREEN, no installs filed.
gg_touched: GG-2021, GG-2014
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: healthcheck faults 1 -> 0 (box run 06:5xZ); combo fetch peak 224.9 -> 157.8 MB (p4, box); combo RFQ rows 0 since 11-26
pattern_sweep: 1000-market combo pages in nba_combo_shadow and nfl_combo_shadow -> 250; opening_day() 200-day floor swept (only mlb_board_install.py)
surface_delta: 0
-->

# SESSION HANDOFF — W134.1 (Sonnet 5.5) — 2026-11-29T07:00Z. PR #633 merged (4eb65ea7), box HEAD 4eb65ea7 at 06:53Z.

Purpose measure: PLUMBING. Result: **NOT GREEN. No install filed.** The box clock was 11-29 06:2xZ, so the 11-29 and 11-30 18:17Z runs and a full NBA slate were still ahead.

## 1. Healthcheck fault (named)
One FAIL, nothing else: `mlb_board_arm_date: NOT ARMED: opening day 2026-05-13 (schedule_cache) ... today 2026-11-29`. W133.1's assumption was right about the line, wrong about the cause: a false alarm. `opening_day()` floored at today-200 d, which is exactly 2026-05-13. Fixed in `scripts/mlb_board_install.py` (runtime side, not healthcheck.sh; GG-2021 RESOLVED, test added). Box healthcheck after deploy: HEALTHY, 0 faults ("not due; arm by 2027-03-18, opening day 2027-03-25 assumed"). `mlb_board_install` is still needed by 2027-03-18 but no longer clears this.
SURFACE BUDGET still shows the old health line until the 17:00Z healthcheck cron rewrites health.log.

## 2. Combo RFQ
Silent because OOM-killed: kernel journal python kills 11-27 18:19:24 (216,756 kB) and 11-28 18:18:50 (246,276 kB); the lock was touched 11-28 18:17Z; no log line. #617 reached the box only 11-29 01:39Z, so neither run had it. With #617 a fetch+build still peaked 219 MB (imports 132 MB). Page size 1000 -> 250 (same 80,000-market coverage): 224.9 -> 157.8 MB peak, measured on the box with public reads only. Row and order logic unchanged. Whether rows come back is NOT known: no run since the fix. The demo was not run by hand (it would spend the day's RFQ budget and shift the pre-registered to-tip window).

## 3-5. Memory, GREEN, installs: not reached
MemAvailable 433-609 MB idle at 06:20-06:53Z; 0 OOM kills since 05:30Z (journal). No full-slate peak. Last memory fix deployed: #633 (06:53Z). Five installs not filed; approval 2026-11-25 20:42 PT stands, all five remain in Needs your decision, unstruck.

## TO RUN (next window, after 07:00Z on 11-30, covers the 11-29 evening slate)
1. `tail logs/combo_rfq_demo.log` and `wc -l exp_output/COMBO_RFQ_DEMO/COMBO_RFQ_DEMO.jsonl` for the 11-29 18:17Z run; if silent, `journalctl -k --since "2026-11-29 18:00" | grep "Killed process"`.
2. `box_memory_read` (24 h) and `budget_read`; GREEN = MemAvailable >= 250 MB at the peak, 0 OOM kills since 06:53Z 11-29, budget GREEN.
3. GREEN only: W131.1 steps 3-7 (pre-check, then props_arm_orders -> nhl_inplay -> data_offload -> archive_dense -> mlb_board, readback each, one registry-flip PR, strike each). Close GG-2014.
4. If RED, next hogs by measured peak: nba_player_points T3 ~210 MB, NHL staked T3 (re-measure), ride_orders readers, state_of_the_bot 197 MB, demo_cancel_sweeper ~137 MB.

## NOT verified
Full-slate memory peak; combo RFQ rows after the fix; NHL staked T3 after #621/#626; whether the 250-page fetch trips a Kalshi rate limit in the real run (400 pages ran clean in my test, 112 s).
