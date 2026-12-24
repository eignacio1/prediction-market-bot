# W177.4: when a pick gets five or ten times the floor (paper, $1,000 bankroll)

**Last reviewed:** 2026-12-24. EXPLORATORY. A draft rule in `c4_risk_engine/paper_stake.py`; no order reads it.

## What must be true for $5 (5x) or more: all of these
1. **Evidence step JUDGED:** a forward look with 90% lower bound above zero that survives Benjamini-Hochberg.
2. **The math asks for it:** shrunk edge, certainty factor and the JUDGED fraction give $5 or more. At a 10c price that takes, for example, +6c measured over more than 100 games, or +10c over 100.
3. **At least two agreeing reasons** on the pick's side and **none against**. A row with no `reasons` field does not qualify. The count of two is a draft; no reason has a proven record yet.
4. **Room:** the game's worst 1% stays within $5 and the night's within $100 after adding it.

Miss 1 or 3 and the size is clipped to $4.

## Ten times ($10) cannot happen under today's limits
A single binary bet's worst 1% is its whole stake. The game limit is $5, so a $10 ticket is cut to $5. Ten times the floor needs the game limit raised to at least $10: Earl's decision, and not one to take before a leaf has earned it.
$5 itself is the whole game's limit: that game then carries nothing else.

## The +900 kind (price 10c, cost 10.6c with fee, pays about 9.4x the stake)
Losing streaks simulated (200,000 runs) at an assumed true win rate. At 12% the edge is about +1.4c; at 11% it is about +0.4c.

| stake | share of bankroll | a winner pays back | 30 bets: longest losing run, median / 1 in 20 | 100 bets: median / 1 in 20 |
|---|---|---|---|---|
| $1 | 0.1% | $9.4 | 13 / 26 | 22 / 39 |
| $5 | 0.5% | $47 | same runs | same runs |
| $10 | 1.0% | $94 | same runs | same runs |

(12% win rate. At 11%: 14 / 27 and 23 / 42.) All 30 of 30 lose about 2% to 3% of the time.

At $5 a ticket, a 1-in-20 run of 39 to 42 straight losses is **$195 to $210, about a fifth of the bankroll**, while the pick is genuinely good. At $10 it is double that. Plain Kelly at the true 12% would be 1.5% of bankroll per ticket, and at 11% 0.4%: the answer swings almost four-fold on one point of win rate we cannot measure at this sample size. That is why the rule starts from the shrunk edge.

## Where we are
No leaf qualifies for a larger ticket today. The one JUDGED leaf (NFL spread, T3, favourite 80c+, price down, ride) sizes at $4 before limits and the `reasons` field it would also need is written by W177.2, which is not on this branch.
