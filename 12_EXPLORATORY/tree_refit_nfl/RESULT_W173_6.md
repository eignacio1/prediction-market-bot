# W173.6: the NFL map on 2025, and a refit (exploratory, 2026-12-23)

SPEC: `SPEC.md`, committed before any code, pull or outcome. One look each. Net is cents per contract at the touch after today's taker fee;
intervals are 90%, clustered by game. Nothing is switched, installed or ordered. The serving `leaf_map.json` was not edited.

## 1. The serving map on 2025 (284 games, 3,177 bets)

| Slice | Bets | Made | 90% interval | Claimed |
|---|---|---|---|---|
| **Spreads and totals** | 3,177 | **-1.77** | [-3.34, -0.28] | +3.19 |
| Spreads | 1,463 | +0.35 | [-1.89, +2.51] | +3.44 |
| Totals | 1,714 | -3.58 | [-5.81, -1.49] | +2.98 |
| Spread ride | 994 | +1.85 | [-0.97, +4.69] | |
| Spread fade | 469 | -2.83 | [-6.73, +1.12] | |
| Total ride | 727 | -6.63 | [-9.74, -3.42] | |
| Total fade | 608 | -0.34 | [-3.52, +2.92] | |
| Total momentum | 379 | -2.91 | [-8.75, +3.19] | |

Riding every row made +0.08c on spreads [-1.70, +1.87] and -5.01c on totals [-6.92, -3.13].

- **The map lost on 2025.** Totals carry the loss, mostly ride-the-favourite. Spreads were flat. The claimed +3.2c did not repeat.
- Claimed against made: 28 armed leaves, 24 with a scored row, 11 positive; claimed minus made averages 4.1c per leaf (unweighted).
- Not bet: 2,898 rows with no arm, 96 model-fade leaves (no engine probability exists for 2025), 1 leaf absent from the map.

### Leaves that pass the pre-stated "still bet" rule (7, all spread ride)

| Leaf (NFL spread) | Claimed | Made 2025 | Games |
|---|---|---|---|
| T1, tier 4 | 2.28 | 1.59 | 208 |
| T2, tier 2, flat | 0.03 | 1.33 | 139 |
| T2, tier 4, down | 4.10 | 3.36 | 64 |
| T2, tier 4, flat | 3.47 | -1.65 | 54 |
| T3, tier 2, down | 7.82 | 1.11 | 188 |
| T3, tier 4, down | 3.33 | 8.29 | 78 |
| T3, tier 4, flat | 2.79 | -0.56 | 38 |

**This is one piece of evidence, not seven.** The leaf-to-leaf spread estimated at about zero, so all seven share one pooled lower bound
(+0.89c). The pooling also treats leaves as independent though they share games, so that bound is too generous. As a family, spread ride is
+1.85c [-0.97, +4.69]. No total leaf passed.

## 2. The refit (fit on 2025, frozen and committed, then one look at 2026 September-October, 106 games)

Challenger: `leaf_map_nfl_challenger_w173_6.json`. 16 armed leaves (15 spread ride, 1 spread momentum), 25 no-bet nodes, no totals bets.
NFL total ride was barred on 2025. None of the five splits (wind, quarterback change, rest, division game, spread width) earned a place.
Detectable effect stated before looking: 4.5c.

| 2026 Sep-Oct | Bets | Made | 90% interval |
|---|---|---|---|
| Challenger (all spreads) | 1,250 | -1.94 | [-4.87, +1.18] |
| Serving map | 1,515 | -0.14 | [-2.18, +2.03] |
| Serving, spreads | 761 | -1.02 | [-4.09, +2.00] |
| Serving, totals | 754 | +0.75 | [-2.00, +3.66] |
| **Challenger minus serving** (paired, no bet = 0) | 2,532 rows | **-0.87** | [-2.58, +0.83] |

September only (the serving map's NFL rows start 10-04, so October tilts toward it): challenger -1.04 [-5.77, +3.73], serving -3.14
[-6.33, +0.12], paired +1.36 [-0.97, +3.69].

No leaf passed the multiple-testing screen (BH q 0.10). The largest negative was spread T3, tier 2, up, ride: -11.3c [-21.0, -2.6], 40 games.

**The challenger did not beat the serving map.** At 4.5c detectable this is a direction, not a verdict. Totals did not lose on 2026, against
-3.6c on 2025.

## 3. What would I still bet tomorrow

- **By the rule written beforehand:** the seven spread ride leaves. On this four-rung ladder they were 44.5 bets a week in 2025 (30 markets,
  3.5 a game) and 64.5 a week in 2026 (40 markets, 4.9 a game). The whole serving map was 144 and 189 a week.
- **What they made on 2026:** -0.20c [-4.01, +3.81]. This cut was not written beforehand; read it as description.
- **So:** none is demonstrated. **Totals route to no bet in the challenger, and so does spread fade.** NFL stays at Kelly 0.

For the window: the 2025 total ride result (-6.6c [-9.7, -3.4], 727 bets) is the one finding here with an interval clear of zero by arm.
The serving map still arms it in demo. Changing that is a map change, which this block does not make.

## Data and checks

- 3,000 of 3,000 calls (cap). 2025 spread candles and start times came from W153.4's saved files (read only).
- 2025: 285 games. Spreads: 1 with no market, 4 left out (under 3 quoted strikes), deep rung 208. Totals: 1 with no market, deep rung 159.
- 2026: 106 of 108 games; the cap left 2 total and 3 spread game ladders unpulled (order is a hash of the game, so the gap is random).
- Settlements against nflverse scores: 0 mismatches in 3,142 spread and 3,030 total rows.
- Compact rows: `nfl_rows.csv.gz`. Re-run: `python3 score.py rows | part1 | fit | judge` (`rows` needs the gitignored pull).

## Not verified

- Fills: takes at the touch are assumed; no depth or fill check.
- Wind is the realised game wind (nflverse), not a forecast, and was missing for 31 of 75 outdoor 2026 games (scored as not windy).
- Quarterback change uses the actual starters, not what was known at T1.
- 2026 start times are nflverse kickoffs, not Kalshi milestones.
- 2025 spreads were not fully blind (one leaf had been tested there).
- Team totals are left out: they began in December 2025 and were barely quoted.

LIBRARY: M10 - a map's claimed leaf nets (+3.2c) came out -1.8c on a season it never saw; report claimed against made on unseen games before trusting any leaf claim.
