# Box task `silent_arms_read` — 20261204T230547Z_silent_arms_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T230547Z_silent_arms_read.toml`
- note: SW-10 Wave 143 close
- ran: 2026-12-04T23:08:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python -m prediction_market_bot.pregame_shadow.silent_arms`

```
[IDLE   ] MLB game-market shadow: no games in the last 12h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] NFL shadow: no games in the last 12h, nothing expected (next game 2026-12-06 18:00Z)
[IDLE   ] NFL QB challenger shadow: no games in the last 12h, nothing expected (next game 2026-12-06 18:00Z)
[IDLE   ] NFL engine v3 challenger shadow (EXP-NFLD1-001): no games in the last 12h, nothing expected (no games on the schedule (offseason or no slate))
[IDLE   ] NFL passing-yards pre-kickoff snapshot (W81.3): no games in the last 12h, nothing expected (next game 2026-12-06 18:00Z)
[IDLE   ] NHL shadow: no games in the last 12h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] NBA engine v1 (EXP-044): no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] NBA engine v2 (EXP-044b): no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] NBA engine v3 (EXP-044c): no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] NBA preseason shadow: no games in the last 12h, nothing expected (last game 2026-10-17, none scheduled after)
[IDLE   ] NBA regular-season shadow: no games in the last 12h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] NBA player points shadow: no games in the last 12h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] NBA player points minutes+injury challenger (EXP-040): no games in the last 12h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] T1 MLB paper pipeline: no games in the last 30h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] T4 MLB live: no games in the last 3h, nothing expected (last game 2026-10-29, none scheduled after)
[IDLE   ] NBA player props EXP-047: no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] NBA player props EXP-047-C1 (lineup-cross): no games in the last 12h, nothing expected (no games on the schedule (offseason or no slate))
[IDLE   ] NBA player props EXP-047-C2: no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] NBA player props EXP-047-S (shrunk means): no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] NBA player props EXP-047-PAM5 (archetype): no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[IDLE   ] Ride/fade board (decisions): no games in the last 12h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] Arm orders (demo forward test): no games in the last 12h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] NBA combo pot-of-gold shadow (W126.4): no games in the last 12h, nothing expected (next game 2026-12-05 05:00Z)
[OK     ] NBA combo RFQ demo execution (W130.3): the 2026-12-04 18:17Z run served 2 game(s) and wrote rows
[IDLE   ] NHL in-play shadow pricer (W129.7): no games in the last 3h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] NHL in-play T5 slice, final 5 min of regulation (W143.3, EXP-NHLINPLAY-002): no games in the last 6h, nothing expected (next game 2026-12-05 00:00Z)
[IDLE   ] NFL in-play shadow pricer (W130.1, probe added W140.1): no games in the last 3h, nothing expected (next game 2026-12-06 18:00Z)
[OK     ] nba_player_box_2026: data/raw/nba/players_2026.json ok (1231 games)

```
