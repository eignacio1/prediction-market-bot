# Box task `board_nba_late_reprice_run` — 20261225T191332Z_board_nba_late_reprice_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T191332Z_board_nba_late_reprice_run.toml`
- note: SW-12: memory and effect of one late re-price pass before the install (approved 12-25 11:13 PT)
- ran: 2026-12-25T19:14:01Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env PM_NBA_WHO_PLAYS=on PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PYTHONPATH=src:. venv/bin/python scripts/run_nba_late_reprice.py`

```
[mem-wait] waited 0s; MemAvailable=579MB floor=250MB max_wait=40s
{"event": "NBA_LATE_REPRICE", "games": [{"game": "nba:26DEC25DENGSW", "reason": {"away": "no_report", "home": "no_report"}, "status": "cannot_price"}, {"game": "nba:26DEC25MIABOS", "reason": {"away": "no_report", "home": "no_report"}, "status": "cannot_price"}, {"game": "nba:26DEC25OKCMIN", "reason": {"away": "no_report", "home": "no_report"}, "status": "cannot_price"}, {"game": "nba:26DEC25PHILAL", "reason": {"away": "no_report", "home": "no_report"}, "status": "cannot_price"}], "peak_mb": {"price": 43.9}, "run_at": "2026-12-25T19:14:00Z", "status": "ok"}

```
