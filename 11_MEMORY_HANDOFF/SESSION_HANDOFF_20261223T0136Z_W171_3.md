# Session Handoff — 2026-12-23T01:36Z

<!-- session-meta
task_id: W171.3
tier: STANDARD
timestamp: 2026-12-23T01:36:00Z
commit: c294818
one_line_summary: W171.3: combo writer 316->~99 MB on Mac fixture; ~2.7 GB log compression; 280 MB gate still not met by this alone
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: R1, R2
gap_delta: R2 "switch" gate 65 -> 30, 35 moved to "no_reader" (RUNNING_INVENTORY.json). No box R1 change.
pattern_sweep: grep for decisions.jsonl and the five MLB log names across src/ scripts/ .claude/ deploy/; readers converted to plain-or-.gz; state_of_the_bot skipped .gz-only files (fixed).
surface_delta: 0 (no new cron, service or workflow; new targets on the existing retention cron)
-->

## RESULT
**Combo writer peak, Mac fixture (10-game slate), MB, before -> after**

| Phase | multi off | multi on |
|---|---|---|
| market pages | 236 -> 69 | 261 -> 81 |
| box store | 304 -> 95 | 336 -> 111 |
| simulation | 316 -> 99 | 340 -> 117 |
| peak | 316 -> 99 | 341 -> 120 |

Rows byte-identical (golden test, `tests/test_w171_3_combo_memory.py`). Box peak before: 233-327 MB (mem sample, 12-16). Box after: not measured.

**Memory gate (280 MB, 00Z-07Z), projected:** 13 of 56 hour-cells failed 12-16..22; with the combo capped at 150 MB, 12 still fail. 12-22 still fails 00Z (~225), 01Z (167), 02Z (220), 04Z (240). **Not met.** Upper bound, from `20261222T045740Z_mem_sample_read`.

**Disk, projected at 90% compression** (samples saved 89-96%): ride board 1.4 GB frees ~1.3 GB (77% -> ~71%); five MLB logs 1.6 GB free ~1.4 GB (-> ~65%). Gate 90%: 26 days away today, ~50 days at the same +0.5/day.

**Switch order** (`04_EXECUTION/SWITCH_ORDER_W171_3.md`): 9 FLIP, 16 HOLD, 5 RETIRE. FLIP, in order: board draws; board challenger; props shape (H-PROPS-SHAPE-1); engine orders (H-ENGINE-ORDERS-1); NHL in-play FLOW; NBA multigame combo.

## METHODS
M9: stream and filter while paging, one game at a time, peak measured per phase. Failure modes checked: Mac figure trusted on the box (labelled unmeasured); compressing a file with an unconverted reader (left HELD); appender finding only `.gz` (tested).

## TO RUN
1. `disk_retention_dryrun`, **before the first 14:17 UTC after deploy**: proves which files compress.
2. `nba_combo_shadow_readback`, then `mem_sample_read` a day later: box peak and hourly minima.
No installs.

## OPEN FOR THE WINDOW
- The retention cron is live on the box, so deploying this compresses without a further step (its registry header still says PAUSED).
- H-ENGINE-ORDERS-1 PREREG is not frozen; it blocks that FLIP.
- The next memory cuts are elsewhere: depth capture (230), run_accept (255), pregame, NHL staked.

## NOT VERIFIED
Nothing run on the box. After MLB resumes, readers of a new plain file see only new rows, and a second compression is refused. `silent_arms` does not list `.gz`-only ride-board files. `test_generate_project_state` project-route fails here as PRE-EXISTING; two test files need Python 3.11.
