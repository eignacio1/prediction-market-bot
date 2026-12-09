
## W151.2 — Look 3 can now be scored even if its export is too big
The next H-EXEC-4 look (12-15) was likely to produce more data than the box can hand back in one piece, and a cut-off export must never be scored. I built a paged version that splits the same rows into pieces, plus a read that only counts rows and bytes. The pieces are checked against each other, and if any is missing or altered the scorer refuses instead of scoring part of it. Proved on a fixture. Nothing runs yet and no money is involved. Next step is for the window to run the count read after 12-13. Real Look 3 size is still unmeasured. This moves PROOF.
# Operator digest — 2026-12-08 (W151.4)
- Fixed a bookkeeping error: the registry said no bot code used Muse's defense data, but one tree split already does. It now says so.
- Built the next Muse family into the tree: team shot zones (where each team shoots from and allows shots). It is switched off and nothing on the box changes.
- Tested it on 397 past games. It nudged results up a little, but the sample is too small to call it real. If it holds, it says ride the market in most games and skip the ones with no zone mismatch.
- Real test is this season's games, which I did not look at. No real money, no change to the box.
- Your call: whether the small zone table goes on the box (B-134).

- W151.1 (memory fix): the NHL job now uses far less memory at its evening peak (331 to 194 MB in a box-sized test), with identical order decisions. It did not reach the 60 MB goal, and the NBA live job is unchanged; both need a bigger change. Ready to merge after the 12-08 Look 2 read. No money at risk, nothing running changed yet.
- W151.3 (auto): W151.3: POWER row (earliest decision + detectable |net|) in distance_read, newest-read THRU, power notes on 6 look files; PR 751 green.

## W152.2 - did the one earned leaf hold up on games it never saw? (PROOF)
No. Last year's NFL spread markets (196 games the rule had never touched) show the rule making about -0.4 cents per contract, give or take 3 cents, and that sample was big enough to see anything of 5 cents or more. The earlier +7.5 cents was not repeated. Betting the same favourites without the "price just fell" condition did the same, so that condition added nothing. The same rule on NBA and NHL markets loses a few cents either way. This closes only that one test, parked for later; the leaf, its forward rows and every real-money guardrail are untouched. Still zero real money at risk. I also updated four tests that were out of date after your taker switch and the collector retirement, which had left the main test suite red.
## W152.1 — evening memory (plumbing, no money involved)
The NHL evening job used to rebuild a big data table every run, which ate memory and starved other jobs. Now the daily refresh builds it once and the job just reads it: memory dropped from 194 MB to 76 MB in my test, with identical bets logged. The NBA job dropped from 133 MB to 104 MB the same way. Neither hit its target (60 and 90 MB), so the box may still dip; we'll only know after one real evening.
Not merged yet: a branch check is red because of four tests tied to the earlier earned-leaf switch-on, not this work; the window needs to fix those first.
One bug found, left alone on purpose: a goalie lookup has silently never worked. Fixing it would change data a running test reads, so it's your call.
**W152.4 (execution numbers stay honest):** From the 12-08 flip, the new "buy at the ask" orders on the NFL spread leaf will fill almost every time. Left alone, they would have made our normal NFL fill rate and profit-per-bet numbers look better than they are. Now those orders get their own separate row everywhere we report fills, so the old numbers mean what they always meant. Two gaps closed, one small new one logged. Nothing touches real money. It is held (not merged) until the Look 2 read is done; PR #758, CI green. This pillar: EXECUTION.
