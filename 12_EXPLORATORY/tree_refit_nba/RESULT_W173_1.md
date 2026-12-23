# W173.1 — the NBA tree, refit on 2025-26 (run 2026-12-22/23)

**Measure:** PROOF (SW-12 goals 1 and 3). **Zone:** EXPLORATORY look-back. Challenger only: no order, no switch, serving map not edited.
**Method:** fixed leaf grid with hierarchical shrinkage (M1), held-out later games, one primary (M4), paired replay (M5). Rules in `SPEC.md`
(committed before outcomes; Amendment 2 raised the games needed to arm a leaf from 10 to 20, before the fit).

## In one line
Refit on October to February, the tree arms **no leaf**: on 421 held-out games (March to the end of the playoffs) it places no bet.

## Sample
| | games | rows (game, market, time) |
|---|---|---|
| fit (before 03-01) | 884 | 13,397 |
| judge (03-01 on) | 421 | 10,711 |

Fit rows by family: winner 2,611 (858 games), spread 5,386 (622), total 5,164 (611), team total 236 (57). Team totals were first listed
02-09, so the tree has almost nothing to say about them.

## Primary (one look)
- Whole routed tree, net per contract on judge games: **undefined, zero bets**. Net per row: 0.
- **Detectable effect:** none exists for a tree with no bets. SPEC's assumed +3c did not apply; the 0.75 the code printed before the judge
  look is meaningless (0 expected bets). The useful yardstick is one arm on every row, below: its 90% interval is about ±1.3c.

One arm on every row, judge games, net per contract after spread and taker fee (90%, game-clustered):
| arm | net | interval |
|---|---|---|
| RIDE (buy the favoured side) | -2.7c | -4.0 to -1.4 |
| FADE (buy the other side) | -2.6c | -3.8 to -1.3 |
| FOLLOW (the last move) | -1.2c | -2.6 to +0.2 |

In the 85-98c bins RIDE is selling the longshot and FADE is the pot of gold; the tree arms neither.

## Why no leaf armed
- No leaf, at any game count, has a positive pooled lower 80% bound on any arm. The best is -2.1c (moneyline, FADE). The 20-game rule
  therefore changed nothing.
- Raw leaves do look positive (9 of 241 leaf-arms with 20+ games, up to +10c). After noise is removed, leaves differ from their parents by
  about 1c, so pooling pulls them back. Nine is fewer than chance alone would give at this bound.
- Arms by family and time: no bet in all 16 family x time cells and all five price bins.

## Against the serving map (T1, T2, T3; 7,226 rows)
| | serving | refit tree |
|---|---|---|
| rows bet | 1,736 (24%) in 39 leaves | 0 |
| net per contract | -0.09c (-2.2 to +2.0) | none |
| net per row, tree minus serving | +0.02c (-0.48 to +0.53) | |

- They disagree on 24% of rows and never take opposite sides.
- On these games the serving map's picks neither made nor lost money. They did not lose what a blanket arm lost (descriptive, not paired).
- The serving map was fit on 2026-27 NBA rows (10-20 to 11-10-2026), so it shares no game with this judge set.
- Serving's `MODEL_FADE` leaves (506 rows) need a model probability and are counted as no bet.

## One cut that looked good and did not hold (post-hoc, about 20 cuts looked at)
Serving's follow-the-move picks on spreads made **+9.2c (+3.4 to +14.7)** on the judge games. The same rule on the fit games, which the
serving map also never saw, made **-5.0c (-9.7 to -0.4)**. Not evidence in either direction.

## Factor verdict
Candidates: lineup out, rest, venue, pace, three-point rate, rotation, PAM. **0 rules** in 1,026 leaf x value cells cleared the flip rule
(20+ fit games, pooled lower 80% above zero and above the leaf's arm). With and without splits are therefore identical. That specific
hypothesis (a factor flips a leaf's arm, this rule, this sample) is closed and parked for R&D. It does not say the factors are useless:
the rule asks a factor to turn a leaf profitable after costs, not merely to move it.

## What it means
- **Routes that would differ:** every serving NBA leaf that bets would read no bet: 39 leaves, about 4.1 rows a game, about 20 a night on
  a 5-game night, mostly 30-minute spreads and totals.
- **Not a reason to switch.** The paired difference is flat. This is a challenger on one season, and it is not a drop-in for the router.
- **Forward test:** none new proposed. LEAF-MAP-FWD (frozen, `retro_route/LEAF_MAP_FORWARD_PREREGISTRATION_2026-11-12.md`) already scores
  the serving leaves forward; this result predicts its NBA leaves will mostly not clear.

## Calls, checks, limits
- Candle calls: 3,600 of 3,600. Saved spread / total and team-total candles from W171.5 and W172.4 were used first.
- Tip times: 1,315 of 1,319 games matched the official start; no quote used is after the tip. 20 games hand-checked: last quote 60 to 90
  minutes before. **4 games not verified.**
- **The call cap cut the pull:** no candles for 827 of 3,939 spread tickers, 832 of 3,954 total, 142 of 2,088 team total, 43 of 1,319
  winner. 24 h quotes are often absent.
- Rungs are chosen from a pre-game expected score using games up to start minus 4 h, so a 24 h row's rung choice can use a game that ended
  after that quote. No leaf armed, so it created no result.
- Fills are not tested: rows are priced at the touch, taker fee. Posting was not tried (see W173.4).
- One season, one split date. Playoffs are all in the judge set, none in fit.

## Files
`SPEC.md` · `lib.py`, `pull.py`, `run.py`, `check_tips.py` · `rows_w173_1.csv.gz` · `leaf_map_w173_1.json` (challenger, frozen before the
judge) · `result_w173_1.json`
