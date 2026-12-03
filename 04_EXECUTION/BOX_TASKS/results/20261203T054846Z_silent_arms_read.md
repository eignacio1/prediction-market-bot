# Box task `silent_arms_read` — 20261203T054846Z_silent_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T054846Z_silent_arms_read.toml`
- note: SW-10 W138 close
- ran: 2026-12-03T05:49:13Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.pregame_shadow.silent_arms`

```
[IDLE   ] MLB game-market shadow: no games in the last 12h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] NFL shadow: no games in the last 12h, nothing expected (next game 2026-12-04 01:15Z)
[IDLE   ] NFL QB challenger shadow: no games in the last 12h, nothing expected (next game 2026-12-04 01:15Z)
[IDLE   ] NFL passing-yards pre-kickoff snapshot (W81.3): no games in the last 12h, nothing expected (next game 2026-12-04 01:15Z)
[OK     ] NHL shadow: 3 game(s) started in the last 12h, rows written
[OK     ] NBA engine v1 (EXP-044): 9 game(s) started in the last 12h, rows written
[OK     ] NBA engine v2 (EXP-044b): 9 game(s) started in the last 12h, rows written
[OK     ] NBA engine v3 (EXP-044c): 9 game(s) started in the last 12h, rows written
[IDLE   ] NBA preseason shadow: no games in the last 12h, nothing expected (last game 2026-10-17, none scheduled after)
[OK     ] NBA regular-season shadow: 11 game(s) started in the last 12h, rows written
[OK     ] NBA player points shadow: 11 game(s) started in the last 12h, rows written
[OK     ] NBA player points minutes+injury challenger (EXP-040): 11 game(s) started in the last 12h, rows written
[IDLE   ] T1 MLB paper pipeline: no games in the last 30h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] T4 MLB live: no games in the last 3h, nothing expected (last game 2026-10-29, none scheduled after)
[OK     ] NBA player props EXP-047: 9 game(s) started in the last 12h, rows written
[IDLE   ] NBA player props EXP-047-C1 (lineup-cross): no games in the last 12h, nothing expected (no games on the schedule (offseason or no slate))
[SILENT ] NBA player props EXP-047-C2 is SILENT: 9 game(s) started in the last 12h but no rows for 13.2h (last row 2026-12-02 16:39Z)
[SILENT ] NBA player props EXP-047-S (shrunk means) is SILENT: 9 game(s) started in the last 12h but no rows for 13.2h (last row 2026-12-02 16:39Z)
[OK     ] Ride/fade board (decisions): 12 game(s) started in the last 12h, rows written
[OK     ] Arm orders (demo forward test): 12 game(s) started in the last 12h, rows written
[SILENT ] NBA combo pot-of-gold shadow (W126.4) is SILENT: 9 game(s) started in the last 12h but no rows for 26.1h (last row 2026-12-02 03:41Z)
[OK     ] NBA combo RFQ demo execution (W130.3): 9 game(s) started in the last 12h, rows written
[IDLE   ] NHL in-play shadow pricer (W129.7): no games in the last 3h, nothing expected (no games on the schedule (offseason or no slate))
[OK     ] nba_player_box_2026: data/raw/nba/players_2026.json ok (1231 games)

```
