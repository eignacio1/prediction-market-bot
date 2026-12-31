# Wave 190: what the window measured before writing the blocks (2026-12-30)

No result was read. `pilot.py` reruns the first table; the rows are 189.1's saved nights.

| Night | Games | Line rows | Strings that can act | A game | Own prices a line | Prices a line logs today |
|---|---|---|---|---|---|---|
| NBA 12-28 | 4 | 1,224 | 5,352 | 1,338 | 3.0 | 1 |
| NFL | 14 | 2,292 | 9,948 | 711 | 3.0 | 1 |
| NHL | 7 | 312 | 1,341 | 192 | 3.0 | 1 |

Player bets and parlays are not in it. "Own prices" counts different (side, price) pairs a line and band. Momentum answers nothing here because the saved rows carry no earlier price.

**Time** (cloud workspace, the push test's made-up games; the server is not measured): a decision takes 0.07 to 0.22 ms a row once the game is loaded; the first row of a game 60 to 74 ms; making a game about 1.2 s (nine in 10.9 s). The thinking is not what is slow. Getting a fact into the game is.

**Freshness today:** T1 9 h, T2 and T3 12 h, players 36 h. At 12 h, 19% (T2) and 24% (T3) of NBA lines had moved 3c or more (`../path_lines_189/RESULT_W189_1.md`).

**Parked ideas:** 78 of the 217 rows in `HYPOTHESIS_DOCTRINE.md` read parked or not supported (a word count, not a reading). Before 189, no cell's decision moved with the shared game.
