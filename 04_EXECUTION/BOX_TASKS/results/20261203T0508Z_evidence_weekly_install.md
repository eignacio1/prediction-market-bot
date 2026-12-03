# Box task `evidence_weekly_install` — 20261203T0508Z_evidence_weekly_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T0508Z_evidence_weekly_install.toml`
- note: Operator approved evidence_weekly_uninstall + evidence_weekly_install 2026-12-03 (W138.3c, flag PM_POT_OF_GOLD_ARM=1)
- ran: 2026-12-03T05:08:29Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/evidence_weekly_install.py install`

```
SURFACE BUDGET: RED (box HEAD dbaddbce, as of 2026-12-03T05:08:20Z)
REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:
  - SILENT ARM NBA combo pot-of-gold shadow (W126.4): NBA combo pot-of-gold shadow (W126.4) is SILENT: 9 game(s) started in the last 12h but no rows for 25.5h (last row 2026-12-02 03:41Z)

```
