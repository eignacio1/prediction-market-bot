# Box task `silent_arms_read` — 20261226T063452Z_silent_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T063452Z_silent_arms_read.toml`
- note: review: NBA game lines and points stopped 12-24 03:14Z
- ran: 2026-12-26T06:35:27Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.pregame_shadow.silent_arms`

```
[mem-wait] waited 0s; MemAvailable=562MB floor=250MB max_wait=40s
[IDLE   ] MLB game-market shadow: no games in the last 12h, nothing expected (last game 2026-10-29, none scheduled after)
[OK     ] NFL shadow: 2 game(s) started in the last 12h, rows written
[OK     ] NFL QB challenger shadow: 2 game(s) started in the last 12h, all served inside their T1 window (12-48h pre-start)
[OK     ] NFL engine v3 challenger shadow (EXP-NFLD1-001): 2 game(s) started in the last 12h, all served inside their T1 window (12-48h pre-start)
[OK     ] NFL passing-yards pre-kickoff snapshot (W81.3): 2 game(s) started in the last 12h, all served inside their T1 window (0-0.5h pre-start)
[IDLE   ] NHL shadow: no games in the last 12h, nothing expected (next game 2026-12-26 23:00Z)
[OK     ] NBA engine v1 (EXP-044): 4 game(s) started in the last 12h, rows written
[OK     ] NBA engine v2 (EXP-044b): 4 game(s) started in the last 12h, rows written
[OK     ] NBA engine v3 (EXP-044c): 4 game(s) started in the last 12h, rows written
[IDLE   ] NBA preseason shadow: no games in the last 12h, nothing expected (last game 2026-10-17, none scheduled after)
[IDLE   ] NBA regular-season shadow: no games in the last 12h, nothing expected (last game 2026-12-24, none scheduled after)
[IDLE   ] NBA player points shadow: no games in the last 12h, nothing expected (last game 2026-12-24, none scheduled after)
[IDLE   ] NBA player points minutes+injury challenger (EXP-040): no games in the last 12h, nothing expected (last game 2026-12-24, none scheduled after)
[IDLE   ] T1 MLB paper pipeline: no games in the last 30h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] T4 MLB live: no games in the last 3h, nothing expected (last game 2026-10-29, none scheduled after)
[OK     ] NBA player props EXP-047: 4 game(s) started in the last 12h, rows written
[IDLE   ] NBA player props EXP-047-C1 (lineup-cross): no games in the last 12h, nothing expected (no games on the schedule (offseason or no slate))
[OK     ] NBA player props EXP-047-C2: 4 game(s) started in the last 12h, rows written
[OK     ] NBA player props EXP-047-S (shrunk means): 4 game(s) started in the last 12h, rows written
[OK     ] NBA player props EXP-047-PAM5 (archetype): 4 game(s) started in the last 12h, rows written
[OK     ] Ride/fade board (decisions): 6 game(s) started in the last 12h, rows written
[OK     ] Arm orders (demo forward test): 6 game(s) started in the last 12h, rows written
[OK     ] NBA combo pot-of-gold shadow (W126.4): 4 game(s) started in the last 12h, rows written
[OK     ] NBA combo RFQ demo execution (W130.3): the 2026-12-25 18:17Z run served 9 game(s) and wrote rows
[IDLE   ] NHL in-play shadow pricer (W129.7): no games in the last 3h, nothing expected (next game 2026-12-26 23:00Z)
[IDLE   ] NHL in-play T5 slice, final 5 min of regulation (W143.3, EXP-NHLINPLAY-002): no games in the last 6h, nothing expected (next game 2026-12-26 23:00Z)
[IDLE   ] NFL in-play shadow pricer (W130.1, probe added W140.1): no games in the last 3h, nothing expected (next game 2026-12-26 21:30Z)
[OK     ] nba_player_box_2026: data/raw/nba/players_2026.json ok (1344 games)

```
