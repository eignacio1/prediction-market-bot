# Box task `nfl_inplay_readback` — 20261225T025214Z_nfl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T025214Z_nfl_inplay_readback.toml`
- note: SW-12: did tonight's game record to the end
- ran: 2026-12-25T02:52:41Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=473MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W130.1 NFL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nfl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nfl_inplay_shadow.l
# END W130.1 NFL INPLAY SHADOW LINE
  _kalshi_state.json  335 bytes  mtime 2026-12-25T02:52Z
  _last_state.json  1996 bytes  mtime 2026-12-04T05:52Z
  kalshi_capture.jsonl  14819 bytes  mtime 2026-12-25T02:52Z
  nfl_game_total_T4NFL-ARITH.jsonl  16434032 bytes  mtime 2026-12-25T02:38Z
  nfl_game_total_T4NFL-FLOW.jsonl  16583671 bytes  mtime 2026-12-25T02:38Z
  nfl_moneyline_T4NFL-ARITH.jsonl  1973719 bytes  mtime 2026-12-25T02:38Z
  nfl_moneyline_T4NFL-FLOW.jsonl  1991751 bytes  mtime 2026-12-25T02:38Z
  nfl_spread_T4NFL-ARITH.jsonl  23762731 bytes  mtime 2026-12-25T02:38Z
  nfl_spread_T4NFL-FLOW.jsonl  23982762 bytes  mtime 2026-12-25T02:38Z
  nfl_team_total_T4NFL-ARITH.jsonl  22127708 bytes  mtime 2026-12-25T02:38Z
  nfl_team_total_T4NFL-FLOW.jsonl  22156656 bytes  mtime 2026-12-25T02:38Z
  pass_log.jsonl  5139843 bytes  mtime 2026-12-25T02:52Z

LOG TAIL (logs/nfl_inplay.log), error lines in last 500: 0
{"live_games": 1, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "NFLKX-20261225T0242-6a57", "skips": {"break_abstain": 1}, "source": "kalshi", "ts_utc": "2026-12-25T02:42:12.436765+00:00"}
{"live_games": 1, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "NFLKX-20261225T0244-0918", "skips": {"break_abstain": 1}, "source": "kalshi", "ts_utc": "2026-12-25T02:44:08.044693+00:00"}
{"live_games": 1, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "NFLKX-20261225T0246-7d1b", "skips": {"break_abstain": 1}, "source": "kalshi", "ts_utc": "2026-12-25T02:46:12.623335+00:00"}
{"live_games": 1, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "NFLKX-20261225T0248-3846", "skips": {"break_abstain": 1}, "source": "kalshi", "ts_utc": "2026-12-25T02:48:16.955021+00:00"}
{"live_games": 1, "priceable_markets": 0, "recency": "IDLE", "recency_detail": "no live games", "rows": 0, "run_id": "NFLKX-20261225T0250-4556", "skips": {"break_abstain": 1}, "source": "kalshi", "ts_utc": "2026-12-25T02:50:09.281208+00:00"}
{"live_games": 1, "priceable_markets": 0, "recency": "STALE", "recency_detail": "1 live game(s), newest play or fetch too old: no price made", "rows": 0, "run_id": "NFLKX-20261225T0252-4631", "skips": {"stale_newest_play_old": 1}, "source": "kalshi", "ts_utc": "2026-12-25T02:52:14.527082+00:00"}

```
