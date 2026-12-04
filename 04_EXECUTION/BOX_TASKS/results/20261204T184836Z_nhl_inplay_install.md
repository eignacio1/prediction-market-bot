# Box task `nhl_inplay_install` — 20261204T184836Z_nhl_inplay_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T184836Z_nhl_inplay_install.toml`
- note: SW-10 GREEN read #3 12-04 18:5xZ: hourly minima since 01:40Z >= 257 MB, 0 OOM, no SILENT arm; operator approved 11-28 by name
- ran: 2026-12-04T18:49:07Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nhl_inplay_install.py install`

```
SURFACE BUDGET: GREEN (box HEAD a7ec211d, as of 2026-12-04T18:48:57Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261204T184907Z.bak
  + */2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nhl_inplay_shadow","event":"SKIP_LOCKED","reason":"p
INSTALLED: 1 in-play line(s) appended; every prior crontab line preserved

```
