# Box task `nfl_resolution_proof_read` — 20261204T0559Z_nfl_resolution_proof_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0559Z_nfl_resolution_proof_read.toml`
- note: W140.1 proof run on the deployed code
- ran: 2026-12-04T06:00:18Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nfl_resolution_proof.py --budget-s 600`

```
IDENTICAL ON 100%: 9527/9527 tickers (27789 settled shadow rows)
{"kalshi_source_counts": {"kalshi_bulk": 9527}, "matched": 9527, "mismatched": 0, "settled_rows_read": 27789, "tickers": 9527, "unresolved": 0, "y_conflicts_within_shadow": 0}

```
