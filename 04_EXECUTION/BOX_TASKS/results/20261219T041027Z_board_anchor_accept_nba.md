# Box task `board_anchor_accept_nba` — 20261219T041027Z_board_anchor_accept_nba

- request: `04_EXECUTION/BOX_TASKS/requests/20261219T041027Z_board_anchor_accept_nba.toml`
- note: SW-11 04Z chain: board_anchor_accept_nba
- ran: 2026-12-19T04:11:42Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 255
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=400M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python 12_EXPLORATORY/board_anchor/run_accept.py nba`

```
[mem-wait] waited 0s; MemAvailable=509MB floor=250MB max_wait=40s

```
