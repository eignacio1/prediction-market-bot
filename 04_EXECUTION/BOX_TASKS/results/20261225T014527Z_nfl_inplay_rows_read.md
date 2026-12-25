# Box task `nfl_inplay_rows_read` — 20261225T014527Z_nfl_inplay_rows_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T014527Z_nfl_inplay_rows_read.toml`
- note: SW-12: tonight's NFL game, are Kalshi rows landing
- ran: 2026-12-25T01:46:18Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_rows_read.py`

```
[mem-wait] waited 0s; MemAvailable=500MB floor=250MB max_wait=40s
== CRONTAB: PM_NFL_INPLAY* on the installed in-play line(s) ==
  lines running the in-play runner: 1   (more than 1 = duplicate cron entries)
  PM_NFL_INPLAY = 1
  PM_NFL_INPLAY_SOURCE = kalshi
  PM_NFL_INPLAY_TIMER: not set
  PM_NFL_INPLAY_ARITH_SOURCE: not set

== game days on disk: 30; showing the last 3 ==

-- game day 2026-12-22 (UTC date of ts - 12 h) --
  cell                                   rows  apisports  other  games  by quarter
  nfl_moneyline / T4NFL-ARITH               0          0      0      0
  nfl_spread / T4NFL-ARITH                  0          0      0      0
  nfl_game_total / T4NFL-ARITH              0          0      0      0
  nfl_team_total / T4NFL-ARITH              0          0      0      0
  nfl_moneyline / T4NFL-FLOW                0          0      0      0
  nfl_spread / T4NFL-FLOW                   0          0      0      0
  nfl_game_total / T4NFL-FLOW               0          0      0      0
  nfl_team_total / T4NFL-FLOW               0          0      0      0
  nfl_moneyline / T5                        0          0      0      0
  nfl_spread / T5                           0          0      0      0
  nfl_game_total / T5                       0          0      0      0
  nfl_team_total / T5                       0          0      0      0
  capture: none
  passes: 419 (arith switch on in 0), rows written 0, recency {'BLIND': 419}
  skips: -

-- game day 2026-12-23 (UTC date of ts - 12 h) --
  cell                                   rows  apisports  other  games  by quarter
  nfl_moneyline / T4NFL-ARITH               0          0      0      0
  nfl_spread / T4NFL-ARITH                  0          0      0      0
  nfl_game_total / T4NFL-ARITH              0          0      0      0
  nfl_team_total / T4NFL-ARITH              0          0      0      0
  nfl_moneyline / T4NFL-FLOW                0          0      0      0
  nfl_spread / T4NFL-FLOW                   0          0      0      0
  nfl_game_total / T4NFL-FLOW               0          0      0      0
  nfl_team_total / T4NFL-FLOW               0          0      0      0
  nfl_moneyline / T5                        0          0      0      0
  nfl_spread / T5                           0          0      0      0
  nfl_game_total / T5                       0          0      0      0
  nfl_team_total / T5                       0          0      0      0
  capture: none
  passes: 419 (arith switch on in 0), rows written 0, recency {'BLIND': 419}
  skips: -

-- game day 2026-12-24 (UTC date of ts - 12 h) --
  cell                                   rows  apisports  other  games  by quarter
  nfl_moneyline / T4NFL-ARITH               0          0      0      0
  nfl_spread / T4NFL-ARITH                  0          0      0      0
  nfl_game_total / T4NFL-ARITH              0          0      0      0
  nfl_team_total / T4NFL-ARITH              0          0      0      0
  nfl_moneyline / T4NFL-FLOW                0          0      0      0
  nfl_spread / T4NFL-FLOW                   0          0      0      0
  nfl_game_total / T4NFL-FLOW               0          0      0      0
  nfl_team_total / T4NFL-FLOW               0          0      0      0
  nfl_moneyline / T5                        0          0      0      0
  nfl_spread / T5                           0          0      0      0
  nfl_game_total / T5                       0          0      0      0
  nfl_team_total / T5                       0          0      0      0
  capture: none
  passes: 264 (arith switch on in 0), rows written 0, recency {'BLIND': 15, 'IDLE': 249}
  skips: {'blind_unknown_provider': 15}

== budget.json: not found (no API-Sports call has been made on this box yet) ==

== SUMMARY for the last game day on disk: 2026-12-24 (counts of cells, not a score) ==
  T4NFL-ARITH  0/4 cells with an apisports row, 0/4 with any row  (counted by B1H when fresh)
  T4NFL-FLOW   0/4 cells with an apisports row, 0/4 with any row  (identity copy, never counted by B1H (EXP-003); expect 0)
  T5           0/4 cells with an apisports row, 0/4 with any row  (EXP-NFLINPLAY-002 last quarter)
NO SCORE: no price, margin or outcome is printed or computed here.

```
