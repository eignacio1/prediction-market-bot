
## W148.5 — NFL last-quarter cells and the breadth count
- No money, nothing switched on. Dry run on last Sunday's real games: the four last-quarter NFL cells would write rows, using about 30 of the 100 daily data calls.
- Found a bug in how breadth is counted: the NFL in-play files were looked up under the wrong spelling, so those cells may have been wrongly read as "no rows". Fixed.
- One decision for you (in the queue): running the four full-game NFL in-play cells on the new data source. It can only run at one check per 6 minutes, not the registered 2, so it is a new test. Recommend yes.
- Still unproven: the timer's unit and how much memory it needs on the server.
- Update: you said yes to the full-game NFL cells on the new data source; the written plan is filed (EXP-NFLINPLAY-003). Build is a few hours of work, first rows around 12-08 to 12-13, first scored read late December.

## W148.3 (NFL v3 weather + matchup)
The NFL simulation that reads forecast weather and team matchups is now counted in the depth score (NFL covers matchup and weather as well as team and personnel). The way to test those inputs as betting-route splits is registered and wired but switched off until memory is checked; it can't change any bet. Realistically the first leaf could be judged around 2031; the windy/cold/wet leaves never alone. Still zero real money at risk.
