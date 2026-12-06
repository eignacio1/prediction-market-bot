
## W148.5 — NFL last-quarter cells and the breadth count
- No money, nothing switched on. Dry run on last Sunday's real games: the four last-quarter NFL cells would write rows, using about 30 of the 100 daily data calls.
- Found a bug in how breadth is counted: the NFL in-play files were looked up under the wrong spelling, so those cells may have been wrongly read as "no rows". Fixed.
- One decision for you (in the queue): running the four full-game NFL in-play cells on the new data source. It can only run at one check per 6 minutes, not the registered 2, so it is a new test. Recommend yes.
- Still unproven: the timer's unit and how much memory it needs on the server.
