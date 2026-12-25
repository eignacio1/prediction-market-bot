# Box task `board_facts_nfl_dry` — 20261225T194955Z_board_facts_nfl_dry

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T194955Z_board_facts_nfl_dry.toml`
- note: SW-12: memory before the switch (approved 12-25 11:13 PT)
- ran: 2026-12-25T19:50:26Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_BOARD_FACTS=on PM_PROPS_CONTEXT=on PYTHONPATH=src:. venv/bin/python scripts/run_board_challenger.py --board --sport nfl --draws-root exp_output/BOARD_DRAWS --out /tmp/board_facts_dry_nfl`

```
[mem-wait] waited 0s; MemAvailable=646MB floor=250MB max_wait=40s
{"anchor": "board_draws.anchor", "anchored": 0, "board": {"cap": 4000, "dropped_games": 0, "dropped_rows": 0, "games": 3, "markets_seen": 485, "no_draws_games": {}, "no_draws_markets": 0, "rows": 485, "unpriced": {}}, "engine_priced": 295, "errors": 0, "event": "BOARD_CHALLENGER_RUN", "mode": "board", "out": "/tmp/board_facts_dry_nfl.jsonl", "peak_rss_mb": 205.4, "player_stats": {"RECYDS": {"engine_priced": 75, "rows": 134, "shape_priced": 130}}, "players_missed": {"player_not_in_draws": {"BMELTON": {"RECYDS": 7}, "CBROOKS": {"RECYDS": 7}, "CDANIELS": {"RECYDS": 7}, "JSMITH": {"RECYDS": 1}, "MREDMAN": {"RECYDS": 7}, "SROUSH": {"RECYDS": 8}, "TATWELL": {"RECYDS": 9}, "XSMITH": {"RECYDS": 6}, "ZTHOMAS": {"RECYDS": 7}}}, "prop_rows": {"nfl|RECYDS|None|routed": 3, "nfl|RECYDS|engine_rung|routed": 73, "nfl|RECYDS|hurdle_lognormal|routed": 58}, "prop_shapes": "on", "prop_status": {"fallback:hurdle_lognormal:anchor_no_quotes": 58, "no_two_sided_main_rung": 3, "ok": 73}, "raw_engine_route": 223, "rows": 485, "seconds": 8.3, "sport": "nfl"}

```
