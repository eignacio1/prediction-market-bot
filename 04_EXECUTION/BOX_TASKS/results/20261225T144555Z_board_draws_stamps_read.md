# Box task `board_draws_stamps_read` — 20261225T144555Z_board_draws_stamps_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T144555Z_board_draws_stamps_read.toml`
- note: SW-12: prove the approved prices were used
- ran: 2026-12-25T14:46:20Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=100M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/board_draws_stamps_read.py`

```
[mem-wait] waited 0s; MemAvailable=550MB floor=250MB max_wait=40s
{"sport": "nba", "game": "26DEC25DENGSW", "model_id": "nba_board_v4_pam_w160_2a", "as_of": "2026-12-25T14:32:18Z", "stamps": {"season_shifts": "not applied: who-plays did not build this game @ 2026-12-25T14:32:18+00:00"}}
{"sport": "nba", "game": "26DEC25MIABOS", "model_id": "nba_board_v4_pam_w160_2a", "as_of": "2026-12-25T14:32:18Z", "stamps": {"season_shifts": "not applied: who-plays did not build this game @ 2026-12-25T14:32:18+00:00"}}
{"sport": "nba", "game": "26DEC25OKCMIN", "model_id": "nba_board_v4_pam_w160_2a", "as_of": "2026-12-25T14:32:18Z", "stamps": {"season_shifts": "not applied: who-plays did not build this game @ 2026-12-25T14:32:18+00:00"}}
{"sport": "nba", "game": "26DEC25PHILAL", "model_id": "nba_board_v4_pam_w160_2a", "as_of": "2026-12-25T14:32:18Z", "stamps": {"season_shifts": "not applied: who-plays did not build this game @ 2026-12-25T14:32:18+00:00"}}
{"sport": "nba", "game": "26DEC25SASNYK", "model_id": "nba_board_v4_pam_w160_2a", "as_of": "2026-12-25T14:32:18Z", "stamps": {"season_shifts": "not applied: who-plays did not build this game @ 2026-12-25T14:32:18+00:00"}}
{"sport": "nfl", "game": "26DEC25BUFDEN", "model_id": "nfl_board_v3_players_v1", "as_of": "2026-12-25T14:30:26Z", "stamps": {}}
{"sport": "nfl", "game": "26DEC25GBCHI", "model_id": "nfl_board_v3_players_v1", "as_of": "2026-12-25T14:30:26Z", "stamps": {}}
{"sport": "nfl", "game": "26DEC25LARSEA", "model_id": "nfl_board_v3_players_v1", "as_of": "2026-12-25T14:30:26Z", "stamps": {}}
{"sport": "nhl", "game": "26DEC26CBJWSH", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': 0.1464, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'for"}}
{"sport": "nhl", "game": "26DEC26DETNSH", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': 0.3394, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'for"}}
{"sport": "nhl", "game": "26DEC26NJBUF", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': -0.3787, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'fo"}}
{"sport": "nhl", "game": "26DEC26NYIBOS", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': -0.1236, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'fo"}}
{"sport": "nhl", "game": "26DEC26PITCAR", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': 0.3862, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'for"}}
{"sport": "nhl", "game": "26DEC26TBFLA", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': 0.3004, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'for"}}
{"sport": "nhl", "game": "26DEC26TORMTL", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': -0.0267, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'fo"}}
{"sport": "nhl", "game": "26DEC26UTALA", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': 0.0848, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'for"}}
{"sport": "nhl", "game": "26DEC26VANCGY", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': -0.1594, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'fo"}}
{"sport": "nhl", "game": "26DEC26VGKSJ", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': 0.083, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'form"}}
{"sport": "nhl", "game": "26DEC26WPGMIN", "model_id": "nhl_engine_board_draws_v1", "as_of": "2026-12-25T14:32:38Z", "stamps": {"team_form": "{'source': 'team_form_nhl (event store + Muse nhl:injuries)', 'margin': -0.0191, 'total': 0.0, 'why': 'absences: no injury rows or no team state', 'parts': {'fo"}}
{"games": 19}

```
