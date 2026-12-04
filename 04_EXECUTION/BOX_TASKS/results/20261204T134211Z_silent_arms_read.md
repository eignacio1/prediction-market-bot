# Box task `silent_arms_read` — 20261204T134211Z_silent_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T134211Z_silent_arms_read.toml`
- note: SW-10 GREEN read #2
- ran: 2026-12-04T13:42:39Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.pregame_shadow.silent_arms`

```
[IDLE   ] MLB game-market shadow: no games in the last 12h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] NFL shadow: no games in the last 12h, nothing expected (next game 2026-12-06 18:00Z)
[IDLE   ] NFL QB challenger shadow: no games in the last 12h, nothing expected (next game 2026-12-06 18:00Z)
[IDLE   ] NFL passing-yards pre-kickoff snapshot (W81.3): no games in the last 12h, nothing expected (next game 2026-12-06 18:00Z)
[OK     ] NHL shadow: 3 game(s) started in the last 12h, rows written
[OK     ] NBA engine v1 (EXP-044): 3 game(s) started in the last 12h, rows written
[OK     ] NBA engine v2 (EXP-044b): 3 game(s) started in the last 12h, rows written
[OK     ] NBA engine v3 (EXP-044c): 3 game(s) started in the last 12h, rows written
[IDLE   ] NBA preseason shadow: no games in the last 12h, nothing expected (last game 2026-10-17, none scheduled after)
[OK     ] NBA regular-season shadow: 1 game(s) started in the last 12h, rows written
[OK     ] NBA player points shadow: 1 game(s) started in the last 12h, rows written
[OK     ] NBA player points minutes+injury challenger (EXP-040): 1 game(s) started in the last 12h, rows written
[IDLE   ] T1 MLB paper pipeline: no games in the last 30h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] T4 MLB live: no games in the last 3h, nothing expected (last game 2026-10-29, none scheduled after)
[OK     ] NBA player props EXP-047: 3 game(s) started in the last 12h, rows written
[IDLE   ] NBA player props EXP-047-C1 (lineup-cross): no games in the last 12h, nothing expected (no games on the schedule (offseason or no slate))
[OK     ] NBA player props EXP-047-C2: 3 game(s) started in the last 12h, rows written
[OK     ] NBA player props EXP-047-S (shrunk means): 3 game(s) started in the last 12h, rows written
[OK     ] NBA player props EXP-047-PAM5 (archetype): 3 game(s) started in the last 12h, rows written
[OK     ] Ride/fade board (decisions): 6 game(s) started in the last 12h, rows written
[OK     ] Arm orders (demo forward test): 6 game(s) started in the last 12h, rows written
[OK     ] NBA combo pot-of-gold shadow (W126.4): 3 game(s) started in the last 12h, rows written
[SILENT ] NBA combo RFQ demo execution (W130.3) is SILENT: 3 game(s) started in the last 12h but no rows for 19.2h (last row 2026-12-03 18:29Z)
[IDLE   ] NHL in-play shadow pricer (W129.7): no games in the last 3h, nothing expected (no games on the schedule (offseason or no slate))
[IDLE   ] NFL in-play shadow pricer (W130.1, probe added W140.1): no games in the last 3h, nothing expected (next game 2026-12-06 18:00Z)
[OK     ] nba_player_box_2026: data/raw/nba/players_2026.json ok (1231 games)

```
