# Box task `props_arm_orders_install` — 20261204T184751Z_props_arm_orders_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T184751Z_props_arm_orders_install.toml`
- note: SW-10 GREEN read #3 12-04 18:5xZ: hourly minima since 01:40Z >= 257 MB, 0 OOM, no SILENT arm; operator approved 11-28 by name
- ran: 2026-12-04T18:48:23Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/props_arm_orders_install.py install`

```
SURFACE BUDGET: GREEN (box HEAD d546a1fe, as of 2026-12-04T18:48:12Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261204T184823Z.bak
  + 47 * * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"props_arm_orders","event":"SKIP_LOCKED","reason":"previous ru
INSTALLED: 1 props-arm-orders line(s) appended; every prior crontab line preserved

```
