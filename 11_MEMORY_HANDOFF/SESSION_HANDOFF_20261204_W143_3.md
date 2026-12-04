<!-- session-meta
task_id: W143.3
tier: STANDARD
timestamp: 2026-12-04T19:35:00Z
commit: 649e84c
one_line_summary: W143.3: NHL T5 (final 5 min of regulation) tagged slice of the in-play pricer merged and on the box; cells flip when rows exist.
gg_touched: GG-2050
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1, B3 (NHL T5)
gap_delta: none yet - 3 T5 cells stay NOT_IMPLEMENTED until the first *_T5.jsonl row exists (no T5 row at close)
pattern_sweep: n/a (no defect fixed); GG-2050 filed for the existing NHL in-play probe reading pass_log.jsonl (grep dir_files in silent_arms.py: NFL excludes it, NHL ARITH does not)
surface_delta: 0 (no new cron; the installed nhl_inplay_shadow cron writes the extra file; probe nhl_inplay_t5_shadow added)
-->
# W143.3 — NHL T5 slice of the in-play pricer, 2026-12-04

PR #706 merged (6eb9ebb). Box HEAD b6480f7c (19:28:51Z, deploy_truth_read #3) contains it. CI green (guard, test).

## Strategic Decisions This Session
Window calls: T5 = period 3, REG, 0 < min_left <= 5.0; T5 rows are tagged copies of ARITH rows in `*_T5.jsonl`; cells stay NOT_IMPLEMENTED until a real row exists; T4 coarse and T4NHL-FLOW not built (relabelled copy / no flow adjustment). In DECISION_LOG. Prereg EXP-NHLINPLAY-002 (+sha256) committed before any T5 row.

## To flip (first window to see a row; first puck 12-05 00:00Z, rows ~02:15Z)
1. Box: read one `data/shadow/nhl_inplay/*_T5.jsonl` row (band "T5", period 3).
2. Uncomment the promotion in the EXP-NHLINPLAY-002 block of `market_type_registry.py`.
3. SHADOW pin in `test_pregame_shadow_framework.py` +3 (rebase and sum with W143.2); update `test_w143_3_nhl_t5.py` cells test and `test_nhl_shadow_registry.py` (skip T5).
4. Regenerate CLAUDE.md Right-now.

## Not verified
No real T5 row yet; window proven on a fixture clock, not a live feed. ~2-3 polls per market per game, so n=300/cell is weeks away. Full local suite not run (816 matching tests + CI green).

## Filed
GG-2050: NHL ARITH probe reads pass_log.jsonl (cannot go SILENT); RUNTIME_REGISTRY NHL in-play entry still "paused".

## One thing pending
Read the first `*_T5.jsonl` row on the box and flip the three cells.

Resume: read this file, then `ls data/shadow/nhl_inplay/` on the box via a box task.
