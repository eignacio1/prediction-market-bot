# Box task `pooled_1_counts_read` — 20261223T171739Z_pooled_1_counts_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T171739Z_pooled_1_counts_read.toml`
- note: H-POOLED-1 Amendment 1: counts only
- ran: 2026-12-23T17:18:25Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/pooled_1_look.py --counts`

```
[mem-wait] waited 0s; MemAvailable=490MB floor=250MB max_wait=40s
{"F_utc": "2026-12-14T00:00:00Z", "games_settled": 88, "games_with_position": 88, "games_without_position": 0, "hypothesis": "H-POOLED-1", "looks_written": [], "mode": "counts_only", "note": "counts only; no statistic is computed in this mode", "now_utc": "2026-12-23T17:18:05Z", "peak_rss_mb": 20.0, "per_family": {"NBA": {"games": 70, "games_with_position": 70, "positions": 4971}, "NFL": {"games": 18, "games_with_position": 18, "positions": 1202}, "NHL": {"games": 0, "games_with_position": 0, "positions": 0}}, "rows": {"before_F_dropped_unread": 135591, "lines": 158606, "other_family": 15373, "rows_kept": 7642}, "schedule": [{"games_short": 30, "look": 1, "n": 118, "opens_utc": null, "reached": false}, {"games_short": 147, "look": 2, "n": 235, "opens_utc": null, "reached": false}, {"games_short": 265, "look": 3, "n": 353, "opens_utc": null, "reached": false}, {"games_short": 382, "look": 4, "n": 470, "opens_utc": null, "reached": false}, {"games_short": 499, "look": 5, "n": 587, "opens_utc": null, "reached": false}]}

```
