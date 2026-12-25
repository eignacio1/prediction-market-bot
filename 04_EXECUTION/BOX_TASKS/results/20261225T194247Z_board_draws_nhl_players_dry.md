# Box task `board_draws_nhl_players_dry` — 20261225T194247Z_board_draws_nhl_players_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T194247Z_board_draws_nhl_players_dry.toml`
- note: SW-12: memory before the switch (approved 12-25 11:13 PT)
- ran: 2026-12-25T19:44:58Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_NHL_TEAM_FORM=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nhl --dry-run --next-slate`

```
[mem-wait] waited 5s; MemAvailable=431MB floor=250MB max_wait=40s
{"as_of": "2026-12-25T19:43:16Z", "built": 11, "bytes": 5698508, "bytes_max_game": 536415, "bytes_per_game": 518046, "dry_run": true, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 11, "joint_version": "base", "next_slate": true, "peak_rss_mb": 290.5, "pruned": null, "retention_days": 3, "seconds": 100.4, "skipped": {"outside_next_slate": 38}, "slate_dates": ["26DEC26"], "sport": "nhl", "store_bytes_after": null, "written": 0}

```
