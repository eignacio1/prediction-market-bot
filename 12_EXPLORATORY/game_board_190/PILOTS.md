# Wave 190: what the window measured before writing the blocks (2026-12-30)

No result was read. `pilot.py` reruns the first table; the rows are 189.1's saved nights.

| Night | Games | Strings that can act, a game, at one moment | Own prices a line | Prices a line logs today |
|---|---|---|---|---|
| NBA 12-28 | 4 | 690 | 4.0 | 1 |
| NFL | 14 | 371 | 4.0 | 1 |
| NHL | 7 | 98 | 4.0 | 1 |

(The saved nights use the same quotes for T1, T2 and T3, so counting all three counts one moment three times: the first draft said 1,338 where it was 447. 690 is after 22:09 PT, when every arm got both ways in.) Player bets and parlays are not in it. "Own prices" counts different (side, price) pairs a line and band. Momentum answers nothing here because the saved rows carry no earlier price.

**Time** (cloud workspace, the push test's made-up games; the server is not measured): a decision takes 0.07 to 0.22 ms a row once the game is loaded; the first row of a game 60 to 74 ms; making a game about 1.2 s (nine in 10.9 s). The thinking is not what is slow. Getting a fact into the game is.

**Freshness today:** T1 9 h, T2 and T3 12 h, players 36 h. At 12 h, 19% (T2) and 24% (T3) of NBA lines had moved 3c or more (`../path_lines_189/RESULT_W189_1.md`).

**Parked ideas:** 78 of the 217 rows in `HYPOTHESIS_DOCTRINE.md` read parked or not supported (a word count, not a reading). Before 189, no cell's decision moved with the shared game.

**A fact must be able to turn a trade around.** In the window's first frame the arms chose their side before the facts arrived: at 50 / 52, our chance falling from .60 to .40 left the model arm on YES at -13.7c. In the frame that ships it flips to NO at +8.2c (`tests/test_game_board_190.py`).
