# Box task `data_offload_install` — 20261204T184932Z_data_offload_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T184932Z_data_offload_install.toml`
- note: SW-10 GREEN read #3 12-04: operator approved 11-28 by name (data_offload also accepts MoneyPuck's terms per operator)
- ran: 2026-12-04T18:50:14Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/data_offload_install.py install`

```
SURFACE BUDGET: GREEN (box HEAD a7ec211d, as of 2026-12-04T18:49:53Z)
BUDGET GATE numbers: {'disk_now_pct': 74.0, 'existing_pct_per_day': 0.5000048225773782, 'new_pct_per_day': 0.048, 'new_mb_per_day': 12.0, 'projected_pct_30d': 90.4}
REFUSED: BUDGET GATE (disk after 30 days < 80%):
  - projected disk after 30 days is 90.4% (limit 80%): now 74% + (0.50 existing + 0.05 new) pct/day

```
