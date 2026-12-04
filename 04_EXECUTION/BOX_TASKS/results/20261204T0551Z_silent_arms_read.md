# Box task `silent_arms_read` — 20261204T0551Z_silent_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0551Z_silent_arms_read.toml`
- note: W140.2 verify
- ran: 2026-12-04T05:52:26Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.pregame_shadow.silent_arms`

```
[IDLE   ] MLB game-market shadow: no games in the last 12h, nothing expected (last game 2026-10-29, none scheduled after)
[OK     ] NFL shadow: 1 game(s) started in the last 12h, rows written
[OK     ] NFL QB challenger shadow: 1 game(s) started in the last 12h, all served inside their T1 window (12-48h pre-start)
[OK     ] NFL passing-yards pre-kickoff snapshot (W81.3): 1 game(s) started in the last 12h, all served inside their T1 window (0-0.5h pre-start)
[OK     ] NHL shadow: 12 game(s) started in the last 12h, rows written
[OK     ] NBA engine v1 (EXP-044): 7 game(s) started in the last 12h, rows written
[OK     ] NBA engine v2 (EXP-044b): 7 game(s) started in the last 12h, rows written
[OK     ] NBA engine v3 (EXP-044c): 7 game(s) started in the last 12h, rows written
[IDLE   ] NBA preseason shadow: no games in the last 12h, nothing expected (last game 2026-10-17, none scheduled after)
[OK     ] NBA regular-season shadow: 3 game(s) started in the last 12h, rows written
[OK     ] NBA player points shadow: 3 game(s) started in the last 12h, rows written
[OK     ] NBA player points minutes+injury challenger (EXP-040): 3 game(s) started in the last 12h, rows written
[IDLE   ] T1 MLB paper pipeline: no games in the last 30h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] T4 MLB live: no games in the last 3h, nothing expected (last game 2026-10-29, none scheduled after)
[OK     ] NBA player props EXP-047: 7 game(s) started in the last 12h, rows written
[IDLE   ] NBA player props EXP-047-C1 (lineup-cross): no games in the last 12h, nothing expected (no games on the schedule (offseason or no slate))
[OK     ] NBA player props EXP-047-C2: 7 game(s) started in the last 12h, rows written
[OK     ] NBA player props EXP-047-S (shrunk means): 7 game(s) started in the last 12h, rows written
[OK     ] NBA player props EXP-047-PAM5 (archetype): 7 game(s) started in the last 12h, rows written
[OK     ] Ride/fade board (decisions): 20 game(s) started in the last 12h, rows written
[OK     ] Arm orders (demo forward test): 20 game(s) started in the last 12h, rows written
[OK     ] NBA combo pot-of-gold shadow (W126.4): 7 game(s) started in the last 12h, rows written
[OK     ] NBA combo RFQ demo execution (W130.3): 7 game(s) started in the last 12h, rows written
[IDLE   ] NHL in-play shadow pricer (W129.7): no games in the last 3h, nothing expected (no games on the schedule (offseason or no slate))
[OK     ] nba_player_box_2026: data/raw/nba/players_2026.json ok (1231 games)

```
