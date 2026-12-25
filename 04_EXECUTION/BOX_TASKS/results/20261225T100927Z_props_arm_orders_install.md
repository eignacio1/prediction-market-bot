# Box task `props_arm_orders_install` — 20261225T100927Z_props_arm_orders_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T100927Z_props_arm_orders_install.toml`
- note: SW-12: Earl approved 2026-12-25 02:06 PT ('And yes -- proceed with recommendations') to the item naming props_arm_orders_install
- ran: 2026-12-25T10:09:57Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/props_arm_orders_install.py install`

```
[mem-wait] waited 0s; MemAvailable=610MB floor=250MB max_wait=40s
SURFACE BUDGET: RED (box HEAD a6cf3f46, as of 2026-12-25T10:09:51Z)
REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:
  - SILENT ARM NFL passing-yards pre-kickoff snapshot (W81.3): NFL passing-yards pre-kickoff snapshot (W81.3) is SILENT: 1 of 1 game(s) started in the last 12h had no row inside their T1 window (0-0.5h pre-start) (last row 2026-12-22 01:02Z)

```
