<!-- session-meta
task_id: W167.4
tier: STANDARD
timestamp: 2026-12-22T02:15:00Z
commit: see PR
one_line_summary: Game-family route table measured: engine earns (vs generic) on 5 of 12, beats the mid on none; NBA routes to generic on all four; NFL spread rides the market.
gg_touched: GG-2162, GG-2163
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: PROOF
gap_measure: P1 (cells at a scored look), game families
gap_delta: game families with a measured route 0 -> 12 (result_w167_4_*.json, 2026-12-21)
pattern_sweep: NBA raw default data/raw/nba fixed in engine_draws.py and board_draws_produce.py; other archive readers of yes_bid_dollars in src/ not swept beyond NflBoxSource
surface_delta: 0 running
-->
# W167.4 handoff: game-family route table

**For 167.1 (order families):** engine = NFL moneyline, NFL total, NHL moneyline, NHL puck line, NHL team total. NBA has no engine family.
Spread / puck line from 12-14 is a frozen population (H-POOLED-1): 167.1 excludes it by source tag whatever this table says.

## Table

e = engine anchored, g = generic stand-in anchored, m = market mid at the same horizon. Differences are log loss, 90% game-clustered bootstrap (b = 2000); negative = the first is better.

| sport × family | route | status | games / legs | log loss e / g / m | e − g | e − m | g − m |
|---|---|---|---|---|---|---|---|
| NFL spread | **market** | provisional | 65 / 1598 | 0.4914 / 0.5033 / 0.4873 | -0.0119 [-0.0254, +0.0002] | +0.0041 [-0.0019, +0.0100] | +0.0159 [+0.0013, +0.0313] |
| NFL total | **engine** | routed | 71 / 1275 | 0.5157 / 0.5487 / 0.5155 | -0.0330 [-0.0675, -0.0003] | +0.0001 [-0.0082, +0.0088] | +0.0331 [+0.0033, +0.0649] |
| NFL moneyline | **engine** | routed | 71 / 142 | 0.5752 / 0.6042 / 0.5576 | -0.0290 [-0.0466, -0.0117] | +0.0176 [-0.0013, +0.0376] | +0.0466 [+0.0177, +0.0759] |
| NFL team total | **generic** | provisional | 71 / 1854 | 0.4195 / 0.4294 / 0.4184 | -0.0098 [-0.0220, +0.0022] | +0.0011 [-0.0026, +0.0050] | +0.0110 [-0.0002, +0.0227] |
| NBA spread | **generic** | routed | 301 / 9507 | 0.4625 / 0.4641 / 0.4609 | -0.0016 [-0.0093, +0.0057] | +0.0016 [-0.0016, +0.0049] | +0.0032 [-0.0042, +0.0112] |
| NBA total | **generic** | routed | 353 / 9884 | 0.4836 / 0.4810 / 0.4754 | +0.0026 [-0.0038, +0.0081] | +0.0082 [+0.0028, +0.0137] | +0.0057 [-0.0019, +0.0136] |
| NBA moneyline | **generic** | routed | 353 / 706 | 0.6149 / 0.6238 / 0.6131 | -0.0089 [-0.0195, +0.0025] | +0.0018 [-0.0069, +0.0100] | +0.0108 [-0.0062, +0.0264] |
| NBA team total | **generic** | routed | 353 / 13408 | 0.4735 / 0.4712 / 0.4680 | +0.0023 [-0.0026, +0.0065] | +0.0055 [+0.0021, +0.0090] | +0.0032 [-0.0020, +0.0090] |
| NHL puck line | **engine** | routed | 330 / 990 | 0.4966 / 0.5044 / 0.4931 | -0.0078 [-0.0124, -0.0031] | +0.0035 [-0.0041, +0.0114] | +0.0113 [+0.0032, +0.0197] |
| NHL total | **generic** | routed | 381 / 2983 | 0.4114 / 0.4108 / 0.4116 | +0.0006 [-0.0018, +0.0030] | -0.0002 [-0.0024, +0.0018] | -0.0008 [-0.0035, +0.0018] |
| NHL moneyline | **engine** | routed | 381 / 762 | 0.6548 / 0.6656 / 0.6516 | -0.0108 [-0.0169, -0.0047] | +0.0032 [-0.0041, +0.0107] | +0.0140 [+0.0040, +0.0234] |
| NHL team total | **engine** | routed | 381 / 3810 | 0.5105 / 0.5129 / 0.5112 | -0.0024 [-0.0043, -0.0006] | -0.0008 [-0.0027, +0.0012] | +0.0016 [-0.0007, +0.0040] |

| sport × family | Brier e / g / m | e − m | g − m |
|---|---|---|---|
| NFL spread | 0.1610 / 0.1644 / 0.1597 | +0.0013 [-0.0007, +0.0033] | +0.0047 [-0.0001, +0.0100] |
| NFL total | 0.1722 / 0.1814 / 0.1723 | -0.0001 [-0.0034, +0.0033] | +0.0090 [-0.0008, +0.0189] |
| NFL moneyline | 0.1948 / 0.2068 / 0.1874 | +0.0074 [-0.0008, +0.0166] | +0.0195 [+0.0062, +0.0324] |
| NFL team total | 0.1365 / 0.1397 / 0.1354 | +0.0011 [-0.0004, +0.0025] | +0.0043 [+0.0003, +0.0083] |
| NBA spread | 0.1505 / 0.1499 / 0.1501 | +0.0004 [-0.0006, +0.0014] | -0.0002 [-0.0023, +0.0020] |
| NBA total | 0.1575 / 0.1565 / 0.1545 | +0.0030 [+0.0011, +0.0050] | +0.0020 [-0.0009, +0.0049] |
| NBA moneyline | 0.2136 / 0.2171 / 0.2131 | +0.0005 [-0.0030, +0.0039] | +0.0040 [-0.0028, +0.0102] |
| NBA team total | 0.1540 / 0.1531 / 0.1521 | +0.0019 [+0.0008, +0.0032] | +0.0010 [-0.0008, +0.0030] |
| NHL puck line | 0.1628 / 0.1654 / 0.1604 | +0.0024 [-0.0003, +0.0052] | +0.0051 [+0.0017, +0.0085] |
| NHL total | 0.1317 / 0.1314 / 0.1319 | -0.0001 [-0.0009, +0.0005] | -0.0004 [-0.0011, +0.0002] |
| NHL moneyline | 0.2312 / 0.2364 / 0.2298 | +0.0014 [-0.0021, +0.0049] | +0.0066 [+0.0020, +0.0109] |
| NHL team total | 0.1689 / 0.1697 / 0.1691 | -0.0002 [-0.0010, +0.0005] | +0.0006 [-0.0002, +0.0015] |

**Changed against the engine-everywhere default (7 of 12):** NFL spread (market), NFL team total (generic), all four NBA families (generic), NHL total (generic).
**Engine earns (5):** NFL moneyline, NFL total, NHL moneyline, NHL puck line, NHL team total. In all five it earns against the generic. **In none does it beat the mid.**

- NBA total and team total: the mid is ahead of the engine (interval off zero). NBA routes to the market-matching generic.
- NFL spread: ride the market (provisional). The generic is behind the mid; the engine is not separated from either.
- NFL total is marginal (e − g upper bound −0.0003; its Brier interval touches zero).
- The NBA generic rows are `routed` by 166.1's second clause (market-matching generic on 100 or more games), not because the generic beat anything.

## What was not verified
- The stand-in generic uses hand-set spread constants (NBA 13 / 18, NFL 13.5 / 10.5, NHL 2.4 / 2.4). 166.1's prop generics were tuned; these were not, so part of each engine-over-generic win may be an untuned generic.
- 12 cells at 90% with no multiplicity correction.
- The frozen engine artifacts' training windows were not checked for overlap with the scored games.
- No fees, spread or fills: these are probabilities, not trades.
- NHL engine scoring base is Poisson (GG-2155). The NBA 161.4 correction column was not run.
- The NFL ladder fix below was verified on this machine's copy of the archive, not on the box.
- Pre- and post-Nov-6 games are pooled, with no split scored.

## Fixed on the way
- **GG-2162:** `NflBoxSource.ladders_at` read field names the price archive never writes, so no NFL ladder could be built from it (all 72 games `no_ladder` on the first run).
- **GG-2163:** the NBA engine draws defaulted to a raw directory with no schedule parquet.
- `acceptance.py` gained `--spread-cap` and `--ml-holdout`; `coverage.py` gained `--hi`.

## Seen, not touched
The session scan shows CLAUDE.md's Right-now block RED (generated 11-19), 13 stale doctrine files and 174 open gaps.
