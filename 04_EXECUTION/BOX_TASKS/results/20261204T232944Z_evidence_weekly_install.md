# Box task `evidence_weekly_install` — 20261204T232944Z_evidence_weekly_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T232944Z_evidence_weekly_install.toml`
- note: SW-10 D4 (operator 12-03 16:33 PT): pot-of-gold weekly, filed once
- ran: 2026-12-04T23:30:16Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/evidence_weekly_install.py install`

```
SURFACE BUDGET: GREEN (box HEAD 18f5fac6, as of 2026-12-04T23:30:05Z)
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261204T233016Z.bak
  + 0 10 * * 2 ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && PM_POT_OF_GOLD_ARM=1 PYTHONPATH=/opt/prediction-mark
INSTALLED: 1 evidence-weekly line(s) appended; every prior crontab line preserved

```
