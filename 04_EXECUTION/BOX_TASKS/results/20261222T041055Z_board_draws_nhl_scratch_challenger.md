# Box task `board_draws_nhl_scratch_challenger` — 20261222T041055Z_board_draws_nhl_scratch_challenger

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T041055Z_board_draws_nhl_scratch_challenger.toml`
- note: SW-11: Wave 166/167 box steps, one per push
- ran: 2026-12-22T04:11:47Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PYTHONPATH=src:. venv/bin/python scripts/run_board_challenger.py --board --sport nhl --draws-root exp_output/BOARD_DRAWS_SCRATCH_NHL --out exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl`

```
[mem-wait] waited 0s; MemAvailable=578MB floor=250MB max_wait=40s
{"anchor": "board_draws.anchor", "anchored": 330, "board": {"cap": 4000, "dropped_games": 0, "dropped_rows": 0, "games": 11, "rows": 330, "unpriced": {}}, "engine_priced": 330, "errors": 0, "event": "BOARD_CHALLENGER_RUN", "mode": "board", "out": "exp_output/BOARD_DRAWS_SCRATCH_NHL/BOARD_CHALLENGER_SCRATCH.jsonl", "peak_rss_mb": 120.6, "prop_rows": {}, "prop_shapes": "off", "prop_status": {}, "raw_engine_route": 0, "rows": 330, "seconds": 7.9, "sport": "nhl"}

```
