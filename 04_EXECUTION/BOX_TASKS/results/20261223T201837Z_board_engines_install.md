# Box task `board_engines_install` — 20261223T201837Z_board_engines_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T201837Z_board_engines_install.toml`
- note: operator 12-23 11:05 PT approved; 07:05Z and 14:30Z
- ran: 2026-12-23T20:19:15Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/board_engines_install.py install`

```
[mem-wait] waited 0s; MemAvailable=499MB floor=250MB max_wait=40s
SURFACE BUDGET: GREEN (box HEAD e0ee1248, as of 2026-12-23T20:19:03Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261223T201915Z.bak
  + 5 7 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper 
  + 30 14 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=pape
INSTALLED: 2 board engines line(s) appended; every prior crontab line preserved

```
