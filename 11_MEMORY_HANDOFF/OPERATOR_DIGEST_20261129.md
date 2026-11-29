
## W132.2 — main's tests are green again (plumbing)
Main had been failing its test suite since 11-26 because one NBA note had no source cited and its rendered copy was stale. Fixed the data (no test weakened); full suite and the docs check are green on the latest commit. The Wave 131 close-out files are filed and the state notes updated. No change to money, models or orders. Not re-checked: the box. Note: about 100 old unmerged session branches exist; your call on routing them.
# Operator digest 2026-11-29 — W132.3 (DEPTH)
- The NBA player-stat test now has what it needs on the box: the player-type classifications, built from public box scores, are in the repo. Players the system can't classify are now counted in every run, not hidden.
- The frozen scorer for this test is built and tested on made-up data only. It refuses to give a verdict until 1,100 games are in, so nothing real was scored.
- Not yet seen: whether the box has pulled this, and how many rows it logged. I'll check after the next NBA game window.
- Known weakness: the classifications are from last season, so new players show as unclassified until they're rebuilt.
- Pillar: DEPTH. This is a measurement of an input, not money. Zero real money at risk.

**W132.1 (box memory).** The box was being killed for memory about 35 times a day. I fixed three of the heavy loaders so they hold far less in memory; no bets or orders changed. Two fixes are live on the box. The third, for the combo-parlay order job that has been silent since 11-26, is merged but the box won't pick it up on its own, because it only updates for service files. That needs your call on a deploy trigger. Still to do after tonight's NBA slate (about 07:00 UTC): check whether memory is healthy. The five installs wait on that; nothing is installed. Still zero real money at risk.

**W133.3 (NFL player types):** The bot can now tell what kind of quarterback, runner and receiver it is looking at (deep thrower, quick passer, mobile, etc.), using only information known before each game. One test is written down in advance: does the quarterback type, against a soft or stiff pass defense, change which side of the passing-yards bet is right. It needs about 219 games per cell, so no answer is possible this season; first look is the end of 2027. It only records data; no bet changes. No money at risk. Part of the north star moved: DEPTH (NFL).

## W133.1 — Box memory alert (plain English)
- Fixed: the check that said "nothing to deploy" was blind to some code. The box was updating all along; the check now sees everything.
- Four memory-hungry jobs now read big logs a line at a time. The box's low point went from 137 MB free to about 307 MB. No more crashes since 11-28 23:42.
- Not yet green: the target is 250 MB free at the busiest moment, and I only saw about 10 minutes of the NBA slate. One health fault is still unnamed, and the combo order demo has been silent since 11-26.
- So I filed none of the five approved installs. Zero real money at risk.
- Next: check the 18:17Z combo run tonight, then fix the NBA player-points job (about 210 MB).

## W134.1 — box red alert (07:00Z)
**Not green. No installs filed.**
- The healthcheck fault was a false alarm on MLB opening day. It read last season's schedule. Fixed.
- The combo RFQ demo wrote nothing because the box killed it for running out of memory on 11-27 and 11-28. I cut the fetch size, and that is deployed. No run has happened since.
- Still unmeasured: memory over a full NBA slate. Surface budget is still red until the 11-29 18:17Z combo run.
- Next window: read that run, then the memory and budget reads. Only if green, file the five installs.
