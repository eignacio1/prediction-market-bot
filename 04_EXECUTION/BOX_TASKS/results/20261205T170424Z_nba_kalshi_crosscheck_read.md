# Box task `nba_kalshi_crosscheck_read` — 20261205T170424Z_nba_kalshi_crosscheck_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T170424Z_nba_kalshi_crosscheck_read.toml`
- note: W146.5 nba_kalshi_crosscheck_read
- ran: 2026-12-05T17:08:55Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/kalshi_settlement_crosscheck.py exp_output/PREGAME_SHADOW/settled --sports NBA --out /tmp/nba_kalshi_crosscheck.json`

```
[mem-wait] waited 5s; MemAvailable=253MB floor=250MB max_wait=40s
by_sport: {('NBA', 'AGREE'): 1500, ('NBA', 'NOT_CHECKED_CAP'): 31837}
AGREEMENT TABLE (sport game_date: agree/disagree/void/unresolved/other)
  NBA 2026-10-20: 87/0/0/0/219
  NBA 2026-10-21: 319/0/0/0/803
  NBA 2026-10-22: 58/0/0/0/146
  NBA 2026-10-23: 348/0/0/0/876
  NBA 2026-10-24: 232/0/0/0/583
  NBA 2026-10-25: 203/0/0/0/511
  NBA 2026-10-26: 253/0/0/0/665
  NBA 2026-10-27: 0/0/0/0/408
  NBA 2026-10-28: 0/0/0/0/1224
  NBA 2026-10-29: 0/0/0/0/308
  NBA 2026-10-30: 0/0/0/0/1032
  NBA 2026-10-31: 0/0/0/0/716
  NBA 2026-11-01: 0/0/0/0/407
  NBA 2026-11-02: 0/0/0/0/1520
  NBA 2026-11-04: 0/0/0/0/1423
  NBA 2026-11-05: 0/0/0/0/204
  NBA 2026-11-06: 0/0/0/0/917
  NBA 2026-11-07: 0/0/0/0/713
  NBA 2026-11-08: 0/0/0/0/711
  NBA 2026-11-09: 0/0/0/0/815
  NBA 2026-11-10: 0/0/0/0/612
  NBA 2026-11-11: 0/0/0/0/1021
  NBA 2026-11-12: 0/0/0/0/408
  NBA 2026-11-13: 0/0/0/0/918
  NBA 2026-11-14: 0/0/0/0/510
  NBA 2026-11-15: 0/0/0/0/917
  NBA 2026-11-16: 0/0/0/0/816
  NBA 2026-11-17: 0/0/0/0/510
  NBA 2026-11-18: 0/0/0/0/1224
  NBA 2026-11-19: 0/0/0/0/408
  NBA 2026-11-20: 0/0/0/0/915
  NBA 2026-11-21: 0/0/0/0/614
  NBA 2026-11-22: 0/0/0/0/712
  NBA 2026-11-23: 0/0/0/0/1019
  NBA 2026-11-24: 0/0/0/0/310
  NBA 2026-11-25: 0/0/0/0/916
  NBA 2026-11-27: 0/0/0/0/1121
  NBA 2026-11-28: 0/0/0/0/509
  NBA 2026-11-29: 0/0/0/0/1020
  NBA 2026-11-30: 0/0/0/0/712
  NBA 2026-12-01: 0/0/0/0/815
  NBA 2026-12-02: 0/0/0/0/1120
  NBA 2026-12-03: 0/0/0/0/306
  NBA 2026-12-04: 0/0/0/0/203
DISAGREEMENTS: 0 (target 0)
{"markets": 33337, "live_calls": 1500, "cache_hits": 0, "capped": 31837, "seconds": 263.0}

```
