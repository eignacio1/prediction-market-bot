# Operator Digest — 2026-12-22

- W166.LAND (auto): Wave 166 landing: #830 merged; #828 #829 #831 #832 integrated into ONE PR #833 (CI green not yet seen); box steps NOT run (window runs them at 04:05Z); branch sweep deleted 8, kept 15.

**W167.4: which game markets our engines earn (PROOF).** We now have a measured route for all 12 (NFL, NBA, NHL by spread, total, moneyline, team total). The engine beats a simple stand-in model in 5, but beats the market price in none. NBA uses the stand-in on all four; NFL spreads ride the market. These are probability scores only: no orders, no fills, no money. The work is in PR #841, waiting to be merged.
## W167.2: orders on player props (PR #837, not merged yet)
- Built the practice-money order stream for props priced by the new shape models. It is switched off and no real money is involved.
- Today it would place no orders: two faults in the NFL simulation (players filed under the wrong ID, no kickoff time) block every one.
- With both faults patched in a throwaway copy, one NFL game would get about 150 orders.
- North star: breadth. Nothing moves until those two faults are fixed.
- W167.5 (auto): NBA props engine was losing mostly on the player's mean; fix gains on points and threes, still behind the market, routes unchanged
---

## W167.6 (testing how we place orders)

**What changed:** built the tool that compares order-placing methods on the same past opportunities. It has not run on real data yet, so there is no answer yet.

**Your money:** no change, still zero real money at risk.

**Your decision:** none needed.

**Worth knowing:** the first real run will rest on a very small stretch of data (about two days of trade records).

## W168.1 (engine prices for every slate)

**What changed:** built a once-a-day run that prices the next NFL, NBA and NHL slates. It is not switched on yet (PR #846, not merged).

**Your money:** no change, zero real money at risk.

**Your decision:** none; you already approved the install.

**Worth knowing:** NBA currently fails on the server, and some afternoon games will get prices without a timing band.

**North star:** breadth, once installed.

19 other branches are still unlanded on GitHub; they are listed by group in the handoff.
**W168.3 (desk rounds, moves EXECUTION):** I replayed two questions on past results, at quoted prices with no real fills.
When to bet: 7 of 115 slices did better by waiting, mostly until under 2 hours before start. What to bet: no market group clearly beat the current mix (0 of 32).
Longshots lost slightly while the rest made slightly money. These are leads to test, not proof. Zero real money at risk.
The work is in PR #843, not yet merged.

- W169.7 (plumbing): the open problem list went from 192 to 95. No money at risk, nothing installed. Two items worth your attention: a test script counts strike results differently from live, and one setting can switch a "no bet" case back on in demo. The work waits in PR 851 to be merged.
## W169.6 (the nine high-priority open problems)

**What changed:** seven are closed with evidence, two stay open (PR #848, not merged yet).

**Your money:** no change, zero real money at risk.

**Your decision:** may we back up your Mac's Prediction Markets folder and move it to the current version?

**Worth knowing:** the server disk reaches 90% around January 16, and it still runs low on memory in the evenings.

**North star:** plumbing.
## W169.5 — would resting orders have done better? (EXECUTION)
We can now tell how most resting orders would have gone: 51,420 decided, up from none. They rarely fill within a minute (about 2 in 100 at best), and they do no better than just taking the price; pooled, about 1 cent worse. These are estimates from trade records, not real fills. The always-on capture you approved should stay off: the box disk is already on course to pass its limit without it. A pull we run on demand replaces it. Still to do: merge the change and run it on the box. No real money at risk.
28 other or in-flight branches on origin are still unmerged; the window decides on them.
- W170.4 (auto): W170.4: no follow-the-move rule survived; one fade cell beats ride but loses 5.6c after costs (EXPLORATORY).

## W170.1 — is Kalshi's price systematically wrong? (PROOF)
Mostly no, on what we measured. One exception: very likely NFL team totals two hours before kickoff, about 3 cents a contract on only 33 games, probably luck of which games had quotes. The earlier NFL spread pattern has lost money since it was checked. No real money involved.

## W170.2 — predictions written down before the timing tests start (PROOF)
We wrote down what we expect from the three "wait to bet" tests before their first data: each should show a cheaper price, with about a 2 in 10 chance each of not. A cheaper price is not a profit. It only counts if PR #857 is merged before 4:00 PM today. No real money involved.
- W170.3 (auto): W170.3: availability at Muse's timing is a pre-game prior, not a timing edge; 10/10 net tests below zero
- W170.5 (auto): W170.5 PDTP: no durable edge demonstrated; aim at selling long combos (paper only), then late-entry timing, then thin-market fair value
- W170.7 (auto): W170.7 R1/R2 now readable from a box readback (order streams, board producers, install keys added); not yet run on the box
- W170.7: not mine, still unlanded: PRs #800 (5 days) and #824 (3 days), plus today's wave. Older closed branches not checked. Nothing merged.
- W170.5 (auto): W170.5 PDTP: no durable edge demonstrated; aim at selling long combos (paper only), then late-entry timing, then thin-market fair value
- W170.3 (auto): W170.3: availability at Muse's timing is a pre-game prior, not a timing edge; 10/10 net tests below zero
- W170.2 (auto): W170.2: after fees Kalshi ladders gave 1 contradiction in 761 games, gone next snapshot; no arm
- W170.2 (auto): W170.2 add-on: the one ladder violation never traded on the tape; PROOF scoreboard lists 74 hypotheses
- W170.6 (auto): W170.6: land_wave.py builds a wave's integration PR; Wave 169 replay matches #855 (87 open, same keys)
- W170.7 (auto): W170.7 R1/R2 now readable from a box readback (order streams, board producers, install keys added); not yet run on the box
- W170.4 (auto): W170.4: no follow-the-move rule survived; one fade cell beats ride but loses 5.6c after costs (EXPLORATORY).
