# Box task `board_draws_nhl_dry` — 20261219T064245Z_board_draws_nhl_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261219T064245Z_board_draws_nhl_dry.toml`
- note: W166.5 step 1: NHL producer dry run on the box
- ran: 2026-12-19T06:43:14Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nhl --dry-run --next-slate`

```
[mem-wait] waited 0s; MemAvailable=473MB floor=250MB max_wait=40s
{"as_of": "2026-12-19T06:42:48Z", "built": 9, "bytes": 549273, "bytes_max_game": 61908, "bytes_per_game": 61030, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 9, "joint_version": "base", "next_slate": true, "peak_rss_mb": 167.6, "pruned": null, "retention_days": 3, "seconds": 25.7, "skipped": {"outside_next_slate": 25}, "slate_dates": ["26DEC19"], "sport": "nhl", "store_bytes_after": null, "written": 0}

```
