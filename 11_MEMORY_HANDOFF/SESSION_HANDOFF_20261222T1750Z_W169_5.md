# Session Handoff — 2026-12-22T17:50Z

<!-- session-meta
task_id: W169.5
tier: STANDARD
timestamp: 2026-12-22T17:50:00Z
commit: 1ea1187
one_line_summary: W169.5: prints pull feeds the backfill; resting is mostly decidable, rarely fills, and does not beat taking.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: resting decisions decided; net per placement (not E1-E3: theoretical, GG-527)
gap_delta: resting decisions 0 -> 51,420 decided; DESK-HOW tape-window opportunities 339 -> 51,759 (local runs on box ledger copies)
pattern_sweep: tape coverage test replaced in all three readers (net_read, calibrate_read, desk_explore) via data.covered; resume compare on whole seconds
surface_delta: 0 (one box key, no cron, no install)
-->

## RESULT
Theoretical, never execution evidence (GG-527). Tape covers 18,998 of 22,737 unsealed tickers; no prints were archived before this pull.

Net per contract per placement, decided decisions, 95% game interval:
| arm | decided / unknown | taker | resting (maybe) | resting minus taker (maybe) |
|---|---|---|---|---|
| RIDE | 27,763 / 3,291 | +0.0097 [-0.002, +0.021] | +0.0003 | -0.0094 [-0.020, +0.002] |
| FADE | 10,558 / 2,058 | +0.0121 [-0.007, +0.031] | +0.0007 | -0.0114 [-0.030, +0.008] |
| MOMENTUM | 8,160 / 1,996 | +0.0115 [-0.022, +0.046] | +0.0010 | -0.0106 [-0.044, +0.022] |
| MODEL_FADE | 4,939 / 870 | +0.0128 [-0.015, +0.038] | +0.0036 | -0.0091 [-0.034, +0.017] |

- Resting fills are rare in a 60 s life: sure 55, maybe 1,092 more, of 51,420 decided (0.1% to 2.2%).
- DESK-HOW: 51,759 of 59,635 opportunities now have tape (was 339); survivors over 180 cells: none. Resting minus taker, ALL: -0.0108 sure [-0.021, -0.0015], -0.0100 maybe [-0.020, -0.0006] (60 s): resting is worse than taking when pooled; no single cell survives.
- Disk: tape so far 23.5 MB, full backfill about 28 MB; forward about 1.2 MB/day (890 new tickers/day). Rate paced at 8 req/s (limit for the gate: under 10).
- `archive_dense_install` still REFUSES: disk 77%, existing growth 0.50 %/day, 92% in 30 days with no capture at all (GG-2049). Do not run it; the on-demand pull replaces it.

## METHODS
M3: resting fill "sure" only on prints strictly through the limit, "maybe" at the limit; game-clustered bootstrap; unfilled = 0. Checked: fills decided from trade prints; no paper rows as execution evidence; production tape not applied to demo (GG-2073).

## TO RUN (outside 16Z-04Z, after merge)
1. `exec_backfill_pull_prints`, rerun until `"left": 0` (about 12 runs of 700 s).
2. `exec_backfill_net_read`: net per placement on the box.
3. `desk_explore_how_read`: DESK-HOW with tape.

## OPEN FOR THE WINDOW
- The 12-21 approval of `archive_dense_install` cannot be used until GG-2049 growth is cut.
- `scripts/desk_explore.py` edited for the add-on (outside my table row).

## NOT VERIFIED
No box run of the new key or new reads. Sealed-population tickers not pulled. Fill rule not re-checked against demo fills (`exec_backfill_calibrate_read`). The `_JSON` leaf tables were not reviewed.

## Stray branches (reported, not merged)
Mine: `w169-5-exec-prints` (PR #854). `scripts/sweep_stray_branches.sh 14` counts 28 unlanded on origin, 0-14 days old; oldest w150-1-stepback (3 commits, 14 d), w152-3-nhl-xg (6, 13 d). Routing them is the window's call.
