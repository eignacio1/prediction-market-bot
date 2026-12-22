# Box task `board_draws_scratch_run` — 20261222T051905Z_board_draws_scratch_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T051905Z_board_draws_scratch_run.toml`
- note: W169.3 GG-2166: dry run built 3/3; write the NBA slate to the scratch store (close condition)
- ran: 2026-12-22T05:19:37Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_draws_produce.py --sport nba --root exp_output/BOARD_DRAWS_SCRATCH --prune`

```
[mem-wait] waited 0s; MemAvailable=612MB floor=250MB max_wait=40s
{"as_of": "2026-12-22T05:19:33Z", "built": 3, "bytes": 513065, "bytes_max_game": 173615, "bytes_per_game": 171021, "dry_run": false, "event": "BOARD_DRAWS_PRODUCE", "first_errors": [], "games": 3, "joint_version": "base", "next_slate": false, "peak_rss_mb": 220.5, "pruned": {"bytes_freed": 0, "deleted": 0, "kept": 3}, "retention_days": 3, "seconds": 3.4, "skipped": {"no_tip": 17, "outside_window": 17}, "slate_dates": ["26DEC22"], "sport": "nba", "store_bytes_after": 513065, "written": 3}

```
