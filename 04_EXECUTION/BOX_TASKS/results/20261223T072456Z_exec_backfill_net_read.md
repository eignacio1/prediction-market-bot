# Box task `exec_backfill_net_read` — 20261223T072456Z_exec_backfill_net_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T072456Z_exec_backfill_net_read.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:40:21Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 124
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/exec_backfill_net_read.py`

```
[mem-wait] waited 0s; MemAvailable=429MB floor=250MB max_wait=40s

[stderr]
[net_read] MLB done, peak RSS 29 MB, records 498
[net_read] NBA done, peak RSS 202 MB, records 47357
[net_read] NFL done, peak RSS 202 MB, records 71814
[net_read] NHL done, peak RSS 298 MB, records 122575

```
