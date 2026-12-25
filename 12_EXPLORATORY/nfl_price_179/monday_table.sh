#!/usr/bin/env bash
# W179.4: rebuild the Week 17 / Week 18 stakes table (W178.6). One command, run from anywhere in the repo:
#   bash 12_EXPLORATORY/nfl_price_179/monday_table.sh 2026-12-29     # the Tuesday after Monday night's game
# Pulls schedules, snaps and injuries from the free nflverse releases, then writes stakes_2026.json and TABLES_2026.md. Commit both.
set -euo pipefail
before="${1:?usage: monday_table.sh YYYY-MM-DD (the Tuesday)}"
cd "$(git rev-parse --show-toplevel)"
py="${PYTHON:-python3}"
PYTHONPATH=src "$py" -m prediction_market_bot.c1_signal_ingestion.nfl_event_store --only schedules snaps injuries --min-season 2026
PYTHONPATH=src:12_EXPLORATORY/nfl_season_stakes "$py" 12_EXPLORATORY/nfl_season_stakes/tables.py --results-before "$before"
git status --short 12_EXPLORATORY/nfl_season_stakes
