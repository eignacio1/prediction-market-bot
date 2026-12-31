# W189.2 result: player cells and hockey team totals ask the shared game first

Shadow only. `PM_GAME_PATH` is OFF. No order, no install, Kelly 0, $0. Every pick on every row is `NO_BET`: the part logs a lean, it
does not bet. No outcome of any 2026-27 NBA player prop was read.

## What changed

- `decision_trees/game_path/players.py`: our price from the saved game, the gap to Kalshi, the cell's choice asked with gap and price,
  and a lean after the fee each side pays. Each row says which game answered, when it was built and on which minutes.
- `board_draws/challenger.py`: the board run now calls the socket, with the draws it already holds (no second load).
- `scripts/build_player_choices.py --game-path` writes `decision_trees/choices/game_path/{nba_players,nfl_players,nhl_teamtotal}.json`.

## Cells

All **23** cells answer on real saved rows. None is left out of `COVERS`.

| run | rows | answered | why the rest did not |
|---|---|---|---|
| NBA 12-28, by cell and band | see table below | 99% or more where the saved game holds the man | man not in the draws; 1 line too few drawn games decide |
| NFL 12-27 (TEN-LV, SF-KC) | 917 player rows run | 100% where the saved game holds the man | man not in the draws, only |
| NFL 12-27 (JAC-DAL) | 472 | 100% where the saved game holds the man | man not in the draws, only |
| NHL 12-28 team totals | 60 of 60 | 100% | none |

| cell (answered / rows) | T1 | T2 | T3 |
|---|---|---|---|
| NBA points | 187/201 | 188/201 | 47/50 |
| NBA rebounds | 214/227 | 214/227 | 53/57 |
| NBA assists | 157/169 | 157/169 | 39/39 |
| NBA threes | 197/213 | 197/213 | 48/48 |
| NBA points+rebounds+assists | 148/157 | | |
| NFL anytime touchdown | 33/50 | 33/45 | |
| NFL passing yards | 20/20 | | |
| NFL receiving yards | 116/140 | 108/145 | |
| NFL receptions | 75/86 | 74/93 | |
| NFL rushing yards | 46/53 | 53/53 | |
| NHL team total | 60/60 | | |

## How often a lean moves

"3 cents": our price moved 3 cents either way. "Pushed": the saved game re-weighted toward a different margin and total (NBA 3 and 6
points, NFL 3 and 4, NHL 0.3 and 0.5 goals). It is a re-weighting of the same draws, not a new simulation.

| sport, cell, band | answered | leans to a side | lean changes on 3 cents | lean changes on a push | price moves 2c+ on a push |
|---|---|---|---|---|---|
| NBA assists T1 / T2 / T3 | 157 / 157 / 39 | 77 / 81 / 72% | 61 / 59 / 79% | 8 / 10 / 8% | 0 / 0 / 0% |
| NBA points T1 / T2 / T3 | 187 / 188 / 47 | 87 / 80 / 77% | 39 / 48 / 57% | 24 / 31 / 23% | 36 / 37 / 34% |
| NBA PRA T1 | 148 | 81% | 39% | 16% | 25% |
| NBA rebounds T1 / T2 / T3 | 214 / 214 / 53 | 69 / 71 / 68% | 67 / 66 / 72% | 20 / 16 / 17% | 0 / 0 / 0% |
| NBA threes T1 / T2 / T3 | 197 / 197 / 48 | 82 / 81 / 73% | 70 / 64 / 67% | 25 / 26 / 23% | 14 / 13 / 6% |
| NFL anytime TD T1 / T2 | 33 / 27 | 55 / 78% | 76 / 78% | 45 / 33% | 33 / 33% |
| NFL passing yards T1 | 20 | 75% | 30% | 20% | 55% |
| NFL receptions T1 / T2 | 75 / 74 | 49 / 70% | 76 / 61% | 13 / 12% | 4 / 0% |
| NFL receiving yards T1 / T2 | 116 / 108 | 65 / 81% | 59 / 44% | 24 / 13% | 22 / 18% |
| NFL rushing yards T1 / T2 | 46 / 53 | 80 / 89% | 48 / 38% | 35 / 26% | 54 / 57% |
| NHL team total T1 | 60 | 38% | 92% | 87% | 92% |

**Under 10%:** NBA assists on a pushed game (8%). The saved game's assist and rebound prices move 2 cents or more on none of the rows
when the margin and total are pushed: in these draws those two stats barely follow the score. That is a fact about the engine, and it
means a game-script view does not reach assists or rebounds today.

## A star out, then in

Same seed both sides. Pages: `STAR_OUT_NBA.md`, `STAR_OUT_NFL.md`.

| | NBA CLE-BOS 12-28, Jayson Tatum | NFL JAC-DAL 12-27, CeeDee Lamb |
|---|---|---|
| team score, in → out | 116.6 / 107.4 → 115.4 / 108.5 | 25.6 / 29.9 → 25.1 / 30.4 |
| his own rows | 18 stop answering | 31 stop answering |
| other rows answered both ways | 203 | 259 |
| moved 2c or more | 90 | 60 |
| **leans changed** | **63** | **41** |
| team lines moved 2c or more | 62 of 110 | 24 of 80 |

Both are **test entries**, not real news: neither man was ruled out that day. The NBA pair reads an empty injury report apart from him.
The football man was entered as a starter with 90% of snaps.

## Checks

- **Both writers agree:** 0 differences on 1,906 shared rows (194 + 967 NBA, 336 + 349 NFL, 60 NHL).
- **Today's fields byte-identical** with the switch off and on: NBA 1,556 rows, NFL 917 and 472, NHL 968. Also a test.
- **By hand, 20 rows a sport plus 20 points+rebounds+assists rows:** 80 of 80 match (`hand.py`, `HAND_ROWS.txt`): price by counting
  the drawn games, lean by arithmetic with the fee. PRA is counted from the per-draw sum. Football counts use the same re-centring
  weights the part uses, so the weights themselves are not checked by this.
- **Anytime touchdown** draws are rushing plus receiving touchdowns: passing is not counted (`player_layer.py:52`). Return touchdowns
  are not drawn.
- **Peak memory** of the board run, off / on: NBA 128.5 / 129.5 MB, NFL about 121 and 110 MB (same both ways), NHL 127.1 / 127.6 MB.
- Tests: `tests/test_game_path_189_players.py` (5).

## What these numbers are not

- **Nothing here says a lean makes money.** Kalshi has been closer than our engines on every player test so far. A lean on 68% to 87%
  of NBA rows means our price and Kalshi's differ by more than the fee, which is as likely to be our error as theirs.
- **The leaves are stand-ins.** The only past-season quotes carry the old model's price. Pooled on 2025-26 at the 4 to 8 hour band, every
  arm loses after fees (ride under -5.84c, se 1.77; level -5.47c; over -12.64c). Football, hockey and PRA leaves are borrowed. Both are
  marked in the files.
- **One quote snapshot** was used for the NBA rows at all three times; only the band and clock differ.
- **The NHL saved games were built** about ten hours after the row time used (08:00Z against 18:21Z). On the box a row can only read a
  game already saved.
- The NBA build used a current-season file that ends 12-21 (the one W187.1 used is no longer on the Mac).
- No box run. A band only the older runner writes (NBA T2, T3) answers from whatever saved game is on the box, up to 36 hours old; how
  often that is stale there is not measured.

## Method check (M2, M9)

Look-ahead: none seen (leaf numbers fitted on the first 70% of 2025-26 dates). Double counting: PRA is one joint sum. Unregularized
means and equal-share redistribution: not touched, the draws are the engines'. Always-true test: the 3-cent and push rates
could have come out zero and did not. Two numbers for one thing: the older shadow row still carries its old
model's `p_yes` beside `game_decision`; the part never reads it.
