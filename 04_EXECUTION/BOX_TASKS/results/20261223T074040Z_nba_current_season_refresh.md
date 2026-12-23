# Box task `nba_current_season_refresh` — 20261223T074040Z_nba_current_season_refresh

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T074040Z_nba_current_season_refresh.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:41:21Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 137
- command (allowlisted, scripts/box_tasks.py): `flock -n /tmp/nba_engine_live.lock systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.c1_signal_ingestion.nba_current_season; rc=$?; ls exp_output/NBA_EVENTS/raw/schedule exp_output/NBA_EVENTS/raw/espn_schedule exp_output/NBA_EVE`

```
[mem-wait] waited 0s; MemAvailable=602MB floor=250MB max_wait=40s
exp_output/NBA_EVENTS/raw/espn_schedule:
espn_schedule_2016.parquet
espn_schedule_2017.parquet
espn_schedule_2018.parquet
espn_schedule_2019.parquet
espn_schedule_2020.parquet
espn_schedule_2021.parquet
espn_schedule_2022.parquet
espn_schedule_2023.parquet
espn_schedule_2024.parquet
espn_schedule_2025.parquet
espn_schedule_2026.parquet
espn_schedule_2027.parquet

exp_output/NBA_EVENTS/raw/schedule:
schedule_2016.parquet
schedule_2017.parquet
schedule_2018.parquet
schedule_2019.parquet
schedule_2020.parquet
schedule_2021.parquet
schedule_2022.parquet
schedule_2023.parquet
schedule_2024.parquet
schedule_2025.parquet
schedule_2026.parquet

exp_output/NBA_EVENTS/raw/team_box:
team_box_2016.parquet
team_box_2017.parquet
team_box_2018.parquet
team_box_2019.parquet
team_box_2020.parquet
team_box_2021.parquet
team_box_2022.parquet
team_box_2023.parquet
team_box_2024.parquet
team_box_2025.parquet
team_box_2026.parquet

```
