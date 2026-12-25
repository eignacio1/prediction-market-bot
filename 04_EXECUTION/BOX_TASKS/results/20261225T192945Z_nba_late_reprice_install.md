# Box task `nba_late_reprice_install` — 20261225T192945Z_nba_late_reprice_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T192945Z_nba_late_reprice_install.toml`
- note: approved by name 12-25 11:13 PT; measured: works on tonight's games
- ran: 2026-12-25T19:30:38Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/w178_4_cron_install.py late install`

```
[mem-wait] waited 0s; MemAvailable=505MB floor=250MB max_wait=40s
SURFACE BUDGET: GREEN (box HEAD 4cf414f0, as of 2026-12-25T19:30:25Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261225T193038Z.bak
INSTALLED: 2 line(s) appended; every prior crontab line preserved

```
