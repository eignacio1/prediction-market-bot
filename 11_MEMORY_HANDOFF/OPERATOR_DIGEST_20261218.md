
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
