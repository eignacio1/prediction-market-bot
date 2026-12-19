# Box task `board_draws_nfl_dry` — 20261219T040816Z_board_draws_nfl_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261219T040816Z_board_draws_nfl_dry.toml`
- note: SW-11 04Z chain: board_draws_nfl_dry
- ran: 2026-12-19T04:08:46Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nfl --dry-run`

```
[mem-wait] waited 0s; MemAvailable=464MB floor=250MB max_wait=40s
{"as_of": "2026-12-19T04:08:41Z", "built": 0, "bytes": 0, "bytes_max_game": null, "bytes_per_game": null, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": ["26DEC19SEAPHI: no_ladder: no PRICE_ARCHIVE spread/total rungs at or before as_of", "26DEC19CHIBUF: no_ladder: no PRICE_ARCHIVE spread/total rungs at or before as_of"], "games": 2, "joint_version": "base", "peak_rss_mb": 145.3, "pruned": null, "retention_days": 3, "seconds": 4.5, "skipped": {"no_ladder": 2, "no_tip": 2, "outside_window": 27}, "sport": "nfl", "store_bytes_after": null, "written": 0}

```
