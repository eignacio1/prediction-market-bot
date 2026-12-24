# Box task `props_arm_orders_readback` — 20261224T145939Z_props_arm_orders_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T145939Z_props_arm_orders_readback.toml`
- note: SW-12: why no NBA props demo orders in 24h
- ran: 2026-12-24T15:00:18Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/props_arm_orders_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=533MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W130.2 PROPS ARM ORDERS LINE
47 * * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"props_arm_orders","event":"SKIP_LOCKED","reason":"previous run still holding /tmp/props_arm_orders.lock"}\n' "$
# END W130.2 PROPS ARM ORDERS LINE
  orders.jsonl  64396722 bytes  mtime 2026-12-24T02:47Z

LOG TAIL (logs/props_arm_orders.log), error lines in last 500: 0
{"mode": "on", "now": "2026-12-24T09:47:04Z", "outcomes": {}, "rows_seen": 0, "skip_reasons": {}, "skips_sum_to_rows": true, "swept_overdue_cancels": 0}
{"mode": "on", "now": "2026-12-24T10:47:05Z", "outcomes": {}, "rows_seen": 0, "skip_reasons": {}, "skips_sum_to_rows": true, "swept_overdue_cancels": 0}
{"mode": "on", "now": "2026-12-24T11:47:05Z", "outcomes": {}, "rows_seen": 0, "skip_reasons": {}, "skips_sum_to_rows": true, "swept_overdue_cancels": 0}
{"mode": "on", "now": "2026-12-24T12:47:05Z", "outcomes": {}, "rows_seen": 0, "skip_reasons": {}, "skips_sum_to_rows": true, "swept_overdue_cancels": 0}
{"mode": "on", "now": "2026-12-24T13:47:04Z", "outcomes": {}, "rows_seen": 0, "skip_reasons": {}, "skips_sum_to_rows": true, "swept_overdue_cancels": 0}
{"mode": "on", "now": "2026-12-24T14:47:05Z", "outcomes": {}, "rows_seen": 0, "skip_reasons": {}, "skips_sum_to_rows": true, "swept_overdue_cancels": 0}

```
