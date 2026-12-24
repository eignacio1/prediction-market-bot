# Box task `nfl_inplay_readback` — 20261224T154727Z_nfl_inplay_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T154727Z_nfl_inplay_readback.toml`
- note: SW-12: fact check for Earl, is NFL in-play blind
- ran: 2026-12-24T15:47:54Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=607MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W130.1 NFL INPLAY SHADOW LINE
*/2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nfl_inplay_shadow","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/nfl_inplay_shadow.l
# END W130.1 NFL INPLAY SHADOW LINE
  _last_state.json  1996 bytes  mtime 2026-12-04T05:52Z
  nfl_game_total_T4NFL-ARITH.jsonl  16006263 bytes  mtime 2026-12-01T04:14Z
  nfl_game_total_T4NFL-FLOW.jsonl  16116632 bytes  mtime 2026-12-01T04:14Z
  nfl_moneyline_T4NFL-ARITH.jsonl  1921967 bytes  mtime 2026-12-01T03:52Z
  nfl_moneyline_T4NFL-FLOW.jsonl  1935239 bytes  mtime 2026-12-01T03:52Z
  nfl_spread_T4NFL-ARITH.jsonl  23100176 bytes  mtime 2026-12-01T04:14Z
  nfl_spread_T4NFL-FLOW.jsonl  23259398 bytes  mtime 2026-12-01T04:14Z
  nfl_team_total_T4NFL-ARITH.jsonl  21514285 bytes  mtime 2026-12-01T04:16Z
  nfl_team_total_T4NFL-FLOW.jsonl  21493692 bytes  mtime 2026-12-01T04:16Z
  pass_log.jsonl  5068993 bytes  mtime 2026-12-24T06:58Z

LOG TAIL (logs/nfl_inplay.log), error lines in last 500: 1
{"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "rows": 0, "run_id": "NFLIP-20261224T0648-d3d9", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "skips": {}, "ts_utc": "2026-12-24T06:48:12.318021+00:00"}
{"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "rows": 0, "run_id": "NFLIP-20261224T0650-f2f5", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "skips": {}, "ts_utc": "2026-12-24T06:50:05.765363+00:00"}
{"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "rows": 0, "run_id": "NFLIP-20261224T0652-43c0", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "skips": {}, "ts_utc": "2026-12-24T06:52:08.482035+00:00"}
{"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "rows": 0, "run_id": "NFLIP-20261224T0654-2f2c", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "skips": {}, "ts_utc": "2026-12-24T06:54:04.838929+00:00"}
{"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "rows": 0, "run_id": "NFLIP-20261224T0656-8931", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "skips": {}, "ts_utc": "2026-12-24T06:56:05.332455+00:00"}
{"live_games": null, "priceable_markets": 0, "recency": "BLIND", "recency_detail": "scoreboard unreadable, live games unknown: HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "rows": 0, "run_id": "NFLIP-20261224T0658-3698", "scoreboard_error": "HTTPError: 403 Client Error: Forbidden for url: https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard", "skips": {}, "ts_utc": "2026-12-24T06:58:11.151150+00:00"}

```
