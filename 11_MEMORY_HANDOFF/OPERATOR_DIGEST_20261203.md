
## W137.4 — box memory (plain English)
The box was running out of memory on two nightly jobs. I made both read much less at a time. On test data of realistic size, one dropped from about 1.2 GB to 0.2 GB and the other from about 1.1 GB to 0.4 GB. Their outputs came out identical before and after. The fix is on the box now, but no real slate has run on it yet, so memory is not GREEN and I'm not calling it that. A third job (the demo fill report) also uses a lot of memory and needs its own block. No real money touched; nothing changed in any bet or result.

## W137.3 — NHL goalie/shot-danger split wired in (off)
The NHL side of the router can now be offered one pre-registered idea: how strong the two starting goalies are against how dangerous the game's shots are, on NHL totals only. It is switched off and can't change any bet. Right now it has no data feeding it, so it does nothing until the next block adds that. No real money involved. Moves DEPTH (NHL). A test that broke on the date rolling over was already fixed by another session; our merge sat blocked for about 40 minutes because it conflicted with the main branch.
- W137.6 (auto): W137.6: PRIZE row in distance_to_optimum = $163/day [-213, 539] at $10k from real fills, 0/54 cells judged; ceiling is not a sizing rule

**W137.5 — first look at whether our demo fills beat the closing price.** Result: keep collecting. 296 filled demo orders over 13 days averaged about +8 cents per contract after fees, but the range of plausible values still includes losing money, and the statistical bar this early is deliberately very high. No order type is proven, none is shown to lose, nothing was dropped. Next look is Tuesday 12-08. Switching on the new placement test (H-EXEC-5) is now yours to decide; I'd wait. Pillar: PROOF / EXECUTION. No real money at risk. Side fix: a test with a hard-coded date was failing every build tonight; fixed.

## W138.2 — the logs can now carry the factor leaves (2026-12-03)
Plain English: the bot's tests could not see two kinds of factor information (player-type and defense-dashboard leaves) because they were never written to the logged rows, and the hockey one had no data feeding it. Both are fixed, and both are switched off, so nothing changed today.
On a two-week slice of real October games from our own hockey data, the hockey leaf has an answer for 83% of games (the rest lack a goalie profile). That is a local copy, not the live box.
Moves: DEPTH (factor leaves reach the tree). Nothing for you to decide; the switch-on order is in the handoff for the next block.

## W138.4 — box memory
The report job that was eating 562 MB of the box's memory now uses about a quarter as much in testing, with identical output. It is deployed. I could not name the process that starved the box 12-02 evening: it shows only as "python". Two more scripts also go low on memory (capacity read, calibration). The box is NOT green; that read waits for the next slate. Pillar: plumbing. No real money involved.
## W138.5 - the box's memory problem, root cause work (plain English)
The box kept running out of memory because many scheduled jobs read whole log files that grow every day. Today 20 of those jobs were changed to read a line at a time instead; the output of the ones I could compare side by side is identical. The jobs still reading whole files now read small daily or settings files, not growing logs. Not yet proven on the box itself, and the change is waiting to merge: the automatic test run is red on one unrelated test from another block that was already red on main. No real money touched.

## W138.1 — why the trees see about 8 games a week
The 8 a week was never a routing problem. It counts only games where our order actually filled. Orders are sent on 10 to 37 games a week per arm; most just don't fill, because nobody trades at our price in the 60 seconds we wait (NBA team totals: 0 fills in 1,400 orders). The cap and bug problems that did cost games were already fixed. I shipped no switch. One mistake: I merged a change while another wave's test was red; it doesn't touch orders, and it's logged. Still your call: the NFL rule that withholds NFL orders. No real money at risk.
