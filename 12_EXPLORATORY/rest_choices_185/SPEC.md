# W185.2: does our price help choose where to wait? (declared 2026-12-28, before any score)

## Expert sheet

- Discipline: conditional execution (which passive orders to send), as a head of a systematic options desk would run it.
- Terms: worth per order sent (unfilled = 0); adverse selection (we fill when wrong); conditioning variable; out-of-fold; placebo (shuffled signal).
- Method: a short nested tree with partial pooling to the parent. Rejected: a fitted regression or forest on worth (about 1,200 games would let it find its own noise).
- Evidence standard: held-out date blocks, errors clustered by game, 80% interval of the paired difference, shuffled signal fails, both halves shown.
- Reference class: fill probability and return after a fill move against each other, so a resting order needs a separate signal ([arXiv 2502.18625](https://arxiv.org/pdf/2502.18625v2)).
- Failure modes: our gap stands in for the price level; a gain that is only the spread or the hour; a cut that lives in one half of the season.
- Have / lack / proxy: one-minute quotes and trades; no queue position (fill only on a print through our price); no live measure of how sure we are, so the minutes model's spread is the proxy.
- Search (one query): nothing better on a decision tree for placement; the method above stands.

## Data and order

- Every listed market in `exp_output/NBA_PROPS_W182_1/raw` with our price `v2` in `nba_props_tree_182/quotes.json.gz`, all four stats. No outcome from 2026-11-01 on.
- Order minute: the last HH:39 that is at least 240 minutes before tip (the server's hourly run). Quote = last candle at or before it. NO bid at `1 - ask + 0.01` when the spread is 2c or more; pulled at tip-30; filled only if a trade prints through it; maker fee charged.
- Score: cents per LISTED market (no order = 0), paired by game.

## Questions, order and leaf limits

Asked in this order. A node splits only if every child holds 400 or more orders in the training rows; 24 leaves at most.

1. stat (4)
2. spread: under 4c, 4c or more
3. our gap = `v2` minus the middle: under by 3c or more, within 3c, over by 3c or more
4. how sure: our minutes spread over our expected minutes (`sd_min / min_exp`), below or above the stat's median
5. hours to tip: under 4.45, 4.45 or more

"Star out" is not one of the shared questions: tested in the step table, never a leaf. If the live row cannot supply "how sure", it is tested and left out of the choices file.

A leaf's worth starts from its parent and moves with its own games (partial pooling of the differences from the parent). A leaf rests only if its pooled worth minus one standard error is above zero.

## Steps (each must beat the one before)

| Step | What it knows |
|---|---|
| S0 | the simple rule: points and threes unders, spread 2c or more |
| S1 | tree on stat and spread |
| S2 | S1 plus our gap. S2 minus S1 is what our price adds |
| S3 | S2 plus how sure and hours |

Controls, reported: the same as S2 with the price level (middle under or over 35c) in place of our gap; star out added to S1.

Held out: six date blocks, leaves learned on five, scored on the sixth. Also shown: both halves of the season for each step and cut, and in-sample beside held-out.

Shuffle: 200 runs permuting the gap within night and stat (permuting `v2` itself would turn the gap into minus the price and keep a price signal). The median shuffled S2 minus S1 must sit near zero and the real one above the 90th percentile. A plain `v2` shuffle is reported too.

## Smallest gain the sample can show (before scoring)

Worth per order has a spread of about 35c. With about 3,000 orders where tree and rule differ, about 20,000 listed markets and errors near independent, the standard error of the difference is about 0.1c per listed market. So the 80% interval clears zero from about 0.13c per listed market (about 0.9c on each differing order); 80% power needs about 0.2c.

## Bar

Tree (S3 as shipped) beats S0 per listed market with the 80% interval above zero; the shuffled tree does not; at least 10% of answers change when our price moves 3 points on 200 markets. If the first or the last fails, the simple rule ships in the choices format and our price is not yet needed.
