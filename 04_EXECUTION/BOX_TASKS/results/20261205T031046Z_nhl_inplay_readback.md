# Box task `nhl_inplay_readback` — 20261205T031046Z_nhl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T031046Z_nhl_inplay_readback.toml`
- note: SW-10: NHL T5 first-row check (W143.3 flip)
- ran: 2026-12-05T03:11:11Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nhl_inplay_install.py readback`

```
CRONTAB BLOCK (1 lines):
# BEGIN W129.7 NHL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nhl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nhl_inplay_shadow.l
# END W129.7 NHL INPLAY SHADOW LINE
  NHL_GAME_TOTAL_T4NHL-ARITH.jsonl  971740 bytes  mtime 2026-12-05T03:10Z
  NHL_GAME_TOTAL_T5.jsonl  15972 bytes  mtime 2026-12-05T02:40Z
  NHL_MONEYLINE_T4NHL-ARITH.jsonl  260355 bytes  mtime 2026-12-05T03:10Z
  NHL_MONEYLINE_T5.jsonl  9835 bytes  mtime 2026-12-05T02:40Z
  NHL_PUCK_LINE_T4NHL-ARITH.jsonl  714958 bytes  mtime 2026-12-05T03:10Z
  NHL_PUCK_LINE_T5.jsonl  10722 bytes  mtime 2026-12-05T02:40Z
  _last_state.json  2505 bytes  mtime 2026-12-05T03:10Z
  pass_log.jsonl  46222 bytes  mtime 2026-12-05T03:10Z

LOG TAIL (logs/nhl_inplay.log), error lines in last 500: 0
{"live_games": 2, "priceable_markets": 38, "recency": "OK", "recency_detail": "2 live game(s), last row 0s ago", "rows": 30, "run_id": "INPLAY-20261205T0300-07c2", "skips": {"one_sided_book": 8}, "t5_rows": 0, "ts_utc": "2026-12-05T03:00:12.885655+00:00"}
{"live_games": 2, "priceable_markets": 38, "recency": "OK", "recency_detail": "2 live game(s), last row 0s ago", "rows": 29, "run_id": "INPLAY-20261205T0302-377b", "skips": {"one_sided_book": 9}, "t5_rows": 0, "ts_utc": "2026-12-05T03:02:39.334790+00:00"}
{"live_games": 2, "priceable_markets": 38, "recency": "OK", "recency_detail": "2 live game(s), last row 0s ago", "rows": 26, "run_id": "INPLAY-20261205T0304-a2e5", "skips": {"one_sided_book": 12}, "t5_rows": 0, "ts_utc": "2026-12-05T03:04:14.293271+00:00"}
{"live_games": 3, "priceable_markets": 55, "recency": "OK", "recency_detail": "3 live game(s), last row 0s ago", "rows": 43, "run_id": "INPLAY-20261205T0306-05cd", "skips": {"one_sided_book": 12}, "t5_rows": 0, "ts_utc": "2026-12-05T03:06:08.505138+00:00"}
{"live_games": 3, "priceable_markets": 55, "recency": "OK", "recency_detail": "3 live game(s), last row 0s ago", "rows": 40, "run_id": "INPLAY-20261205T0308-0eba", "skips": {"one_sided_book": 15}, "t5_rows": 0, "ts_utc": "2026-12-05T03:08:21.772378+00:00"}
{"live_games": 3, "priceable_markets": 55, "recency": "OK", "recency_detail": "3 live game(s), last row 0s ago", "rows": 41, "run_id": "INPLAY-20261205T0310-9415", "skips": {"one_sided_book": 14}, "t5_rows": 0, "ts_utc": "2026-12-05T03:10:21.695059+00:00"}

```
