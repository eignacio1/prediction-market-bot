# W189.5 result: the push test

`python3 scripts/push_test.py` names every cell still standing still. The page is `PAGE.md`.

## Numbers

| | Moved | Still | No answer | No part |
|---|---|---|---|---|
| This branch | 1 | 0 | 0 | 90 |
| Preview with 189.1 to 189.3 unfinished parts | 69 | 0 | 0 | 22 |

- Map: built 1 of 91 on this branch; running "not read". The registry note no longer counts.
- Plants: 6 of 6 right (a constant answer is "still", a live one "moved", in NBA, NFL and NHL). A part that answers nothing is "no answer".
- Time: the push tests took about 29 s with the preview parts. Re-time on the landed code.

## The combo cell

NBA same-game combo rows now carry `game_decision`: a joint price from one saved game and a lean. Today's fields are unchanged (tested). Only rows 15 to 60 minutes before tip have a band (T3), so only those belong to a cell. No pick: it logs NO_BET with the lean.

## Not verified

- No real saved combo row was found on the Mac, so "answers on real saved rows", the socket's rule for `COVERS`, is not shown.
- The combo writer: the registry says it waits on `nba_combo_shadow_install`. Whether it runs was not read.
- The preview is over other blocks' uncommitted code.
- The push shows a cell is connected, not that it moves the right way.
- The 3-cent price move was not measured: this block pushes the game. The parts' own blocks report it.

## Versions

v1 (SPEC) with Amendment 1.

## To do at landing

1. After 189.1 to 189.4 merge: `python3 scripts/push_test.py --write`, then `python3 scripts/connection_map.py --write`.
2. To read "running": set `PM_GAME_PATH` on the server, then run box key `game_path_read`.

## Method

M2 and M10 (metamorphic relation with seeded faults). Failure modes checked: passing because nothing answered (plant), passing on noise (two seeds), passing on price or clock (held identical), raising the map by editing text (tested).

LIBRARY: a connection is tested by changing the lowest input and requiring the decision above to change, with a dead and a live plant; a passed push shows connection, never correctness.
