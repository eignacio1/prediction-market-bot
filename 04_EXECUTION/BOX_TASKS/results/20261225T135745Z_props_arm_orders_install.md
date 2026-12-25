# Box task `props_arm_orders_install` — 20261225T135745Z_props_arm_orders_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T135745Z_props_arm_orders_install.toml`
- note: approved by name 12-25 02:06 PT; retry after GG-2187
- ran: 2026-12-25T13:58:21Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/props_arm_orders_install.py install`

```
[mem-wait] waited 0s; MemAvailable=551MB floor=250MB max_wait=40s
SURFACE BUDGET: GREEN (box HEAD 6d2a02ae, as of 2026-12-25T13:58:11Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261225T135820Z.bak
  + 42 * * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"props_arm_orders","event":"SKIP_LOCKED","reason":"previous ru
INSTALLED: 1 props-arm-orders line(s) appended; every prior crontab line preserved

```
