# W173.5: how much really loses together

EXPLORATORY. No outcome was read, no order placed, no switch turned on, no limit changed. No hypothesis was tested, so no DESK row.

## The answer

- **A 1-in-100 night is 1.68 times worse than today's sizing assumes.** At 1 unit a bet: 108 units if bets are independent, 182 measured with
  same-game dependence and a shared night factor (179 with same-game only).
- **The night's swing is 2.35 times wider** than assumed (standard deviation 33.6 units assumed, 78.9 with same-game dependence).
- **About 462 bets a night are worth about 81 independent ones** (86 with same-game only).
- **The switch `PM_SAME_GAME_DRAWS` (default OFF) fixes the within-game part.** With it on, the night's swing is 30.0 units, below the 33.6 that
  today's sizing believes it is carrying on the flat book. It does this by staking about half as much.
- **It does not make the legs independent.** At its own smaller stakes, the switched book's 1-in-100 night is still 1.28 times what independent
  bets of those sizes would give (72 units against 56). It beats simply betting less by about 23% (72 against 92).

## Worst 1% on average, and the cut against betting less

Units at 1 a bet, mean of the 46 nights, night factor included (`es.py` -> `es.json`). Added after an expert review of my own method: a
1-in-100 point says nothing about how bad the nights beyond it are (expected shortfall does).

| Book | Staked a night | 1-in-100 night | Average of the worst 1% |
|---|---|---|---|
| Today, as sizing assumes (independent) | 462 | 108 | 117 |
| Today, with dependence | 462 | 182 | 195 (1.66 times) |
| Every stake cut by the same share | 235 | 92 | 99 |
| Switch on | 235 | 72 | 76 |
| Switch on, if its bets were independent | 235 | 56 | 60 |

## What was rebuilt

Today's router, run on this season's prices at 24 h, 6 h and 30 min for NBA and NHL game lines (moneyline, spread, total, team total),
one bet per market and side, 46 nights since 11-06. **This is what the router arms, not what was ordered:** order logs were not read and demo
caps are lifted here.

| | |
|---|---|
| Bets | 21,231 |
| Bets a night | mean 462, median 398, max 1,297 (12-10) |
| Bets a game | mean 33, max 109 |
| Events (one market type in one game) with more than 5 bets | 1,192 of 1,566 |
| By sport | NBA 17,661, NHL 3,570 |
| By arm | momentum 8,613, fade 6,918, ride 5,700 |
| By side | yes 10,755, no 10,476 (spreads are almost all yes; totals and team totals lean no) |
| Same ticker and side armed again at a later time (dropped here) | 6,064 |

NFL is left out because every NFL per-leaf order is withheld today. With NFL in: 566 bets a night, 1-in-100 of 113 units independent against
185 measured (1.63 times).

**Is it the same bet twice?** Among 619,374 same-game pairs: mean phi 0.08, mean size of phi 0.29, 14.3% at 0.50 or more, **0.90% at 0.90 or
more**, 6.2% at -0.50 or less (hedges).

`arm_sizing.py` merges two legs only at phi 0.90 or more. It can bind, but rarely: two rungs of one ladder reach 0.90 only when their prices are
nearly equal. A moneyline and a spread at different prices do not (0.5 and 0.4 give phi 0.82). So the threshold alone does not fix this.

By sport the gap is very different: NBA 1.69 times, NHL 1.03 times. NHL has few rungs a game.

## Operator table

Per night, in whole contracts as the order client buys them (at least 1, rounded down). Market price is taken as the true probability, so the
loss includes spread and fees. "Today" is flat staking. "Switch on" is the same bets with the same-game cut.

| Bet size | | Staked a night | Normal bad night (1 in 20) | Rare (1 in 100) | Rare, busiest night | Bad season (worst fall, 1 in 20) | Most on one game |
|---|---|---|---|---|---|---|---|
| $1 | today | $401 | $145 | $172 | $419 | $8,406 | $96 |
| $1 | switch on | $267 | $67 | $83 | $173 | $4,069 | $67 |
| $5 | today | $2,292 | $780 | $933 | $2,224 | $45,347 | $536 |
| $5 | switch on | $1,145 | $305 | $363 | $825 | $19,564 | $263 |
| $20 | today | $9,466 | $3,172 | $3,800 | $9,005 | $184,321 | $2,227 |
| $20 | switch on | $4,757 | $1,253 | $1,493 | $3,380 | $80,555 | $1,065 |

A season is 180 nights drawn from these 46. **Most of the season figure is cost, not bad luck:** at $1 the average season loses $6,340 today
($3,214 with the switch), because every bet pays spread and fee and this calculation credits no advantage.

At $1 the switch cannot cut a mid-priced bet below 1 contract. It acts there by skipping duplicates (1,016 bets) and trimming cheap ones.

## Against today's limits

| Limit | Value | What the table says |
|---|---|---|
| Single event (`risk.py`) | $500 | Largest event at $20: $967 today, $663 with the switch. $1 and $5 fit. |
| Per game (ADR-0054 s5.1, provisional) | $1,000 | Largest game at $20: $2,227 today, $1,065 with the switch. |
| Daily loss 15% | bankroll needed for the 1-in-100 night to fit | today: $1,145 / $6,221 / $25,335 at $1 / $5 / $20. Switch on: $552 / $2,423 / $9,956 |
| Deployment 60% | bankroll needed for the average night, all bets open at once | today: $668 / $3,820 / $15,776. Switch on: $445 / $1,908 / $7,929 |
| Drawdown 20%, permanent stop | bankroll needed for the bad season | today: $42,000 / $227,000 / $922,000. Switch on: $20,000 / $98,000 / $403,000 |
| Demo arm book (GG-2008 lists the copies) | base $5 event, $50 day; raised $25, $2,500 | At $1 the base day cap stops after about $50 of $401. |
| Demo ride board (GG-2008) | $500 event, $150 day, copied from real-money constants | Board is OFF. $150 is under one $1 night. |
| Market depth (GG-045) | no number | Not measured: these rows carry no size at the touch. |

**What the limits would need before real money** (an ADR revision, not made here):

1. A per-game limit in C4 (GG-192). Today nothing sits between one bet and the whole portfolio.
2. A limit on bets or dollars a night. No current limit holds 462 flat bets to a size by itself, except the daily loss after the fact.
3. A daily-loss test made before the order, from the slate's expected 1-in-100 loss (`slate_exposure.report`), not only from realised losses.

## What was built

- `c4_risk_engine/slate_exposure.py`: correlated same-game draws (the `DRAWS_PROVIDER` signature), the variance-neutral cut, and `report()`:
  tonight's open bets in, effective independent bets and 1-in-20 / 1-in-100 loss out. `python -m ...slate_exposure bets.json`.
- `decision_trees/row_sizing.py`: reads `PM_SAME_GAME_DRAWS`. Off, sizing is byte-identical (tested). On, it can only cut a stake.
- `tests/test_slate_exposure.py`: hand-built cases with known answers.

The cut: a new bet adds no more variance than it would as an independent bet. With b the covariance with the open legs over its own standard
deviation per dollar, stake = flat x min(1, sqrt(b^2 + 1) - b). A hedge is not scaled up.

## Method and failure modes checked

M6 (joint outcomes in one game: two latent normal factors, margin and total, with spreads taken from this season's price ladders), M8
(dependence and tail loss, 20,000 draws a night), M9. SPEC.md was committed before the simulation.

- **Marginals:** every bet's probability stays the market's. Expected loss is the same in every scenario.
- **Tail dependence:** a Gaussian copula has none, so joint extremes may be worse than shown. The stress case (night factor 0.15) gives 187
  units against 182.
- **Night factor:** 0.045 is assumed for bets leaning one way, not measured here. It moves the answer by under 2%.
- **In-sample:** ladder spreads and prices come from the same season.

## Not covered or not verified

- **Player props, period markets and MLB are not modelled.** `slate_exposure` treats them as independent and counts them (`n_unmodelled`).
  That understates risk.
- NHL margin spread is taken as 2.46 goals; its spread ladder had too few rungs to fit.
- Which demo cap setting and which NFL per-leaf scope are live on the box.
- Whether the same ticker is in fact ordered twice at two times. The order code has no per-ticker check that I found; order logs were not read.
- The switch in a live order run. It is tested on hand-built cases and replayed on rebuilt nights only.

## Sources

- [ParlayMarket](https://arxiv.org/html/2603.22596)
- [Simultaneous Kelly](https://arxiv.org/pdf/2604.24723)

- [Gaussian copula box scores](https://arxiv.org/pdf/2611.10152)
- [Tail dependence of the Gaussian copula revisited](https://arxiv.org/pdf/1607.04736)
- [Caesars same-game parlay guide](https://www.caesars.com/sportsbook-and-casino/ne/betting-guide/same-game-parlay)

The effective-bet count is n times the independent variance over the dependent variance (a design effect). I did not look up a source for it.
