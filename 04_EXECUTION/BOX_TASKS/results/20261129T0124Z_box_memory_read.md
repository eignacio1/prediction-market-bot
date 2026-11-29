# Box task `box_memory_read` — 20261129T0124Z_box_memory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0124Z_box_memory_read.toml`
- note: W133.1 step2: NBA peak memory before fixes
- ran: 2026-11-29T01:24:24Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/box_memory_read.py --since '24 hours ago'`

```
== meminfo / load ==
  MemTotal:         984676 kB
  MemAvailable:     137192 kB
  SwapTotal:       2097148 kB
  SwapFree:        1047688 kB
  loadavg: 6.04 4.61 4.08 10/187 1962623

== bot python processes now (12) ==
  pid 1962548 scripts/run_nba_player_points_shadow.py --bands T3         rss  164.9 MB  peak  164.9 MB  swap    2.9 MB
  pid 1962553 -m prediction_market_bot.nba_engine.live_v3                rss  137.2 MB  peak  137.2 MB  swap    0.0 MB
  pid 1962538 scripts/demo_cancel_sweeper.py                             rss   93.1 MB  peak   93.1 MB  swap    3.1 MB
  pid 1956678 scripts/run_nba_pregame_shadow.py --bands T3               rss   92.0 MB  peak  664.4 MB  swap  231.6 MB
  pid 1962533 scripts/demo_fill_markout_collector.py                     rss   87.3 MB  peak   87.3 MB  swap    3.5 MB
  pid 1962075 scripts/run_nhl_shadow_staked.py --band T3                 rss   80.6 MB  peak  518.2 MB  swap  322.7 MB
  pid 1962540 scripts/run_nfl_inplay_shadow.py                           rss   56.0 MB  peak   56.0 MB  swap    1.4 MB
  pid 1950325 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   20.4 MB  peak  184.2 MB  swap  100.9 MB
  pid 1962623 scripts/box_memory_read.py                                 rss   13.2 MB  peak   13.2 MB  swap    0.0 MB
  pid 1962444 scripts/run_ride_board.py                                  rss   10.0 MB  peak  110.4 MB  swap   63.2 MB
  pid 1954498 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss    4.5 MB  peak  148.6 MB  swap   82.6 MB
  pid 1960593 scripts/web_dashboard.py                                   rss    3.5 MB  peak  321.7 MB  swap  111.8 MB

== OOM kills since '24 hours ago': 31 ==
  by UTC-offset hour of the journal stamp: 01:1 02:1 03:1 04:1 15:1 16:2 17:2 18:4 19:3 20:4 21:6 22:3 23:2
  2026-11-28T20:44:18 pid 1943630 python     anon-rss 170.1 MB
  2026-11-28T21:14:34 pid 1945428 python     anon-rss 122.9 MB
  2026-11-28T21:24:07 pid 1945693 python     anon-rss 131.1 MB
  2026-11-28T21:38:35 pid 1946519 python     anon-rss 192.6 MB
  2026-11-28T21:42:20 pid 1945924 python     anon-rss 152.2 MB
  2026-11-28T21:42:43 pid 1946670 python     anon-rss 77.3 MB
  2026-11-28T21:45:18 pid 1946906 python     anon-rss 43.0 MB
  2026-11-28T22:15:17 pid 1946912 python     anon-rss 72.2 MB
  2026-11-28T22:41:52 pid 1949089 python     anon-rss 141.8 MB
  2026-11-28T22:44:09 pid 1949547 python     anon-rss 58.6 MB
  2026-11-28T23:28:42 pid 1949247 python     anon-rss 206.8 MB
  2026-11-28T23:42:45 pid 1951074 python     anon-rss 239.1 MB
  python               kills 31  largest anon-rss at kill 318.1 MB

== state files jobs load (MB) ==
     190.1 MB  logs/arm_orders/orders.jsonl
     114.1 MB  logs/demo_fill_policy.jsonl
      77.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T2.jsonl
      60.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T3.jsonl
      52.8 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T1.jsonl
      50.7 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T1.jsonl
      50.3 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T1.jsonl
      50.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T2.jsonl
      46.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T2.jsonl
      45.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T3.jsonl
      45.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T3.jsonl
      40.7 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T2.jsonl
      39.5 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T3.jsonl
      30.6 MB  exp_output/PREGAME_SHADOW/NFL_NFL_TEAM_TOTAL_T1.jsonl

== data inputs the forecasters load (W132.1: sum of file sizes, MB) ==
       6.8 MB in     4 files  data/raw/nba  (largest players_2026.json 5.1 MB)
     104.2 MB in  6974 files  data/raw/nhl/boxscore  (largest 2024020592.json 0.0 MB)
       2.0 MB in     6 files  data/raw/nhl/schedule  (largest 2026.json 0.3 MB)
       0.0 MB in     0 files  data/raw/nfl
       0.0 MB in     0 files  data/raw/mlb
       0.1 MB in    39 files  models  (largest prod_model.joblib 0.0 MB)

== lock skips (logs/t3_skips.jsonl): 612  {"nba_pregame_shadow_t3": 334, "nba_player_points_t3": 21, "nhl_staked_t3": 117, "mlb_pregame_shadow_t3": 1, "pregame_shadow_t3": 24, "nhl_staked_t2": 57, "nba_pregame_shadow_t2": 48, "nba_player_points_t2": 2, "pregame_shadow_t2": 1, "nfl_inplay_shadow": 7} ==

```
