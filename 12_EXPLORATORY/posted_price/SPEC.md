# W172.2 posted price on real trades: SPEC (committed before any scoring)

**Last reviewed:** 2026-12-22. EXPLORATORY look-back. No order, no switch, Kelly 0. Hypothesis id: **H-POST-1**.
Method: M3 (queue bounds, adverse selection, markouts), M5 (replay of a policy not run), M4 (BH, game clusters).

## Question
Does a one-contract posted bid, filled against real prints, earn more than zero per fill after the maker fee, even if we are last in line?

## Population
- Series: NBA and NHL winner (GAME), total, team total, points (PTS); NFL total and team total; MLB total and team total. No spreads,
  so no H-POOLED-1 market is touched. `seal.sealed` is still applied.
- Fit: games starting before 2026-11-06T00Z (2026-27 season to date; MLB 2026). Judge: 2026-11-06 to 2026-12-22. MLB has no judge games,
  so no MLB cell can survive.
- Sample, seed 1722: by game, one random market per game per cell, so markets in a cell are independent. Target 80 judge and 45 fit
  markets per sport x family (MLB 60 fit). Candidates, fit and judge alike: settled markets from the API with volume > 0 (selects on
  trading, not outcome; `scalar` settlements kept). A market with no two-sided quote at any post time is replaced by another game.
  (Amended before any pull: the first commit named `rows.parquet` for judge, which had dropped `scalar` results, e.g. scratched players.) Cells are pulled round-robin so the
  2,900-call cap truncates them evenly.
- Start time: Kalshi milestone `start_date` (the W170.1 rule), not expiration minus 3 h.

## Policies (fixed)
- Post time T: start - 6 h, - 2 h, - 30 min. Quote = close of the last one-minute candle ending at or before T, at most 60 min old, two-sided.
- Both sides: YES bid at `yes_bid`; NO bid at `1 - yes_ask`.
- JOIN: at the best bid, any spread. IMPROVE: best bid + 1c, only where spread >= 3c.
- Live from T to min(T + 30 min, start). One contract. Each (market, T, side, policy) is one post.

## Fills
Prints where the taker sold into our side (`taker_side` = the other outcome), strictly after T, at or before cancel.
- BEST: first such print at our price or lower (for NO, in NO price).
- WORST: first such print strictly below our price. Ties never fill us.
Both are always reported. Opposite signs = undecided. They are never averaged.

## Measures
- Net per fill: settlement value of our side - price - maker fee. `scalar` settlements use `settlement_value_dollars`.
- Fees (operator addendum 12-22, before any score; `money.fee()`'s table is stale): taker 0.07 p(1-p); maker 0.0175 p(1-p) on KXNBAGAME,
  KXNBASPREAD, KXNBATOTAL, KXNFLGAME, KXNFLSPREAD, KXNFLTOTAL, KXNHLGAME, KXMLBGAME, zero on every other series. Unrounded.
- Move: mid of our side at +1 / +5 / +30 min after the fill minus our price; also from T for filled and unfilled posts.
- Picked-off cost: net (held to settlement, at our posted price) of filled posts minus that of unfilled posts.
- Taking: same side, same T, at the touch, taker fee. Per post: posting EV (0 when unfilled) minus taking EV. Paired.

## Cells, intervals, bar
- Judged cells: policy x sport-family, sides and post times pooled (2 x 12 cells; the 4 MLB ones are fit only). Declared now.
  Breakdowns by side, hours to start and spread are descriptive; a breakdown is never a survivor.
- 90% intervals and one-sided p from 4,000 game-clustered bootstrap draws (seed 1722). BH q = 0.10 over the judge cells with >= 20
  games with a fill. Cells under 20 are "not judged".
- **Survives:** WORST-case net per fill > 0 on fit AND on judge, and judge passes BH. **Undecided:** no survivor, and in some
  cell BEST is above zero while WORST is not. **Hypothesis closed:** no cell is above zero on either bound.

## Modal outcome expected before scoring
BEST near zero or slightly positive on winner markets, WORST below zero everywhere; verdict "undecided" or "closed".
