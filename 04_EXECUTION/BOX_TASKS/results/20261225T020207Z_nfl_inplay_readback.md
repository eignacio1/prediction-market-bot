# Box task `nfl_inplay_readback` — 20261225T020207Z_nfl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T020207Z_nfl_inplay_readback.toml`
- note: SW-12: rows after the provider fix
- ran: 2026-12-25T02:02:36Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=565MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W130.1 NFL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nfl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nfl_inplay_shadow.l
# END W130.1 NFL INPLAY SHADOW LINE
  _kalshi_state.json  335 bytes  mtime 2026-12-25T02:02Z
  _last_state.json  1996 bytes  mtime 2026-12-04T05:52Z
  kalshi_capture.jsonl  1098 bytes  mtime 2026-12-25T02:02Z
  nfl_game_total_T4NFL-ARITH.jsonl  16047694 bytes  mtime 2026-12-25T02:02Z
  nfl_game_total_T4NFL-FLOW.jsonl  16161871 bytes  mtime 2026-12-25T02:02Z
  nfl_moneyline_T4NFL-ARITH.jsonl  1927133 bytes  mtime 2026-12-25T02:02Z
  nfl_moneyline_T4NFL-FLOW.jsonl  1940881 bytes  mtime 2026-12-25T02:02Z
  nfl_spread_T4NFL-ARITH.jsonl  23164877 bytes  mtime 2026-12-25T02:02Z
  nfl_spread_T4NFL-FLOW.jsonl  23330049 bytes  mtime 2026-12-25T02:02Z
  nfl_team_total_T4NFL-ARITH.jsonl  21577831 bytes  mtime 2026-12-25T02:02Z
  nfl_team_total_T4NFL-FLOW.jsonl  21562374 bytes  mtime 2026-12-25T02:02Z
  pass_log.jsonl  5133378 bytes  mtime 2026-12-25T02:02Z

LOG TAIL (logs/nfl_inplay.log), error lines in last 500: 0
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0152-8316", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:52:13.285927+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0154-1111", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:54:04.957982+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0156-5966", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:56:05.513576+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "rows": 0, "run_id": "NFLKX-20261225T0158-b451", "scoreboard_error": "live data unreadable for 1 of 1 game(s): ['unknown_provider']", "skips": {"blind_unknown_provider": 1}, "source": "kalshi", "ts_utc": "2026-12-25T01:58:13.273744+00:00"}
{"live_games": 1, "priceable_markets": 75, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 134, "run_id": "NFLKX-20261225T0200-1968", "skips": {"one_sided_book": 8}, "source": "kalshi", "ts_utc": "2026-12-25T02:00:11.924213+00:00"}
{"live_games": 1, "priceable_markets": 75, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 134, "run_id": "NFLKX-20261225T0202-4a1a", "skips": {"one_sided_book": 8}, "source": "kalshi", "ts_utc": "2026-12-25T02:02:11.739025+00:00"}

```
