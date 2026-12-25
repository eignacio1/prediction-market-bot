# Session Handoff — 2026-12-25T21:51:13Z (W181.1, NBA price, second half)

<!-- session-meta
task_id: W181.1
tier: STANDARD
timestamp: 2026-12-25T21:51:13Z
commit: a2fb006
one_line_summary: W181.1: NBA morning price built (OFF); prop quotes priced 403->543 of 546; late-season minutes add nothing
gg_touched: GG-2188
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NBA)
gap_delta: replay quotes priced 403 -> 543 of 546 (12_EXPLORATORY/nba_181/REPLAY.json); gap to Kalshi 2025-26 offline refit 2.92 -> 2.67 points, not applied live (AFTER.json)
pattern_sweep: accented-name matching; grep _norm_surname src/ -> main NBA prop arm and its readers share it (frozen, GG-2188, not changed); V2 matcher fixed
surface_delta: 0 running components; one new switch PM_NBA_NO_REPORT_PRICE, OFF
-->

## RESULT
Full tables: `12_EXPLORATORY/nba_181/RESULT_W181_1.md`.
- Price before the report: beats today's fallback, 2022-25 squared margin error -8.84 [-11.66, -6.09] (MORNING.json). Built, OFF.
- Quotes (50-game replay): 403 -> 543 of 546; 95.8% within 2c of offline (REPLAY.json).
- Late-season minutes: -0.013 [-0.121, +0.094] alone. Not wired.
- Refit with player worth minus today: all -0.31 [-0.95, +0.32]; from February -1.17 [-2.23, -0.06] (AFTER.json, an extra look; none of the declared three survives Holm).
- Gap to Kalshi, today -> refit: Dec 2.28 -> 2.09, Jan 2.15 -> 2.09, Feb 3.36 -> 3.14, Mar 3.31 -> 2.94, Apr 4.11 -> 3.65.

## METHODS
M2, M3, M10, M12: leave one season out, 95% by date, smallest visible gain printed first, live replayed against offline.
LIBRARY: M12 - live uses last season's positions; that is most of the live/offline prop drift (23 quotes over 2c falls to 7 with this season's).

## TO RUN
No box keys. Nothing installed. Switching `PM_NBA_NO_REPORT_PRICE` on needs the window's call.

## OPEN FOR THE WINDOW
- Weights: form 0.586, stakes 0.781, home b2b -2.334, away b2b 1.996, worth 0.584 for `season_shift_weights.json`. Apply with player worth or not at all.
- GG-2188: frozen prop arm drops accented names.
- Follow-ups: this season's positions live; traded players on the team side; why the morning price beats the with-report price.

## NOT VERIFIED
- Live box name spellings beyond the replay's.
- Traded-player fix: unit test only (the replay had no trade).
- Nothing read from the server.
- 2025-26 has been read many times.
- prepush: CLEAN, with tests/test_silent_arms_coverage.py ENV-SKIP (Python 3.9), test_project_served_with_back_link_and_cached PRE-EXISTING (GG-2186), and 155 tests of changed-data readers cut by its limit.
