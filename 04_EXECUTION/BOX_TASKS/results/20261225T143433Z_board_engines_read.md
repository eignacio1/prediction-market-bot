# Box task `board_engines_read` — 20261225T143433Z_board_engines_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T143433Z_board_engines_read.toml`
- note: SW-12: did the 14:30Z run use the approved prices
- ran: 2026-12-25T14:35:02Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_board_engines.py --read`

```
[mem-wait] waited 0s; MemAvailable=637MB floor=250MB max_wait=40s
{"anchored": 662, "engine_priced": 662, "peak_mb": 136.5, "rows": 920, "run_day": "2026-12-24", "seconds": 10.8, "skipped": null, "slate": "26DEC25", "sport": "nba", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 217.9, "rows": 5, "run_day": "2026-12-24", "seconds": 4.9, "skipped": {"no_tip": 13, "outside_next_slate": 8}, "slate": "26DEC25", "sport": "nba", "status": "ok", "step": "produce"}
{"anchored": 120, "engine_priced": 120, "peak_mb": 137.1, "rows": 231, "run_day": "2026-12-24", "seconds": 17.6, "skipped": null, "slate": "26DEC24", "sport": "nfl", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 240.1, "rows": 1, "run_day": "2026-12-24", "seconds": 38.0, "skipped": {"no_tip": 2, "outside_next_slate": 29}, "slate": "26DEC24", "sport": "nfl", "status": "ok", "step": "produce"}
{"anchored": 165, "engine_priced": 165, "peak_mb": 136.7, "rows": 165, "run_day": "2026-12-24", "seconds": 9.5, "skipped": null, "slate": "26DEC26", "sport": "nhl", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 166.1, "rows": 11, "run_day": "2026-12-24", "seconds": 14.5, "skipped": {"outside_next_slate": 30}, "slate": "26DEC26", "sport": "nhl", "status": "ok", "step": "produce"}
{"anchored": 758, "engine_priced": 758, "peak_mb": 176.2, "rows": 1027, "run_day": "2026-12-25", "seconds": 10.3, "skipped": null, "slate": "26DEC25", "sport": "nba", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 232.0, "rows": 5, "run_day": "2026-12-25", "seconds": 5.8, "skipped": {"no_tip": 6, "outside_next_slate": 20}, "slate": "26DEC25", "sport": "nba", "status": "ok", "step": "produce"}
{"anchored": 431, "engine_priced": 431, "peak_mb": 180.0, "rows": 698, "run_day": "2026-12-25", "seconds": 12.0, "skipped": null, "slate": "26DEC25", "sport": "nfl", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 252.4, "rows": 3, "run_day": "2026-12-25", "seconds": 95.0, "skipped": {"outside_next_slate": 28}, "slate": "26DEC25", "sport": "nfl", "status": "ok", "step": "produce"}
{"anchored": 330, "engine_priced": 330, "peak_mb": 178.1, "rows": 330, "run_day": "2026-12-25", "seconds": 13.9, "skipped": null, "slate": "26DEC26", "sport": "nhl", "status": "ok", "step": "challenge"}
{"anchored": null, "engine_priced": null, "peak_mb": 168.2, "rows": 11, "run_day": "2026-12-25", "seconds": 15.7, "skipped": {"outside_next_slate": 38}, "slate": "26DEC26", "sport": "nhl", "status": "ok", "step": "produce"}
{"event": "BOARD_ENGINES_READ", "lines": 12, "days": 3.0}

```
