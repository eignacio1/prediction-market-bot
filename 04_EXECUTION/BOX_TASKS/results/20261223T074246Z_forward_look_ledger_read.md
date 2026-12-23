# Box task `forward_look_ledger_read` — 20261223T074246Z_forward_look_ledger_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T074246Z_forward_look_ledger_read.toml`
- note: SW-12: verify GG-2169 fix
- ran: 2026-12-23T07:53:47Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=200M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/forward_look_ledger.py`

```
[mem-wait] waited 0s; MemAvailable=559MB floor=250MB max_wait=40s
# Forward look ledger, 2026-12-23
Games are counted; no price, probability, outcome or score is read.

| state | id | sport | start | need | next look | job | ledger | newest row | game nights | row nights | n | projected | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RED-SILENT | H-INPLAY-NFL-1 | NFL | 2026-11-06 | 40 | 2026-12-15 | run_nfl_inplay_shadow.py | data/shadow/nfl_inplay/[!p]*.jsonl | 2026-12-01T04:16Z | 23 | 4 | 14 | 14 | games on 2026-12-21, newest row 2026-12-01T04:16Z; look 2026-12-15 passed |
| NO-RECORDER | EXP-MLBSIM-001 | MLB | — | held-out 2026 report | — | - | - | - | 2353 | 0 | 0 | - | waits on none: a held-out 2026 report, no forward recorder |
| NO-RECORDER | EXP-NBAMATCHUP-001 | NBA | not started (flag OFF) | 238 | 2027-03-01 | - | - | - | 58 | 0 | 0 | 1335 | waits on the matchup flag (OFF) |
| NO-RECORDER | EXP-NBAMULTI-001 | NBA | not started (flag OFF) | 250 rows per leaf from 40 slate-days | at judged n | - | - | - | 58 | 0 | 0 | - | waits on PM_MULTIGAME_COMBO (OFF) |
| NO-RECORDER | EXP-NFLCOMBO-001 | NFL | not started (writer not installed) | 40 | 2027-11-16 at earliest | nfl_combo_shadow.py | exp_output/COMBO_SHADOW/NFL_SAME_GAME_COMBO*.jsonl | - | 703 | 0 | 0 | 285 | waits on installing nfl_combo_shadow.py |
| NO-RECORDER | EXP-NFLCOMBO-002 | NFL | not started (writer not installed) | 40 | 2027-11-16 at earliest | nfl_combo_shadow.py | exp_output/COMBO_SHADOW/NFL_SAME_GAME_COMBO*.jsonl | - | 703 | 0 | 0 | 285 | waits on installing nfl_combo_shadow.py |
| NO-RECORDER | EXP-NFLCOMBO-003 | NFL | not started (writer not installed) | 40 | 2027-11-16 at earliest | nfl_multigame_combo_shadow.py | exp_output/COMBO_SHADOW/NFL_MULTI*.jsonl | - | 703 | 0 | 0 | 285 | waits on installing nfl_multigame_combo_shadow.py |
| NO-RECORDER | EXP-NFLD1-001 | NFL | not started (flag OFF) | 595 | end of 2027 regular season (descriptive) | - | - | - | 703 | 0 | 0 | 285 | waits on PM_NFL_ENGINE_V3 (OFF) |
| NO-RECORDER | EXP-NFLINPLAY-003 | NFL | not started (switch OFF) | 40 | at judged n | - | - | - | 703 | 0 | 0 | 285 | waits on PM_NFL_INPLAY_ARITH_SOURCE=apisports (OFF) |
| NO-RECORDER | EXP-NHLINPLAY-003 | NHL | not started (built OFF) | 40 | at judged n | - | - | - | 250 | 0 | 0 | 1417 | waits on PM_NHL_INPLAY_FLOW (OFF) |
| NO-RECORDER | EXP-POTEVID-001 | NFL+NBA+NHL | not started (flag OFF) | 30 | at judged n | - | - | - | 871 | 0 | 0 | 3037 | waits on PM_POT_OF_GOLD (OFF) |
| NO-RECORDER | H-DEPTH-NBA-S7 | NBA | not started (splits flag OFF) | see PREREG | 2027-01-15 | - | - | - | 58 | 0 | 0 | - | waits on the splits flag (OFF) |
| NO-RECORDER | H-EXEC-5 | NFL+NBA+NHL | not started (challenger OFF) | 2,108 orders/arm (fill rate); 15,462 fills/arm (net) | — | - | - | - | 871 | 0 | 0 | - | waits on the H-EXEC-5 challenger (OFF) |
| NO-RECORDER | H-INPLAY-NFL-2 | NFL | not started (code ready) | 40 | at judged n | - | - | - | 703 | 0 | 0 | 285 | waits on PM_NFL_INPLAY_SOURCE=apisports / PM_NFL_INPLAY_TIMER |
| NO-RECORDER | H-PROPS-SHAPE-1 | NBA | not started (built OFF 12-21) | 184 | at judged n | - | - | - | 58 | 0 | 0 | 1335 | waits on props_shape_orders_install (built OFF 12-21) |
| UNREACHABLE | E12 | NHL | 2026-10-06 | 2500 | projected 2028-04, or not reached | run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T02:40Z | 76 | 78 | 556 | 1418 | projected 1418 (rate 14d) < needed 2500 |
| UNREACHABLE | EXP-041 | NFL | 2026-10-22 | 500 | at judged n | run_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:05Z | 30 | 54 | 132 | 172 | projected 172 (rate 14d) < needed 500 |
| UNREACHABLE | EXP-044b | NBA | 2026-10-28 | 1200 | 2027-01-31 | nba_engine.live_v2 | exp_output/NBA_ENGINE_LIVE_V2/rows.jsonl | 2026-12-23T02:32Z | 50 | 51 | 354 | 1101 | projected 1101 (rate 14d) < needed 1200 |
| UNREACHABLE | EXP-044c | NBA | 2026-10-30 | 1200 | 2027-01-31 | nba_engine.live_v3 | exp_output/NBA_ENGINE_LIVE_V3/rows.jsonl | 2026-12-23T02:33Z | 48 | 47 | 328 | 1075 | projected 1075 (rate 14d) < needed 1200 |
| UNREACHABLE | H-DEPTH-ARCH-1 | NBA | 2026-12-01 | 1073 | not in 2026-27 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 18 | 22 | 145 | 869 | projected 869 (rate 14d) < needed 1073 |
| UNREACHABLE | H-DEPTH-NFL-COV-1 | NFL | 2026-12-04 | 1073 | not in 2026-27 | run_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:05Z | 9 | 16 | 45 | 85 | projected 85 (rate 14d) < needed 1073 |
| UNREACHABLE | H-DEPTH-PAM-5 | NBA | 2026-11-28 | 1100 | end of 2026-27 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 21 | 25 | 167 | 891 | projected 891 (rate 14d) < needed 1100 |
| UNREACHABLE | H-DEPTH-PAM-7 | NBA | 2026-12-01 | 1073 | not in 2026-27 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 18 | 22 | 145 | 869 | projected 869 (rate 14d) < needed 1073 |
| UNREACHABLE | H-DEPTH-PAM-8 | NHL | 2026-11-30 | 1073 | not in 2026-27 | run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T02:40Z | 23 | 23 | 171 | 1033 | projected 1033 (rate 14d) < needed 1073 |
| UNREACHABLE | H-DEPTH-PAM-WR-1 | NFL | 2026-12-05 | 1073 | not in 2026-27 | run_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:05Z | 9 | 15 | 45 | 85 | projected 85 (rate 14d) < needed 1073 |
| PER-LEAF | H-DEPTH-NBA-S1..S5 | NBA | 2026-11-10 | 238 | 2027-05-22 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 38 | 43 | 294 | 1018 | projected 1018 games over ALL leaves; needs 238 in one |
| OK | BLEND-TEST | NBA | 2026-12-29 | 4 O'Brien-Fleming looks | 2026-12-29 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | DESK-WHEN | NFL+NBA+NHL | 2026-12-23 | see the three H-DESK rows | 2027-01-05 | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 0 | 0 | 16 | - |  |
| OK | E15 | MLB | 2027-03-01 | — | judged games begin 2027-03-01 | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | EXP-038 (+W111.1 addendum) | NFL+NBA | 2026-10-02 | 150 games per cell, then 400 / per cell, see each PREREG | at 150; second at 400 or 2027-01-31 / at judged n | run_pregame_shadow.py, run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 70 | 79 | 624 | - |  |
| OK | EXP-040 | NBA | 2026-10-12 | 300 player-games / 040: 300 player-games | at judged n | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW_EXP040/NBAMIN_*.jsonl | 2026-12-23T04:21Z | 58 | 64 | 438 | - |  |
| OK | EXP-043 | NFL+NBA+NHL | 2026-10-28 | H-B 7,535 games; H-A 284 and 61 / per cell, see PROOF_CALENDAR.md | 2027-01-31 | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 56 | 56 | 911 | - |  |
| OK | EXP-045 | NBA | 2026-10-20 | 165 | 2027-01-12 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 58 | 63 | 448 | 1172 |  |
| OK | EXP-047 | NBA | 2026-11-10 | per family, see PREREG | at judged n | run_nba_engine_props_shadow.py | exp_output/PREGAME_SHADOW_EXP047/*.jsonl | 2026-12-23T07:43Z | 38 | 40 | 274 | - |  |
| OK | EXP-MLBENGINE-SPLIT-2027 | MLB | 2027-03-01 | see PREREG | 2027-04-13 | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | EXP-NBACOMBO-002 | NBA | 2026-12-04 | 40 | at judged n | nba_combo_shadow.py | exp_output/COMBO_SHADOW/NBA_SAME_GAME*.jsonl | 2026-12-23T02:45Z | 15 | 18 | 113 | 860 |  |
| OK | EXP-NBAPROPS-001 | NBA | 2026-11-20 | — | — | run_nba_engine_props_shadow.py | exp_output/PREGAME_SHADOW_EXP047/*.jsonl | 2026-12-23T07:43Z | 28 | 32 | 218 | - |  |
| OK | EXP-NHLINPLAY-002 | NHL | 2026-12-05 | 40 | at judged n | nhl_inplay_shadow.py | data/shadow/nhl_inplay/*_T5.jsonl | 2026-12-23T05:20Z | 18 | 18 | 137 | 983 |  |
| OK | EXP-W117.1 | NFL+NBA+NHL | 2026-11-18 | 100 resolved orders and 20 games, per arm and option | at judged n (est. 2027-02-14) | run_ride_board.py | logs/ride_board/decisions*.jsonl, logs/arm_orders/orders.jsonl | 2026-12-23T07:45Z | 35 | 35 | 659 | - |  |
| OK | EXP-W119.1-NHL-GOALIE-ST | NHL | 2026-11-06 | 370 | — | run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T02:40Z | 45 | 47 | 338 | 1200 |  |
| OK | EXP-W119.3 | NFL+NBA+NHL | 2026-11-18 | 100 resolved orders and 20 games, per option | at judged n (est. 2027-02-14) | run_ride_board.py | logs/ride_board/decisions*.jsonl, logs/arm_orders/orders.jsonl | 2026-12-23T07:45Z | 35 | 35 | 659 | - |  |
| OK | H-DEPTH-NBA-S6 | NBA | 2026-12-04 | see PREREG (held-out bar) | 2027-01-15 | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 15 | 19 | 123 | - |  |
| OK | H-DEPTH-NFL-1 | NFL | 2026-11-06 | — | — | run_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:05Z | 23 | 41 | 103 | - |  |
| OK | H-DEPTH-NHL-1 | NHL | 2026-11-06 | 370 | — | run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T02:40Z | 45 | 47 | 338 | 1200 |  |
| OK | H-DEPTH-PAM-4 | NBA | 2026-27 games after freeze | see PREREG (n*) | at n* | run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 58 | 66 | 448 | - |  |
| OK | H-DEPTH-PAM-6 | NFL | 2026-27 games after freeze | 219 QB-games per leaf (2,626 total) | end of 2027 (descriptive) | run_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:05Z | 703 | 70 | 176 | - |  |
| OK | H-DESK-LATE-1 | NFL+NBA | 2026-12-23 | 229 | 2027-01-05 | run_pregame_shadow.py, run_nba_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:05Z | 0 | 0 | 9 | 939 |  |
| OK | H-DESK-LATE-MLB-1 | MLB | 2027-03-25 | 170 | 2027-04-27 | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | 2483 |  |
| OK | H-DESK-MID-1 | NFL+NBA+NHL | 2026-12-23 | 48 | 2027-01-05 | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 0 | 0 | 16 | 1829 |  |
| OK | H-EXEC-4 | NFL+NBA+NHL | 2026-11-20 | see amendment | after Look 3 (12-17: CONTINUE) | run_ride_board.py | logs/ride_board/decisions*.jsonl, logs/arm_orders/orders.jsonl | 2026-12-23T07:45Z | 33 | 33 | 629 | - |  |
| OK | H-INPLAY-NHL-1 | NHL | 12-04 (NHL in-play runner live) | 40 | at judged n | nhl_inplay_shadow.py | data/shadow/nhl_inplay/*.jsonl | 2026-12-23T06:58Z | 250 | 19 | 140 | 994 |  |
| OK | H-POOLED-1 | NFL+NBA+NHL | 2026-12-14 | 587 | first Tue on/after each of 5 look sizes | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 9 | 9 | 168 | 2149 |  |
| OK | H-ROUTER-2 | NFL+NBA+NHL | — | e-process, no fixed n | weekly | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 871 | 82 | 1202 | - |  |
| OK | L01 | MLB+NFL | 2027-03-25 | — | forward rows from ~2027-03-25 (MLB); NFL KXNFLTOTAL during the season | run_mlb_pregame_shadow.py, run_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | L02 | MLB | 2027-03-25 | — | MLB from ~2027-03-25 | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | LEAF-KEY-FAV-FWD | NFL+NBA+NHL | 2026-12-05 | 15 position-games per leaf and arm | at judged n | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 18 | 18 | 303 | - |  |
| OK | LEAF-MAP-V2-FWD | NFL+NBA+NHL | 2026-12-04 | 15 games per leaf | at judged n | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 19 | 19 | 309 | - |  |
| OK | LEAF-MAP-V2-FWD / POT | NFL+NBA+NHL | 2026-12-05 | 15 games per leaf | at judged n | run_pregame_shadow.py, run_nba_pregame_shadow.py, run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T06:11Z | 18 | 18 | 303 | - |  |
| OK | MLB-2027 | MLB | 2027 season | 10 held-out games per leaf | weekly in season | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-10-28T23:43Z | 2353 | 22 | 26 | - |  |
| OK | NHL-TOTALS | NHL | 2026-11-05 | — | — | run_nhl_shadow_staked.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | 2026-12-23T02:40Z | 46 | 47 | 349 | - |  |
| OK | R03 | MLB | 2027-03-25 | — | forward rows from ~2027-03-25 | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | R04 | MLB | 2027-03-25 | — | forward rows from ~2027-03-25 | run_mlb_pregame_shadow.py | exp_output/PREGAME_SHADOW/*_T*.jsonl, data/shadow/nhl/NHL_*.jsonl | - | 0 | 0 | 0 | - |  |
| OK | THIN-MARKET | NFL | 2026-10-20 | 60 | at judged n | thin_market_depth_capture.py, passyds_prekickoff_snapshot.py | exp_output/KALSHI_HISTORY/thin_capture/*.jsonl, exp_output/PREGAME_SHADOW_PASSYDS/*.jsonl | 2026-12-23T06:54Z | 30 | 63 | 145 | 184 |  |
| OK | W107.3 threshold | NBA | — | — | — | nba_engine.live_v3 | exp_output/NBA_ENGINE_LIVE_V3/rows.jsonl | 2026-12-23T02:33Z | 58 | 47 | 328 | - |  |
| OK | X04 | NFL | 2026-11-06 | — | post-fix rows (epoch 2026-11-06T01:03:42Z) | run_ride_board.py | logs/ride_board/decisions*.jsonl, logs/arm_orders/orders.jsonl | 2026-12-23T07:45Z | 23 | 40 | 120 | - |  |
| OK | X05 | NBA | 2026-11-06 | — | post-fix rows | run_ride_board.py | logs/ride_board/decisions*.jsonl, logs/arm_orders/orders.jsonl | 2026-12-23T07:45Z | 42 | 41 | 300 | - |  |

Counts: RED-UNREAD 0 · RED-SILENT 1 · RED-PAST 0 · NO-RECORDER 14 · UNREACHABLE 10 · PER-LEAF 1 · OK 40 · total 66 · silence unchecked (schedule unreadable) 0

[stderr]
installed checked against: box crontab · peak RSS MB 137.2

```
