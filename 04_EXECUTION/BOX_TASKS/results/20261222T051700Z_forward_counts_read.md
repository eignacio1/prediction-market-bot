# Box task `forward_counts_read` — 20261222T051700Z_forward_counts_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261222T051700Z_forward_counts_read.toml`
- note: W169.2 games per week per family for the DESK confirm look calendar (counts only)
- ran: 2026-12-22T05:17:01Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/forward_counts_read.py`

```
[mem-wait] waited 0s; MemAvailable=573MB floor=250MB max_wait=40s
{"asof": "2026-12-22T05:16:48Z", "families": {"NBA|NBA_GAME_TOTAL": {"games_settled_total": 420, "games_since": {"2026-11-12T00:25:00Z": 257, "2026-12-05T00:00:00Z": 95, "2026-12-14T00:00:00Z": 57}, "games_trailing_14d": 80, "per_week_trailing_14d": 40.0}, "NBA|NBA_MONEYLINE": {"games_settled_total": 420, "games_since": {"2026-11-12T00:25:00Z": 257, "2026-12-05T00:00:00Z": 95, "2026-12-14T00:00:00Z": 57}, "games_trailing_14d": 80, "per_week_trailing_14d": 40.0}, "NBA|NBA_SPREAD": {"games_settled_total": 420, "games_since": {"2026-11-12T00:25:00Z": 257, "2026-12-05T00:00:00Z": 95, "2026-12-14T00:00:00Z": 57}, "games_trailing_14d": 80, "per_week_trailing_14d": 40.0}, "NBA|NBA_TEAM_TOTAL": {"games_settled_total": 420, "games_since": {"2026-11-12T00:25:00Z": 257, "2026-12-05T00:00:00Z": 95, "2026-12-14T00:00:00Z": 57}, "games_trailing_14d": 80, "per_week_trailing_14d": 40.0}, "NFL|NFL_GAME_TOTAL": {"games_settled_total": 174, "games_since": {"2026-11-12T00:25:00Z": 87, "2026-12-05T00:00:00Z": 43, "2026-12-14T00:00:00Z": 17}, "games_trailing_14d": 30, "per_week_trailing_14d": 15.0}, "NFL|NFL_MONEYLINE": {"games_settled_total": 174, "games_since": {"2026-11-12T00:25:00Z": 87, "2026-12-05T00:00:00Z": 43, "2026-12-14T00:00:00Z": 17}, "games_trailing_14d": 30, "per_week_trailing_14d": 15.0}, "NFL|NFL_SPREAD": {"games_settled_total": 174, "games_since": {"2026-11-12T00:25:00Z": 87, "2026-12-05T00:00:00Z": 43, "2026-12-14T00:00:00Z": 17}, "games_trailing_14d": 30, "per_week_trailing_14d": 15.0}, "NFL|NFL_TEAM_TOTAL": {"games_settled_total": 174, "games_since": {"2026-11-12T00:25:00Z": 87, "2026-12-05T00:00:00Z": 43, "2026-12-14T00:00:00Z": 17}, "games_trailing_14d": 30, "per_week_trailing_14d": 15.0}}, "forward_starts": ["2026-11-12T00:25:00Z", "2026-12-05T00:00:00Z", "2026-12-14T00:00:00Z"], "mode": "counts_only", "peak_rss_mb": 17.5}

```
