# Box task `archive_dense_install` — 20261204T185016Z_archive_dense_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T185016Z_archive_dense_install.toml`
- note: SW-10 GREEN read #3 12-04: operator approved 11-28 by name (data_offload also accepts MoneyPuck's terms per operator)
- ran: 2026-12-04T18:50:46Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/archive_dense_install.py install`

```
SURFACE BUDGET: GREEN (box HEAD a7ec211d, as of 2026-12-04T18:50:36Z)
BUDGET GATE numbers: {'disk_now_pct': 74.0, 'existing_pct_per_day': 0.5000048225773782, 'new_pct_per_day': 0.122, 'new_mb_per_day': 30.5, 'projected_pct_30d': 92.7, 'burst_rps': 7.92, 'avg_req_per_min': 26.7, 'burst_req_per_min': 475.3, 'half_limit_req_per_min': 600.0}
REFUSED: BUDGET GATE (disk after 30 days < 80%, request rate < half the documented limit):
  - projected disk after 30 days is 92.7% (limit 80%): now 74% + (0.50 existing + 0.12 new) pct/day

```
