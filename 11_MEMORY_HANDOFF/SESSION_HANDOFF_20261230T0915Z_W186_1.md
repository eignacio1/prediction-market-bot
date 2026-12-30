# Session Handoff — 2026-12-30T09:15Z

<!-- session-meta
task_id: W186.1
tier: STANDARD
timestamp: 2026-12-30T09:15:00Z
commit: 9d35fb79
one_line_summary: W186.1: QB date cuts change-game miss 13.98 to 13.74 (close 13.30); 13/13 playoff games price; both switches OFF
gg_touched: GG-2184, GG-2196, GG-2214, GG-2215
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NFL)
gap_delta: change-game miss 13.98 -> 13.74 points, 524 games 2018-26, switch OFF (12_EXPLORATORY/nfl_playoffs_186/RESULT_W186_1.md @ 9d35fb79)
travelled: down: every NFL game-line second price once on, player cells only through playoff rows (a dated starter does not re-cast who throws, GG-2214); across: a public date per change (first_date / qb_since) is the shape other sports' news can use; back up: game_rating_qb on each price row's inputs_stamp. Live choices changed: 0.
pattern_sweep: grep for regular-season-only filters (GG-2184): live inputs fixed; training and player-attribute builds left on purpose, listed in RESULT_W186_1.md
surface_delta: 0 (one check line added to the session scan; no cron, service or workflow)
-->

**Trigger:** block complete. **PR:** #978.

## RESULT
- Change games 2018-26 (n=524), points missed: today 13.98, judged 13.74, close 13.30. Squared, judged minus today: -6.69, 90% [-11.93, -1.75]. All games: 12.98 to 12.92, no worse.
- **The date does the work:** dated starter alone 13.72. The fitted size is not proven.
- Playoffs: 13/13 past games price; from the Divisional round each uses the round before (`PLAYOFF_REPLAY.md`).
- Playoff games now kept by: `player_layer.py`, `matchup_cross.py`, `matchup_book_v3.py`, `nfl_prekickoff_capture.py`, `nfl_event_store.yml`, `passyds_model.py`.
- Choices moved: 0 live. CIN at MIA: 74 of 89 prices moved, 0 changed side. Super Bowl LX: 11 crossed 50%.
- Stale check: the 12-04 book replayed at 12-23 is RED.

## METHODS
Walk forward by season; season-week cluster bootstrap. Checked: only dates before game day count; the failed draft-round prior not re-run; the dated-starter-only control shown beside. Not fully clean: the diagnosis read every season, 2024-26 was read before, base settings are in-sample 2018-21.

LIBRARY: M2 - score a fitted availability size against the dated fact alone before keeping it; here the date did all the work.

## TO RUN
1. `bundle_nfl_dry` with `deploy/board_switches_184.env`.
2. Set GitHub repository variable `PM_NFL_PLAYOFF_INPUTS=on` before Wild Card weekend.
3. `12_EXPLORATORY/nfl_passer_181/weekly.sh <data_dir>`, commit the ratings file (until then `PM_NFL_QB_KNOWN` says "NOT applied"). Each playoff round: re-run it and `scripts/nfl_build_snapshots.py --schedule-only <games.csv>`.
4. `scripts/nfl_store_staleness.py` on the server.

## OPEN FOR THE WINDOW
- Who adds rows to `nfl_qb_change_dates.csv`? No feed does.
- The GitHub variable also changes EXP-037..039 playoff-game inputs.
- Scan ALARMs outside this block: MLB Games Cache Sync and Muse Live Refresh last failed; Muse live feed last refreshed 12-26 03:26Z.

## NOT VERIFIED
Nothing ran on the server; `bundle_nfl_dry` not run; player cache on the server; pre-kickoff capture on a real playoff week; 46 changes undated; GG-2185/2189/2202 untouched. 15 `tests/test_copies.py` failures also fail on origin/main (GG-2215).
