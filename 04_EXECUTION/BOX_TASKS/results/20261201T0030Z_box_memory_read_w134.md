# Box task `box_memory_read_w134` — 20261201T0030Z_box_memory_read_w134

- request: `04_EXECUTION/BOX_TASKS/requests/20261201T0030Z_box_memory_read_w134.toml`
- note: W134.6 OOM kills + procs since #633 deploy, covers 11-29 slate
- ran: 2026-12-01T00:31:06Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/box_memory_read.py --since '2026-11-29 06:53'`

```
== meminfo / load ==
  MemTotal:         984676 kB
  MemAvailable:     591976 kB
  SwapTotal:       2097148 kB
  SwapFree:        1710432 kB
  loadavg: 1.87 2.67 2.94 4/152 2090589

== bot python processes now (7) ==
  pid 2089306 scripts/run_nba_pregame_shadow.py --bands T3               rss   67.9 MB  peak  227.0 MB  swap   57.9 MB
  pid 2090508 scripts/demo_cancel_sweeper.py                             rss   41.0 MB  peak   41.0 MB  swap    0.0 MB
  pid 2090523 scripts/archive_market_prices.py                           rss   40.9 MB  peak   41.5 MB  swap    0.0 MB
  pid 1976974 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   19.8 MB  peak  149.3 MB  swap   69.2 MB
  pid 2085594 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   19.1 MB  peak  192.4 MB  swap   99.9 MB
  pid 2090589 scripts/box_memory_read.py                                 rss   13.2 MB  peak   13.2 MB  swap    0.0 MB
  pid 1995931 scripts/web_dashboard.py                                   rss    3.1 MB  peak  138.0 MB  swap   81.9 MB

== OOM kills since '2026-11-29 06:53': 0 ==

== state files jobs load (MB) ==
     228.9 MB  logs/arm_orders/orders.jsonl
     115.0 MB  logs/demo_fill_policy.jsonl
      90.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T2.jsonl
      69.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T3.jsonl
      56.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T1.jsonl
      56.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T2.jsonl
      54.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T1.jsonl
      54.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T1.jsonl
      52.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T2.jsonl
      52.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T3.jsonl
      52.1 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T3.jsonl
      46.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T2.jsonl
      45.8 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T3.jsonl
      31.5 MB  exp_output/PREGAME_SHADOW/NFL_NFL_TEAM_TOTAL_T1.jsonl

== data inputs the forecasters load (W132.1: sum of file sizes, MB) ==
       6.8 MB in     4 files  data/raw/nba  (largest players_2026.json 5.1 MB)
     104.5 MB in  6989 files  data/raw/nhl/boxscore  (largest 2024020592.json 0.0 MB)
       2.0 MB in     6 files  data/raw/nhl/schedule  (largest 2026.json 0.3 MB)
       0.0 MB in     0 files  data/raw/nfl
       0.0 MB in     0 files  data/raw/mlb
       0.1 MB in    39 files  models  (largest prod_model.joblib 0.0 MB)

== lock skips (logs/t3_skips.jsonl): 667  {"nba_pregame_shadow_t3": 352, "nba_player_points_t3": 21, "nhl_staked_t3": 118, "mlb_pregame_shadow_t3": 1, "pregame_shadow_t3": 24, "nhl_staked_t2": 57, "nba_pregame_shadow_t2": 53, "nba_player_points_t2": 2, "pregame_shadow_t2": 1, "nfl_inplay_shadow": 38} ==

```
