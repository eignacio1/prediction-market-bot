# Box task `state_sizes_read` — 20261204T0725Z_state_sizes_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0725Z_state_sizes_read.toml`
- note: W141.6: sizes of the state files recurring readers load whole
- ran: 2026-12-04T07:25:28Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/state_sizes_read.py`

```
STATE FILES (non-ledger, not .jsonl/.gz) at or above the size floor, largest first:
     33.3 MB   83.5d old  logs/paper_portfolio_mlb_t4.rejected_positions_history.20260911T191230Z.json
     30.7 MB     32m old  exp_output/KALSHI_HISTORY/thin_capture/state.json
     30.7 MB   19.8h old  exp_output/FORWARD_TEST/demo_fill_forward_cache.json
     25.5 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2026.parquet
     25.3 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2019.parquet
     25.0 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2025.parquet
     24.9 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2023.parquet
     24.7 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2024.parquet
     24.7 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2016.parquet
     24.5 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2017.parquet
     24.5 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2022.parquet
     24.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2018.parquet
     21.5 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2021.parquet
     20.7 MB   49.1d old  exp_output/NBA_EVENTS/raw/pbp/pbp_2020.parquet
     19.8 MB   29.6d old  exp_output/MLB/mlb_feature_matrix.csv
     19.7 MB  125.5d old  exp_output/PHASE0_SURVEY/series_all.json
     19.5 MB  122.3d old  exp_output/PHASE0_SURVEY/markets_open_20260804T000153Z.json
     19.4 MB   94.3d old  logs/paper_portfolio_mlb_t4.pre_adr0055_d1d3_20260831T234430Z.json
     17.9 MB  122.3d old  exp_output/PHASE0_SURVEY/markets_open_20260803T233850Z.json
     15.9 MB  125.5d old  exp_output/PHASE0_SURVEY/markets_sample.json
     14.4 MB   98.3d old  logs/paper_portfolio_mlb_t4.pre_adr0055_d2_20260828T004224Z.json
     14.3 MB   98.3d old  logs/paper_portfolio_mlb_t4.pre_adr0055_d2_20260828T003247Z.json
     11.7 MB   64.2d old  exp_output/EXP-031-MKT-EFF-SURVEY/settlements/KXMLBHIT.json
      9.1 MB   36.2d old  logs/paper_portfolio_mlb_t4.json
      8.1 MB   17.9h old  exp_output/NHL_EVENTS/events_2025.parquet
      8.0 MB     44m old  data/raw/nba_props/box.json
      7.9 MB  186.2d old  exp_output/EXP-005/EXP-005_feature_matrix.csv
      7.4 MB   66.3d old  exp_output/T577_cohort_salvage/paper_portfolio_mlb_t4.LIVE.20260922.json
      5.6 MB    2.9d old  exp_output/EVIDENCE_WEEKLY/state.json
      5.2 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2025.parquet
      5.2 MB   17.9h old  exp_output/NHL_EVENTS/shifts_2025.parquet
      5.2 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2024.parquet
      5.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2026.parquet
      5.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2023.parquet
      5.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2022.parquet
      5.0 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2019.parquet
      4.9 MB    4.8d old  data/raw/nba/players_2026.json
      4.8 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2018.parquet
      4.7 MB  189.7d old  exp_output/EXP-001/EXP-001_feature_matrix.csv
      4.7 MB  189.7d old  exp_output/EXP-001-ablation-v10/EXP-001_feature_matrix.csv
      4.7 MB  189.7d old  exp_output/BACKTEST/EXP-002/EXP-002_feature_matrix.csv
      4.7 MB  189.7d old  exp_output/BACKTEST/EXP-003/EXP-003_feature_matrix.csv
      4.7 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2017.parquet
      4.6 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2016.parquet
      4.5 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2021.parquet
      4.4 MB   49.1d old  exp_output/NBA_EVENTS/raw/shots/shots_2020.parquet
      4.3 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2016.parquet
      4.3 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2026.parquet
      4.3 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2017.parquet
      4.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2025.parquet
      4.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2023.parquet
      4.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2019.parquet
      4.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2024.parquet
      4.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2022.parquet
      4.1 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2018.parquet
      3.8 MB   44.1d old  exp_output/FORWARD_TEST/w82_2/demo_fill_forward_cache.json
      3.8 MB   44.1d old  exp_output/FORWARD_TEST/w81_1/demo_fill_forward_cache.json
      3.7 MB  114.3d old  logs/paper_portfolio_mlb_t4.pre_t437_rederivation_20260812T001532Z.json
      3.6 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2021.parquet
      3.5 MB   49.1d old  exp_output/NBA_EVENTS/raw/possessions/possessions_2020.parquet

DIRECTORIES HOLDING >= 200 state files (one reader may open them all):
   11944 files    245.9 MB total     33.3 MB largest  logs
    7007 files     99.9 MB total     15.4 KB largest  data/raw/nhl/boxscore
     570 files     47.6 MB total    438.2 KB largest  12_EXPLORATORY/frozen_evidence_check/_cache/units91
    5907 files     11.6 MB total      9.6 KB largest  12_EXPLORATORY/frozen_evidence_check/_cache/settle
     654 files      5.6 MB total     63.2 KB largest  12_EXPLORATORY/20261012_nba_points_minutes/inj
     631 files      3.4 MB total     59.1 KB largest  04_EXECUTION/BOX_TASKS/results
     316 files      2.2 MB total      1.0 MB largest  11_MEMORY_HANDOFF
     614 files     51.0 KB total       256 B largest  04_EXECUTION/BOX_TASKS/requests

```
