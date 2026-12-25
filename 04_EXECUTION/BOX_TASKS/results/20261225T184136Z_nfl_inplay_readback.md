# Box task `nfl_inplay_readback` — 20261225T184136Z_nfl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T184136Z_nfl_inplay_readback.toml`
- note: SW-12 10:40 PT check
- ran: 2026-12-25T18:41:59Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=580MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W130.1 NFL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nfl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nfl_inplay_shadow.l
# END W130.1 NFL INPLAY SHADOW LINE
  _kalshi_state.json  851 bytes  mtime 2026-12-25T18:40Z
  _last_state.json  1996 bytes  mtime 2026-12-04T05:52Z
  kalshi_capture.jsonl  48315 bytes  mtime 2026-12-25T18:40Z
  nfl_game_total_T4NFL-ARITH.jsonl  17456935 bytes  mtime 2026-12-25T18:40Z
  nfl_game_total_T4NFL-FLOW.jsonl  17700584 bytes  mtime 2026-12-25T18:40Z
  nfl_game_total_T5.jsonl  191718 bytes  mtime 2026-12-25T04:16Z
  nfl_moneyline_T4NFL-ARITH.jsonl  2126348 bytes  mtime 2026-12-25T18:40Z
  nfl_moneyline_T4NFL-FLOW.jsonl  2158422 bytes  mtime 2026-12-25T18:40Z
  nfl_moneyline_T5.jsonl  54027 bytes  mtime 2026-12-25T04:14Z
  nfl_spread_T4NFL-ARITH.jsonl  25324373 bytes  mtime 2026-12-25T18:40Z
  nfl_spread_T4NFL-FLOW.jsonl  25687799 bytes  mtime 2026-12-25T18:40Z
  nfl_spread_T5.jsonl  387625 bytes  mtime 2026-12-25T04:16Z
  nfl_team_total_T4NFL-ARITH.jsonl  23568431 bytes  mtime 2026-12-25T18:40Z
  nfl_team_total_T4NFL-FLOW.jsonl  23713795 bytes  mtime 2026-12-25T18:40Z
  nfl_team_total_T5.jsonl  289802 bytes  mtime 2026-12-25T04:16Z
  pass_log.jsonl  5180932 bytes  mtime 2026-12-25T18:40Z

LOG TAIL (logs/nfl_inplay.log), error lines in last 500: 0
{"live_games": 1, "priceable_markets": 74, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 144, "run_id": "NFLKX-20261225T1830-dd4a", "skips": {"one_sided_book": 2}, "source": "kalshi", "ts_utc": "2026-12-25T18:30:05.473728+00:00"}
{"live_games": 1, "priceable_markets": 74, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 144, "run_id": "NFLKX-20261225T1832-2975", "skips": {"one_sided_book": 2}, "source": "kalshi", "ts_utc": "2026-12-25T18:32:09.945998+00:00"}
{"live_games": 1, "priceable_markets": 74, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 144, "run_id": "NFLKX-20261225T1834-94cd", "skips": {"one_sided_book": 2}, "source": "kalshi", "ts_utc": "2026-12-25T18:34:10.707321+00:00"}
{"live_games": 1, "priceable_markets": 73, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 142, "run_id": "NFLKX-20261225T1836-a26e", "skips": {"one_sided_book": 2}, "source": "kalshi", "ts_utc": "2026-12-25T18:36:10.512762+00:00"}
{"live_games": 1, "priceable_markets": 73, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 142, "run_id": "NFLKX-20261225T1838-cf9e", "skips": {"one_sided_book": 2}, "source": "kalshi", "ts_utc": "2026-12-25T18:38:11.509633+00:00"}
{"live_games": 1, "priceable_markets": 73, "recency": "OK", "recency_detail": "1 live game(s), last row 0s ago", "rows": 140, "run_id": "NFLKX-20261225T1840-2cf4", "skips": {"one_sided_book": 3}, "source": "kalshi", "ts_utc": "2026-12-25T18:40:06.173706+00:00"}

```
