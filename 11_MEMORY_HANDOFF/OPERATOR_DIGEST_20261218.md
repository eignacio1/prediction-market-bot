
## W162.2 — props and parlays (2026-12-18)
- Checked whether the bot's models can earn their keep on player props and parlays. Player props are well covered for NBA (every game sampled); NFL props have prices an hour before kickoff in only about 4 games in 10.
- A simple generic model, given the market's own price at one point on the ladder, already lands close to the market on NBA props. NFL receiving and rushing yards are where it falls well short, so that is where a real model might add something.
- Parlays have no posted price at all (they trade by request), and most never trade. They can only be judged against last trade prices.
- Not done: the engine's own scores and the parlay scoring. They need a run on the server; the task is written and tested but not run. No real money involved.
# Operator digest — 2026-12-18 (W162.4)

- **What moved:** the bot can now sort a bet by how far its own model disagrees with the market. It is built but switched off, and nothing it does today has changed (a test proves the output is identical).
- **Test plan for that idea is final.** On last spring's NBA games, when our model disagreed with the market by more than 5 points, riding the market did slightly better than fading it. The result is small and could be noise. We can't judge it this season for NBA alone; NBA and NHL together get there around March 4.
- **New test plan for the demo-exchange orders** (the ones now priced off the demo book). It is a draft. Tonight's first read counts how many orders the thin demo books actually accept. Expect that number to be low.
- **Your two calls were handled for you:** the plan stands as written, and the older execution test is left alone, with any overlap reported.
- **Money at risk:** still zero. No real capital, nothing changed on live trading.

**W162.1 (plain English):** The five pieces of last wave's work are now all in the main code. No real money moved. The test that asks "does our engine's shape beat a generic shape?" has not run yet: it uses a lot of the server's memory, so the rules say wait until 8 pm PT. Tonight's runs are queued in the handoff. I wasted time waiting on automated checks instead of running them locally first; that is fixed going forward. Pillar: PROOF, nothing scored yet.

## W163.4 — the box runs out of memory in the evening (plain English)
The small server that runs the logging jobs runs short of memory most evenings around 00Z–03Z and 06Z, which is why the new installs keep waiting. I found who is in the room each time: mostly the NBA parlay logger, plus a test run the deploy process starts whenever new code lands. I made the big jobs take turns (no job is dropped, they just wait up to four minutes) and made the deploy test wait for room. None of it has run on the server yet, so I can't say it's fixed; the answer to "install tonight" is still no. After the next full evening the window reads it back. Real money at risk: still zero.

## W165.2 — pot-of-gold runner memory (plain English)
The memory failure blocking the new pot-of-gold runner was a bad measurement, not a heavy program. On the test server, a small program started late in a long test run reported the long run's memory peak as its own: 1.2 GB for something that really uses about 40 MB. The measurement now reads the program's own peak. I pushed that fix and CI has not rerun on it yet. Still to do: the window runs two box checks (how often Kalshi answers our combo price requests, and a memory-capped dry run). Neither has run. No money, no live behavior changed.
## W164.5 — execution backfill (EXECUTION / PROOF)
We built the tool that replays past games to estimate what our bets would have cost to place: crossing the spread is measured almost exactly, waiting at a price is shown as a range, and the demo account's real fills will tell us how far to trust it. It is built and tested but not yet run, because the data lives on the server; no results yet, so no answer yet to which bet types survive costs. One correction to your list: the leaf-map test starts 11-12, not 11-06, so games between those dates stay open. Games inside the frozen tests are computed blind and locked away. Still zero real money at risk. One gap: spreads, totals, hockey and football props have no trade record, so waiting-orders can't be measured there yet.
## W164.2 — player-rung anchoring
- The pricing engine can now pin each player's main prop line to the market's price, and price every other line and parlay from the same set of simulations. This was before only a research script.
- It matches what last block measured, to eight decimal places. Moves DEPTH.
- Catch: doing this for every player in a game at once uses up most of the simulations. In 13 of 30 NFL games it falls back to the plain engine. It stays OFF; fixing that (more simulations, looser floor, or fewer players) is the next decision.
- No orders, no real money, nothing running that wasn't before. PR #820 is waiting for CI and the window to merge.
