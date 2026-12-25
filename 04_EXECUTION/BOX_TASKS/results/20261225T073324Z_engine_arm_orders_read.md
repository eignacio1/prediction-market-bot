# Box task `engine_arm_orders_read` — 20261225T073324Z_engine_arm_orders_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T073324Z_engine_arm_orders_read.toml`
- note: SW-12: why no demo orders in 24h
- ran: 2026-12-25T07:33:56Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/run_engine_arm_orders.py --readback`

```
[mem-wait] waited 0s; MemAvailable=568MB floor=250MB max_wait=40s
{"by_sport_family_arm": {}, "events": {}, "exists": false, "families_enabled": [], "last_ts": null, "log": "logs/engine_arm_orders/orders.jsonl", "orders_accepted": 0, "skip_reasons": {}}

```
