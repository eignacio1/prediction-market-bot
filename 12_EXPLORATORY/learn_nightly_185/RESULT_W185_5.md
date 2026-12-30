# W185.5: the worth the trees read now moves with results

**Built, OFF, nothing live has changed.** `PM_FRESH_WORTH` is off and off is byte-identical. No order, no install, $0.

## What it does when on
Settled shadow rows become one row per night, cell, arm and price range (`results_back.py`). `fresh.py` blends them into the worth in the
choices file: at most 1c of movement a week, and a separate running count of losses switches an arm off. The rule is in `SPEC.md`, written
before the replay, with one amendment (A1: only nights after a file's `as_of` date count).

This is not retraining (Hard Rule 4). It moves the worth of an arm from that arm's own results inside fixed bounds. No model, frozen test
or test book is touched.

## What it reaches
- **23 cells**: 13 NBA player, 9 NFL player, 1 NHL team total. 115 price ranges. **Every one is NO_BET today**, so turning the switch on
  changes no answer until an arm has 30 nights of its own and is positive by more than its noise.
- **Not reached:** the 33 game-line cells (they ask gap and ladder gap, and are read by `line_answers.py`, not owned here) and the parlay cell.
- **Enough settled rows:** not counted. The ledger is on the server and was not read. The W183.4 run settled NBA 3,623, NFL 1,164, NHL 0
  rows in total, not per cell, and they are dated before the files' `as_of`, so they do not count.

## Replay: 2026 NBA half season (01-01 to 06-13, 142 nights), resting bids, filled only on a trade through our price
| | orders | per order |
|---|---|---|
| worth frozen | 10,967 | +1.15c |
| worth moving | 7,712 | +1.87c |

Difference +0.72c, 90% interval by game [0.36, 1.11]. The bar (no worse) is met. **Read it narrowly:** nearly all of it is one switch-off,
points over on 01-11. The interval counts games, not the number of decisions, so it is not evidence the rule is good in general.
It also missed one: rebounds under went from -0.8c to +0.9c and was never switched on.

## Planted arms (100 runs, 7.4c of noise a night, arm dies about night 100)
| plant | off within 30 nights | median | 9 in 10 by | never in 200 |
|---|---|---|---|---|
| falls to -2c | 70 of 100 | 22 | 49 | 0 |
| falls to zero | 21 of 100 | 63 | 194 | 10 |
| only unlucky (+2c, 170 nights) | stayed on 94 of 100 | | | |

"-2c is off within 30 nights" is true of the typical run, not of every run. Some runs were already off before the plant (5 and 3).
**To move one answer:** 30 nights at the least to switch an arm on; about 22 to switch off one losing 2c. A worth moves at most 1c a week.

## Three changed answers, checked by hand
01-03 threes under off, 01-04 back on, 01-11 points over off. `handcheck.txt` walks the 01-10 night for points over from the order log
to the lesson to the answer: 20 orders in 6 games, -14.42c; 5 filled and none won; 5 of the 15 that did not fill would have won.
An off arm can still show a positive worth (points over: +0.16c): the loss count decides off, not the worth.

## Order streams (all demo; a fill rate only, no worth moves)
| stream | writes the line |
|---|---|
| `arm_orders` | yes, on orders before 11-20 only (H-EXEC-4 seals the rest) |
| `props_arm_orders`, `engine_arm_orders`, `props_shape_orders` | yes, through the same fill join |
| `scorer_rest` | yes, from its own cancel rows |
| `ride_board` | no: its rows are `ride_order`, not `arm_order`, and record no fill. Not one of the five |

`run_fills_back_nightly.py` is not installed, so nothing is written yet. No choice reads these lines.

## TO RUN
- `results_back_run` (existing key). `fills_back_nightly_run` (existing, prints only). Installing either needs approval by name.

## Not verified
- Memory on the server for either job. `fills_back` now joins four logs under a 200 MB cap, never measured; `results_back` has one more
  pass under 250 MB.
- No real ledger row has gone through `night_rows`; its tests use made-up rows.
- The stream logs were not read; their row format is taken from the writing code and tested on made-up rows.
- Neighbour pooling was not scored on its own.
- 185.1: its judged rule is not touched. `resting.py` was not edited.

## OPEN FOR THE WINDOW
- Game lines need `line_answers.py` to read `FRESH.today` before 33 of the 56 cells can learn.
- Switched on, the nightly update learns from live games after 11-01. Do not switch on while 185.1 needs them untouched.
- `results_back` waits on server memory; until it runs, the switch has nothing to read.

travelled: down to 23 cells' arms; across by shared pooling; back up: settled results to choice (OFF), fill rates to a file nothing reads.
Method: M4 sequential evidence (a running loss count for off, a capped blend for worth), M11 planted failures. Source: https://arxiv.org/pdf/1711.03539
Failure modes checked: chasing one week (cap), bad luck (planted), a zero arm (slow: reported), untraceable change (tickers on every row).
LIBRARY: M4 - a switch-off needs its own running count; a capped blended worth alone can stay positive while the arm is losing.
