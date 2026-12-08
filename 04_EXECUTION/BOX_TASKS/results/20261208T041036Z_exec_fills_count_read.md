# Box task `exec_fills_count_read` — 20261208T041036Z_exec_fills_count_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T041036Z_exec_fills_count_read.toml`
- note: SW-11 04:10Z: Look 2 export size vs 52,000-byte cap (counts only)
- ran: 2026-12-08T04:16:36Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/exec_fills_count_read.py`

```
{"read_utc": "2026-12-08T04:11:07Z", "cut": "2026-11-20T20:00:00+00:00", "forward_filled": 301, "pre_cut_filled_not_exported": 157, "rows": 301, "row_bytes": 31386, "bytes_per_row": 104.3, "bridge_cap": 52000, "fits_bridge_cap": true, "headroom_bytes": 20614, "page_cap": 45000, "pages": 1, "plan": [{"page": 1, "from_fill_ts": "2026-11-20T23:51:49.072347+00:00", "to_fill_ts": "2026-12-06T17:37:57.147217+00:00", "rows": 301, "row_bytes": 31386}], "plan_sha": "f5d4430137c7c57e", "use": "exec_fills_export"}

```
