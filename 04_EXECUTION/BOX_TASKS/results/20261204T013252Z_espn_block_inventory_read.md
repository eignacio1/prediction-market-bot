# Box task `espn_block_inventory_read` — 20261204T013252Z_espn_block_inventory_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T013252Z_espn_block_inventory_read.toml`
- note: W139.1 GG-2033: ESPN/cdn consumer inventory + C2/S traceback, read-only
- ran: 2026-12-04T01:33:11Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 2
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/espn_block_inventory.py --probe`

```

[stderr]
venv/bin/python: can't open file '/opt/prediction-market-bot/scripts/espn_block_inventory.py': [Errno 2] No such file or directory

```
