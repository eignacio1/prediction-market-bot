# Box task `board_engines_read` — 20261224T142803Z_board_engines_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T142803Z_board_engines_read.toml`
- note: SW-12: first scheduled board-engines run 07:05Z, rows by sport
- ran: 2026-12-24T14:28:51Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_board_engines.py --read`

```
[mem-wait] waited 0s; MemAvailable=635MB floor=250MB max_wait=40s
{"anchored": 510, "engine_priced": 510, "peak_mb": 133.2, "rows": 765, "run_day": "2026-12-24", "seconds": 9.4, "skipped": null, "slate": "26DEC25", "sport": "nba", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 218.1, "rows": 5, "run_day": "2026-12-24", "seconds": 4.2, "skipped": {"no_tip": 13, "outside_next_slate": 8}, "slate": "26DEC25", "sport": "nba", "status": "ok", "step": "produce"}
{"anchored": 116, "engine_priced": 116, "peak_mb": 134.7, "rows": 204, "run_day": "2026-12-24", "seconds": 7.5, "skipped": null, "slate": "26DEC24", "sport": "nfl", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 239.4, "rows": 1, "run_day": "2026-12-24", "seconds": 29.7, "skipped": {"no_tip": 2, "outside_next_slate": 29}, "slate": "26DEC24", "sport": "nfl", "status": "ok", "step": "produce"}
{"anchored": 165, "engine_priced": 165, "peak_mb": 134.4, "rows": 165, "run_day": "2026-12-24", "seconds": 7.3, "skipped": null, "slate": "26DEC26", "sport": "nhl", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 164.6, "rows": 11, "run_day": "2026-12-24", "seconds": 13.2, "skipped": {"outside_next_slate": 30}, "slate": "26DEC26", "sport": "nhl", "status": "ok", "step": "produce"}
{"event": "BOARD_ENGINES_READ", "lines": 6, "days": 3.0}

```
