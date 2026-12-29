# Box task `box_memory_read` — 20261229T020020Z_box_memory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T020020Z_box_memory_read.toml`
- note: Earl asked: state of the box
- ran: 2026-12-29T02:00:53Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/box_memory_read.py --since '24 hours ago'`

```
== meminfo / load ==
  MemTotal:         984676 kB
  MemAvailable:     627392 kB
  SwapTotal:       2097148 kB
  SwapFree:        1802316 kB
  loadavg: 0.58 0.75 0.88 1/142 19402

== bot python processes now (5) ==
  pid 19190   scripts/demo_cancel_sweeper.py                             rss   38.2 MB  peak   43.7 MB  swap    0.0 MB
  pid 4017025 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   21.4 MB  peak  146.4 MB  swap   68.8 MB
  pid 4080    /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   18.5 MB  peak  127.9 MB  swap   59.2 MB
  pid 19402   scripts/box_memory_read.py                                 rss   13.4 MB  peak   13.4 MB  swap    0.0 MB
  pid 13432   scripts/web_dashboard.py                                   rss   10.1 MB  peak  170.1 MB  swap   96.3 MB

== OOM kills since '24 hours ago': 0 ==

== state files jobs load (MB) ==
     638.1 MB  logs/arm_orders/orders.jsonl
     228.3 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T2.jsonl
     172.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T3.jsonl
     135.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T2.jsonl
     133.7 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T3.jsonl
     133.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T2.jsonl
     128.4 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T3.jsonl
     126.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T2.jsonl
     124.7 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T3.jsonl
     123.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T1.jsonl
     121.8 MB  logs/demo_fill_policy.jsonl
     120.4 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T1.jsonl
     116.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T1.jsonl
      95.2 MB  logs/props_arm_orders/orders.jsonl

== data inputs the forecasters load (W132.1: sum of file sizes, MB) ==
       8.7 MB in     4 files  data/raw/nba  (largest players_2026.json 6.0 MB)
     107.3 MB in  7178 files  data/raw/nhl/boxscore  (largest 2024020592.json 0.0 MB)
       2.0 MB in     6 files  data/raw/nhl/schedule  (largest 2026.json 0.3 MB)
       0.0 MB in     0 files  data/raw/nfl
       0.0 MB in     0 files  data/raw/mlb
       0.1 MB in    44 files  models  (largest nfl_player_layer_v1.json 0.0 MB)

== lock skips (logs/t3_skips.jsonl): 3098  {"nba_pregame_shadow_t3": 598, "nba_player_points_t3": 23, "nhl_staked_t3": 179, "mlb_pregame_shadow_t3": 1, "pregame_shadow_t3": 33, "nhl_staked_t2": 97, "nba_pregame_shadow_t2": 99, "nba_player_points_t2": 2, "pregame_shadow_t2": 1, "nfl_inplay_shadow": 76, "nhl_inplay_shadow": 1726, "nhl_shadow_staked": 254, "nba_engine_props_shadow": 4, "props_arm_orders": 5} ==

```
