# Box task `evidence_weekly_uninstall` — 20261203T0507Z_evidence_weekly_uninstall

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T0507Z_evidence_weekly_uninstall.toml`
- note: Operator approved evidence_weekly_uninstall + evidence_weekly_install 2026-12-03 (W138.3c, flag PM_POT_OF_GOLD_ARM=1)
- ran: 2026-12-03T05:07:40Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/evidence_weekly_install.py uninstall`

```
BACKUP: /opt/prediction-market-bot/logs/crontab_backups/crontab_20261203T050740Z.bak
UNINSTALLED: W121.1 block removed; every other crontab line preserved

```
