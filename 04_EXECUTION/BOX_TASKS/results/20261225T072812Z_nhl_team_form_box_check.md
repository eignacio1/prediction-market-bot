# Box task `nhl_team_form_box_check` — 20261225T072812Z_nhl_team_form_box_check

- request: `04_EXECUTION/BOX_TASKS/requests/20261225T072812Z_nhl_team_form_box_check.toml`
- note: SW-12: after wave 179 landed, read-only
- ran: 2026-12-25T07:28:58Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/nhl_team_form_box_check.py`

```
[mem-wait] waited 0s; MemAvailable=594MB floor=250MB max_wait=40s
{"store": "/opt/prediction-market-bot/exp_output/NHL_EVENTS", "seasons": [2025, 2026], "missing_files": [], "value_rows": 1069, "injury_files": 0, "newest_injury_file": null, "form_games": 600, "slate": "2026-12-26", "games": [{"home": "FLA", "away": "TBL", "margin": 0.3, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "BOS", "away": "NYI", "margin": -0.124, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "BUF", "away": "NJD", "margin": -0.379, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "MTL", "away": "TOR", "margin": -0.027, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "CAR", "away": "PIT", "margin": 0.386, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "NSH", "away": "DET", "margin": 0.339, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "MIN", "away": "WPG", "margin": -0.019, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "WSH", "away": "CBJ", "margin": 0.146, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "CGY", "away": "VAN", "margin": -0.159, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "LAK", "away": "UTA", "margin": 0.085, "total": 0.0, "why": "absences: no injury rows or no team state"}, {"home": "SJS", "away": "VGK", "margin": 0.083, "total": 0.0, "why": "absences: no injury rows or no team state"}], "peak_rss_mb": 162}

```
