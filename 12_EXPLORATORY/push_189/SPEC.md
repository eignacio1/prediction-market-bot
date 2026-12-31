# W189.5: one push at the bottom of a sport

## Expert sheet

- Discipline: systems testing of connected components at an exchange (metamorphic testing, fault seeding).
- Terms: push = a change to the saved game at the bottom; moved = pick or lean differs; built = moved in the test; running = a server read shows `game_decision` rows.
- Chosen: one relation (push the game, the decision must change), proved by planted faults. Rejected: snapshot of expected numbers (passes a cell that answers a constant).
- Evidence standard: 6 of 6 plants right; unstable or silent cells never pass; no result is graded.
- Reference class: metamorphic testing (Segura et al. 2016): a broken relation shows a fault, a passed one does not prove correctness.
- Failure modes: (1) pass because nothing answered; (2) pass from the price or clock moving, not the game; (3) test rows shaped unlike the rows the writers send.
- Have: made-up engine games, the socket. Lack: real saved rows here, live in-play state. Proxy: generic rows in the writers' field names.

## What a push is

| Sport | Made-up game | Push at the bottom |
|---|---|---|
| NBA | the engine's own draws | home offence and pace up |
| NFL | the adapter's draws | our own margin and home scoring up; the market line stays |
| NHL | the engine's own draws | home first-five scoring rate up 10% |
| MLB | none | no part yet |

The price, the clock and the ticker are identical in both runs. The push goes in under the price, never at it.

## What must move, what may stand still

- A cell is every registry (market, band) pair that is SHADOW or ACTIVE. All are listed.
- **moved**: any of its rows (several lines, both teams) has a different pick or lean (side, price, edge). A different `our_p` alone does not count.
- **still**: it answers and nothing changes, or two runs of the same game disagree (unstable).
- **no answer**: the part returns nothing or has no price for every row; the reason is kept.
- **no part**: no part claims the cell in `COVERS`.
- May stand still with a reason: a line the push cannot reach. That is why each cell gets several lines.

## The map

- **built** = moved, read from the committed `PUSH_RESULT.json`. The registry note no longer counts.
- The test reruns the push: a committed "moved" the fresh run does not reproduce is red. A new `COVERS` cell is pushed without an edit; until the file is rewritten it under-counts, never over.
- **running** = built and a committed box result shows its rows carrying `game_decision`. Printed with the read date, outside `numbers` and the equality check. Otherwise "built, not running".

## The combo cell

NBA same-game combos price every leg together from one saved game (`price_joint` through `combo_price`), and lean at the price paid. A pair nothing measured, or a leg with no rule, gives no price and the reason. EXP-NBACOMBO-002's own fields are unchanged; `build_rows` adds `game_decision` only.

## Versions

Declared: v1, as above. Others tried are listed in RESULT_W189_5.md.

## Amendment 1 (written after the first runs; no result is graded, so none was read)

- The push also includes player inputs, or prop cells could not move: NBA home first player +4 minutes; NFL home first receiver and back used 1.6 times as much (receiving and rushing attempts), home usual team points lowered; NHL home first skater a bigger even-strength share.
- Noise rule, which sharpens "moved": each game is built a third time with another seed. A cell moves only if its pick or side changes, or its edge changes by more than the two seeds differ (never under $0.002).
- Versions tried: the first NFL usage push silently changed nothing (wrong container in the test roster) and was fixed. NFL draws cut from 20,000 to 10,000 for time. No other rule changed.
