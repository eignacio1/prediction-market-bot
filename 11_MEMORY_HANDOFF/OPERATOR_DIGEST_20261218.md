# Operator digest — 2026-12-18 (W162.4)

- **What moved:** the bot can now sort a bet by how far its own model disagrees with the market. It is built but switched off, and nothing it does today has changed (a test proves the output is identical).
- **Test plan for that idea is final.** On last spring's NBA games, when our model disagreed with the market by more than 5 points, riding the market did slightly better than fading it. The result is small and could be noise. We can't judge it this season for NBA alone; NBA and NHL together get there around March 4.
- **New test plan for the demo-exchange orders** (the ones now priced off the demo book). It is a draft. Tonight's first read counts how many orders the thin demo books actually accept. Expect that number to be low.
- **Your two calls were handled for you:** the plan stands as written, and the older execution test is left alone, with any overlap reported.
- **Money at risk:** still zero. No real capital, nothing changed on live trading.

**W162.1 (plain English):** The five pieces of last wave's work are now all in the main code. No real money moved. The test that asks "does our engine's shape beat a generic shape?" has not run yet: it uses a lot of the server's memory, so the rules say wait until 8 pm PT. Tonight's runs are queued in the handoff. I wasted time waiting on automated checks instead of running them locally first; that is fixed going forward. Pillar: PROOF, nothing scored yet.
