# Box task `nba_settle_fallback_dryrun_read` — 20261205T170958Z_nba_settle_fallback_dryrun_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T170958Z_nba_settle_fallback_dryrun_read.toml`
- note: W146.5 fallback dry run
- ran: 2026-12-05T17:10:01Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 2
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/run_nba_pregame_shadow_settle.py --dry-run`

```
[mem-wait] waited 0s; MemAvailable=385MB floor=250MB max_wait=40s

[stderr]
usage: run_nba_pregame_shadow_settle.py [-h] [--raw RAW]
                                        [--ledger-dir LEDGER_DIR]
                                        [--model MODEL] [--list-alarms]
run_nba_pregame_shadow_settle.py: error: unrecognized arguments: --dry-run

```
