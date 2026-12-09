# Box task `demo_fill_markout_retire_readback` — 20261208T105115Z_demo_fill_markout_retire_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T105115Z_demo_fill_markout_retire_readback.toml`
- note: SW-11: readback after retire
- ran: 2026-12-08T10:51:32Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/demo_fill_markout_retire.py readback`

```
[mem-wait] waited 0s; MemAvailable=487MB floor=250MB max_wait=40s
COLLECTOR CRON LINE: ABSENT
W81.1-B comment block in crontab: no

LOG logs/demo_fill_markout.log: 675189 bytes, mtime 2026-12-08T10:44:34Z
  MARKOUT: epoch=2026-10-21T04:30:36.838079+00:00 shadow_orders_seen=155431 fills_seen=38551 new_rows=0
  MARKOUT: epoch=2026-10-21T04:30:36.838079+00:00 shadow_orders_seen=155431 fills_seen=38551 new_rows=0
  MARKOUT: epoch=2026-10-21T04:30:36.838079+00:00 shadow_orders_seen=155431 fills_seen=38551 new_rows=0

markouts.jsonl (kept either way): 11202220 bytes, mtime 2026-11-19T06:24:36Z

```
