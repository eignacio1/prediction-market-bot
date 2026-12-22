# Box task `board_draws_nba_dry` — 20261222T051730Z_board_draws_nba_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T051730Z_board_draws_nba_dry.toml`
- note: W169.3 GG-2166: box HEAD 5b831292 has the raw-path fix; do NBA draws build for the next slate?
- ran: 2026-12-22T05:18:11Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nba --dry-run --next-slate`

```
[mem-wait] waited 0s; MemAvailable=587MB floor=250MB max_wait=40s
{"as_of": "2026-12-22T05:18:01Z", "built": 3, "bytes": 512903, "bytes_max_game": 173631, "bytes_per_game": 170967, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 3, "joint_version": "base", "next_slate": true, "peak_rss_mb": 216.2, "pruned": null, "retention_days": 3, "seconds": 8.3, "skipped": {"no_tip": 17, "outside_next_slate": 17}, "slate_dates": ["26DEC22"], "sport": "nba", "store_bytes_after": null, "written": 0}

```
