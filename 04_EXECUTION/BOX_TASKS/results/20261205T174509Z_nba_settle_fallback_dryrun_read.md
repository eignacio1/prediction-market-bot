# Box task `nba_settle_fallback_dryrun_read` — 20261205T174509Z_nba_settle_fallback_dryrun_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T174509Z_nba_settle_fallback_dryrun_read.toml`
- note: W146.5 fallback dry run after fix
- ran: 2026-12-05T17:46:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 3
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_nba_pregame_shadow_settle.py --dry-run`

```
[mem-wait] waited 0s; MemAvailable=324MB floor=250MB max_wait=40s
settled_new: {'NBA_NBA_GAME_TOTAL_T1': 0, 'NBA_NBA_GAME_TOTAL_T2': 0, 'NBA_NBA_GAME_TOTAL_T3': 0, 'NBA_NBA_MONEYLINE_T1': 0, 'NBA_NBA_MONEYLINE_T2': 0, 'NBA_NBA_MONEYLINE_T3': 0, 'NBA_NBA_PLAYER_POINTS_T1': 0, 'NBA_NBA_PLAYER_POINTS_T2': 0, 'NBA_NBA_PLAYER_POINTS_T3': 0, 'NBA_NBA_SPREAD_T1': 0, 'NBA_NBA_SPREAD_T2': 0, 'NBA_NBA_SPREAD_T3': 0, 'NBA_NBA_TEAM_TOTAL_T1': 0, 'NBA_NBA_TEAM_TOTAL_T2': 0, 'NBA_NBA_TEAM_TOTAL_T3': 0}
kalshi_fallback: {"mode": "dry_run", "kalshi_settled": 0, "kalshi_unresolved": 0, "kalshi_void_or_other": 0, "kalshi_capped": 0, "live_calls": 0, "cache_hits": 0}

[stderr]
ALARM LOOKUP_FAILED: {"cell": "NBA_NBA_PLAYER_POINTS_T1", "reason": "unparseable_ticker", "n": 10718, "examples": ["KXNBAPTS-26OCT20BOSDET-DETJDUREN0-25", "KXNBAPTS-26OCT20BOSDET-DETJDUREN0-20", "KXNBAPTS-26OCT20BOSDET-DETJDUREN0-15"]}
ALARM LOOKUP_FAILED: {"cell": "NBA_NBA_PLAYER_POINTS_T2", "reason": "unparseable_ticker", "n": 13599, "examples": ["KXNBAPTS-26OCT20BOSDET-DETJDUREN0-25", "KXNBAPTS-26OCT20BOSDET-DETJDUREN0-20", "KXNBAPTS-26OCT20BOSDET-DETJDUREN0-15"]}
ALARM LOOKUP_FAILED: {"cell": "NBA_NBA_PLAYER_POINTS_T3", "reason": "unparseable_ticker", "n": 13339, "examples": ["KXNBAPTS-26OCT20BOSDET-BOSSHAUSER30-15", "KXNBAPTS-26OCT20BOSDET-BOSSHAUSER30-10", "KXNBAPTS-26OCT20BOSDET-BOSMROBINSON4-15"]}

```
