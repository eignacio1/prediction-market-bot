# W190.4: the record on a string (what its orders did, what it was worth)

## Expert sheet
- Discipline: performance attribution and execution analysis on few, linked outcomes. Terms: fill rate per order sent, clustering by game, partial pooling (shrinkage), scope.
- Method: count games, lean a thin cell on its parent with weight g/(g+10), from all -> sport -> market -> own -> own price. Rejected: a tau fitted across sibling cells (DerSimonian-Laird): with one week of nights most cells are all-filled or none-filled, so tau is noise.
- Evidence standard: an order's fill is read only from the venue's answer to our cancel; unknown stays unknown. Every worth carries net, error, games, scope, source.
- Reference class: execution attribution (fill probability, e.g. https://arxiv.org/pdf/2403.02572); nothing better found for pooling sparse fill cells (search 12-30).
- Failure modes here: (1) 40 bets on one game counted as 40; (2) a resting order booked on the string that pays the ask; (3) a sealed result leaking through a group average.
- Data: have, order logs and the cancel log (game-line orders 11-12..11-19 saved). Lack: fill time, box logs for four streams. Proxy: seconds until the cancel answered; made-up orders in the same shape.

## What each stream may give back
| stream | may give back | sealed |
|---|---|---|
| ARM_ORDERS, ENGINE_ARM_ORDERS | sent, filled or not, how long it stood | price against the market, profit, won or lost; no price at all from 12-17 |
| PROPS_ARM_ORDERS | the same | and for NBA players from 11-01: the count of orders, nothing else |
| PROPS_SHAPE_ORDERS | NBA from 11-01: the count. Otherwise counted | the shape arm is not an arm of the frame: "no matching string: shape" |
| COMBO_RFQ_DEMO | count of requests | not an arm of the frame: "no matching string: combo" |

## Which string an order is
The same trade only: (sport, market, band, arm, side, way in). An order that rested at the touch is the waiting string (arm REST, way `rest`); the arm that sent it
is kept as a breakdown (`by_arm`). An order that crossed is that arm's `take` string. Price band (own price, 20c wide) only for orders sent before 12-17.

## Fill, from the cancel log
contracts = floor(stake / own price), at least 1 (the client's own rule). `cancel_ok`: filled = contracts - reduced_by. `already_terminal executed`: filled.
Anything else (no cancel row, `cancel_failed`, already cancelled by someone else): unknown, counted apart, in no rate.

## Leaning on the group
For fills (rate) and worth (net): value = w x own + (1-w) x parent, w = games / (games + 10), applied from all sports down to the string's own cell.
Scope is the narrowest level that has any game: `own_price`, `own`, `market`, `sport`, `all`. Demo fills are scoped `demo:` and never enter a worth.
Error: clustered by game, never below the add-one binomial error on games (a 3-of-3 cell has no zero error). Groups pool the same arm and way in.

## Worth
From two unsealed sources only: the morning job's settled night rows (taker net, onto `take` strings) and the waiting-bid replay lessons (one tick inside,
onto REST strings, scope says "replay"). A fill never writes a worth. `record.py` ranks nothing.

## Out of scope
No order, no install, no result read, no edit to another stage.

## Addendum 2026-12-30, after the spec commit and before the first test: the frame changed (0b400504, 22:10 PT)
Every arm now has both ways in and `REST` is no longer an arm. So a waiting order lands on **its own arm's** waiting string (not a `REST` arm; no
`by_arm` breakdown), a crossed order on that arm's take string, and a waiting-bid replay lesson reaches **every arm's** waiting string on its side.
Fills and worth do not differ by `view`.
