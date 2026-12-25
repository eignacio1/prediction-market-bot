# Box task `nfl_inplay_readback` — 20261225T014639Z_nfl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T014639Z_nfl_inplay_readback.toml`
- note: SW-12: tonight's NFL passes
- ran: 2026-12-25T01:47:10Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=556MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W130.1 NFL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nfl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nfl_inplay_shadow.l
# END W130.1 NFL INPLAY SHADOW LINE
  _kalshi_state.json  282 bytes  mtime 2026-12-25T01:46Z
  _last_state.json  1996 bytes  mtime 2026-12-04T05:52Z
  nfl_game_total_T4NFL-ARITH.jsonl  16006263 bytes  mtime 2026-12-01T04:14Z
  nfl_game_total_T4NFL-FLOW.jsonl  16116632 bytes  mtime 2026-12-01T04:14Z
  nfl_moneyline_T4NFL-ARITH.jsonl  1921967 bytes  mtime 2026-12-01T03:52Z
  nfl_moneyline_T4NFL-FLOW.jsonl  1935239 bytes  mtime 2026-12-01T03:52Z
  nfl_spread_T4NFL-ARITH.jsonl  23100176 bytes  mtime 2026-12-01T04:14Z
  nfl_spread_T4NFL-FLOW.jsonl  23259398 bytes  mtime 2026-12-01T04:14Z
  nfl_team_total_T4NFL-ARITH.jsonl  21514285 bytes  mtime 2026-12-01T04:16Z
  nfl_team_total_T4NFL-FLOW.jsonl  21493692 bytes  mtime 2026-12-01T04:16Z
  pass_log.jsonl  5130544 bytes  mtime 2026-12-25T01:46Z

LOG TAIL (logs/nfl_inplay.log), error lines in last 500: 0
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0136-0f1d", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:36:11.036931+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0138-6090", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:38:11.561781+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0140-ab99", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:40:07.217783+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0142-ad34", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:42:12.084009+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0144-b703", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:44:05.937962+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0146-18d5", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:46:12.392855+00:00"}

```
