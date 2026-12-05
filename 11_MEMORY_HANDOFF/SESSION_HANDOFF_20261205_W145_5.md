<!-- session-meta
task_id: W145.5
tier: STANDARD
timestamp: 2026-12-05T08:45:00Z
commit: see PR
one_line_summary: W145.5: markout collector keeps only unprocessed fills/orders; fixture peak 266 -> 52 MB, markouts byte-identical; box not measured or deployed
gg_touched: GG-2014
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (box memory floor 250 MB on five built switches); lowest hours had demo_fill_markout_collector at 122-165 MB
gap_delta: fixture peak RSS 266 -> 52 MB (-214 MB) vs the 101 MB needed for the 23Z hour; box real peak not measured; projected lowest hour NOT yet claimed
pattern_sweep: slurp-whole-history-as-dicts; swept scripts/ for paginate_fills/load_orders callers: only arm_orders_read.py (kept on full dicts via default); no other copies
surface_delta: none (no cron/service added or retired; cron-minute change is a Needs-your-decision line only)
-->
# W145.5 handoff - markout collector memory peak (PLUMBING, GG-2014)

## What the job was holding
Every 10 minutes: all ~38.5k demo fills since the epoch as full dicts, plus all ~155k shadow orders as dicts (only ~5k fills are unprocessed; the rest are in the done set).

## The cut (`scripts/demo_fill_markout_collector.py`)
- `paginate_fills(..., skip=done)`: each page is reduced to the 9 fields `group_fills` reads, dropping fills with no order id or an already-done order. Default call (no `skip`) is unchanged: `arm_orders_read.py` still gets full dicts.
- `load_orders(path, wanted=set(fills))`: keeps only orders that have an unprocessed fill; cheap `"shadow_order" in line` prefilter before `json.loads`. Last-wins per id unchanged.
- Order in `main`: done set -> slim fills -> orders. The MARKOUT log line now prints `shadow_orders_seen=` (ok shadow events read) in place of `orders_logged=` (unique ids); nothing in the repo parses it.
- No watermark added (not needed).

## Proof
- Fixture on this Mac (py3.9): 155k orders / 125 MB log, 39k fills with 17 fields each, 33.5k done, 1.5k unprocessed + 4k non-shadow fills. Fake venue pages fills from disk, `now` frozen.
  - Cap 400: peak 266 -> 52 MB; markouts.jsonl sha identical (041d09c7d406032a).
  - Cap 5000 (all 1,500 new rows): 267 -> 51 MB; sha identical (b838669bf056a2ae). Import baseline ~25 MB of that.
- Tests: `tests/test_demo_fill_markout_collector.py` (+3: slim equals full path, pagination skip, load_orders wanted/last-wins); `test_arm_orders*.py` pass.

## Is the job still producing? No.
Box log: every run since 11-19 06:24Z says `new_rows=0`; last shadow_order in `logs/demo_fill_policy.jsonl` is 11-18 00:51Z; markouts.jsonl last written 11-19 06:24Z (33,535 rows). So the job reads ~116 MB of log and pages ~38k fills every 10 minutes to write nothing. Retiring it is the operator's call (queue line added).

## Cron minute
`4-54/10` collides with `nba_player_points_t3` (`14,24,44,54`). Needs-your-decision line written with candidate `9,29,49 * * * *`; no install task exists, so one must be built first.

## What I did NOT verify
- **Box peak before/after and the projected lowest hour.** My attempt to run the old and new script on the box (scratch dir, read-only demo GETs) was denied by the permission classifier; I did not retry. Mac py3.9 RSS is not box py3.12 RSS, and the box's real 122-165 MB peaks may include allocator effects the fixture lacks. The 23Z hour needs >= 101 MB off; the fixture shows ~214 MB off, so the margin is large, but it is a projection.
- Not merged, not deployed, no `deploy_truth_read`. Needs the box read after deploy: `mem_sample_read` over a slate.
- Fixture has 39k fills, not 50k; box real is 38.5k.

## Strategic Decisions This Session
None — implementation-only session (retire-job and cron-minute are queued for the operator).

**One thing pending:** operator decides box run / merge-deploy, then `mem_sample_read` after a slate.
**Resume:** `bash .claude/hooks/session_guard.sh`; read this file; PR #719.
