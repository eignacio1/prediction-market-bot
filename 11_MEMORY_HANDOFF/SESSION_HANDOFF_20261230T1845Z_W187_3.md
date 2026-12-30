# Session Handoff — 2026-12-30T18:45Z (W187.3)

<!-- session-meta
task_id: W187.3
tier: STANDARD
timestamp: 2026-12-30T18:45:00Z
commit: 5920d415
one_line_summary: W187.3 news on time and hockey's late goalie pass built, all OFF; NHL goalies 2/70 on time today, 62/70 with the poller
gg_touched: GG-2217
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: none on the server (all OFF); replayed: NHL goalies on time 2/70 to 62/70, NBA lineups 4/80 to 56/80 (ON_TIME.md)
travelled: nothing decides differently on the server yet. In replay: hockey lines and players (model side 4 and 18, gap bin 5 and 33, arm 0). Next: NBA pass gets the poller's lineups; hockey's second-price pass
pattern_sweep: exploratory scripts that spawned processes or wrote outside safe_out (3 files of mine) and a plain archive reader (1); isolation and reader tests pass across 12_EXPLORATORY
surface_delta: 0 running (2 registry rows added as paused)
-->

## RESULT
- News on time, 12-19 to 12-29: NHL 2/70 today, 62/70 with the poller; NBA 4/80, 56/80 (`12_EXPLORATORY/nhl_goalie_187/ON_TIME.md`).
- Replay: 6/6 catchable games on 12-19 and 7/7 on 12-28 re-priced; passes 10.6 and 12.3 s, peak 150.0 MB; lines moved 26/144 (max 2.56c) and 65/112 (max 7.11c).
- Choices on the same quotes: model side 4 and 18, gap bin or route 5 and 33, arm 0, fade 0, tree route 0.
- Minnesota at Vegas 12-28: home win .578 to .507.
- Right goalie's worth, 2022-26: winner log loss +0.00065 [-0.00059, +0.00187]. Not clear.
- Not finished (COMMON_RULES 6): everything is off. Detail: `RESULT_W187_3.md`. PR #986.

## METHODS
Replay of the runner on its cron minutes, news read at the time it LANDED (M9/M10), not when published. Checked: same seed, byte-identical saved inputs (16/16), no overwrite when not named.
LIBRARY: nothing new

## TO RUN
1. Turn on the poller: `python3 scripts/muse_poller_on.py`, commit. Proves files land within about 15 minutes.
2. `PM_MUSE_STATUS_ROWS` to `'on'` in the workflow (closes GG-2217).
3. `PM_NHL_LATE_REPRICE=on` in box `.env` before the 07:05Z / 14:30Z board runs.
4. `nhl_late_reprice_install`, then `nhl_late_reprice_install_readback` (approval by name).

## OPEN FOR THE WINDOW
- The install needs the operator's approval by name.
- Outside the owned list: `archive_intake/snapshots.py`, `tests/test_box_tasks.py`, `scripts/muse_poller_on.py`.
- Not fixed: `filters/nhl_depth.py` reads only confirmed goalies; `muse_freshness` pools hockey's file kinds; the second-price pass is not re-priced.
- Mac storage alarm RED: 46 GB free, 58 copies.

## NOT VERIFIED
- The full `prepush_check.py` was not re-run to CLEAN after the last fixes (stopped on the operator's words), so no CLEAN marker.
- Earlier run's other failures: `test_off_is_written_as_false` (no tomllib on 3.9), `test_copies` (GG-2215).
- Who started on 12-19 / 12-28; the new goalie source; anything on the server; the poller has never run.
