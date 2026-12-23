# Box task `pooled_1_look_read` — 20261223T172157Z_pooled_1_look_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T172157Z_pooled_1_look_read.toml`
- note: H-POOLED-1 Look 1, due since 12-22 10:00Z under Amendment 1
- ran: 2026-12-23T17:22:59Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/pooled_1_look.py --look --looks-dir exp_output/POOLED_1/looks`

```
[mem-wait] waited 0s; MemAvailable=328MB floor=250MB max_wait=40s
{"F_utc": "2026-12-14T00:00:00Z", "boundary_crossed": false, "boundary_z": 4.23, "counts": {"games_in_cut": 118, "games_settled": 160, "games_settled_beyond_cut_not_scored": 42, "games_with_position": 160, "games_without_position": 0, "per_family": {"NBA": {"games": 70, "games_with_position": 70, "positions": 4971}, "NFL": {"games": 18, "games_with_position": 18, "positions": 1202}, "NHL": {"games": 72, "games_with_position": 72, "positions": 1776}}, "rows": {"before_F_dropped_unread": 156683, "lines": 182062, "other_family": 15373, "rows_kept": 10006}}, "hypothesis": "H-POOLED-1", "interval90_hi": -0.0014285540483161478, "interval90_lo": -0.08662649551654146, "last_game_start_in_cut_utc": "2026-12-20T23:00:00Z", "look": 1, "mean_net_per_contract": -0.04350396540381706, "n": 118, "not_here": "no per-leaf number, no RIDE / FADE / MOMENTUM net, no per-family mean; CLV is secondary and is not computed here", "opened_utc": "2026-12-22T10:00:00Z", "peak_rss_mb": 20.2, "prereg": "12_EXPLORATORY/pooled_forward_1/PREREG_POOLED_1.md", "read_at_utc": "2026-12-23T17:22:20Z", "sd_per_game": 0.2785149468070438, "smallest_net_80pct_power": 0.06371385699786275, "statistic": "pooled MODEL_FADE, equal-weight mean over games of the per-game mean net per contract after the exact taker fee, held to settlement", "z": -1.696763610341653}

```
