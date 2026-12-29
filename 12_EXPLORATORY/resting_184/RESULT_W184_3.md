# W184.3: when waiting at a better price beats paying the ask (NBA props)

## Answer

- **Rest, do not take, on points unders and threes unders.** A NO bid one cent inside the spread (spread 2c or more), placed 240 minutes
  before tip and left until 30 minutes before, was worth **+2.00c an order** on points (90% lower bound +1.16c) and **+2.54c** on threes
  (+1.42c). Taking the same side at the ask at the same minute lost 6.04c and 5.19c. Both passed after correcting for the 8 kinds tried and
  were positive in both halves of the season.
- **Overs never pay** (about 3% to 7% fill, worth -0.04c to -0.24c an order). **Assists and rebounds unders are not shown** (+1.10c, +0.72c).
- **Evidence grade:** one season that had already been read. It goes to shadow; only new games confirm it. Nothing is switched on.

## The two older numbers: both stand, and they measured different things

182.1 rerun first: it reproduces exactly (23,020 orders, 19.4% filled, +1.59c a fill, 862 games with fills, unfilled would have made +3.89c).

| Setting (worst place in line) | Fill | Worth per order | Per fill | Under, per order |
|---|---|---|---|---|
| 182.1: 1c inside, 240 min, 60 wait | 19% | +0.31c [0.13, 0.49] | +1.59c | +0.80c |
| join, 240 min, 60 wait | 7% | +0.10c | +1.42c | +0.21c |
| join, 240 min, 30 wait | 3% | +0.10c | +2.78c | +0.21c |
| join, 120 min, 30 wait | 6% | +0.09c | +1.63c | +0.21c |
| join, 60 min, 30 wait | 8% | +0.02c | +0.21c | +0.11c |

- **182.1's +1.6c** is per FILL. Per order, which is what a choice is worth, it is +0.31c. Much of the gap to today's +2c is the wait: on points
  unders, 60 minutes fills 46% (+0.91c an order) and leaving the bid until 30 minutes before tip fills 74% (+2.00c).
- **183.6's .04c to .06c** fits joining the best price for 30 minutes: few fills, so very little per order. It also used a different score
  (5-minute mid move on this season, old map nets), so this is consistent with it, not a rerun of it.

## By kind (held out: setting chosen on five date blocks, scored on the sixth)

| Kind | Orders | Games | Fill worst / best | Worth per order, worst [90%] | Best | At the ask | Halves | Pass | Games for 2c |
|---|---|---|---|---|---|---|---|---|---|
| points under | 3,885 | 977 | 74% / 82% | +2.00c [1.16, 2.86] | +2.46c | -6.04c | +4.14 / +0.91 | **yes** | 503 |
| threes under | 2,099 | 819 | 63% / 71% | +2.54c [1.42, 3.65] | +3.29c | -5.19c | +2.90 / +2.29 | **yes** | 693 |
| assists under | 2,434 | 903 | 49% / 59% | +1.10c [0.25, 1.91] | +1.74c | -5.06c | +0.65 / +1.35 | no | 470 |
| rebounds under | 3,092 | 933 | 52% / 61% | +0.72c [-0.12, 1.49] | +0.63c | -6.38c | +0.24 / +1.00 | no | 422 |
| points over | 4,188 | | 7% / 12% | -0.24c | -0.28c | -5.31c | | no | 36 |
| assists over | 2,690 | 941 | 4% / 7% | -0.18c | -0.07c | -6.33c | | no | 38 |
| rebounds over | 3,439 | | 3% / 6% | -0.04c | -0.12c | -4.20c | | no | 25 |
| threes over | 2,304 | | 3% / 7% | -0.12c | -0.47c | -8.64c | | no | 26 |

Under, all stats: +1.56c [1.06, 2.06]. All orders: +0.67c [0.43, 0.91]. Price ranges are in `RESULT.json`; all 21 settings are in `grid.csv` (git-ignored; `resting.py` rebuilds it).
The under side chose the same setting in all six blocks. The over side chose three different ones: there is nothing stable to find there.

## What we do not get

- Unfilled points unders would have made +4.98c, filled ones +2.71c; threes +9.66c against +4.03c. **The fills are the worse bets.** The
  average order is still positive.
- **Taking the ask late rescues nothing:** rest then take was worse than resting alone everywhere (all unders -1.07c [-1.79, -0.38];
  taking the unfilled ones at the end of the wait lost 6.69c each). Unfilled stays no bet.

## One slate: 12 April 2026 (`slate.py`, in-sample, illustration only)

122 prop markets at 240 minutes. At the ask: NO_BET on all. Allowed to wait: **60 would rest** (38 of 39 points, 22 of 22 threes, no
rebounds or assists).

One market before and after, `KXNBAPTS-26APR12ORLBOS-ORLPBANCHERO5-20`, book 54 / 58: before, no bet; after, rest NO at 43c, placed 4
hours out, cancelled 30 minutes before tip, +2.2c expected per order (the price range's number).

## Into the choice

- `lessons/resting.jsonl`: 17 rows (8 judged kinds, price ranges, one borrowed row per side marked for other sports that never answers).
  Note: the over side wrote no rows because no single setting held across blocks.
- `arm_costs/resting.py` behind `PM_RESTING_ARM`, OFF. Off returns the same object, tested. The shared format has no rest field, so the
  answer is carried beside the choice and no arm or pick changes.

## When it fails, and what was not verified

- One season, already read. Only the strike nearest each player's season mean was tested.
- Points weakens in the second half (+0.91c) and March, the largest month, was -0.4c. Early November was negative for both.
- No depth or queue data. Counting a fill only where 100 or more contracts traded afterwards: points +1.25c [0.53, 1.99], threes +2.11c
  [1.19, 2.94]. A real order's size and place in line are unmeasured.
- A real bid can move the price; a replay cannot show that.
- Not verified: any 2026-27 game, any live or demo order, any other sport.
- A kind with few games does not yet start from its neighbour's number inside one sport; each kind uses its own.
- Nothing updates these rows from our own fills yet.

## OPEN FOR THE WINDOW

- `board_draws/challenger.py` (nobody's file this wave): wrap `prop_decision`'s result in `arm_costs.resting.with_rest(...)` so shadow rows
  log the answer. Without it the switch changes nothing on the box.
- The shared choice format has no "rest at this price" field.

## Method

M3 (execution against take and wait), M5 (orders we did not send), M4, M10. Expert sheet and grid committed before any code (`SPEC.md`).
Why: the unit is the order, so an unfilled bid counts zero and a high per-fill number cannot hide a low fill rate. Failure modes checked:
touch counted as fill (worst place requires a print through), fills being the bad orders (measured above), setting picked on the scored games
(date-block holdout), many kinds tried (Holm), one half carrying the result (halves), thin prints (100-contract variant).

LIBRARY: M3 - score a resting order per order sent (unfilled = 0); a per-fill number can be five times the per-order one.
