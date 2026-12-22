<!-- session-meta
task_id: W167.2
tier: STANDARD
timestamp: 2026-12-22T01:30:00Z
commit: see PR
one_line_summary: props shape order stream (props_shape_v1) built-off, H-PROPS-SHAPE-1 pre-registered; 0 would-orders as the code stands (two NFL defects, GG-2162/2163), 150 with a scratch-only patch.
gg_touched: GG-2162, GG-2163 (new, OPEN HIGH)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B4 / E1-E3 (props on new stats)
gap_delta: none yet (stream built, no order placed)
pattern_sweep: GG-2162/2163 are in the NFL draws producer / pricer, outside this block's files; registered, not fixed
surface_delta: +1 paused registry component, +4 box keys, 0 running
-->
# W167.2 handoff: props shape order stream

## Built (switches nothing on)
- `src/prediction_market_bot/decision_trees/props_shape_orders.py`, `scripts/run_props_shape_orders.py`,
  `scripts/props_shape_orders_install.py`, `deploy/cron.props_shape_orders`, registry entry `paused`.
- Demo only, $1 flat, caps $139 per event / $3616 per day (derivation in the PREREG). Family switch `PM_PROPS_SHAPE_FAMILIES` empty.
- PREREG: `12_EXPLORATORY/props_shape_orders/PREREG.md` (H-PROPS-SHAPE-1, line in HYPOTHESIS_DOCTRINE).

## Exclusion proof
`tests/test_w167_2_props_shape_orders.py`: orders go to `logs/props_shape_orders/orders.jsonl` with `source = props_shape_v1`.
With that log written, `load_placed` on the arm-order and EXP-NBAPROPS-002 logs is byte-identical; the path differs from the logs
`exec_fills_export` (H-EXEC-4) and the props arm read use. EXP-NBAPROPS-002 kept (stat, leaf) cells are skipped.
The exclusion rests on the separate path; the event name is the shared `arm_order`.

## Next slates (public Kalshi reads, quotes 00:58Z 12-22; NOT on the box)
NFL, 1 game (26DEC21NEKC), 372 prop rows.

| stat | shape / route | rows | would-orders as code stands | with scratch patch |
|---|---|---|---|---|
| REC | nb, routed | 87 | 0 | 59 |
| RECYDS | hurdle lognormal, routed | 139 | 0 | 91 |
| RSHYDS | hurdle lognormal, provisional | 50 | 0 | 0 |
| TD | poisson, unmeasured | 39 | 0 | 0 |
| PASSYDS | hurdle gamma, provisional | 17 | 0 | 0 |
| RRYDS | hurdle lognormal, unmeasured | 9 | 0 | 0 |
| PASSTDS | poisson, unmeasured | 7 | 0 | 0 |
| PASSATT, PASSCOMP, PASSINT, RSHATT | poisson, unmeasured | 6 each | 0 | 0 |

- As the code stands: every REC / RECYDS rung falls back (`player_not_in_draws`, GG-2162) and every row has no band (GG-2163).
- Scratch patch (players rekeyed gsis to Kalshi code, tip set 6 h ahead; not committed): 184 eligible, 150 would-orders.
- NBA next slate (3 games, 12-22): 6 rows, no player prop market open. NHL not measured.

## Keys TO RUN (window; box requests were not filed, outside hours)
1. `props_shape_orders_install` (approved 12-21 16:56 PT, demo, kelly 0; run after merge, memory green).
2. `props_shape_orders_readback`, then `props_shape_orders_read`.
3. The board challenger is not scheduled; until 166.1's step runs, this stream sees no rows. The :53 cron reads a 65-minute window.

## Not verified
- Demo listing, demo book and 0.05 mid-gap gates: no demo key on this machine. The 150 uses the production best bid; the real count is lower.
- Install script never run on the box. NHL slate not measured.
- NFL orders stay at zero until GG-2162 and GG-2163 are fixed.

## Strategic decisions
None (implementation only; the install approval was already logged).

## Close-out
- Paper bet count not re-checked. Nav files (TODO_NEXT, MEMORY_BANK, PLAN) not edited: shared, outside this block's files.
- Stray branches on origin (not merged, not touched): W160.3, W165.4, W166.2-4, W166.5, W167.1/.3/.5/.6, w153-5-pin-bump, w141-6, w120-2, w1475, w150-1, w152-3, rescue/mac-w120-2, data/nba-injury-reports.
- Resume: merge #837, then "run the W167.2 keys" from this handoff.
