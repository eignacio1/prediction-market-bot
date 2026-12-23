# Box task `path_trace_read` — 20261223T063752Z_path_trace_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T063752Z_path_trace_read.toml`
- note: SW-12 overnight read after the W172 deploy
- ran: 2026-12-23T06:39:04Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/path_trace.py --last 20 --fills`

```
[mem-wait] waited 0s; MemAvailable=507MB floor=250MB max_wait=40s
rows 20 | order log logs/arm_orders/orders.jsonl | fills: no orders to look up
--- KXNBATEAMTOTAL-26DEC21INDLAL-LAL103 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.915 (simulated), -0.035 vs mid
  2 market  bid 0.94 ask 0.96, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND98 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.896 (simulated), +0.011 vs mid
  2 market  bid 0.88 ask 0.89, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND96 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.924 (simulated), +0.009 vs mid
  2 market  bid 0.91 ask 0.92, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND94 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.946 (simulated), +0.001 vs mid
  2 market  bid 0.94 ask 0.95, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND92 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.962 (simulated), -0.003 vs mid
  2 market  bid 0.96 ask 0.97, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND128 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.092 (simulated), +0.022 vs mid
  2 market  bid 0.06 ask 0.08, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND126 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.124 (simulated), +0.034 vs mid
  2 market  bid 0.08 ask 0.10, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND124 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.163 (simulated), +0.038 vs mid
  2 market  bid 0.12 ask 0.13, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND122 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.209 (simulated), +0.044 vs mid
  2 market  bid 0.16 ask 0.17, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND120 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.262 (simulated), +0.057 vs mid
  2 market  bid 0.20 ask 0.21, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|3|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND118 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.321 (simulated), +0.056 vs mid
  2 market  bid 0.26 ask 0.27, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|3|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND116 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.385 (simulated), +0.070 vs mid
  2 market  bid 0.31 ask 0.32, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|3|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND114 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.452 (simulated), +0.067 vs mid
  2 market  bid 0.38 ask 0.39, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|2|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND112 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.521 (simulated), +0.066 vs mid
  2 market  bid 0.45 ask 0.46, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|2|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND110 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.589 (simulated), +0.054 vs mid
  2 market  bid 0.53 ask 0.54, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|2|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND108 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.655 (simulated), +0.045 vs mid
  2 market  bid 0.60 ask 0.62, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|2|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND106 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.716 (simulated), +0.041 vs mid
  2 market  bid 0.67 ask 0.68, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|3|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND104 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.771 (simulated), +0.026 vs mid
  2 market  bid 0.74 ask 0.75, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|3|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND102 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.820 (simulated), +0.025 vs mid
  2 market  bid 0.79 ask 0.80, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|3|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
--- KXNBATEAMTOTAL-26DEC21INDLAL-IND100 T3 2026-12-22T02:35:20.401052+00:00
  1 price   p_yes=0.862 (simulated), +0.017 vs mid
  2 market  bid 0.84 ask 0.85, T3, 0.411h to start, move from na:unavailable
  3 factors 68 computed; moved the arm: none; kept splits matched: 0; logged only: 4; untested: 60
  4 arm     NO_BET  because leaf_thin; leaf NBA|NBA_TEAM_TOTAL|T3|4|na
  5 net     MISSING -> src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test) [map arm NO_BET: no held-out test]
  6 size    stake $0.0 arm NO_BET NO_BET arm: no stake (demo, Kelly 0)
  7 order   no order: no_bet
    fill    none (no order)
    result  SEALED (LEAF-MAP-FWD: this decision is in that test's own population; not read)
MISSING by layer: {"net": 20}

```
