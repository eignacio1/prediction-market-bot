# PREREG — H-PROPS-SHAPE-1: props priced by the measured shape, demo forward test (W167.2)

**Last reviewed:** 2026-12-21. **Frozen before any order is placed.** No order, fill or settlement for this book exists when this
file is committed. Any change after the first order is a new pre-registration, not an edit. Runs under the ADR-0072 addendum
(arm orders: demo only, flat stake, kelly 0). Operator approved `props_shape_orders_install` by name 2026-12-21 16:56 PT.
Purpose / measure moved: EXECUTION E1 / E2 / E3 on props beyond the 14 NBA leaves; BREADTH B4.

## 1. What is tested
Demo orders on player-prop rungs priced by the route table `board_draws/prop_shapes.ROUTES` (W166.1). Population: a board-challenger
prop row whose (sport, stat) is named in `PM_PROPS_SHAPE_FAMILIES`, whose route is `routed` on the row AND in today's table, and
whose `prop_shape_status` is `ok` (a fallback or unsolved level is not the measured shape: counted skip). Provisional and unmeasured
routes are never ordered. Routed today: nfl REC, nfl RECYDS (engine_rung), nhl goals, nhl points (poisson).
A later re-routing of the table adds or removes stats; each order logs its shape, and the read reports by (sport, stat, shape).

**Excluded:** every (sport, stat, band) cell that holds one of EXP-NBAPROPS-002's 14 kept leaves. **Sealing:** orders go to
`logs/props_shape_orders/orders.jsonl` with `source = "props_shape_v1"`; H-EXEC-4 reads `logs/arm_orders/orders.jsonl` and
EXP-NBAPROPS-002 reads `logs/props_arm_orders/orders.jsonl`, so neither population changes
(`tests/test_w167_2_props_shape_orders.py`). H-POOLED-1 (game spread families) holds no player prop.

## 2. Entry rule
- Side: YES if the shape P(yes) is above the row's mid, else NO; equal to the mid → skip.
- Band: T1 12–48 h, T2 4–8 h, T3 15–60 min, from the row; the row must be younger than the band's lower bound, so the order is pre-game.
- Price: ADR-0072 placement unchanged (`demo_fill_policy.decide`, the demo book at submit under `DEMO_BOOK_PRICING`, rest at the
  touch, mid-gap gate, 60 s cancel).
- Order only if shape P(side) − entry price > `fee_k007(entry)` (ADR-0016).
- One order per ticker per UTC day (uuid5 client order id + order-log check).
- Demo host only; global and shadow kill switches; listing and cash gates.

## 3. Stake and caps (derived here; no real-money constant is read)
- Flat demo stake **$1.00**, `kelly_fraction` 0.
- **Per-event cap $139:** the largest routed ladder listed on one event in the 12-21 snapshot (26DEC21NEKC receiving yards, 139
  rungs). One order per ticker, so the cap cannot starve the stream (GG-1935).
- **Per-day cap $3616:** (87 REC + 139 RECYDS = 226 routed rungs per game) × 16 games (largest NFL slate).
- NHL was not measured; re-derive both caps (dated, before the first NHL order) before enabling an NHL stat.

## 4. Settlement and voids
Each order joins to the market's settlement. A player who sits (venue void, or 0 minutes / snaps on an unsettled market) leaves
E1 / E2 / E3 and is counted `voided`. Partial fills count at the filled size. The venue fee is deducted on every fill.

## 5. Metrics
E1 filled / submitted; E2 P&L per filled bet after fees; E3 win rate on fills vs would-have-won on non-fills. By (sport, stat,
shape) descriptively; one pooled test. Every skip reason is a counted number. No per-stat verdict below n*.

## 6. Judged n (games are the unit)
`quant/variance.games_needed(sd 0.5, rows_per_game 10, icc 0.10, effect)`: effect 0.04 → **184 games**; 0.02 → 734.
**n\* = 184 games** with at least one filled order (alpha 0.05 one-sided, power 0.80, minimum detectable effect 0.04 per $1).
icc 0.10 is an assumption; many rungs sit on one player, so the realised icc is reported with the look and the MDE restated.

## 7. Looks and modal outcome
- Descriptive look 2027-02-15 (E1, skips, E3; E2 with its interval, no verdict).
- Verdict look: first date with ≥ 184 games carrying a filled order. NFL has about one season of games a year (285), so this is
  reached in the 2027 season unless NHL is enabled.
- **Modal outcome:** fill rate well under half; E2 interval spans zero; fills win less often than non-fills. Negative or spanning
  zero: hypothesis closed (H-PROPS-SHAPE-1, parked for R&D); the stats stay logged and routed to ride / no bet.

## 8. State at freeze
No order can be placed: the switch is empty, and on NFL every rung is skipped until GG-2162 (player keys) and GG-2163 (tip time)
are fixed. Fixing them does not change this rule.
