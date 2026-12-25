# Box task `board_facts_nhl_dry` — 20261225T194906Z_board_facts_nhl_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T194906Z_board_facts_nhl_dry.toml`
- note: SW-12: memory before the switch (approved 12-25 11:13 PT)
- ran: 2026-12-25T19:49:45Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on PYTHONPATH=src:. venv/bin/python scripts/run_board_challenger.py --board --sport nhl --draws-root exp_output/BOARD_DRAWS --out /tmp/board_facts_dry_nhl`

```
[mem-wait] waited 0s; MemAvailable=615MB floor=250MB max_wait=40s
{"anchor": "board_draws.anchor", "anchored": 330, "board": {"cap": 4000, "dropped_games": 0, "dropped_rows": 0, "games": 11, "markets_seen": 330, "no_draws_games": {}, "no_draws_markets": 0, "rows": 330, "unpriced": {}}, "engine_priced": 330, "errors": 0, "event": "BOARD_CHALLENGER_RUN", "mode": "board", "out": "/tmp/board_facts_dry_nhl.jsonl", "peak_rss_mb": 195.6, "player_stats": {}, "players_missed": {}, "prop_rows": {}, "prop_shapes": "on", "prop_status": {}, "raw_engine_route": 0, "rows": 330, "seconds": 11.6, "sport": "nhl"}

```
