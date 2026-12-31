# Pilots behind Wave 189 (window, 2026-12-30). No outcome read, no sealed row.

## 1. Joined is not enough: the decision has to move (`lean_moves.py`)
Wave 183 gave 33 game-line cells choices that ask the shared game. All but 3 of 330 leaves are fixed at no bet, so moving our price 3 cents changed 0 of 200 rows.
The `lean` in `game_path` is what the game alone says to do after the fee. On Wave 183's own past rows:

| Market | Rows with a price of ours | The game leans to a side | A 3-cent move of our price changes the lean |
|---|---|---|---|
| NBA winner / spread / total / team total | 2,529 / 5,527 / 5,388 / 751 | 85 / 78 / 76 / 62% | 38 / 41 / 42 / 38% |
| NFL spread (totals sit on Kalshi's line and are left out) | 3,139 | 77% | 48% |
| NHL winner / puck line / total | 3,593 / 6,776 / 11,083 | 65 / 69 / 53% | 69 / 56 / 73% |

Three cents of price, not three points of the game: the block measures the game push too. NFL winners and team totals: no past rows.

A lean is not a good bet: leaning on three rows in four mostly says our price differs from Kalshi's by more than the fee. That is what the next window tests.

## 2. NBA minutes (188.4's `INPUT.txt`, regrouped by the window)
Season ending 2027, 1,062 team-games. Prices built on expected minutes add to 86% to 111% of the team's real points, depending on how many men are listed. The same prices at the minutes really
played add to 109.9 against 109.1 real. So the rates are right and the minutes are wrong.
