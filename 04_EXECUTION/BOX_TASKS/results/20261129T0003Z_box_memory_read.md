# Box task `box_memory_read` — 20261129T0003Z_box_memory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0003Z_box_memory_read.toml`
- note: W132.1 step 2: peaks, OOM timestamps, state-file sizes before slate
- ran: 2026-11-29T00:03:41Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/box_memory_read.py --since '24 hours ago'`

```
== meminfo / load ==
  MemTotal:         984676 kB
  MemAvailable:     106940 kB
  SwapTotal:       2097148 kB
  SwapFree:        1194772 kB
  loadavg: 6.12 4.68 3.73 6/182 1956089

== bot python processes now (8) ==
  pid 1954693 scripts/run_nhl_shadow_staked.py --band T3                 rss  322.5 MB  peak  676.0 MB  swap  230.4 MB
  pid 1955908 -m prediction_market_bot.nba_engine.live_v2                rss  240.2 MB  peak  305.1 MB  swap    0.0 MB
  pid 1955666 scripts/run_ride_board.py                                  rss   77.1 MB  peak   97.8 MB  swap    0.6 MB
  pid 1954839 scripts/state_of_the_bot.py                                rss   16.5 MB  peak  196.7 MB  swap  212.2 MB
  pid 1954498 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss   15.8 MB  peak  148.6 MB  swap   73.9 MB
  pid 1956089 scripts/box_memory_read.py                                 rss   13.4 MB  peak   13.4 MB  swap    0.0 MB
  pid 1950325 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss    7.1 MB  peak  184.2 MB  swap  112.0 MB
  pid 1954490 scripts/web_dashboard.py                                   rss    3.7 MB  peak  332.3 MB  swap   82.3 MB

== OOM kills since '24 hours ago': 35 ==
  by UTC-offset hour of the journal stamp: 00:4 01:1 02:1 03:1 04:1 15:1 16:2 17:2 18:4 19:3 20:4 21:6 22:3 23:2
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
  python               kills 35  largest anon-rss at kill 318.1 MB

== state files jobs load (MB) ==
     187.3 MB  logs/arm_orders/orders.jsonl
     114.0 MB  logs/demo_fill_policy.jsonl
      77.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T2.jsonl
      58.9 MB  exp_output/PREGAME_SHADOW/NBA_NBA_PLAYER_POINTS_T3.jsonl
      52.1 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T1.jsonl
      50.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T2.jsonl
      50.0 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T1.jsonl
      49.5 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T1.jsonl
      46.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T2.jsonl
      45.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_TEAM_TOTAL_T3.jsonl
      45.6 MB  exp_output/PREGAME_SHADOW/NBA_NBA_SPREAD_T3.jsonl
      40.7 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T2.jsonl
      39.2 MB  exp_output/PREGAME_SHADOW/NBA_NBA_GAME_TOTAL_T3.jsonl
      29.7 MB  exp_output/PREGAME_SHADOW/NFL_NFL_TEAM_TOTAL_T1.jsonl

== lock skips (logs/t3_skips.jsonl): 600  {"nba_pregame_shadow_t3": 327, "nba_player_points_t3": 21, "nhl_staked_t3": 116, "mlb_pregame_shadow_t3": 1, "pregame_shadow_t3": 24, "nhl_staked_t2": 57, "nba_pregame_shadow_t2": 48, "nba_player_points_t2": 2, "pregame_shadow_t2": 1, "nfl_inplay_shadow": 3} ==

```
