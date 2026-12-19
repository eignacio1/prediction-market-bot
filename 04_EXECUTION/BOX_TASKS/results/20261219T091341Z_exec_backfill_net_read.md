# Box task `exec_backfill_net_read` — 20261219T091341Z_exec_backfill_net_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261219T091341Z_exec_backfill_net_read.toml`
- note: W166.3 step 1: backfilled net after costs, sealed populations blind
- ran: 2026-12-19T09:18:52Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 255
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/exec_backfill_net_read.py`

```
[mem-wait] waited 0s; MemAvailable=614MB floor=250MB max_wait=40s

```
