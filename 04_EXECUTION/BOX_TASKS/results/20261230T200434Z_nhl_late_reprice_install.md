# Box task `nhl_late_reprice_install` — 20261230T200434Z_nhl_late_reprice_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261230T200434Z_nhl_late_reprice_install.toml`
- note: approved by Earl by name 2026-12-30 11:48 PT
- ran: 2026-12-30T20:05:12Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_nhl_late_reprice.py --cron install`

```
[mem-wait] waited 0s; MemAvailable=620MB floor=250MB max_wait=40s
SURFACE BUDGET: RED (box HEAD 2c32b1ef, as of 2026-12-30T20:05:03Z)
REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:
  - STALE cron|32 15 * * *|scripts/resting_forward.py --run: no write found

```
