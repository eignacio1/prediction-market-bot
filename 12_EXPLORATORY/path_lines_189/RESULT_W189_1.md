# W189.1 - line cells on the shared game

**Built, off (`PM_GAME_PATH`). No pick and no order changed, on or off. Not finished as a decision change.**

## What it does with the part on
30 line cells log, on every row: our price from the saved game, the side that pays after that series' fee, the game's time and age, and why when there is no answer.
Moved game example: DET at BUF, winner BUF, ask 0.56. Our price 0.5395, no side pays. Home side a quarter goal stronger: 0.5975, the lean becomes YES (+2.0c).

## Cells
- Joined (30): NBA moneyline, spread, game total, team total; NFL moneyline, spread, team total; NHL moneyline, puck line, game total - T1, T2, T3.
- Out (3): nfl_game_total T1-T3. The saved game keeps Kalshi's total. `our_price` says so, but the socket only calls covered cells, so **those rows and baseball's carry no reason** (798 NFL rows on the night). The socket was not this block's file.
- NFL team total now answers: margin ours, total Kalshi's; the row says it in `basis`.

## One saved night a sport (`run.py`)
| | NBA | NFL | NHL |
|---|---|---|---|
| games | 4 | 14 | 7 |
| covered rows, answered | 1224, 100% | 2292, 100% | 312, 100% |
| 3c push of our price moves the lean | 41% (465/1131) | 46% (891/1956) | 81% (222/273) |
| game push (1 pt, 1 pt, 0.25 goal) moves the lean | 13% (150/1131) | 15% (300/1956) | 66% (180/273) |
| picks moved | 0 | 0 | 0 |
| contradictions inside a game | 0 | 0 | 0 |
| 20 rows by hand | 20 agree | 20 agree | 20 agree |

- Picks cannot move: every leaf is fixed at no bet. The lean moves, the pick does not.
- Under the game push the lean moved in 27 of 30 cells. NBA moneyline (3) moved price only, on 4 games.
- The same quotes stand in for all three bands, so bands repeat each other. Row times are the game's time plus 1 h.

## Age limit: T1 9 h, T2 12 h, T3 12 h (`age.py`, archive 12-20 to 12-29)
Longest age with under 25% of lines moved 3c or more, worst sport. T1 NBA 19% at 9 h, 27% at 12 h. T2 NBA 19% at 12 h, 38% at 18 h. T3 NBA 24% at 12 h, 30% at 18 h.
T3 is read off weekday 17:00-23:00Z (the archive has no start times); NFL T3 was not measured.

**What the limit costs today:** the pre-game engines run 07:05Z and 14:30Z. From the 14:30Z game, T1 rows after 23:30Z and T2/T3 rows after 02:30Z answer "too old". The late re-price writes the second root, read only with its lead switch. Computed from the schedule, not counted on server rows.

## Untouched and memory (`untouched.py`)
4,626 rows through the router, part off and on: today's fields identical (sha256 c7e51ea4…), 0 errors, the game block on 3,828 rows. Peak 92.7 MB off, 92.9 MB on.

## Also changed
`line_answers.our_price` no longer refuses a football team total. It also reaches `scripts/results_back.py` (the morning job, running), which now fills our price on those rows, and the OFF Wave 183 block.

## Not verified
Nothing ran on the server. No server row, age or memory is measured. Nothing is graded on results.

## To run
`path_lines_dry_read`: writes nothing; rows answered, reasons, oldest game, peak memory. Outside 16Z-04Z.
