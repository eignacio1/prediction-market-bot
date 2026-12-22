# Box task `box_memory_read` — 20261222T053352Z_box_memory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T053352Z_box_memory_read.toml`
- note: W169.6 GG-2014: OOM kills and free memory, last 24 h
- ran: 2026-12-22T05:34:20Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/box_memory_read.py --since '24 hours ago'`

```
== meminfo / load ==
  MemTotal:         984676 kB
  MemAvailable:     529388 kB
  SwapTotal:       2097148 kB
  SwapFree:        1946736 kB
  loadavg: 0.81 1.04 1.00 1/142 3662103

== bot python processes now (5) ==
  pid 3661206 scripts/web_dashboard.py                                   rss   75.4 MB  peak  156.4 MB  swap   21.4 MB
  pid 3662029 scripts/run_nfl_inplay_shadow.py                           rss   49.0 MB  peak   49.0 MB  swap    0.0 MB
  pid 3662024 scripts/demo_cancel_sweeper.py                             rss   38.0 MB  peak   43.5 MB  swap    0.0 MB
  pid 3314311 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   20.2 MB  peak  149.2 MB  swap   68.8 MB
  pid 3662103 scripts/box_memory_read.py                                 rss   13.4 MB  peak   13.4 MB  swap    0.0 MB

== OOM kills since '24 hours ago': 0 ==

== state files jobs load (MB) ==
     520.0 MB  logs/arm_orders/orders.jsonl
     195.4 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T2.jsonl
     148.8 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T3.jsonl
     121.4 MB  logs/demo_fill_policy.jsonl
     109.3 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T1.jsonl
     106.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T1.jsonl
     105.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T2.jsonl
     105.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T2.jsonl
     104.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T1.jsonl
      98.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T2.jsonl
      96.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T3.jsonl
      93.1 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T3.jsonl
      88.5 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T3.jsonl
      59.1 MB  exp_output/PREGAME_SHADOW/NFL_NFL_TEAM_TOTAL_T1.jsonl

== data inputs the forecasters load (W132.1: sum of file sizes, MB) ==
       8.1 MB in     4 files  data/raw/nba  (largest players_2026.json 5.7 MB)
     106.8 MB in  7144 files  data/raw/nhl/boxscore  (largest 2024020592.json 0.0 MB)
       2.0 MB in     6 files  data/raw/nhl/schedule  (largest 2026.json 0.3 MB)
       0.0 MB in     0 files  data/raw/nfl
       0.0 MB in     0 files  data/raw/mlb
       0.1 MB in    44 files  models  (largest nfl_player_layer_v1.json 0.0 MB)

== lock skips (logs/t3_skips.jsonl): 2914  {"nba_pregame_shadow_t3": 587, "nba_player_points_t3": 21, "nhl_staked_t3": 172, "mlb_pregame_shadow_t3": 1, "pregame_shadow_t3": 33, "nhl_staked_t2": 92, "nba_pregame_shadow_t2": 96, "nba_player_points_t2": 2, "pregame_shadow_t2": 1, "nfl_inplay_shadow": 74, "nhl_inplay_shadow": 1600, "nhl_shadow_staked": 231, "nba_engine_props_shadow": 4} ==

```
