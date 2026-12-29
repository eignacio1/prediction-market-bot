# W184.3 — when waiting at a better price beats paying the ask, NBA props (S-22)

Written 2026-12-28, before any code, pull or score of this block. Changes after a look are dated amendments at the bottom.

## Expert sheet

- **Discipline:** head of market making at an electronic trading firm. Rejects: a fill counted on a touch; an average over fills that hides that the unfilled orders were the good ones. **Terms:** order (not fill) is the unit; worst place in line = a trade prints strictly through our price; markout = mid 5 minutes after the fill minus our price.
- **Method:** direct replay of orders we did not send over 1-minute quotes and prints, settled outcomes, game-clustered intervals, setting chosen on other dates (M3, M4, M5, M10). Rejected: a fitted fill-probability model (no queue or depth data to fit it on; a touch-or-through bracket says what we do not know).
- **Evidence:** 90% lower bound of worth per order at worst place above zero after Holm over the 8 kinds, and the same sign in both halves. **Reference class:** W172.2, W173.4, 182.1 §6, 183.6.
- **Likely failures here:** (1) a touch counted as a fill; (2) winner's curse over the grid; (3) settlement or line numbering wrong (GG-2199: use `strike`, never ticker digits).
- **Have:** 1-minute bid/ask/low/high/volume from 5 h to 30 min before tip, settlements. **Lack:** depth, queue, trade direction. **Proxy:** through (worst) and touch (best).
- **Web check (one search):** [market simulation under adverse selection](https://arxiv.org/pdf/2409.12721), [negative drift of a fill](https://arxiv.org/pdf/2407.16527), [queue models](https://www.mintlify.com/nkaz001/hftbacktest/concepts/queue-position). All model queue and adverse selection from depth or live fills, which we lack. Nothing better adopted.

## The two older results side by side

| | 182.1 §6 | 183.6 (`scripts/fills_back_build.py`) |
|---|---|---|
| Price offered | 1c over the best bid (spread 2c or more) | join the best price |
| Before the game | 240 min | the posts of `posted_price` (several leads) |
| Wait | 60 min | 30 min |
| Counts as a fill | trade strictly through | strictly through (worst bound) |
| Scored on | the settled result | 5-minute mid move and fee, times old map-arm nets; no settled result of the resting order |
| Games | 862, season 2025-26 | 39 to 94 NBA prop games, season 2026-27 |
| Says | +1.6c a FILL (19% filled); unfilled would have made 3.9c | adds .04c to .06c an OPPORTUNITY |

## Grid (declared; every cell is reported)

- **Offer:** join (best bid); inside1 (best bid + 1c, only when spread is 2c or more); mid (mid rounded down to the cent). Never at or above the ask.
- **Start:** 240, 120, 60 minutes before tip (the last quote ending at or before that time).
- **Wait:** 30 minutes, 60 minutes, to tip − 30. Where two are the same window it is run once; a window may not pass tip − 30 (the data ends there).
- **Side:** yes (over) rests at its bid; no (under) rests at its bid = 1 − yes ask. Fill: worst = a later candle trades strictly through; best = touches. A candle that ends at the order time is not used.
- **Money:** pay − price − maker fee (`money.fee`, 100 contracts); an unfilled order is 0. Settlement fractions kept. Every listed player-stat in the file is an order, whether or not they played.

## Judged once

- **Kind:** stat × side (points, rebounds, assists, threes × over, under) = 8. Price ranges are described and become lessons rows; they are not judged.
- **Setting:** one per side (pooled over stats), chosen on five of six contiguous date blocks by worst-place worth per order, scored on the sixth; all six rotations. So every judged order is scored by a setting chosen without its date.
- **Pass:** game-clustered one-sided 90% lower bound of the held-out worth per order above zero, Holm over 8, and held-out mean above zero in blocks 1-3 and in blocks 4-6.
- **If nothing passes:** closed as tested (parked for R&D), with games needed to see +2c per order at 80% power from the game-level spread.
- **Against:** taking the same side at the ask at the same minute (taker fee); no bet (0). Reported beside: what unfilled orders would have made; taking the ask at the end of the wait if unfilled, next to "wait and take" (M3); mid 5 minutes after a fill.
- **Old numbers:** 182.1 is rerun first, then moved to 183.6's setting one ingredient at a time (offer, wait, start, unit).
- A pass goes to shadow only, Kelly 0; the season was already read, so only new games confirm it.

## Amendment, 2026-12-28 (after the first run; the judge rule is unchanged)

- The fee is `quant.money.fee_rate` (rate per contract), not `money.fee` at 100 contracts: the block names `fee_rate`.
- Added and reported, never judged: worth counting a fill only where 100 or more contracts traded from the first trade through our price to the end of the wait (there is no depth or queue data).
- Population: the player-stats of 182.1's quotes file that have a settlement, matched on game and ticker.
