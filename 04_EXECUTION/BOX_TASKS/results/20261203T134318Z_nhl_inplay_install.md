# Box task `nhl_inplay_install` — 20261203T134318Z_nhl_inplay_install

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T134318Z_nhl_inplay_install.toml`
- note: SW-10: operator approved 11-28 by name; box GREEN 12-03 (hourly minima since 05:12Z >= 253 MB, 0 OOM)
- ran: 2026-12-03T13:43:44Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/nhl_inplay_install.py install`

```
SURFACE BUDGET: RED (box HEAD c3354981, as of 2026-12-03T13:43:39Z)
REFUSED: Hard Rule 14 -- no new live component while the budget is RED. Red items:
  - SILENT ARM NBA player props EXP-047: NBA player props EXP-047 is SILENT: 2 game(s) started in the last 12h but no rows for 20.1h (last row 2026-12-02 17:39Z)
  - SILENT ARM NBA player props EXP-047-C2: NBA player props EXP-047-C2 is SILENT: 2 game(s) started in the last 12h but no rows for 21.1h (last row 2026-12-02 16:39Z)
  - SILENT ARM NBA player props EXP-047-S (shrunk means): NBA player props EXP-047-S (shrunk means) is SILENT: 2 game(s) started in the last 12h but no rows for 21.1h (last row 2026-12-02 16:39Z)
  - SILENT ARM NBA combo pot-of-gold shadow (W126.4): NBA combo pot-of-gold shadow (W126.4) is SILENT: 2 game(s) started in the last 12h but no rows for 34h (last row 2026-12-02 03:41Z)
  - SILENT ARM NBA combo RFQ demo execution (W130.3): NBA combo RFQ demo execution (W130.3) is SILENT: 2 game(s) started in the last 12h but no rows for 19.3h (last row 2026-12-02 18:26Z)

```
