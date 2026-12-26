# W183.5 result: one line, many structures, one budget

## Verdict
**The bar is not met.** The declared rule (SPEC.md, version 1, the only one run) picks 1.8 bets a game instead of 32.5, but per unit staked
its 1-in-100 night is **worse**: 0.436 of stake, against 0.399 for the same stake spread evenly over today's bets and 0.315 for the existing
`PM_SAME_GAME_DRAWS` cut. The night is smaller in dollars only because far less is staked, which the SPEC says does not count. No constant
was moved after the first run. Nothing is switched on and nothing the bot sends changes.

If it had worked: each game's many bets become the best few under one budget. It did not, so this rule does not replace today's bets. What
is left behind: the structure list with its refusal reasons, and a log-only reading of one budget (`PM_ONE_BUDGET`, OFF).

## The 46 nights (NBA and NHL game lines, 653 games, night correlation 0.045)
| book | staked a night (units) | 1-in-100 loss (units) | per unit staked | es100 per unit | worst night | venue cost per unit |
|---|---|---|---|---|---|---|
| today, flat | 461.5 | 181.6 | 0.399 | 0.428 | 428.3 | 0.075 |
| `PM_SAME_GAME_DRAWS` cut | 234.8 | 71.5 | **0.315** | 0.337 | 160.8 | 0.070 |
| chosen structures | 26.1 | 10.4 | 0.436 | 0.477 | 17.9 | 0.039 |

"loss" and "worst night" are means over nights of the simulated 1-in-100 loss, and the largest of them. At night correlation 0.15 the order
is the same: 0.408, 0.318, 0.447. A tail fit on all nights pooled gives es100 per unit 0.517, 0.417, 0.642.

- Bets a game: 32.5 to 1.84 (21,231 to 1,201). Structures looked at per view: 596. No game chose nothing.
- Chosen: 807 other lines, 200 team totals, 165 main lines, 29 moneylines. Mean kept (correlation with the view): 0.756.
- The one number in the chosen set's favour: it pays the venue about half as much per unit staked (0.039 against 0.075).
- Likely reason it misses (not tested on its own): the rule keeps legs that all lean the same way, while today's 32 bets on a game include
  legs that partly offset each other.

Structures listed, all games: main line 3,406, other line 39,378, moneyline 2,612, team total 30,644, two legs 29,385, three legs 78,360,
offsetting pair 204,681, nothing 653. Props: none, these nights hold game lines only.

Refusals (counts of sets or structures refused): same bet twice 642,769; a pair inside a multi-leg is refused or untested 107,745; cost
outside 0.10-0.90: 18,108; same opinion as a chosen leg 1,329; near-certain pair (a "middle") 338.

## NFL, apart and not judged
The map's NFL picks are all withheld from ordering (per-leaf rule), so these are picks the bot does not send. 23 nights, 98 games, 4,205
to 232 bets. Per unit: today 0.308, cut 0.262, chosen 0.465. Same direction as above.

## Three real games (the sport's game with the most of today's bets)
Worst 1% of draws, in units, at $1 a bet.

| game | today | chosen | worst 1% today | worst 1% chosen |
|---|---|---|---|---|
| NBA 26NOV12DETWAS | 110 bets | 1: Washington team total 107, no (cost 0.54); kept 0.76 of best 0.90 | 51.04 (0.46 a unit) | 1.00 (1.00 a unit) |
| NFL 26NOV25GBLAR (withheld picks) | 78 bets | 2: GB7 spread no (0.76), LAR10 spread no (0.77); kept 0.67 | 15.89 (0.20 a unit) | 0.71 (0.35 a unit) |
| NHL 26NOV12DETFLA | 15 bets | 3: FLA2 spread yes (0.44), total 6 yes (0.59), total 8 no (0.78); kept 0.81 | 10.51 (0.70 a unit) | 1.72 (0.57 a unit) |

One game of three (NHL) is better per unit. Refusal reasons for each are in `games.json`.

**Players.** NBA: all 550 player structures refused. NHL: all 164. NFL: 642 of 790. The missing link is player stat to who wins (the margin):
`slate_exposure` has it measured for NFL rushing yards and attempts only. NBA 2+ and 3+ doubles, PRA and steals are not modelled at all.

## One budget (log only, `one_budget.jsonl`)
Each game's bets fed in the order armed, $5 a game (the limit already in `order_permit_tests.toml`), $1 a bet.

| game | allowed | refused: same bet twice | refused: over the budget |
|---|---|---|---|
| NBA | 6 of 110 | 12 | 92 |
| NFL | 25 of 78 | 20 | 33 |
| NHL | 7 of 15 | 1 | 7 |

These are map arm bets from a replay, not live orders, so the five streams and their separate caps were not exercised together. In the code,
`order_permit_io.check` writes the reading for every stream that calls it, resting bids included; it never changes an order.

## The six questions
1. Which structures a view becomes: listed above and in `structures.py`. 2. What they may cost: $5 a game, logged only. 3. Same opinion
once: phi 0.8. 4. Refused with the reason: yes, by name. 5. Three real games: above. 6. The bar: not met.

## Not verified
- The draws that score a choice come from the same joint that made it (other seeds). It shows the shape of risk, never profit. No result
  was read.
- The draws are the measured copula in `slate_exposure`, not the engines' stored draws (the store keeps 3 days), so "our chance" is blank.
- No combo has a venue quote in our data: multi-leg structures and offsetting pairs are listed and never chosen.
- Depth and what fills at size were not read.
- `choices/` does not exist yet, so every pick came from the old map; `picks_from_choices` has run on no real choices file.
- The offsetting pairs and the NFL nights were added after the first run. Neither changes which set is chosen; the NBA and NHL numbers came
  out identical on the rerun.
- Nothing was run on the server; memory use of `PM_ONE_BUDGET` there is unmeasured.

travelled: down (one game's joint to every line and pair on it) and across (one code path for NBA, NFL, NHL); back up: each refused
structure names the missing link. Player structures reach NFL rushing only.

## OPEN FOR THE WINDOW
- On this measure the cut already built (`PM_SAME_GAME_DRAWS`, OFF) beats both today's bets and this rule, on NBA, NHL and NFL. It also
  stakes half as much. Whether to turn it on is not this block's call.
- Player bets cannot join a game's budget by link until player-to-margin is measured for NBA, NHL and NFL passing and receiving
  (`board_draws/pairs.py` and stored draws are where to look).
- The five streams still keep their own caps; `PM_ONE_BUDGET=log` is what would show the difference on live orders.
