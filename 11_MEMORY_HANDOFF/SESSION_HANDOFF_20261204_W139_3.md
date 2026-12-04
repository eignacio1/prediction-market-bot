<!-- session-meta
task_id: W139.3
tier: STANDARD
timestamp: 2026-12-04T01:55:00Z
commit: fdc275f
one_line_summary: W139.3: mem_sample names -m jobs; NBA engine archive and calibration ledgers stream, outputs byte-identical on fixtures; deployed, box not yet re-read, not GREEN
gg_touched: GG-2030, GG-2034, GG-2014
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (B-149: box memory GREEN read gates five installs); hourly minima under 250 MB after 12-03 05:12Z
gap_delta: hourly minima under floor after 12-03 05:12Z: 9 of 20 hours before (stem 20261204T0048Z_w139_3_mem_sample_read); after: not read, deploy 01:43Z (stem 20261204T0146Z_w139_3_deploy_truth_read). Fixture peak RSS only: 1179 -> 127 MB, 750 -> 147 MB
pattern_sweep: whole-file read of a ledger behind a path parameter; grep read_text().splitlines() + jsonl helper defs in src/ scripts/ -> calibration_engine._jsonl, nba_engine live x3 archive, live_v3 snapshots fixed; ~20 other files still match (not recurring-checked); detector blind spot filed GG-2034
surface_delta: 0
-->

## Strategic Decisions This Session
None. Implementation only. No stagger prepared, so no "Needs your decision" line.

## Pending
Read the box again after a slate (`mem_sample_read` + `box_memory_read`): the first check is that the unnamed `python` hours now carry a `-m` module name. Not GREEN until every hour is at or above 250 MB with 0 OOM kills. The window makes that call.

# W139.3 handoff - hourly minima under 250 MB: name them, fix the process (PLUMBING, GG-2014 / GG-2030, B-149)
**Merged:** PR #674 -> `fdc275f`. `deploy_truth_read` (stem `20261204T0146Z_w139_3_deploy_truth_read`): box HEAD `fdc275ff` = origin/main, deployed 01:43:46Z.

## Hourly minima before (read 12-04 00:56Z, stem `20261204T0048Z_w139_3_mem_sample_read`, hours after 12-03 05:12Z, floor 250 MB)
20 hours (05Z-00Z): **9 under the floor, 11 at or above.** Under: 13Z 188 MB, 16Z 159, 17Z 158, 18Z 58, 19Z 105, 20Z 86, 21Z 127, 23Z 50, 00Z 156. At or above: 05Z-12Z, 14Z, 15Z, 22Z (256).

## The named processes
| Hour (UTC) | Process at the minimum | How known |
|---|---|---|
| 13Z (12-01, 12-02, 12-03) | `calibration_engine.py` 409 / 311 / 365 MB | a reading (the daily 13:49Z cron) |
| 16Z-21Z, 23Z, 00Z (8 hours) | `python` 276-491 MB | **a match, not a reading**: every minute is 0-3 min after a start of `nba_engine.live` + `live_v2` (cron.conf L663) or `live_v3` (L666); 23:43 and 00:23 also within 6 min of `catchup` (L670). Only a `-m` job can read "python" |

## What I fixed (outputs byte-identical old vs new on fixtures; nothing run on the box)
- `scripts/mem_sample.py`: `-m pkg.mod` logged as `pkg.mod`; second-largest process logged (optional fields 7-8; reader unchanged for old lines, prints `+ name MB`).
- `nba_engine/live.py`, `live_v2.py`, `live_v3.py`: price archive streamed (`pending_quotes`, two passes), parquet columns projected, `live_v3` injury snapshots streamed.
- `pregame_shadow/calibration_engine.py`: ledgers streamed (`ledger_summary`); NHL join keeps only matched ledger rows.
- Fixture peak RSS: live.run 1,179 -> 127 MB (pandas baseline); calibration run 750 -> 147 MB. Tests: `test_w139_3_nba_live_streaming.py`, `test_w139_3_calibration_stream.py`, `test_w134_6_mem_sample.py`. CI green on #674 (test 7m45s, guard).
- Docs: BURN_DOWN.md section, GG-2030 update, GG-2034 (detector cannot see readers whose path is a parameter).
- The first differential run caught a real bug in my own change (`field_goals_attempted` listed twice in the projected columns); fixed before commit.

## Allowlist
Pruned **0**: no allowlist entry was for a reader fixed here (the fixed readers were never on it, which is GG-2034).

## What is left
- The `python` hours are unnamed until the `-m` name is on the box and read. If they are still under the floor after this fix, the next reader names the pair (second-process field).
- Still held whole: settled rows in `calibration_engine`; injury-snapshot dicts in `live_v3`; the `team_game_table` history frame.
- `capacity_read.py` 574 MB (12-03 01:18Z) is a hand-run box task before the window; untouched. `demo_fill_markout_collector.py` 253 MB minimum (06Z) is above the floor.
- No stagger prepared: the sampler logged one process per minute, so no overlapping pair can be named from data.

## What I did NOT verify
- Anything on the box: no read after the deploy; real memory effect unmeasured. Fixture savings depend on the box's real archive mix (NBA-series share of the ~100 MB day file) and `team_box` width, both unknown.
- Which of live / live_v2 / live_v3 / catchup was the `python` job (a match only).
- `iter_lines` vs `splitlines` differ only for rows with raw U+2028 / U+0085 etc.; the ledgers are written by `json.dumps` (escaped), not checked on the real files.
- Full suite run locally: not done (Python 3.9 lacks `tomllib`; `test_silent_arms_coverage.py` errors on collection on the base too). CI ran it.
- Hard Rule 13 sweep: ~20 other files still match `read_text().splitlines()`; I did not classify them as recurring or not.
