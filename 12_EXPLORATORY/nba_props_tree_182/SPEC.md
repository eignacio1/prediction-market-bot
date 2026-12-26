# W182.1 — does our NBA prop price add anything to Kalshi's on a season of quotes, then the tree

Written 2026-12-25, before any pull, price or result join. Changes after a look are dated amendments below.

## Expert sheet

- **Discipline:** head of player-props trading at a betting group. Rejects: a mid treated as a fill, a leaf chosen and judged on the same games, twenty props from one game counted as twenty bets.
- **Terms:** mid = (yes bid + yes ask)/2; taker cost = ask (or 1 − bid for under) + fee; gap = our price − mid; weight = how much of the gap shows up in results.
- **Method:** encompassing regression of the result on the mid and the gap, game-clustered (M3, M4). Rejected: comparing Brier / log loss of our price alone with Kalshi's, which answers "who is better", not "does ours add".
- **Tree:** M1 partial pooling of per-game means, arms on a 90% game interval, five-blocks-fit one-block-graded (M10).
- **Evidence:** weight's 95% game-clustered interval above zero AND blend beats Kalshi on held-out log loss. **Reference class:** football's margin (weight about .26).
- **Likely failures here:** (1) quoting only players who turned out to play (look-ahead); (2) stale or one-sided books read as a price; (3) a chance leaf from many splits.
- **Have:** 1-minute candles, box, pre-tip injury reports and lineups. **Lack:** depth of book, props before mid Nov 2025. **Proxy:** traded-through for a resting fill.
- **Web check (under 10 min):** one search found no published test better suited than the clustered encompassing regression; nothing newer adopted.

## Universe (chosen from pre-game information only)

- Games: 2025-26, every game with a Kalshi prop event (`KXNBAPTS`, `KXNBAREB`, `KXNBAAST`, `KXNBA3PT`), playoffs included and marked.
- A player-stat enters if Kalshi listed them and they had at least 3 earlier games this season in the box scores. Strike = the listed strike nearest their mean of that stat over those earlier games (ties: the lower strike). Whether they then played is never used to pick.
- Our price: v2 (Wave 180) for the yes side of that strike, lineup and injury report as of tip − 240 min. A player with no v2 price (outside the roster rule: under 4 games or 10 minutes, or not in the top 10) is counted and dropped from everything. That rule uses earlier games only. A listed player who did not play gets the same pre-game v2 price as anyone else; if one cannot be computed, the number is reported and the tree is re-run with them priced at settlement as a bound.
- Quotes: yes bid, ask and volume at tip − 240, − 60 and − 30 min (last candle at or before the time). A quote needs both a bid and an ask, 0 < bid < ask < 1. Missing ones are counted, never filled.
- Settlement: Kalshi's `settlement_value_dollars` (a listed player who is active and never plays settles at the last fair price).

## The one judged number

OLS over all quotes with a tip − 240 quote and a 0/1 settlement:
`y − 0 = a[stat] + b·mid240 + w·(v2 − mid240)`, **w** with a 95% interval from resampling games. Price and quote are as of the same time, four hours out.
Reported also: without the 127 games whose bet results 179.2 read; playoffs apart; by stat (four p-values, Holm); at the 60 and 30 minute mids (our price still the 4-hour one).
**Beside it:** log loss of the mid alone against `clip(mid + w'·(v2 − mid), .01, .99)`, with w' fitted (no intercept) on the other five date blocks; difference by game.

**Bar:** w's interval above zero and the blend's held-out log loss below the mid's. Otherwise: the hypothesis "v2 adds to Kalshi's prop price at four hours" is closed (W182.1) and parked, and the interval is written in plain words.

## Date blocks

All quoted games ordered by date, cut into six contiguous blocks of about equal game counts (a date is never split). Each block is graded by a fit on the other five.

## Tree (described; not the judged number)

- Bet time: tip − 60 min. Each quote gives two rows, over and under. Taker: over pays ask60, under pays 1 − bid60, plus `quant.money.fee` per contract (100-lot). Net = payout − price − fee.
- Levels, in this order: side (over / under) → stat → price tier of that side's mid (<.35, .35–.45, .45–.55, .55–.65, ≥.65) → move of that side's mid from 240 to 60 (toward ≥ .02 / against ≤ −.02 / flat) → our price on that side minus its mid at 60 (above ≥ .05 / below ≤ −.05 / near) → role (mean minutes before the game: ≥30, 20–30, <20) → a missing star on their team at 240 (yes / no).
- Node value: mean of per-game mean net, partially pooled to its parent with weight tau²/(se²+tau²), method of moments per level, se floored as `tree_refit_nba`.
- Arms: BET or NO BET. A bet is labelled **ride** (side mid ≥ .5), **fade** (< .5) or **follow** (move toward). A leaf bets only if it has ≥ 20 fit games and the pooled 90% interval (mean ± 1.645 sd) is above zero.
- Reported: net per bet by game over the six graded blocks with its 90% interval and upper limit; against no bet and always-under; the leaf table. Declared version: with our-price level. Also run and listed: the same tree without it.

## Checks before the tree is read

1. **Shuffle:** permute settlement among quotes within (stat, price tier), 20 times. The tree should arm almost nothing; report leaves armed per run and the graded net.
2. **Plant:** in the real rows, flip enough losing results to make one slice (under, our price below) earn +3c a bet; 50 seeds; report how often the method arms a leaf inside it.
3. **Parity:** 50 of our v2 prices against the served code path as `PARITY.json` did.

## Resting price (described)

A bid one cent above the best yes bid at 240 (and the same on the no side), only where the spread is ≥ 2c. Filled if in the next 60 minutes a trade prints strictly through it. Report fill rate and net on fills (fee as maker). Queue place unknown; trading through is the conservative end.

## Not touched

Frozen tests and their logs, `live_v3.py`, `v3_params.json`, `leaf_map.json`, anything outside this folder (raw downloads go to the main folder's `exp_output/`). No orders, Kelly 0, no switch.

## Amendments

- **2026-12-25, before any price or result join.** Shuffle check: the block says "within a stat and price tier by night"; the line above dropped "by night". Settlement is permuted within (date, stat, price tier).
- **2026-12-25 16:14 PT, operator add-on (16:05 and 16:07 PT), before any price or result join.** "this price is too new to be judged against the market." The weight and the tree become description; steps 5 and 7 only if time is left. **No verdict on our price is written and nothing in the build stops or turns on either number**; the "Bar" above is withdrawn. New bar: A (the ruler file) and B (where we are wrong and why) delivered, C (team sums against our team price) answered. If time runs short: cut D, then steps 5 and 7. The result opens with the build list from B, C and D in order of points gained.
