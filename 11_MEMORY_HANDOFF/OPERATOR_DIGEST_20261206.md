
## W148.5 — NFL last-quarter cells and the breadth count
- No money, nothing switched on. Dry run on last Sunday's real games: the four last-quarter NFL cells would write rows, using about 30 of the 100 daily data calls.
- Found a bug in how breadth is counted: the NFL in-play files were looked up under the wrong spelling, so those cells may have been wrongly read as "no rows". Fixed.
- One decision for you (in the queue): running the four full-game NFL in-play cells on the new data source. It can only run at one check per 6 minutes, not the registered 2, so it is a new test. Recommend yes.
- Still unproven: the timer's unit and how much memory it needs on the server.
- Update: you said yes to the full-game NFL cells on the new data source; the written plan is filed (EXP-NFLINPLAY-003). Build is a few hours of work, first rows around 12-08 to 12-13, first scored read late December.

## W148.3 (NFL v3 weather + matchup)
The NFL simulation that reads forecast weather and team matchups is now counted in the depth score (NFL covers matchup and weather as well as team and personnel). The way to test those inputs as betting-route splits is registered and wired but switched off until memory is checked; it can't change any bet. Realistically the first leaf could be judged around 2031; the windy/cold/wet leaves never alone. Still zero real money at risk.

## W148.1 — demo orders for the one earned leaf (built, switched OFF)
The one NFL pattern that has earned its place can now be traded on the demo account the way the test measured it: by paying the price on offer instead of waiting in the queue. It is built and turned off. Nothing was ordered, no real money moved.
Two things to know. First, flipping the switch alone does nothing yet: a separate rule that blocks all NFL pattern orders has no switch, so after the 12-08 10:00Z execution read the window must narrow that block to this one pattern, then turn the switch on. Second, I chose how long an order may wait: 20 seconds; the pre-registration was silent. Say if you want 60.
Three small follow-up gaps are logged. Moves: Execution, built but not yet filling.

## W149.5 — gap cleanup
Open gaps went 182 to 173; nine closed with proof, no money, orders or sizing touched. One call for you: a prior draft (#737) would hide 79 more gaps by filing them in the archive without fixing any. I left it out; say yes only if you want a shorter list that fixes nothing.
