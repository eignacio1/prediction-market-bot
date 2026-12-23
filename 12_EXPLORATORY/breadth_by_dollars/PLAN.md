# W174.5 — breadth by dollars: expert sheet and plan

Committed before any code or data pull. EXPLORATORY; no outcome is scored and no DESK row is added.

## Expert sheet

**Expert:** head of product at a sports exchange. **Rejects:** a ranking by contract count when contracts cost 2 cents; a "built" cell that never writes a row.

**Question:** which market families should be built next, and can NHL player props produce a row at all?

**Methods (Toolbox / library):**
- M7 who pays. Dollars = price x contracts, never contract count. Buyer type is read from W172.1's two-sided print accounting where it sampled the family; elsewhere it is an inference and labelled so.
- M2 player models. Reuse the W160.4 skater layer on the W164.4 recipe (expected lineup = last 10 box lines before as_of, league rates from seasons 2021-2024). No new model, no tuning.
- M9 point-in-time. Only games finished at least 4 h before as_of. A player, goalie or name that does not match is counted, never invented.
- M14 what reads it. A price counts only if `board_draws.price` finds it under the Kalshi leg's own key (side, player code, stat).
- Fees from `quant/money.py` (`fee_rate`); the w92 table is not used.

**Best practice checked (two searches, 12-23):** sportsbooks report much higher hold on longshot props and parlays than on spreads; no public source sets a build order for an exchange, and none found states Kalshi's player-goal rule. The rule is read from `rules_primary` on the live market.

**Failure modes to check:**
- Contract count read as dollars; lifetime volume read as daily volume; in-game volume read as pre-game.
- One quiet day or a holiday week taken as the season (state the window and the games in it).
- Spread taken from empty books; a family with no open markets today scored as worthless.
- "Priceable" claimed from a series name, not from a priced leg.
- Look-ahead in lineup, goalie or league rates; unregularized player means; name mismatches dropped silently.
- A switch that changes output while OFF.
- Mac memory quoted as box memory.
- GG-2155: home/away goals in the NHL joint draws have the wrong sign, so each prop is priced alone; no combination is read.

## Plan

1. **Pull (public API, no key, at most 900 calls, 1 a second):** sports series list; open events with nested markets for our four leagues; a sample of trades to split pre-game from in-game and to get dollars. NHL is off 12-24 to 12-26: its figure is taken from a settled window and the dates are stated.
2. **Rank:** one row per family: dollars a day, open boards, spread, fee, likely buyer, engine can price it (yes / no / partial), exclusive, registered cells it lights. Then families Kalshi trades that the registry does not list. Output `ranking.csv`.
3. **Order:** top ten with reason and hours; cells to drop from the plan and why (the window decides).
4. **Fix:** a player-layer callable for `NhlBoxSource`, keyed by Kalshi player codes, behind a default-OFF switch; byte-identical while off (test); dry run on five finished October games: rows, price against closing mid, peak memory.

**Scope note:** the block owns `board_draws_v1.py` and `player_layer_v1.py`. Turning the layer on needs one hook in `board_draws/box_sources.py` and a key in `scripts/running_inventory.py` (COMMON_RULES 6). Both are outside the ownership table, no other W174 block lists them, and the edits are kept to the hook and the one line.
