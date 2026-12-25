# Box task `board_draws_nba_switch_dry` — 20261225T102655Z_board_draws_nba_switch_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T102655Z_board_draws_nba_switch_dry.toml`
- note: SW-12: memory trial before the approved switches
- ran: 2026-12-25T10:27:24Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nba --dry-run --next-slate`

```
[mem-wait] waited 0s; MemAvailable=562MB floor=250MB max_wait=40s
{"as_of": "2026-12-25T10:27:18Z", "built": 5, "bytes": 855627, "bytes_max_game": 172695, "bytes_per_game": 171125, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 5, "joint_version": "base", "next_slate": true, "peak_rss_mb": 237.7, "pruned": null, "retention_days": 3, "seconds": 5.3, "skipped": {"no_tip": 6, "outside_next_slate": 20}, "slate_dates": ["26DEC25"], "sport": "nba", "store_bytes_after": null, "written": 0}

```
