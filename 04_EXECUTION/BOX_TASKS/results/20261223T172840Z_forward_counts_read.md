# Box task `forward_counts_read` — 20261223T172840Z_forward_counts_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T172840Z_forward_counts_read.toml`
- note: GG-2169 check: hockey counted
- ran: 2026-12-23T17:29:30Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/forward_counts_read.py`

```
[mem-wait] waited 0s; MemAvailable=413MB floor=250MB max_wait=40s
{"asof": "2026-12-23T17:29:09Z", "families": {"NBA|NBA_GAME_TOTAL": {"games_settled_total": 433, "games_since": {"2026-11-12T00:25:00Z": 270, "2026-12-05T00:00:00Z": 108, "2026-12-14T00:00:00Z": 70}, "games_trailing_14d": 93, "per_week_trailing_14d": 46.5}, "NBA|NBA_MONEYLINE": {"games_settled_total": 433, "games_since": {"2026-11-12T00:25:00Z": 270, "2026-12-05T00:00:00Z": 108, "2026-12-14T00:00:00Z": 70}, "games_trailing_14d": 93, "per_week_trailing_14d": 46.5}, "NBA|NBA_SPREAD": {"games_settled_total": 433, "games_since": {"2026-11-12T00:25:00Z": 270, "2026-12-05T00:00:00Z": 108, "2026-12-14T00:00:00Z": 70}, "games_trailing_14d": 93, "per_week_trailing_14d": 46.5}, "NBA|NBA_TEAM_TOTAL": {"games_settled_total": 433, "games_since": {"2026-11-12T00:25:00Z": 270, "2026-12-05T00:00:00Z": 108, "2026-12-14T00:00:00Z": 70}, "games_trailing_14d": 93, "per_week_trailing_14d": 46.5}, "NFL|NFL_GAME_TOTAL": {"games_settled_total": 175, "games_since": {"2026-11-12T00:25:00Z": 88, "2026-12-05T00:00:00Z": 44, "2026-12-14T00:00:00Z": 18}, "games_trailing_14d": 31, "per_week_trailing_14d": 15.5}, "NFL|NFL_MONEYLINE": {"games_settled_total": 175, "games_since": {"2026-11-12T00:25:00Z": 88, "2026-12-05T00:00:00Z": 44, "2026-12-14T00:00:00Z": 18}, "games_trailing_14d": 31, "per_week_trailing_14d": 15.5}, "NFL|NFL_SPREAD": {"games_settled_total": 175, "games_since": {"2026-11-12T00:25:00Z": 88, "2026-12-05T00:00:00Z": 44, "2026-12-14T00:00:00Z": 18}, "games_trailing_14d": 31, "per_week_trailing_14d": 15.5}, "NFL|NFL_TEAM_TOTAL": {"games_settled_total": 175, "games_since": {"2026-11-12T00:25:00Z": 88, "2026-12-05T00:00:00Z": 44, "2026-12-14T00:00:00Z": 18}, "games_trailing_14d": 31, "per_week_trailing_14d": 15.5}}, "forward_starts": ["2026-11-12T00:25:00Z", "2026-12-05T00:00:00Z", "2026-12-14T00:00:00Z"], "mode": "counts_only", "peak_rss_mb": 17.5}

```
