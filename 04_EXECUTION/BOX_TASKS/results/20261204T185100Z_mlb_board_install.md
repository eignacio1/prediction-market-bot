# Box task `mlb_board_install` — 20261204T185100Z_mlb_board_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T185100Z_mlb_board_install.toml`
- note: SW-10 GREEN read #3 12-04: operator approved 11-28 by name (data_offload also accepts MoneyPuck's terms per operator)
- ran: 2026-12-04T18:51:25Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mlb_board_install.py install`

```
SURFACE BUDGET: GREEN (box HEAD a7ec211d, as of 2026-12-04T18:51:19Z)
BUDGET GATE numbers: {'disk_now_pct': 74.0, 'existing_pct_per_day': 0.5000048225773782, 'new_pct_per_day': 0.0064, 'new_mb_per_day': 1.6, 'projected_pct_30d': 89.2, 'requests_per_min': 0}
REFUSED: BUDGET GATE (disk after 30 days < 80%):
  - projected disk after 30 days is 89.2% (limit 80%)

```
