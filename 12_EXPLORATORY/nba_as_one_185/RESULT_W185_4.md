# W185.4 - one NBA price (PARTIAL: stopped at a usage limit, 2026-12-28/29)

## Together (held out, 2024-25 + 2025-26, 2,138 games, 29,791 rows; squared error; `together.py`, `TOGETHER.json`)
| stat | none on | 184.2's three | player switch alone | all on | all minus three (95%, by date) |
|---|---|---|---|---|---|
| points | 48.148 | 47.768 | 41.175 | 41.179 | -6.589 [-8.867, -5.099] |
| rebounds | 7.008 | 6.986 | 6.758 | 6.768 | -0.218 [-0.265, -0.175] |
| assists | 4.050 | 4.038 | 3.902 | 3.899 | -0.139 [-0.165, -0.111] |
| threes | 1.880 | 1.877 | 1.879 | 1.877 | 0.000 [-0.011, 0.011] |

Players against their team (points): share of rows cut to fit .319 (three) to .235 (all); named minus actual 4.11 to -1.45; absolute miss 14.72 to 11.48.

Accuracy bar met. One small clash: PM_NBA_PACE_FOLLOW on top of PM_NBA_TRIES costs rebounds .009 [.0009, .0175] against TRIES alone. Not fixed.
TRIES does not touch the game draw (margin and total as W184.2); this was NOT re-checked on the board.

## End to end (server runner, dry, this Mac, slate 26DEC29, as of ~03:00Z 12-29)
produce 9 games 249.9 MB; challenge 882 rows, 35 of 35 series, 0 lost, 121.7 MB; produce2 9 games **286.6 MB** (cap 300); challenge2 882 rows, 116.6 MB; 0 failed, 52.5 s.
Draws stamps show TRIES (19 of 19 players in BKN@POR), pace follow, total v2 and season shifts on the path.

## Kalshi errors (GG-2208)
The first pass now retries 429 and server errors, records series asked/got/lost, and prints ALARM BOARD_SERIES_LOST. Tests: `tests/test_w185_4_board_series.py`.
No new switch: the block directed the change; rows are unchanged when there are no errors.

## Switch
`PM_NBA_TRIES=on` added to `deploy/board_switches_184.env` (second price only).

## Not done / not verified
- No player market was priced end to end (12-29 props were not listed yet).
- Quote step failed for lack of VENUE_API_KEY, so 0 rows were anchored and no choice was checked against a live price.
- One real game, every price and choice before and after: not done.
- Memory without TRIES not measured. Server not run (key `bundle_nba_dry`).
- prepush_check, handoff, push and PR: not done.

LIBRARY: nothing added.
