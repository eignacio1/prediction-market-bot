# Box task `box_memory_read` — 20261128T232900Z_box_memory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261128T232900Z_box_memory_read.toml`
- note: W131.2 step 1: fresh read before diagnosis
- ran: 2026-11-28T23:28:48Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/box_memory_read.py --since '24 hours ago'`

```
== meminfo / load ==
  MemTotal:         984676 kB
  MemAvailable:     131040 kB
  SwapTotal:       2097148 kB
  SwapFree:         787644 kB
  loadavg: 5.20 4.47 3.92 6/175 1951967

== bot python processes now (17) ==
  pid 1951074 scripts/run_nhl_shadow_staked.py --band T3                 rss  191.2 MB  peak  410.0 MB  swap  812.4 MB
  pid 1951563 scripts/demo_cancel_sweeper.py                             rss  167.7 MB  peak  262.0 MB  swap   16.5 MB
  pid 1951585 scripts/run_pregame_shadow.py --bands T3                   rss  147.1 MB  peak  291.1 MB  swap   88.2 MB   <-- 3 copies running
  pid 1951583 scripts/run_ride_board.py                                  rss   29.7 MB  peak   70.4 MB  swap   20.9 MB   <-- 3 copies running
  pid 1951576 scripts/run_nfl_inplay_shadow.py                           rss   29.5 MB  peak   69.6 MB  swap   19.6 MB   <-- 3 copies running
  pid 1951967 scripts/box_memory_read.py                                 rss   13.1 MB  peak   13.1 MB  swap    0.0 MB   <-- 2 copies running
  pid 1950325 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss    9.9 MB  peak  184.2 MB  swap  104.1 MB
  pid 1858111 scripts/web_dashboard.py                                   rss    3.7 MB  peak  304.9 MB  swap   91.6 MB
  pid 1858144 /opt/prediction-market-bot/venv/bin/python src/prediction_ rss    3.1 MB  peak  149.6 MB  swap   82.5 MB
  pid 1951966 scripts/box_memory_read.py                                 rss    1.9 MB  peak    1.9 MB  swap    0.0 MB   <-- 2 copies running
  pid 1951556 scripts/run_ride_board.py                                  rss    1.8 MB  peak    3.2 MB  swap    0.2 MB   <-- 3 copies running
  pid 1951558 scripts/run_pregame_shadow.py --bands T3                   rss    1.8 MB  peak    3.1 MB  swap    0.2 MB   <-- 3 copies running
  pid 1951559 scripts/run_nfl_inplay_shadow.py                           rss    1.8 MB  peak    3.0 MB  swap    0.1 MB   <-- 3 copies running
  pid 1950323 timeout 21600 /opt/prediction-market-bot/venv/bin/python s rss    1.6 MB  peak    1.9 MB  swap    0.0 MB
  pid 1951568 scripts/run_ride_board.py                                  rss    1.6 MB  peak    1.8 MB  swap    0.0 MB   <-- 3 copies running
  pid 1951564 scripts/run_pregame_shadow.py --bands T3                   rss    1.0 MB  peak    2.0 MB  swap    0.2 MB   <-- 3 copies running
  pid 1951566 scripts/run_nfl_inplay_shadow.py                           rss    1.0 MB  peak    1.9 MB  swap    0.2 MB   <-- 3 copies running

== OOM kills since '24 hours ago': 39 ==
  python               kills 39  largest anon-rss at kill 318.1 MB

== lock skips (logs/t3_skips.jsonl): 599  {"nba_pregame_shadow_t3": 327, "nba_player_points_t3": 21, "nhl_staked_t3": 115, "mlb_pregame_shadow_t3": 1, "pregame_shadow_t3": 24, "nhl_staked_t2": 57, "nba_pregame_shadow_t2": 48, "nba_player_points_t2": 2, "pregame_shadow_t2": 1, "nfl_inplay_shadow": 3} ==

```
