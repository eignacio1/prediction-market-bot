# Box task `demo_fill_counterparty_read` — 20261209T1610Z_demo_fill_counterparty_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261209T1610Z_demo_fill_counterparty_read.toml`
- note: W154.1: who is on the other side of demo fills, demo flow per day 11-29..12-08; read-only, one job alone
- ran: 2026-12-09T16:10:38Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 2
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/demo_fill_counterparty_read.py`

```
[mem-wait] waited 0s; MemAvailable=517MB floor=250MB max_wait=40s

[stderr]
venv/bin/python: can't open file '/opt/prediction-market-bot/scripts/demo_fill_counterparty_read.py': [Errno 2] No such file or directory

```
