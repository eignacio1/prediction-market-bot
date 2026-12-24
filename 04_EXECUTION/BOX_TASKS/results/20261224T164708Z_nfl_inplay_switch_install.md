# Box task `nfl_inplay_switch_install` — 20261224T164708Z_nfl_inplay_switch_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T164708Z_nfl_inplay_switch_install.toml`
- note: SW-12: operator approved nfl_inplay_switch_install by name 2026-12-24 08:10 PT
- ran: 2026-12-24T16:47:44Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_inplay_install.py install`

```
[mem-wait] waited 0s; MemAvailable=585MB floor=250MB max_wait=40s
SURFACE BUDGET: GREEN (box HEAD e89da097, as of 2026-12-24T16:47:37Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261224T164744Z.bak
  + */2 17-23,0-6 * * * ( flock -n 9 || { printf '{"ts":"\%s","runner":"nfl_inplay_shadow","event":"SKIP_LOCKED","reason":"p
REPLACED: the in-play block now matches deploy/cron.nfl_inplay (1 line); every other crontab line preserved

```
