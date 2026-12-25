# Box task `board_draws_nhl_switch_dry` — 20261225T102730Z_board_draws_nhl_switch_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T102730Z_board_draws_nhl_switch_dry.toml`
- note: SW-12: memory trial before the approved switches
- ran: 2026-12-25T10:28:17Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NHL_TEAM_FORM=on PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nhl --dry-run --next-slate`

```
[mem-wait] waited 0s; MemAvailable=529MB floor=250MB max_wait=40s
{"as_of": "2026-12-25T10:27:55Z", "built": 11, "bytes": 674945, "bytes_max_game": 62017, "bytes_per_game": 61358, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 11, "joint_version": "base", "next_slate": true, "peak_rss_mb": 171.7, "pruned": null, "retention_days": 3, "seconds": 21.8, "skipped": {"outside_next_slate": 38}, "slate_dates": ["26DEC26"], "sport": "nhl", "store_bytes_after": null, "written": 0}

```
