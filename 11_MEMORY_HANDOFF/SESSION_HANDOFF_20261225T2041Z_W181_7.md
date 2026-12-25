# Session Handoff — 2026-12-25T20:41Z — W181.7

<!-- session-meta
task_id: W181.7
tier: STANDARD
timestamp: 2026-12-25T20:41:27Z
commit: c95d00b
one_line_summary: W181.7 news: chain measured, alarm on, chained copy job and NHL scratches built OFF; NBA lineup reader fixed
gg_touched: GG-2176, GG-2188
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, PLUMBING
gap_measure: D1 personnel; R1 running
gap_delta: none. Feeds that reach a price 1 before, 1 after merge; nothing switched on (12_EXPLORATORY/news_181/CHAIN.md)
pattern_sweep: GG-2176 (full team names in a code lookup): box_sources.tonight_news and run_nba_inplay_shadow already translate; only availability.games_from_player_rows did not; fixed
surface_delta: 0 (the copy-job poller is commented out; the alarm extends an existing script)
-->

## RESULT
- Block's lead number (0 of 5 NBA, 0 of 11 NHL games with injury news, 12-25) **not re-read from the server**; agrees with the repo: no injuries file has ever arrived.
- Chain table and first broken link per row: `12_EXPLORATORY/news_181/CHAIN.md`.
- Announced to priced (from Muse's read; announcement time is recorded nowhere): NBA lineups 4.3 h to the repo on 12-23, by hand after the first game on 12-25. NHL goalies and NFL inactives: never reach a price. With the poller on: about 16 min to the server (expected, not measured).
- No source: NBA injury report; NHL injuries (never delivered); NHL lineups.
- NBA lineup reader: 0 games before, 4 of 4 after (`reader_replay.py`).
- NHL scratches, 10 games: 55 rows; 34 of 59 absent regulars listed (`scratch_check.py`).
- Alarm, 12-25: NBA RED, NFL 1 of 3 games, empty folder RED (test).

## METHODS
M12: one item followed from Muse's commit to the reader's stamp. M10: file stamps and commit times. M9: copy job stays off the server. Failure mode checked: a file present read as a feed alive (the alarm reads item times per game day).
LIBRARY: M12 - follow the item into the reader's rows: the NBA reader returned nothing from a full file while its test passed.

## TO RUN
No box keys. On 12-26 the window times scratches: `python3 -m prediction_market_bot.nhl_engine.who_plays_nhl 2026-12-26`. No installs.

## OPEN FOR THE WINDOW
1. GG-2188: NHL board reads frozen goalie files (`box_sources.py`).
2. Turn on the poller (4 "POLLER ON" lines) and watch day one.
3. Add `nba:lineups` to board engine families; then, with approval, `PM_NFL_AVAILABILITY`.
4. Health line, PAUSED: hourly `muse_freshness.py`, RED lines only. `RUNTIME_REGISTRY.toml` ~1117 still describes only the 36 h alarm.
5. For Earl: NBA injury news = Muse lineup "out" rows marked "lineup source only" (recommended), or "no injury source".
6. Muse list (5 lines) in `RESULT_W181_7.md`.

## NOT VERIFIED
Server draws, timing and `.env` values; the poller on GitHub (self-dispatch, all-day runner); scratch publication time; replays stop at the reader's stamp, not at a price. Prepush cut 43 reader-module tests.
