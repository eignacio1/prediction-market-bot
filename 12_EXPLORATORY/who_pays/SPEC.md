# W172.1 SPEC — who loses money on Kalshi (fixed before any outcome is joined)

Committed before the first pull. EXPLORATORY look-back. No capital, Kelly 0, no order.

## Question
On each public print, the taker crossed the spread and the maker waited. Where does the maker side, net of today's maker fee, earn money?
A pool is what **all** makers earned together, not what a new maker would earn.

## Population and split
- Series: KXNBA{GAME,TOTAL,TEAMTOTAL,PTS,REB,3PT}, KXNFL{GAME,TOTAL,TEAMTOTAL,TD}, KXNHL{GAME,TOTAL,TEAMTOTAL,GOAL}, KXMLB{GAME,TOTAL,TEAMTOTAL,HIT}. Each series is a "family".
- Game date is the Eastern-time date of the start. Start = `expected_expiration_time` - 3 h (NBA, NFL, NHL); MLB from the ticker (Eastern).
- **Fit:** 2026-09-01 to 2026-11-05. **Judge:** 2026-11-06 to 2026-12-22. One judge look.
- MLB has no games in the judge window, so no MLB cell can count. MLB is fit-only and is left out of pooled cells.
- `market_calibration/seal.py` `sealed()` is applied to every market (none of these series is a spread).

## Sample (seed 172)
- Unit = (series, split, game). Games drawn uniformly without replacement.
- Within a game, **one market**, drawn with probability proportional to its volume (every print of it then carries weight game-family volume / market volume).
- Quotas per series, fit / judge: NBA and NHL ladders 30 / 65; NFL ladders 30 / 55; NBA, NFL, NHL winners 10 / 20; MLB 15 per series, 8 for the winner.
- Units are pulled in order of the fraction of their quota already filled, so a stop at the call cap leaves every family at about the same fraction. Cap 2,900 calls in total at 1.2 s.
- Trades of a sampled market: the whole history when it fits 5 pages (5,000 prints) and the market is under 1,000,000 contracts and is not a game winner; otherwise time-sliced:
  - in game: 5 random 5-minute slices, weight = blocks / slices;
  - last 3 h before start: whole (up to 4 pages);
  - 3-6 h before: one random 30-minute slice of six;
  - 6-24 h before: one random 1-hour slice of eighteen;
  - over 24 h before: one random 6-hour slice.
  Note: if a slice or the 3 h window does not fit its page cap, it is re-cut into ten equal parts, two drawn, weight 5. The three strata before 3 h are an addition to the block's design, so that the "over 6 h" cell exists for winners.

## Accounting, per print
- Taker price = `yes_price` if the taker took YES, else 1 - `yes_price`. Value = settlement value of the side taken; `scalar` results use `settlement_value_dollars`; no settled result is dropped.
- Taker net = value - price - taker fee. Maker net = (price - value) - maker fee. Fees: `quant/money.py` `fee()` for that series and size, `live` phase for prints at or after start. **Today's fee table on every trade.**
- Check: taker gross + maker gross = 0 on every print.
- Block trades are not counted (negotiated off the book); their volume is reported.

## Cells
- Family (18).
- Within each family, and pooled over NBA+NFL+NHL families, one-way cuts: price paid by taker (0-10, 10-25, 25-40, 40-50, 50-60, 60-75, 75-90, 90-100 cents);
  side taken (YES, NO); favourite (price >= 50c) or longshot; print size in taker dollars (under 10, 10-100, 100-1,000, over 1,000);
  time (over 6 h, 0-6 h, in game).
- Also pooled by kind (winner, total, team total, player prop).
- A print is one fill, not one order, so the size cut is by fill size.

## Measures, per cell
- Maker net per contract (ratio of weighted sums), dollars per game-date ("per night") scaled to all games in the frame, share of the family's volume.
- 90% interval by bootstrap over games (2,000 draws, seed 172); a game keeps all its families together. Frame scaling: weight x (games in frame / games sampled), per series and split.
- Testable: at least 20 games on fit and 20 on judge.
- p = one-sided, maker net per contract > 0, cluster-robust (game) t on judge. BH at q 0.10 across all testable cells.

## Bar
A pool counts only if maker net > 0 on fit AND on judge, with the judge interval clear of zero and the cell passing BH. If none does, the result says so first.
The five largest pools that pass (by judge dollars per night, overlapping cuts of one family counted once) get a named payer.

## Fee addendum (12-23, applied before any result was read)

Fees come from the Wave 172 addendum, not `money.fee()` / `kalshi_fees.json`: taker 0.07 p(1-p) a contract on every series (MLB full since 12-14); maker 0.0175 p(1-p) on KXNBAGAME, KXNBATOTAL, KXNFLGAME, KXNFLTOTAL, KXNHLGAME, KXMLBGAME, zero on every other series here. Same $0.0001 round-up per order. `money.py` and the table are not edited (block 172.6 owns them).
