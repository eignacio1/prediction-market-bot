# Box task `results_back_install` — 20261229T074732Z_results_back_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T074732Z_results_back_install.toml`
- note: Operator approved by name 12-28 15:29 PT; gate met: every hour 00Z-07Z 12-29 at 380 MB or more
- ran: 2026-12-29T07:48:12Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/results_back_install.py install`

```
[mem-wait] waited 0s; MemAvailable=648MB floor=250MB max_wait=40s
REFUSED (surface budget / memory gate):
  - cron|20 11 * * *|scripts/results_back.py --scope: declared peak 180 MB + the box's worst 7-day use leaves 229 MB (box low 409 MB available) < 250 MB floor

```
