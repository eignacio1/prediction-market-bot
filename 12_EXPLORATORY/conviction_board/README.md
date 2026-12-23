# The conviction board (EL-01)

> Operator, 2026-12-23 14:27 PT: "this needs to just be a tool that we use as another measuring method for refinement. We could use it on the basis of routing -- it could be for larger tickets (obviously scored with kelly and risk etc etc once running at optimum)." 14:43 PT: "let's get this built so we have a better sense of our betting matrices."

**What it is.** A read-only measuring tool: every night it lines up our best bet from each game, ranks them by how wrong we think the price is, keeps ten, and scores the rank against what happened. It prices, routes, sizes and orders nothing.
Core `src/prediction_market_bot/research_desk/conviction.py`; run `scripts/conviction_board.py --history` or, on the box, key `conviction_board_read`. Tests `tests/test_conviction_board.py`.

**What it answers.** Do the top picks beat the lower ones · do the ten beat betting everything · how much of our gap comes true, by market · the matrix, market by price.

**Two rankings.** *Raw*: the engine's own gap. *Marked down*: the gap times the share of past gaps in that market that came true, learned from earlier nights only (half weight at 100 games). With no record, nothing is trusted.

## First read: the history in the repo (`HISTORY_2026.md`), EXPLORATORY

5,002 contracts, 1,428 games: MLB 2026 game lines 6 h out, NBA winners February to April 2026 (an older engine, W109.1). At the ask, fee paid, no fills.

1. **Our conviction carries no information yet.** The top three a night said +12.6c and made -1.3c [-4.5, +2.0]; ranks four to ten said +5.8c and made -4.9c [-7.9, -2.0]. Top three minus the rest: +3.3c with a standard error of 2.6c, not shown.
2. **Ten a night did not beat betting everything:** -3.3c [-5.5, -1.1] against -2.0c [-4.0, -0.1].
3. **No market has a track record.** The share of our gap that came true spans zero in all five. Marked down by it, the board is empty on 153 of 210 nights.
4. **The NBA engine is too timid, and that is where its "conviction" comes from.** Where the market says the home side is 12%, we said 28% and it won 5%; at 89% we said 78% and it won 90%. So the biggest gaps are nearly all underdogs: 49 bets under 10c, none won. Whether today's engine (v3 / v4) does the same is NOT checked.

**So what.** The size of our gap is not conviction; it mostly measures where the engine is wrong. The board should rank on reasons that agree (who is out, role, matchup, line move) and on engines whose spread is right. 176.4 puts the first of those on the row.

**Limits.** Two sports, one decision time, one old NBA engine. Game lines, no props. Not a forward test. The MLB player-hits file was left out: its "our probability" column is the market's mid on every row.
