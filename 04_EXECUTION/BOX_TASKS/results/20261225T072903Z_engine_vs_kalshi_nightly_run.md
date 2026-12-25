# Box task `engine_vs_kalshi_nightly_run` — 20261225T072903Z_engine_vs_kalshi_nightly_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T072903Z_engine_vs_kalshi_nightly_run.toml`
- note: SW-12: after wave 179 landed, read-only
- ran: 2026-12-25T07:29:43Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PM_NBA_WHO_PLAYS=on PYTHONPATH=src:. venv/bin/python scripts/engine_vs_kalshi_nightly.py`

```
[mem-wait] waited 0s; MemAvailable=541MB floor=250MB max_wait=40s
NBA 2026-12-22: 0 of 3 games scored. Missing: DAL@GSW: no saved inputs (who-plays off, or the board was not built); DET@OKC: no saved inputs (who-plays off, or the board was not built); TOR@WAS: no saved inputs (who-plays off, or the board was not built).
NBA 2026-12-23: 0 of 15 games scored. Missing: CHA@ORL: no saved inputs (who-plays off, or the board was not built); CHI@MIA: no saved inputs (who-plays off, or the board was not built); CLE@WAS: no saved inputs (who-plays off, or the board was not built); DAL@SAC: no saved inputs (who-plays off, or the board was not built); DEN@LAL: no saved inputs (who-plays off, or the board was not built); DET@ATL: no saved inputs (who-plays off, or the board was not built); GSW@LAC: no saved inputs (who-plays off, or the board was not built); HOU@PHI: no saved inputs (who-plays off, or the board was not built); IND@PHX: no saved inputs (who-plays off, or the board was not built); MIN@MIL: no saved inputs (who-plays off, or the board was not built); OKC@NOP: no saved inputs (who-plays off, or the board was not built); POR@BOS: no saved inputs (who-plays off, or the board was not built); SAS@BKN: no saved inputs (who-plays off, or the board was not built); TOR@MEM: no saved inputs (who-plays off, or the board was not built); UTA@NYK: no saved inputs (who-plays off, or the board was not built).
{"event": "NBA_ENGINE_VS_KALSHI", "nights": ["2026-12-22", "2026-12-23"], "peak_mb": 71.0}

```
