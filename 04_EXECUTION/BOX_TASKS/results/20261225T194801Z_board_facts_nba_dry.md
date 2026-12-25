# Box task `board_facts_nba_dry` — 20261225T194801Z_board_facts_nba_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T194801Z_board_facts_nba_dry.toml`
- note: SW-12: memory before the switch (approved 12-25 11:13 PT)
- ran: 2026-12-25T19:48:51Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on PYTHONPATH=src:. venv/bin/python scripts/run_board_challenger.py --board --sport nba --draws-root exp_output/BOARD_DRAWS --out /tmp/board_facts_dry_nba`

```
[mem-wait] waited 0s; MemAvailable=496MB floor=250MB max_wait=40s
{"anchor": "board_draws.anchor", "anchored": 530, "board": {"cap": 4000, "dropped_games": 0, "dropped_rows": 0, "games": 5, "markets_seen": 942, "no_draws_games": {}, "no_draws_markets": 0, "rows": 942, "unpriced": {}}, "engine_priced": 690, "errors": 0, "event": "BOARD_CHALLENGER_RUN", "mode": "board", "out": "/tmp/board_facts_dry_nba.jsonl", "peak_rss_mb": 250.0, "player_stats": {"pra": {"engine_priced": 149, "rows": 161, "shape_priced": 145}}, "players_missed": {"player_not_in_draws": {"DJONES": {"pra": 3}, "KDUNN": {"pra": 3}, "KWILLIAMSSF": {"pra": 3}, "RHACHIMURA": {"pra": 3}}}, "prop_rows": {"nba|pra|None|unmeasured": 16, "nba|pra|poisson|unmeasured": 145}, "prop_shapes": "on", "prop_status": {"no_two_sided_main_rung": 16, "ok": 145}, "raw_engine_route": 149, "rows": 942, "seconds": 20.5, "sport": "nba"}

```
