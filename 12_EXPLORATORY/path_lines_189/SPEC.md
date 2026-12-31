# W189.1 - line cells on the shared game

## Expert sheet
1. Discipline: running one book off one model (trading-floor head). One game, one set of draws, every line read from it.
2. Terms: our_p = price of YES from the saved game; lean = the side that pays after the fee at our price; age = row time minus the game's as_of; contradiction = our own prices break an identity (a line not falling as the strike rises, winner below "wins by over N", both teams' winner not summing to 1).
3. Method: M2 (price from the shared draws, `price.price_leg`; football re-centred on our margin, total left at Kalshi's). Rejected: fit a distribution to each line's own old model - that is what these cells do now, and moneyline and spread then come from two games.
4. Age limit, stated before measuring: per band, the longest age on the grid 1,2,3,6,9,12,18,24 h at which under 25% of game lines (mid 0.05-0.95) have moved 3c or more, worst sport. Past it: no price, NO_BET, the reason says the age.
5. Evidence: nothing is graded on results. Counts on saved nights, 20 rows a sport by hand, tests that fail when the code is broken.
6. Reference class: a book's own consistency checks; line_choices_183 and lines_learn_187 for what the cells asked before.
7. Failure modes here: (a) a stale game answering silently; (b) a cell listed in COVERS that no real row can answer; (c) a push that moves our_p but no lean because the fee swallows it.
8. Have: price archive (3-minute snapshots), saved NBA and NHL nights. Lack: a saved NFL night (built from the archive here), start times in the archive (T3 is read off weekday 17:00-23:00Z). Proxy: the market's mid move for how fast a line goes stale.
9. Search (12-30): nothing better found on age limits for a fair price; news is priced within minutes (https://www.covers.com/guides/what-line-moves-can-tell-us), so age is a floor, not proof the game knows the news.

## Cells
- Answer (30): NBA moneyline, spread, game total, team total; NFL moneyline, spread, team total; NHL moneyline, puck line, game total - each at T1, T2, T3.
- Cannot (3): nfl_game_total T1-T3. The saved football game keeps Kalshi's total, so "our" total is the market's.
- A cell enters COVERS only if it answers on real saved rows.
- NFL team total: margin ours, total Kalshi's, and the row says so.
- Baseball: no saved game exists. No cell covered.

## Bar
Every covered cell answers on real saved rows, 95% or more where a saved game exists; a 3c move of our price changes the lean on 25% or more of rows in each sport; no contradiction inside a game; today's fields byte-identical with the part on.

## Order of work
Age study, `lines.py`, one game one voice, the push (3c; then 1 point NBA/NFL, 0.25 goals NHL, reported apart), untouched and memory, server key.
