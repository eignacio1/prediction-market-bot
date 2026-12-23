# W172.5 — which NBA inputs can move a route (2026-12-22)

**Measure:** DEPTH D5 / D6 (PLUMBING for the wire). **Method:** M5 replay, one input at a time, on the same rows against a fixed baseline policy.
**Data:** `market_calibration/rows.parquet`, NBA game winner / spread / total / team total, 71,929 rows, 314 games, 2026-10 to 12-22; `y` never loaded.
Map v1 (serving). Bands: 24h→T1, 6h→T2, 30m→T3 (2h rows excluded). Scripts: `ablate_w172_5.py` → `ablation_shipped.json`, `ablation_all_on.json`.
No score was read and no hypothesis was tested, so no DESK or HYPOTHESIS_DOCTRINE row. A "bet" here is a demo arm order; no real money.

## 1. Baseline (model_p = mid)

Arms, shipped: NO_BET 53,083 · RIDE 4,859 · FADE 4,341 · MOMENTUM 9,646. Every switch on: 52,763 / 4,787 / 4,636 / 9,743.

| family | band | NO_BET | RIDE | FADE | MOMENTUM |
|---|---|---|---|---|---|
| winner | T1 / T2 / T3 | 628 / 624 / 628 | 0 | 0 | 0 |
| spread | T1 | 3144 | 681 | 0 | 0 |
| spread | T2 | 5044 | 679 | 887 | 1368 |
| spread | T3 | 4017 | 1427 | 1237 | 1412 |
| total | T1 | 4081 | 0 | 0 | 0 |
| total | T2 | 6955 | 495 | 640 | 958 |
| total | T3 | 5653 | 369 | 552 | 2532 |
| team total | T1 | 4132 | 0 | 0 | 0 |
| team total | T2 | 9003 | 865 | 1025 | 962 |
| team total | T3 | 9174 | 343 | 0 | 2414 |

Top NO_BET reasons: team total `leaf_no_arm_positive_in_fit` 13,968, `leaf_thin` 7,872; spread no-arm-positive 5,181, thin 4,277; total thin 5,123,
no-arm-positive 2,194, `model_fade_no_net_edge_now` 2,137; winner thin 1,878 (the winner family never arms).

Armed routes decided by a filter split rather than the market-state map: **spread 3,940 of 7,691 (51%)**, **total 626 of 5,546 (11%)**, team total 0.

## 2-3. Can this input change a bet today?

Counts are rows whose route changed when the input went to its most extreme real value (of 71,929; the largest setting is shown).

| input | answer today | shipped | all on | why / what stops it |
|---|---|---|---|---|
| price move since the previous band (`prev_mid`) | **yes** | 26,998 | 26,067 | picks the move bin of the leaf |
| filter splits (matchup / style, 68 supplied) | **yes, spread and total only** | 8,793 (all removed) | 9,467 | winner leaves thin or not in map; no team-total split |
| largest single filter, `leading_big_q4_defence_ppp@side` | yes (spread) | 8,344 | 8,344 | |
| engine probability ±5c | **yes, only through MODEL_FADE** | 9,686 | 10,730 | total 7,726 · spread 1,491 · team total 469 · winner 0 |
| live spread / book | yes, only MODEL_FADE net-after-cost | 7,669 | 7,811 | |
| prop splits | **yes, `NBA_PLAYER_*` only** (candidate `nba_props` → `props_arm_orders.py`, 14 kept leaves) | not measured | not measured | rows.parquet game families only |
| depth `net_rating@side` | only with a switch | 0 | 1,310 | `PM_LEAF_MAP_VERSION=v1+nba_depth` (logged candidate; orders follow v1) |
| depth `shotzone_matchup@side` / `@total` | only with a switch | 0 | 1,340 / 150 | same |
| depth `pace_prod@total` | only with a switch | 0 | 101 | same |
| depth `home_road_gap@side` | cannot | 0 | 0 | its splits sit in leaves that are thin (winner) |
| depth `rest@side`, `density@total`, `rotation_out` | cannot | 0 | 0 | no kept split in `nba_depth_v2.json`; `rotation_out` is `unknown` on 100% of rows |
| `lineup_status`, `ref_crew@total` | cannot | — | — | `DEPTH_SPLIT_LOGGED`: written to the row, never split on |
| PAM leaves (6 extra with `PM_PAM_SPLITS`) | cannot | — | 0 | no split names them |
| `engine_delta` ±0.30 | cannot | 0 | 0 | `Evidence.delta_splits` empty by default (`router.py`, delta split block) |
| `move_1h`, time tier, `t3`, `half_spread` field | cannot | 0 | 0 | legacy path only; `_route_core` takes the leaf-map path |
| `nba_engine/availability.py` | cannot change `route()` | — | — | feeds engine draws only (`board_draws/box_sources.py`); its lineup source is gone (GG-2070) |
| `archive_intake/nba_refs.py` | cannot | — | — | not wired into `filter_supply`'s depth inputs; the ref leaf is logged-only anyway |
| `game_routes.py` | cannot | — | — | read only by `board_draws/challenger.gap_route`, not by `router.route` |

## 4. One path: `scripts/path_trace.py`

Family: game total (most armed leaves in the shipped map: 15 of 27). `path_trace.py --ticker|--row-file|--last N` prints price, market state,
factors, arm and why, that leaf's held-out net, size, order, fill, result (**SEALED** under a frozen seal; unknown start counts as sealed).
It writes nothing and computes no P&L.

**Wire built: `PM_SPLIT_NET`** (`decision_trees/split_net.py`, default OFF). Why this one: a split overrides the map arm on 51% of armed spread
routes and 11% of armed totals, and on those the row carried no held-out net for the arm actually chosen (only the net of the arm it replaced).
With the switch on, a filter-overridden row gains one key, `split_net` (split, arm, held-out net per contract, test games). Routes, sides and
sizes are unchanged; with it off the row is byte-identical (test). **Limits:** the net is a point estimate with no interval, sometimes on about
10 games; it is what the split was kept on, not a new test. Depth-split overrides are not covered (filter splits only).

**MISSING layers:** on a row with no stored order / fill, `order` and `fill` print MISSING with the log or API that should hold them; `net` prints
MISSING when the leaf map has no test net for the arm, or on a split override with the switch off. A real box row has not been traced yet.

## What was not verified

- `path_trace_read` not run on the box; only a fabricated row and tests exercised the script.
- Prop-row route counts not measured. The "yes" for props rests on reading `props_arm_orders.py` and `shadow_route.py`, not on a box readback.
- Failure modes of this replay: baseline engine probability is the mid (live engine values will differ, so engine counts are reach, not frequency);
  band timing is synthetic; `prev_mid` is the previous horizon's mid; one input at a time cannot see interactions (the known limit of
  one-at-a-time sensitivity, https://www.wikiwand.com/en/Sensitivity_analysis); a route change says nothing about whether it is better.
