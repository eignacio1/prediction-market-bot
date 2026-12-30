# W185.4 - one NBA price (2026-12-28/29)

**Verdict: bar met.** All on beats 184.2's three on player points and on rebounds and assists. Margin and total are unchanged by the added switch. The full path ran end to end with players and quotes. A made-up 429 loses no series; a made-up outage raises the alarm. `PM_NBA_TRIES=on` is in `deploy/board_switches_184.env` (second price only; `PM_BOARD_SECOND_PRICE` stays default OFF).

Note: with `all on` set against `player switch alone`, rebounds are very slightly worse (below). The bar is against 184.2's three, so both stay on.

## Together (held out, 2024-25 + 2025-26, 2,138 games, 29,791 rows; squared error; `together.py`, `TOGETHER.json`)
| stat | none on | 184.2's three | player switch alone | all on | all minus three (95%, by date) |
|---|---|---|---|---|---|
| points | 48.148 | 47.768 | 41.175 | 41.179 | -6.589 [-8.867, -5.099] |
| rebounds | 7.008 | 6.986 | 6.758 | 6.768 | -0.218 [-0.265, -0.175] |
| assists | 4.050 | 4.038 | 3.902 | 3.899 | -0.139 [-0.165, -0.111] |
| threes | 1.880 | 1.877 | 1.879 | 1.877 | 0.000 [-0.011, 0.011] |

Players against their team (points): share of rows cut to fit .319 (three) to .235 (all); named minus actual 4.11 to -1.45; absolute miss 14.72 to 11.48.

Margin / total squared-error roots are W184.2's: margin none 13.896, all 13.575; total none 18.895, all 18.321.

**Clash (named):** `PM_NBA_PACE_FOLLOW` on top of `PM_NBA_TRIES` costs rebounds +.0092 [.0009, .0175] against TRIES alone, and still helps assists (-.0031 [-.0055, -.0008]) and threes (-.0014 [-.0025, -.0003]). So it stays on, a judgment call; `PM_NBA_PACE_FOLLOW=off` in `.env` turns it off.

## End to end (server runner, dry, this Mac)
`scripts/nba_board_replay.py`: the 12-28 slate (4 games) as of 23:55Z on saved pre-game quotes, both passes, real runner. Log: `END_TO_END_26DEC28.log`.
- 1,556 rows each pass, 1,328 engine-priced and anchored, 0 errors. 65 markets unmodelled (double-double 51, triple-double 14).
- Peak memory: produce 253.6 MB, challenge 173.9, produce2 **283.5**, challenge2 135.2 (cap 300). Cumulative switches: 246.0 / 252.1 / 251.9 / 283.4, so TRIES adds about 31 MB. Under the cap, not by much.
- An earlier run on the 12-29 slate (9 games, props not yet listed): 35 of 35 series, 0 lost, produce2 286.6 MB.
- The quote step was left out of the replay, so its series counts are null there.

**Broke and fixed:** a pass whose rows all errored reported `ok` (seen with a bad input file: 1,556 of 1,556). The runner now says `failed:all_rows_errored`.

## What each switch moved (`one_game.py` for one game, `ONE_GAME_MINDEN.csv`)
- `PM_NBA_NO_REPORT_PRICE`: nothing (an injury report was available).
- `PM_NBA_TOTAL_V2`: game totals, team totals, spreads, moneyline, win margin and players (totals up to .05).
- `PM_NBA_PACE_FOLLOW`: players only.
- `PM_NBA_TRIES`: players only (up to .25). Every spread, total, team total, moneyline and win margin is identical, which confirms on the board that it leaves the game draw alone.
- Choices: every row is NO_BET (`no_tested_rule`) before and after. No choice changed; the model's side of the market flipped on some rows.

Against the market middle (spread 6c or less, middle .15 to .85; mean absolute gap today, then pace, then TRIES; one slate, not a score): points .090 / .087 / .079, rebounds .074 / .073 / .065, assists .064 / .064 / .061, threes .067 / .069 / .052, PRA .108 / .105 / .089, game total .069 to .052, team total .057 to .043, spread .043 unchanged.

**One game, DEN@MIN (377 markets).** Moved by 0.1c or more: total v2 249, TRIES 173, pace follow 164, none 107. Examples: DEN moneyline .6195 to .6205 (book .68/.69); over 224 .4895 to .5225 (.64/.65).
**A real miss:** Jokic 20+ points .617 to .390 (book .75/.77), 30+ .172 to .057 (.28/.30). TRIES takes the mean from 22.6 to 18.4; the box shows the last five at 18, 13, 14, 22, 24, so it follows recent form against the market.

## Series lost (GG-2208)
Before: 16 of 34 NFL reads got 429 and were dropped without a word (W184.2). After: the first pass waits and asks again on 429 and server errors, writes series asked / got / lost, and prints `ALARM BOARD_SERIES_LOST`. NBA 12-29 slate from this Mac: 35 of 35, 0 lost. Tests: `tests/test_w185_4_board_series.py` (all three sports). No new switch: the block directed it, and rows are unchanged when there are no errors.

## Found, logged, not fixed
- GG-2210: 17 games are saved twice (two feed ids) in the refreshed box file on this Mac. Before and after used the same file; the together table does not use it.
- GG-2211: steals and blocks rows are labelled `player_not_in_draws`; the draws do not carry those stats.
- GG-2192 (players follow the game): the board path now stamps it. GG-2203 (game and prop minutes, roster misses players): still open; a few listed players are not in the draws. GG-2176, GG-2188, GG-2200 to GG-2202: not touched.

## Not verified
- The server: nothing ran there. TO RUN: `bundle_nba_dry` (memory must stay under 300 MB; quotes step and series counts included).
- NFL and NHL were not run live with the new retry (tests only).
- The season-shifts stamp says no out list is applied while `who_out` lists players (its value weight is 0); not looked into.
- `PM_NFL_OWN_CENTRE` unchanged: a second number, never the price.

Travelled: down, every NBA total, team total, player and parlay leg reads this draw; across, the series retry serves football and hockey on the same run; back up, every saved row carries `bundle_switches`.

LIBRARY: nothing added.
