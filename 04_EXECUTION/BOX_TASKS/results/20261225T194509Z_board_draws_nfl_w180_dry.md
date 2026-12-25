# Box task `board_draws_nfl_w180_dry` — 20261225T194509Z_board_draws_nfl_w180_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T194509Z_board_draws_nfl_w180_dry.toml`
- note: SW-12: memory before the switch (approved 12-25 11:13 PT)
- ran: 2026-12-25T19:47:44Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NFL_PLAYER_USAGE=on PM_NFL_SIM_V4=on PM_NFL_GAME_RATING=1 PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nfl --dry-run --next-slate`

```
[mem-wait] waited 0s; MemAvailable=674MB floor=250MB max_wait=40s
{"as_of": "2026-12-25T19:45:38Z", "built": 2, "bytes": 1772339, "bytes_max_game": 926846, "bytes_per_game": 886169, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 2, "joint_version": "base", "next_slate": true, "peak_rss_mb": 239.9, "pruned": null, "retention_days": 3, "seconds": 125.5, "skipped": {"outside_next_slate": 29}, "slate_dates": ["26DEC26"], "sport": "nfl", "store_bytes_after": null, "written": 0}

```
