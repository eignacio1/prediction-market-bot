# Operator digest — 2026-12-18 (W164.2)

- The pricing engine can now pin each player's main prop line to the market's price, and price every other line and parlay from the same set of simulations. This was before only a research script.
- It matches what last block measured, to eight decimal places. Moves DEPTH.
- Catch: doing this for every player in a game at once uses up most of the simulations. In 13 of 30 NFL games it falls back to the plain engine. It stays OFF; fixing that (more simulations, looser floor, or fewer players) is the next decision.
- No orders, no real money, nothing running that wasn't before. PR #820 is waiting for CI and the window to merge.
