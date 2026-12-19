# Box task `demo_cross_read` — 20261218T190000Z_demo_cross_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261218T190000Z_demo_cross_read.toml`
- note: W163.3: demo-book order book states per arm family + derived crossing projection (read-only, no outcome columns)
- ran: 2026-12-19T06:52:47Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 2
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=90M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/demo_cross_read.py`

```
[mem-wait] waited 0s; MemAvailable=376MB floor=250MB max_wait=40s

[stderr]
venv/bin/python: can't open file '/opt/prediction-market-bot/scripts/demo_cross_read.py': [Errno 2] No such file or directory

```
