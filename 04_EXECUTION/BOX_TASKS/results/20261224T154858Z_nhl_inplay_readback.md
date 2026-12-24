# Box task `nhl_inplay_readback` — 20261224T154858Z_nhl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T154858Z_nhl_inplay_readback.toml`
- note: SW-12: is anything else silently blind
- ran: 2026-12-24T15:49:24Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nhl_inplay_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=599MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W129.7 NHL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nhl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nhl_inplay_shadow.l
# END W129.7 NHL INPLAY SHADOW LINE
  NHL_GAME_TOTAL_T4NHL-ARITH.jsonl  47138158 bytes  mtime 2026-12-23T05:20Z
  NHL_GAME_TOTAL_T5.jsonl  1278095 bytes  mtime 2026-12-23T05:20Z
  NHL_MONEYLINE_T4NHL-ARITH.jsonl  13077849 bytes  mtime 2026-12-23T05:16Z
  NHL_MONEYLINE_T5.jsonl  648597 bytes  mtime 2026-12-23T05:16Z
  NHL_PUCK_LINE_T4NHL-ARITH.jsonl  39671133 bytes  mtime 2026-12-23T05:20Z
  NHL_PUCK_LINE_T5.jsonl  1237093 bytes  mtime 2026-12-23T05:20Z
  _last_state.json  84646 bytes  mtime 2026-12-23T05:22Z
  pass_log.jsonl  1521196 bytes  mtime 2026-12-24T06:58Z

LOG TAIL (logs/nhl_inplay.log), error lines in last 500: 0
{"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "INPLAY-20261224T0648-8e49", "skips": {}, "ts_utc": "2026-12-24T06:48:10.305425+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "INPLAY-20261224T0650-24ac", "skips": {}, "ts_utc": "2026-12-24T06:50:05.523778+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "INPLAY-20261224T0652-35b3", "skips": {}, "ts_utc": "2026-12-24T06:52:08.178093+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "INPLAY-20261224T0654-e2b7", "skips": {}, "ts_utc": "2026-12-24T06:54:04.568615+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "INPLAY-20261224T0656-0fed", "skips": {}, "ts_utc": "2026-12-24T06:56:05.000559+00:00"}
{"live_games": 0, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "INPLAY-20261224T0658-be72", "skips": {}, "ts_utc": "2026-12-24T06:58:09.194727+00:00"}

```
