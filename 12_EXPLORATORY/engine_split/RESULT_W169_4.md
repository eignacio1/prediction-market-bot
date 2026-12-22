# W169.4: the engine-vs-market gap as a tree split (challenger, logged beside the serving route)

**Status:** exploratory. Kelly 0. Serving route unchanged. Switching it is the operator's call.

## The split as built
- Gap = engine probability minus anchored market, per row, in its horizon band. Bins cut at -0.05 / -0.02 / +0.02 / +0.05.
- Families: the ones `game_routes.py` sends to the engine (NFL moneyline and total; NHL moneyline, puck line, team total).
- Config: `decision_trees/leaf_maps/engine_gap_w169.json`. Output: the `gap_route` field on board challenger rows.
- A cell is (sport, family, band) x gap bin. Arm = best positive fit net on the earliest 70% of games (>= 60 rows, >= 20 games);
  kept only with >= 10 held-out games and held-out net after costs above zero.
- **Kept:** one split, NHL team total, T3, engine below market by 2-5c, RIDE. Fit +0.045 per contract (26 games, 64 rows), held out
  +0.092 (10 games, 31 rows). Selected on these rows, so it is not evidence by itself. **It cannot act today:** team total has no leaf
  in leaf map v1.

## Replay (`replay_w169_4.py`, pre-cut 2026-11-06; rows at or after the cut are counted for route changes only, never scored)
13,203 rows. Games: NFL 71 (34 pre-cut), NHL 381 (52 pre-cut). Dropped for no two-sided book: NHL T1 3865, T2 378; NFL T1 1417, T2 1137.

| Family | rows T1 / T2 / T3 | rows with a gap outside 2c | routes changed |
|---|---|---|---|
| NFL moneyline | - / 14 / 71 | - / 13 / 48 | 0 |
| NFL total | - / 252 / 1275 | - / 155 / 477 | 0 |
| NHL moneyline | 116 / 355 / 381 | 86 / 269 / 258 | 0 |
| NHL puck line | 306 / 924 / 990 | 231 / 678 / 558 | 0 |
| NHL team total | 1159 / 3550 / 3810 | 636 / 1942 / 2038 | 0 |

No route changed: NHL moneyline and puck line have no gap cell large enough to fit, NFL total's one candidate failed held out, and the
kept team-total split has no leaf to act on. The serving route is NO_BET on every row, so serving net and challenger net are both 0 on
all 68 leaf-period entries.

## NHL arm nets per usable leaf (pre-cut, backfill taker costs, per contract; descriptive, not a verdict)
| Leaf (band, tier) | games | RIDE | FADE | MODEL_FADE |
|---|---|---|---|---|
| moneyline T1, 2 | 13 | +0.112 | -0.156 | -0.136 (n=9) |
| puck line T1, 2 | 5 | -0.015 | -0.031 | -0.175 |
| puck line T1, 3 | 14 | +0.030 | -0.071 | -0.056 (n=18) |
| puck line T1, 4 | 16 | +0.127 | -0.159 | +0.110 (n=12) |

## Caveats
- T1 / T2 use the book mid where the anchor is missing for that band, and the engine probability from the tip-minus-1h rows (mild
  look-ahead).
- Costs are paper taker costs, not fills (GG-527).
- Inputs are the W167.4 game-route rows and the local price archive; neither is in the repo.
