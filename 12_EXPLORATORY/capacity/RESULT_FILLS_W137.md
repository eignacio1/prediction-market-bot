# W137.6 — Prize per arm × sport from real demo fills, net of fees

**Source:** box `capacity_read` run 2026-12-03T01:31Z (`04_EXECUTION/BOX_TASKS/results/20261203T011530Z_capacity_read.md`, fills read 01:24Z, post-epoch 2026-11-06T01:03:42Z). Computed by `scripts/capacity_ceiling.py` from that file. Tables carry n fills and n games (game = ticker middle segment).

**THIS IS A CEILING, NOT A SIZING RULE.** Kelly stays 0, no real capital moves, no arm is armed by this ranking. Bankroll, 1% stake and the $25 event cap are **scenario knobs**. A row that spans 0 is "routed to ride / no bet in these leaves" until it clears; it is not "no edge".

## Headline
**PRIZE: $163/day [-$213, +$539] at $10k, spans 0.** Cells judged: **0 of 54 with fills** (a cell is judged only at its pre-registered n in games: NBA 150, NHL 2,500, NFL 60). The 11-20 table summed to about $1,300/day at $10k. The drop is fill rate (6-16%, not 100%) plus real filled-contract net in place of the W117.1 crossing estimate.

## Net per FILLED contract after fee, by arm × sport (90% interval, game-clustered)
| Arm · sport | placed | filled (fill rate) | games | net/contract [low, high] | spans 0 |
|---|---|---|---|---|---|
| MOMENTUM · NBA | 1,456 | 232 (15.9%) | 46 | +0.075 [-0.017, +0.168] | yes |
| FADE · NBA | 1,352 | 83 (6.1%) | 36 | +0.055 [-0.043, +0.153] | yes |
| RIDE · NBA | 1,291 | 50 (3.9%) | 14 | -0.027 [-0.147, +0.093] | yes |
| MODEL_FADE · NBA | 1,732 | 56 (3.2%) | 17 | -0.064 [-0.197, +0.070] | yes |
| MOMENTUM · NHL | 73 | 5 (6.9%) | 3 | +0.547 [+0.236, +0.859] | no (n = 4 fills / 3 games: not judged) |
| RIDE · NHL | 672 | 8 (1.2%) | 4 | -0.042 [-0.470, +0.386] | yes |
| MODEL_FADE · NHL | 203 | 3 (1.5%) | 3 | -0.384 [-0.484, -0.285] | no (3 fills / 3 games: not judged) |
| FADE · NHL | 87 | 0 | 0 | none | no net |
| RIDE · NFL | 47 | 13 (27.7%) | 2 | +0.144 [+0.143, +0.146] | no (2 games: interval is not meaningful) |
| FADE · NFL | 15 | 2 | 2 | +0.058 [-0.790, +0.905] | yes |
| MOMENTUM · NFL | 1 | 1 | 1 | -0.117, no interval | n = 1 |

No arm × sport has reached its judged n in games. The two intervals that clear 0 sit on 3-4 games and are read as "not judged", not as results.

## $/day ceiling by arm × sport, point [low, high] (scenario knobs)
| Arm · sport | $1k | $10k and $100k |
|---|---|---|
| MOMENTUM · NBA | 42 [-10, 94] | 99 [-23, 221] |
| FADE · NBA | 33 [-26, 93] | 83 [-65, 231] |
| MOMENTUM · NHL | 7 [3, 11] | 18 [8, 28] |
| RIDE · NHL | -1 [-6, 5] | -1 [-15, 13] |
| MODEL_FADE · NHL | -2 [-3, -1] | -4 [-5, -3] |
| RIDE · NBA | -2 [-13, 8] | -6 [-32, 20] |
| MODEL_FADE · NBA | -10 [-32, 11] | -26 [-80, 28] |

$10k and $100k are identical: the $25 event cap binds before bankroll does. The interval is the net's interval only; depth is held at its median. NFL has no depth samples, so no NFL ceiling is stated. FADE · NHL has no fills.

## Beside the 11-20 table (point at $10k, $/day)
| Arm · sport | 11-20 (crossing estimate, fill rate 1) | W137.6 (filled net × measured fill rate) | What moved |
|---|---|---|---|
| FADE · NBA | 1,107 [-106, 2,325] | 83 [-65, 231] | fill rate 6.1%; net +0.166 → +0.055 |
| MOMENTUM · NBA | 86 [-131, 316] | 99 [-23, 221] | fill rate 15.9% helps; net +0.052 → +0.075 |
| RIDE · NBA | 10 [-21, 54] | -6 [-32, 20] | net +0.016 → -0.027 |
| FADE · NHL | 64 [-1, 133] | none | 0 fills in 87 orders |
| MOMENTUM · NHL | 7 [-11, 25] | 18 [8, 28] | 4 fills on 3 games; not judged |
| RIDE · NHL | 7 [-26, 40] | -1 [-15, 13] | fill rate 1.2% |

**Why it moved:** the 11-20 FADE number assumed every opportunity fills at the crossing price. Measured, 6% of FADE · NBA orders fill, and resting orders that fill are adversely selected (consistent with the D6 read: no arm clears zero after costs yet). Fill rate, not edge, is the first lever.

## Top 5 cells by capacity (contracts/day at $10k; ranked by capacity, not by net)
| # | Cell | contracts/day | $ staked/day | $/day [low, high] | cell fills / games | judged n | spans 0 |
|---|---|---|---|---|---|---|---|
| 1 | NBA · NBA_SPREAD · T3 · FADE | 1,130 | 68 | 62 [-48, 173] | 41 / 22 | 150 games: not judged | yes |
| 2 | NBA · NBA_SPREAD · T2 · MOMENTUM | 580 | 177 | 44 [-10, 97] | 131 / 25 | 150: not judged | yes |
| 3 | NBA · NBA_TEAM_TOTAL · T3 · MOMENTUM | 221 | 108 | 17 [-4, 37] | 0 / 0 (arm × sport net used) | none registered | yes |
| 4 | NBA · NBA_SPREAD · T2 · FADE | 187 | 56 | 10 [-8, 29] | 25 / 12 | 150: not judged | yes |
| 5 | NBA · NBA_GAME_TOTAL · T2 · MOMENTUM | 179 | 99 | 13 [-3, 30] | 35 / 10 | 150: not judged | yes |

**What to wire / switch on first (capacity order):** NBA spread T3 FADE, then NBA spread T2 MOMENTUM. Together they carry 1,710 of the 2,660 contracts/day across the five top cells. Both fill thinly (6% and 16%), so fill rate and then judged n are what limit them. None is armed by this table. NBA team-total T3 MOMENTUM ranks third on capacity but has no cell fills, so its row borrows the arm × sport net and cannot be judged.

## Every other cell
41 cells carry a priced ceiling and 13 have no net (no fills for that arm × sport). Every cell is listed with its n in `ceiling.json`; each is "not judged" (0 of 54 cells with fills reached its judged n). Cells with orders but no fills are carried by placed count in the box result.

## Limits
- Net is pooled at arm × sport and applied to every cell of that arm; the cell n shown is for the cell only. Cell-level net waits for judged n.
- Fills are demo fills of flat-stake arm orders, 2026-11-06 to 2026-12-03. NBA 46 games at most. NHL and NFL are too thin to read.
- Depth is the cross-touch size at submit. Ticks 1/2/3 depth is still not measured (see 11-20 RESULT.md).
- Fill rate counts only orders with a known fill status.
