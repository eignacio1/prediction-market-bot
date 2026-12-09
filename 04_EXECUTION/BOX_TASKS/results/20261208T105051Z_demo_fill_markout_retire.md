# Box task `demo_fill_markout_retire` — 20261208T105051Z_demo_fill_markout_retire

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T105051Z_demo_fill_markout_retire.toml`
- note: SW-11: D11 retire markout collector cron line, after Look 2 (recorded 10:20Z)
- ran: 2026-12-08T10:51:11Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/demo_fill_markout_retire.py retire`

```
[mem-wait] waited 0s; MemAvailable=271MB floor=250MB max_wait=40s
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261208T105111Z.bak
  - 4-54/10 * * * * cd /opt/prediction-market-bot && PYTHONPATH=/opt/prediction-market-bot/src:/opt/prediction-market-bot /opt/prediction-market
READBACK OK: the collector line is gone and every other crontab line is unchanged (703 lines)
NEXT (separate change, only after this readback): registry entry -> retired and its staleness alarm removed.

```
