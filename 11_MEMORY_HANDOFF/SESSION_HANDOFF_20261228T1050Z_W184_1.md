# Session Handoff — 2026-12-28T10:50Z (W184.1)

<!-- session-meta
task_id: W184.1
tier: STANDARD
timestamp: 2026-12-28T10:50:00Z
commit: 94071f2b
one_line_summary: W184.1: second-copy tool built and drilled on made-up data; NBA/NFL/NHL silent arms got a second schedule source
gg_touched: GG-2197 (open), GG-2194, GG-2209 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (S-27)
gap_delta: none
travelled: second schedule source reaches the NBA, NFL and NHL silent-arm entries; the row check reaches their shadow books; not MLB, not order streams, not other alarm scripts; no cell decides differently
pattern_sweep: grep "_nfl_starts|_nba_engine_starts|_nhl_starts" scripts/ -> distance_to_optimum.py and forward_look_ledger.py share the source, registered GG-2209, not fixed (not this block's files)
surface_delta: 0 (nothing installed; three read-only box keys)
-->

## RESULT
S-27 is **not closed**: no real record has a second copy yet. Detail and the alarm table: `12_EXPLORATORY/second_copy_184/RESULT_W184_1.md`.
- Cannot be made again: **at most about 9.1 GB** (estimate from box result `20261226T065855Z_disk_read`).
- Recommended home: **Earl's Mac, `~/PMBackup`, weekly pull**: no new server key, no archive on its disk. It showed 12 GiB free (99% full).
- Made-up 961 MB folder: restore matched 12,275,000 rows and sha256; **peak 17-18 MB on this Mac**, not the box.
- Alarms that shared a source: silent arms for NBA, NFL, NHL (fixed; NFL and NHL only partly, same upstream). Still blind: MLB, NBA preseason, playoffs, a missing install folder. Still shared: GG-2209.
- Broken December NBA schedule replayed: `nba_shadow` reads silent (`tests/test_alarms_do_not_share_a_source.py`).

## METHODS
M9: streamed one file at a time, measured peak. M12: restore drilled end to end; alarms judged by failing every loader the job uses. Failure modes checked: file growing while read, shorter source over a good copy, missed pull.
LIBRARY: M12 - test an alarm by making every loader its job uses fail: does it still know what was due?

## TO RUN
1. `ledger_copy_dry`: real bytes by class.
2. `ledger_copy_one`: biggest order log round trip in box memory.
3. `shadow_ledger_check`: the new row check on real ledgers.
4. `silent_arms_read`: second sources on the box.
5. From the Mac, outside 16Z-04Z: `ledger_copy.py pull --host prediction-market-vps --dest ~/PMBackup`, then `restore` one order log. Closes S-27. No install, no schedule.

## OPEN FOR THE WINDOW
- Put the Mac recommendation to Earl, with its disk space and that it is one copy, not two.
- Before the first full pull: withhold H-EXEC-4 demo fill records from the order logs, or not?
- This Mac's clock read 10:47Z 12-28 while box results on main are stamped 12-29T01:05Z. One is wrong; not diagnosed.

## NOT VERIFIED
Nothing ran on the box or over SSH. Box memory and time for the remote `send` (no memory cap on it). Real compression. Providers still serving past days. That `settled/` writers can rebuild. Price units on real shadow rows. Other alarm scripts read by header only.
Prepush: `test_off_is_written_as_false` fails on origin/main too (PRE-EXISTING); `test_silent_arms_coverage.py` skipped on 3.9, passed under 3.11.
