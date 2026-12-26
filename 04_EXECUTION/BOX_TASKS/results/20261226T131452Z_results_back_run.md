# Box task `results_back_run` — 20261226T131452Z_results_back_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T131452Z_results_back_run.toml`
- note: W183.4: first lessons, after the crash fix
- ran: 2026-12-26T13:15:46Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/results_back.py`

```
[mem-wait] waited 0s; MemAvailable=515MB floor=250MB max_wait=40s
RUN {"judged": {"judged": 2402, "no_price": 1155}, "ledger": {"logged": 9726, "sealed": 2616, "settled": 4787, "unsettled": 2323}, "lessons": 104, "peak_mb": 84.5, "settle": {"already_settled": 4787, "api_calls": 0, "call_cap_hits": 0, "newly_settled": 0, "not_started": 2323, "sealed": 2616, "unsettled": 0}, "ts": "2026-12-26T13:15:45Z"}
TRUTH (Kalshi vs final score, differ of checked; NFL has no score file and is not checked) {"nba": {"checked": 345, "differ": 0, "examples": []}}
LINKS_ALL {"nba": {"information": {"games": 3, "rows": 65, "share": 0.017}, "information+game": {"games": 3, "rows": 215, "share": 0.175}, "price": {"games": 5, "rows": 515, "share": 0.362}, "unexplained": {"games": 5, "rows": 1054, "share": 0.445}}, "nfl": {"information": {"games": 1, "rows": 4, "share": 0.0}, "price": {"games": 4, "rows": 249, "share": 0.414}, "unexplained": {"games": 4, "rows": 300, "share": 0.586}}}
LINKS_LAST_WEEK {"nba": {"information": {"games": 3, "rows": 65, "share": 0.017}, "information+game": {"games": 3, "rows": 215, "share": 0.175}, "price": {"games": 5, "rows": 515, "share": 0.362}, "unexplained": {"games": 5, "rows": 1054, "share": 0.445}}, "nfl": {"information": {"games": 1, "rows": 4, "share": 0.0}, "price": {"games": 4, "rows": 249, "share": 0.414}, "unexplained": {"games": 4, "rows": 300, "share": 0.586}}}
EXAMPLE null
MOVES on 2026-12-25 from earlier nights' lessons: cell -> (move, se, games, lesson scope)
LN 0 did_not_play:shape+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 1 did_not_play:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 2 did_not_play:shape+nfl_board_v3_players_v1
LN 3 late_move:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 4 late_move:anchored+nfl_board_v3_players_v1
LN 5 late_move:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 6 ll_vs_mid:anchored+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 7 ll_vs_mid:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 8 ll_vs_mid:anchored+nfl_board_v3_players_v1
LN 9 ll_vs_mid:shape+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 10 ll_vs_mid:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 11 ll_vs_mid:shape+nfl_board_v3_players_v1
LN 12 price_error:anchored+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 13 price_error:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 14 price_error:anchored+nfl_board_v3_players_v1
LN 15 price_error:shape+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 16 price_error:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 17 price_error:shape+nfl_board_v3_players_v1
LR ["game",12,"nba","*","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",12,"nba","KXNBAGAME","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",12,"nba","KXNBATEAMTOTAL","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",12,"nba","KXNBATOTAL","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",13,"nba","*","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",13,"nba","KXNBAGAME","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",13,"nba","KXNBAGAME","T1",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATEAMTOTAL","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATEAMTOTAL","T1",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATOTAL","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATOTAL","T1",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",15,"nba","*","*",-0.02379,0.20054,4,"2026-12-26"]
LR ["game",15,"nba","KXNBAPRA","*",-0.02379,0.20054,4,"2026-12-26"]
LR ["game",16,"nba","*","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBA3PT","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBA3PT","T2",-0.02041,0.17511,2,"2026-12-26"]
LR ["game",16,"nba","KXNBAAST","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBAAST","T1",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBAPRA","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBAPRA","T1",-0.02041,0.17511,4,"2026-12-26"]
LR ["game",16,"nba","KXNBAPTS","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBAPTS","T1",-0.02041,0.17511,4,"2026-12-26"]
LR ["game",16,"nba","KXNBAREB","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",16,"nba","KXNBAREB","T1",-0.02041,0.17511,4,"2026-12-26"]
LR ["game",14,"nfl","*","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",14,"nfl","KXNFLGAME","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",14,"nfl","KXNFLGAME","T1",-0.16296,0.19231,3,"2026-12-26"]
LR ["game",14,"nfl","KXNFLTEAMTOTAL","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",14,"nfl","KXNFLTEAMTOTAL","T1",-0.16296,0.19231,3,"2026-12-26"]
LR ["game",14,"nfl","KXNFLTOTAL","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",14,"nfl","KXNFLTOTAL","T1",-0.16296,0.19231,3,"2026-12-26"]
LR ["game",17,"nfl","*","*",-0.11312,0.20625,4,"2026-12-26"]
LR ["game",17,"nfl","KXNFLPASSYDS","*",-0.11312,0.20625,4,"2026-12-26"]
LR ["game",17,"nfl","KXNFLRSHATT","*",-0.11312,0.20625,3,"2026-12-26"]
LR ["game",17,"nfl","KXNFLRSHYDS","*",-0.11312,0.20625,3,"2026-12-26"]
LR ["game",6,"nba","*","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",6,"nba","KXNBAGAME","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",6,"nba","KXNBATEAMTOTAL","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",6,"nba","KXNBATOTAL","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",7,"nba","*","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",7,"nba","KXNBAGAME","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",7,"nba","KXNBAGAME","T1",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",7,"nba","KXNBATEAMTOTAL","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",7,"nba","KXNBATEAMTOTAL","T1",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",7,"nba","KXNBATOTAL","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",7,"nba","KXNBATOTAL","T1",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",9,"nba","*","*",0.01364,0.02113,4,"2026-12-26"]
LR ["game",9,"nba","KXNBAPRA","*",0.01364,0.02113,4,"2026-12-26"]
LR ["game",10,"nba","*","*",0.00504,0.00435,5,"2026-12-26"]
LR ["game",10,"nba","KXNBA3PT","*",-0.0017,0.00192,5,"2026-12-26"]
LR ["game",10,"nba","KXNBA3PT","T2",-0.0017,0.00192,2,"2026-12-26"]
LR ["game",10,"nba","KXNBAAST","*",0.00378,0.00433,5,"2026-12-26"]
LR ["game",10,"nba","KXNBAAST","T1",0.00378,0.00433,5,"2026-12-26"]
LR ["game",10,"nba","KXNBAPRA","*",0.00521,0.00513,5,"2026-12-26"]
LR ["game",10,"nba","KXNBAPRA","T1",0.00521,0.00513,4,"2026-12-26"]
LR ["game",10,"nba","KXNBAPTS","*",0.00591,0.00497,5,"2026-12-26"]
LR ["game",10,"nba","KXNBAPTS","T1",0.00591,0.00497,4,"2026-12-26"]
LR ["game",10,"nba","KXNBAREB","*",0.0033,0.004,5,"2026-12-26"]
LR ["game",10,"nba","KXNBAREB","T1",0.0033,0.004,4,"2026-12-26"]
LR ["game",8,"nfl","*","*",-0.00659,0.00517,4,"2026-12-26"]
LR ["game",8,"nfl","KXNFLGAME","*",-0.00014,0.00207,4,"2026-12-26"]
LR ["game",8,"nfl","KXNFLGAME","T1",-0.00014,0.00207,3,"2026-12-26"]
LR ["game",8,"nfl","KXNFLTEAMTOTAL","*",-0.00946,0.00426,4,"2026-12-26"]
LR ["game",8,"nfl","KXNFLTEAMTOTAL","T1",-0.00946,0.00426,3,"2026-12-26"]
LR ["game",8,"nfl","KXNFLTOTAL","*",-0.00424,0.00563,4,"2026-12-26"]
LR ["game",8,"nfl","KXNFLTOTAL","T1",-0.00424,0.00563,3,"2026-12-26"]
LR ["game",11,"nfl","*","*",0.02431,0.01329,4,"2026-12-26"]
LR ["game",11,"nfl","KXNFLPASSYDS","*",0.01925,0.01116,4,"2026-12-26"]
LR ["game",11,"nfl","KXNFLRSHATT","*",0.01631,0.01376,3,"2026-12-26"]
LR ["game",11,"nfl","KXNFLRSHYDS","*",0.03219,0.01351,3,"2026-12-26"]
LR ["information",0,"nba","*","*",0.0438,0.10232,4,"2026-12-26"]
LR ["information",0,"nba","KXNBAPRA","*",0.0438,0.10232,4,"2026-12-26"]
LR ["information",1,"nba","*","*",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBA3PT","*",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBA3PT","T2",0.033,0.07989,2,"2026-12-26"]
LR ["information",1,"nba","KXNBAAST","*",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBAAST","T1",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBAPRA","*",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBAPRA","T1",0.033,0.07989,4,"2026-12-26"]
LR ["information",1,"nba","KXNBAPTS","*",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBAPTS","T1",0.033,0.07989,4,"2026-12-26"]
LR ["information",1,"nba","KXNBAREB","*",0.033,0.07989,5,"2026-12-26"]
LR ["information",1,"nba","KXNBAREB","T1",0.033,0.07989,4,"2026-12-26"]
LR ["information",2,"nfl","*","*",0.01117,0.05256,4,"2026-12-26"]
LR ["information",2,"nfl","KXNFLPASSYDS","*",0.01117,0.05256,4,"2026-12-26"]
LR ["information",2,"nfl","KXNFLRSHATT","*",0.01117,0.05256,3,"2026-12-26"]
LR ["information",2,"nfl","KXNFLRSHYDS","*",0.01117,0.05256,3,"2026-12-26"]
LR ["information",3,"nba","*","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",3,"nba","KXNBAGAME","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",3,"nba","KXNBAGAME","T1",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",3,"nba","KXNBATEAMTOTAL","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",3,"nba","KXNBATEAMTOTAL","T1",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",3,"nba","KXNBATOTAL","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",3,"nba","KXNBATOTAL","T1",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","*","*",-0.00261,0.20493,4,"2026-12-26"]
LR ["information",5,"nba","KXNBAPRA","*",-0.00261,0.20493,4,"2026-12-26"]
LR ["information",5,"nba","KXNBAPRA","T1",-0.00261,0.20493,4,"2026-12-26"]
LR ["information",4,"nfl","*","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",4,"nfl","KXNFLGAME","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",4,"nfl","KXNFLGAME","T1",0.00015,0.19231,3,"2026-12-26"]
LR ["information",4,"nfl","KXNFLTEAMTOTAL","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",4,"nfl","KXNFLTEAMTOTAL","T1",0.00015,0.19231,3,"2026-12-26"]
LR ["information",4,"nfl","KXNFLTOTAL","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",4,"nfl","KXNFLTOTAL","T1",0.00015,0.19231,3,"2026-12-26"]

```
