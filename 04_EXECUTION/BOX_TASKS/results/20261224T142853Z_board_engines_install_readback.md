# Box task `board_engines_install_readback` — 20261224T142853Z_board_engines_install_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T142853Z_board_engines_install_readback.toml`
- note: SW-12: board engines log tail and peak memory
- ran: 2026-12-24T14:29:23Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/board_engines_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=632MB floor=250MB max_wait=40s
CRONTAB BLOCK (2 lines):
# BEGIN W168.1 BOARD ENGINES LINE
5 7 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PYTHONPATH=/opt/prediction-market-bot/src:/opt/pre
30 14 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PYTHONPATH=/opt/prediction-market-bot/src:/opt/p
# END W168.1 BOARD ENGINES LINE
  exp_output/BOARD_ENGINES/RUNS.jsonl  5703 bytes  mtime 2026-12-24T07:06Z
  exp_output/BOARD_CHALLENGER/BOARD_CHALLENGER.jsonl  2729063 bytes  mtime 2026-12-24T07:06Z
LOG TAIL (logs/board_engines.log):
{"event": "BOARD_ENGINES_STEP", "first_errors": [], "games": 5, "out": {"as_of": "2026-12-24T07:06:08Z", "built": 5, "bytes": 855756, "bytes_max_game": 172835, "bytes_per_game": 171151, "dry_run": false, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 5, "joint_version": "base", "next_s
{"anchored": 510, "engine_priced": 510, "errors": 0, "event": "BOARD_ENGINES_STEP", "out": {"anchor": "board_draws.anchor", "anchored": 510, "board": {"cap": 4000, "dropped_games": 0, "dropped_rows": 0, "games": 5, "markets_seen": 765, "no_draws_games": {}, "no_draws_markets": 0, "rows": 765, "unpri
{"event": "BOARD_ENGINES_STEP", "out": null, "peak_mb": 41.9, "run_at": "2026-12-24T07:05:03Z", "seconds": 3.2, "sport": "nhl", "status": "ok", "step": "quotes"}
{"event": "BOARD_ENGINES_STEP", "first_errors": [], "games": 11, "out": {"as_of": "2026-12-24T07:06:25Z", "built": 11, "bytes": 673953, "bytes_max_game": 61811, "bytes_per_game": 61268, "dry_run": false, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 11, "joint_version": "base", "next_
{"anchored": 165, "engine_priced": 165, "errors": 0, "event": "BOARD_ENGINES_STEP", "out": {"anchor": "board_draws.anchor", "anchored": 165, "board": {"cap": 4000, "dropped_games": 0, "dropped_rows": 0, "games": 11, "markets_seen": 165, "no_draws_games": {}, "no_draws_markets": 0, "rows": 165, "unpr
{"event": "BOARD_ENGINES_RUN", "failed": 0, "run_at": "2026-12-24T07:05:03Z", "seconds": 101.9, "sports": {"nba": "ok", "nfl": "ok", "nhl": "ok"}}

```
