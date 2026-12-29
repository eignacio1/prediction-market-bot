# Box task `results_back_run` — 20261229T080547Z_results_back_run

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T080547Z_results_back_run.toml`
- note: Second try: first lost its connection at 07:54Z; settled rows are saved, so this resumes
- ran: 2026-12-29T08:14:40Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=250M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/results_back.py`

```
[mem-wait] waited 0s; MemAvailable=618MB floor=250MB max_wait=40s
RUN {"judged": {"judged": 7102, "no_price": 3238}, "ledger": {"logged": 24881, "sealed": 6756, "settled": 14783, "unsettled": 3342}, "lessons": 229, "peak_mb": 99.4, "settle": {"already_settled": 11049, "api_calls": 3000, "call_cap_hits": 1887, "newly_settled": 3734, "not_started": 1455, "sealed": 6756, "unsettled": 1887}, "ts": "2026-12-29T08:14:40Z"}
TRUTH (Kalshi vs final score, differ of checked; NFL has no score file and is not checked) {"nba": {"checked": 1725, "differ": 0, "examples": []}, "nhl": {"checked": 378, "differ": 0, "examples": []}}
LINKS_ALL {"nba": {"information": {"games": 6, "rows": 84, "share": 0.014}, "information+game": {"games": 12, "rows": 676, "share": 0.282}, "price": {"games": 23, "rows": 1194, "share": 0.314}, "unexplained": {"games": 24, "rows": 1629, "share": 0.391}}, "nfl": {"information": {"games": 1, "rows": 4, "share": 0.0}, "price": {"games": 15, "rows": 1244, "share": 0.483}, "unexplained": {"games": 15, "rows": 1806, "share": 0.517}}, "nhl": {"price": {"games": 18, "rows": 250, "share": 0.523}, "unexplained": {"games": 18, "rows": 215, "share": 0.477}}}
LINKS_LAST_WEEK {"nba": {"information": {"games": 6, "rows": 84, "share": 0.014}, "information+game": {"games": 12, "rows": 676, "share": 0.282}, "price": {"games": 23, "rows": 1194, "share": 0.314}, "unexplained": {"games": 24, "rows": 1629, "share": 0.391}}, "nfl": {"information": {"games": 1, "rows": 4, "share": 0.0}, "price": {"games": 15, "rows": 1244, "share": 0.483}, "unexplained": {"games": 15, "rows": 1806, "share": 0.517}}, "nhl": {"price": {"games": 18, "rows": 250, "share": 0.523}, "unexplained": {"games": 18, "rows": 215, "share": 0.477}}}
EXAMPLE {"after": 0.2698, "before": 0.3226, "mid": 0.33, "result": 0.0, "ticker": "KXNBAGAME-26DEC27ATLSAS-ATL"}
MOVES on 2026-12-27 from earlier nights' lessons: cell -> (move, se, games, lesson scope)
MOVE nba KXNBAGAME T1 (-0.0527, 0.1446, 7, 'nba/KXNBAGAME/T1')
MOVE nba KXNBATEAMTOTAL T1 (-0.0527, 0.1446, 7, 'nba/KXNBATEAMTOTAL/T1')
MOVE nba KXNBATOTAL T1 (-0.0527, 0.1446, 7, 'nba/KXNBATOTAL/T1')
MOVE nfl KXNFLGAME * (-0.0105, 0.2678, 2, 'nfl/KXNFLGAME/*')
MOVE nfl KXNFLGAME T1 (-0.0105, 0.2678, 2, 'nfl/KXNFLGAME/T1')
MOVE nfl KXNFLPASSCOMP * (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLPASSCOMP T2 (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLPASSYDS * (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLPASSYDS T1 (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLREC * (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLREC T2 (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLRECYDS * (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLRECYDS T2 (0.0097, 0.27, 2, 'nfl/*/*')
MOVE nfl KXNFLTEAMTOTAL * (-0.0105, 0.2678, 2, 'nfl/KXNFLTEAMTOTAL/*')
MOVE nfl KXNFLTEAMTOTAL T1 (-0.0105, 0.2678, 2, 'nfl/KXNFLTEAMTOTAL/T1')
MOVE nfl KXNFLTOTAL * (-0.0105, 0.2678, 2, 'nfl/KXNFLTOTAL/*')
MOVE nfl KXNFLTOTAL T1 (-0.0105, 0.2678, 2, 'nfl/KXNFLTOTAL/T1')
MOVE nfl KXNFLWINMARGIN * (-0.0105, 0.2678, 2, 'nfl/*/*')
MOVE nfl KXNFLWINMARGIN T2 (-0.0105, 0.2678, 2, 'nfl/*/*')
MOVE nhl KXNHL1PTOTAL T1 (-0.0223, 0.1246, 11, 'nhl/KXNHL1PTOTAL/T1')
MOVE nhl KXNHLGAME T1 (-0.0223, 0.1246, 11, 'nhl/KXNHLGAME/*')
MOVE nhl KXNHLTEAMTOTAL T1 (-0.0223, 0.1246, 11, 'nhl/KXNHLTEAMTOTAL/T1')
MOVE nhl KXNHLTOTAL T1 (-0.0223, 0.1246, 11, 'nhl/KXNHLTOTAL/*')
LN 0 did_not_play:shape+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 1 did_not_play:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 2 did_not_play:shape+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 3 did_not_play:shape+nfl_board_v3_players_usage_v1_mc1
LN 4 did_not_play:shape+nfl_board_v3_players_v1
LN 5 late_move:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 6 late_move:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 7 late_move:anchored+nfl_board_v3_players_usage_v1_mc1
LN 8 late_move:anchored+nfl_board_v3_players_v1
LN 9 late_move:anchored+nhl_engine_board_draws_v1
LN 10 late_move:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 11 late_move:shape+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 12 ll_vs_mid:anchored+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 13 ll_vs_mid:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 14 ll_vs_mid:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 15 ll_vs_mid:anchored+nfl_board_v3_players_usage_v1_mc1
LN 16 ll_vs_mid:anchored+nfl_board_v3_players_v1
LN 17 ll_vs_mid:anchored+nhl_engine_board_draws_v1
LN 18 ll_vs_mid:shape+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 19 ll_vs_mid:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 20 ll_vs_mid:shape+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 21 ll_vs_mid:shape+nfl_board_v3_players_usage_v1_mc1
LN 22 ll_vs_mid:shape+nfl_board_v3_players_v1
LN 23 price_error:anchored+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 24 price_error:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 25 price_error:anchored+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 26 price_error:anchored+nfl_board_v3_players_usage_v1_mc1
LN 27 price_error:anchored+nfl_board_v3_players_v1
LN 28 price_error:anchored+nhl_engine_board_draws_v1
LN 29 price_error:shape+nba_board_v4_pam_w160_2a+e00875f+v4+shifts
LN 30 price_error:shape+nba_board_v4_pam_w160_2a+e598fe8+v4
LN 31 price_error:shape+nba_board_v4_pam_w160_2a+e598fe8+v4+follow_game_v1
LN 32 price_error:shape+nfl_board_v3_players_usage_v1_mc1
LN 33 price_error:shape+nfl_board_v3_players_v1
LR ["game",23,"nba","*","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",23,"nba","KXNBAGAME","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",23,"nba","KXNBATEAMTOTAL","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",23,"nba","KXNBATOTAL","*",-0.04806,0.19856,4,"2026-12-26"]
LR ["game",24,"nba","*","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",24,"nba","KXNBAGAME","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",24,"nba","KXNBAGAME","T1",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",24,"nba","KXNBATEAMTOTAL","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",24,"nba","KXNBATEAMTOTAL","T1",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",24,"nba","KXNBATOTAL","*",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",24,"nba","KXNBATOTAL","T1",-0.12393,0.17998,5,"2026-12-26"]
LR ["game",25,"nba","*","*",-0.03152,0.09052,20,"2026-12-28"]
LR ["game",25,"nba","KXNBAGAME","*",-0.03152,0.09052,20,"2026-12-28"]
LR ["game",25,"nba","KXNBAGAME","T1",-0.03152,0.09052,19,"2026-12-28"]
LR ["game",25,"nba","KXNBATEAMTOTAL","*",-0.03152,0.09052,20,"2026-12-28"]
LR ["game",25,"nba","KXNBATEAMTOTAL","T1",-0.03152,0.09052,19,"2026-12-28"]
LR ["game",25,"nba","KXNBATOTAL","*",-0.03152,0.09052,20,"2026-12-28"]
LR ["game",25,"nba","KXNBATOTAL","T1",-0.03152,0.09052,19,"2026-12-28"]
LR ["game",29,"nba","*","*",-0.02379,0.20054,4,"2026-12-26"]
LR ["game",29,"nba","KXNBAPRA","*",-0.02379,0.20054,4,"2026-12-26"]
LR ["game",30,"nba","*","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBA3PT","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBA3PT","T2",-0.02041,0.17511,2,"2026-12-26"]
LR ["game",30,"nba","KXNBAAST","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBAAST","T1",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBAPRA","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBAPRA","T1",-0.02041,0.17511,4,"2026-12-26"]
LR ["game",30,"nba","KXNBAPTS","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBAPTS","T1",-0.02041,0.17511,4,"2026-12-26"]
LR ["game",30,"nba","KXNBAREB","*",-0.02041,0.17511,5,"2026-12-26"]
LR ["game",30,"nba","KXNBAREB","T1",-0.02041,0.17511,4,"2026-12-26"]
LR ["game",31,"nba","*","*",0.01002,0.13439,8,"2026-12-27"]
LR ["game",31,"nba","KXNBAAST","*",0.01002,0.13439,8,"2026-12-27"]
LR ["game",31,"nba","KXNBAAST","T1",0.01002,0.13439,3,"2026-12-27"]
LR ["game",26,"nfl","*","*",-0.08389,0.11542,11,"2026-12-28"]
LR ["game",26,"nfl","KXNFLGAME","*",-0.08389,0.11542,11,"2026-12-28"]
LR ["game",26,"nfl","KXNFLGAME","T1",-0.08389,0.11542,5,"2026-12-28"]
LR ["game",26,"nfl","KXNFLTEAMTOTAL","*",-0.08389,0.11542,11,"2026-12-28"]
LR ["game",26,"nfl","KXNFLTEAMTOTAL","T1",-0.08389,0.11542,5,"2026-12-28"]
LR ["game",26,"nfl","KXNFLTOTAL","*",-0.08389,0.11542,11,"2026-12-28"]
LR ["game",26,"nfl","KXNFLTOTAL","T1",-0.08389,0.11542,5,"2026-12-28"]
LR ["game",26,"nfl","KXNFLWINMARGIN","*",-0.08389,0.11542,9,"2026-12-28"]
LR ["game",26,"nfl","KXNFLWINMARGIN","T2",-0.08389,0.11542,2,"2026-12-28"]
LR ["game",27,"nfl","*","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",27,"nfl","KXNFLGAME","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",27,"nfl","KXNFLGAME","T1",-0.16296,0.19231,3,"2026-12-26"]
LR ["game",27,"nfl","KXNFLTEAMTOTAL","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",27,"nfl","KXNFLTEAMTOTAL","T1",-0.16296,0.19231,3,"2026-12-26"]
LR ["game",27,"nfl","KXNFLTOTAL","*",-0.16296,0.19231,4,"2026-12-26"]
LR ["game",27,"nfl","KXNFLTOTAL","T1",-0.16296,0.19231,3,"2026-12-26"]
LR ["game",32,"nfl","*","*",-0.04315,0.11601,11,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSCOMP","*",-0.04315,0.11601,9,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSCOMP","T2",-0.04315,0.11601,2,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSINT","*",-0.04315,0.11601,2,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSTDS","*",-0.04315,0.11601,2,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSTDS","T1",-0.04315,0.11601,2,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSYDS","*",-0.04315,0.11601,9,"2026-12-28"]
LR ["game",32,"nfl","KXNFLPASSYDS","T1",-0.04315,0.11601,3,"2026-12-28"]
LR ["game",32,"nfl","KXNFLREC","*",-0.04315,0.11601,9,"2026-12-28"]
LR ["game",32,"nfl","KXNFLREC","T2",-0.04315,0.11601,2,"2026-12-28"]
LR ["game",32,"nfl","KXNFLRECYDS","*",-0.04315,0.11601,9,"2026-12-28"]
LR ["game",32,"nfl","KXNFLRECYDS","T2",-0.04315,0.11601,2,"2026-12-28"]
LR ["game",33,"nfl","*","*",-0.11312,0.20625,4,"2026-12-26"]
LR ["game",33,"nfl","KXNFLPASSYDS","*",-0.11312,0.20625,4,"2026-12-26"]
LR ["game",33,"nfl","KXNFLRSHATT","*",-0.11312,0.20625,3,"2026-12-26"]
LR ["game",33,"nfl","KXNFLRSHYDS","*",-0.11312,0.20625,3,"2026-12-26"]
LR ["game",28,"nhl","*","*",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHL1PTOTAL","*",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHL1PTOTAL","T1",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHL3PTOTAL","*",-0.04313,0.09714,11,"2026-12-28"]
LR ["game",28,"nhl","KXNHL3PTOTAL","T1",-0.04313,0.09714,11,"2026-12-28"]
LR ["game",28,"nhl","KXNHLGAME","*",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHLGAME","T1",-0.04313,0.09714,7,"2026-12-28"]
LR ["game",28,"nhl","KXNHLTEAMTOTAL","*",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHLTEAMTOTAL","T1",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHLTOTAL","*",-0.04313,0.09714,18,"2026-12-28"]
LR ["game",28,"nhl","KXNHLTOTAL","T1",-0.04313,0.09714,7,"2026-12-28"]
LR ["game",12,"nba","*","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",12,"nba","KXNBAGAME","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",12,"nba","KXNBATEAMTOTAL","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",12,"nba","KXNBATOTAL","*",-0.00629,0.01504,4,"2026-12-26"]
LR ["game",13,"nba","*","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",13,"nba","KXNBAGAME","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",13,"nba","KXNBAGAME","T1",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATEAMTOTAL","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATEAMTOTAL","T1",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATOTAL","*",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",13,"nba","KXNBATOTAL","T1",-0.00189,0.01864,5,"2026-12-26"]
LR ["game",14,"nba","*","*",0.00082,0.00779,20,"2026-12-28"]
LR ["game",14,"nba","KXNBAGAME","*",-0.00231,0.00434,20,"2026-12-28"]
LR ["game",14,"nba","KXNBAGAME","T1",-0.00231,0.00434,19,"2026-12-28"]
LR ["game",14,"nba","KXNBATEAMTOTAL","*",0.00033,0.00756,20,"2026-12-28"]
LR ["game",14,"nba","KXNBATEAMTOTAL","T1",0.00033,0.00756,19,"2026-12-28"]
LR ["game",14,"nba","KXNBATOTAL","*",0.00147,0.0076,20,"2026-12-28"]
LR ["game",14,"nba","KXNBATOTAL","T1",0.00147,0.0076,19,"2026-12-28"]
LR ["game",18,"nba","*","*",0.01364,0.02113,4,"2026-12-26"]
LR ["game",18,"nba","KXNBAPRA","*",0.01364,0.02113,4,"2026-12-26"]
LR ["game",19,"nba","*","*",0.00504,0.00435,5,"2026-12-26"]
LR ["game",19,"nba","KXNBA3PT","*",-0.0017,0.00192,5,"2026-12-26"]
LR ["game",19,"nba","KXNBA3PT","T2",-0.0017,0.00192,2,"2026-12-26"]
LR ["game",19,"nba","KXNBAAST","*",0.00378,0.00433,5,"2026-12-26"]
LR ["game",19,"nba","KXNBAAST","T1",0.00378,0.00433,5,"2026-12-26"]
LR ["game",19,"nba","KXNBAPRA","*",0.00521,0.00513,5,"2026-12-26"]
LR ["game",19,"nba","KXNBAPRA","T1",0.00521,0.00513,4,"2026-12-26"]
LR ["game",19,"nba","KXNBAPTS","*",0.00591,0.00497,5,"2026-12-26"]
LR ["game",19,"nba","KXNBAPTS","T1",0.00591,0.00497,4,"2026-12-26"]
LR ["game",19,"nba","KXNBAREB","*",0.0033,0.004,5,"2026-12-26"]
LR ["game",19,"nba","KXNBAREB","T1",0.0033,0.004,4,"2026-12-26"]
LR ["game",20,"nba","*","*",-0.00053,0.00173,8,"2026-12-27"]
LR ["game",20,"nba","KXNBAAST","*",-0.00053,0.00173,8,"2026-12-27"]
LR ["game",20,"nba","KXNBAAST","T1",-0.00053,0.00173,3,"2026-12-27"]
LR ["game",15,"nfl","*","*",-0.00359,0.00879,11,"2026-12-28"]
LR ["game",15,"nfl","KXNFLGAME","*",-0.00359,0.00879,11,"2026-12-28"]
LR ["game",15,"nfl","KXNFLGAME","T1",-0.00359,0.00879,5,"2026-12-28"]
LR ["game",15,"nfl","KXNFLTEAMTOTAL","*",-0.00359,0.00879,11,"2026-12-28"]
LR ["game",15,"nfl","KXNFLTEAMTOTAL","T1",-0.00359,0.00879,5,"2026-12-28"]
LR ["game",15,"nfl","KXNFLTOTAL","*",-0.00359,0.00879,11,"2026-12-28"]
LR ["game",15,"nfl","KXNFLTOTAL","T1",-0.00359,0.00879,5,"2026-12-28"]
LR ["game",15,"nfl","KXNFLWINMARGIN","*",-0.00359,0.00879,9,"2026-12-28"]
LR ["game",15,"nfl","KXNFLWINMARGIN","T2",-0.00359,0.00879,2,"2026-12-28"]
LR ["game",16,"nfl","*","*",-0.00659,0.00517,4,"2026-12-26"]
LR ["game",16,"nfl","KXNFLGAME","*",-0.00014,0.00207,4,"2026-12-26"]
LR ["game",16,"nfl","KXNFLGAME","T1",-0.00014,0.00207,3,"2026-12-26"]
LR ["game",16,"nfl","KXNFLTEAMTOTAL","*",-0.00946,0.00426,4,"2026-12-26"]
LR ["game",16,"nfl","KXNFLTEAMTOTAL","T1",-0.00946,0.00426,3,"2026-12-26"]
LR ["game",16,"nfl","KXNFLTOTAL","*",-0.00424,0.00563,4,"2026-12-26"]
LR ["game",16,"nfl","KXNFLTOTAL","T1",-0.00424,0.00563,3,"2026-12-26"]
LR ["game",21,"nfl","*","*",0.00607,0.00537,11,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSCOMP","*",0.00226,0.01044,9,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSCOMP","T2",0.00226,0.01044,2,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSINT","*",-0.00442,0.00943,2,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSTDS","*",0.00147,0.00338,2,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSTDS","T1",0.00147,0.00338,2,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSYDS","*",0.0378,0.00536,9,"2026-12-28"]
LR ["game",21,"nfl","KXNFLPASSYDS","T1",0.0378,0.00536,3,"2026-12-28"]
LR ["game",21,"nfl","KXNFLREC","*",0.00724,0.00599,9,"2026-12-28"]
LR ["game",21,"nfl","KXNFLREC","T2",0.00724,0.00599,2,"2026-12-28"]
LR ["game",21,"nfl","KXNFLRECYDS","*",0.00056,0.0075,9,"2026-12-28"]
LR ["game",21,"nfl","KXNFLRECYDS","T2",0.00056,0.0075,2,"2026-12-28"]
LR ["game",22,"nfl","*","*",0.02431,0.01329,4,"2026-12-26"]
LR ["game",22,"nfl","KXNFLPASSYDS","*",0.01925,0.01116,4,"2026-12-26"]
LR ["game",22,"nfl","KXNFLRSHATT","*",0.01631,0.01376,3,"2026-12-26"]
LR ["game",22,"nfl","KXNFLRSHYDS","*",0.03219,0.01351,3,"2026-12-26"]
LR ["game",17,"nhl","*","*",0.00513,0.00214,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHL1PTOTAL","*",0.0013,0.0031,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHL1PTOTAL","T1",0.0013,0.0031,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHL3PTOTAL","*",0.00493,0.005,11,"2026-12-28"]
LR ["game",17,"nhl","KXNHL3PTOTAL","T1",0.00493,0.005,11,"2026-12-28"]
LR ["game",17,"nhl","KXNHLGAME","*",-0.00102,0.00122,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHLGAME","T1",-0.00102,0.00122,7,"2026-12-28"]
LR ["game",17,"nhl","KXNHLTEAMTOTAL","*",0.00962,0.00267,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHLTEAMTOTAL","T1",0.00962,0.00267,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHLTOTAL","*",0.00337,0.00356,18,"2026-12-28"]
LR ["game",17,"nhl","KXNHLTOTAL","T1",0.00337,0.00356,7,"2026-12-28"]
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
LR ["information",2,"nba","*","*",0.01053,0.03608,8,"2026-12-27"]
LR ["information",2,"nba","KXNBAAST","*",0.01053,0.03608,8,"2026-12-27"]
LR ["information",2,"nba","KXNBAAST","T1",0.01053,0.03608,3,"2026-12-27"]
LR ["information",3,"nfl","*","*",0.0,0.03015,11,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSCOMP","*",0.0,0.03015,9,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSCOMP","T2",0.0,0.03015,2,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSINT","*",0.0,0.03015,2,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSTDS","*",0.0,0.03015,2,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSTDS","T1",0.0,0.03015,2,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSYDS","*",0.0,0.03015,9,"2026-12-28"]
LR ["information",3,"nfl","KXNFLPASSYDS","T1",0.0,0.03015,3,"2026-12-28"]
LR ["information",3,"nfl","KXNFLREC","*",0.0,0.03015,9,"2026-12-28"]
LR ["information",3,"nfl","KXNFLREC","T2",0.0,0.03015,2,"2026-12-28"]
LR ["information",3,"nfl","KXNFLRECYDS","*",0.0,0.03015,9,"2026-12-28"]
LR ["information",3,"nfl","KXNFLRECYDS","T2",0.0,0.03015,2,"2026-12-28"]
LR ["information",4,"nfl","*","*",0.01117,0.05256,4,"2026-12-26"]
LR ["information",4,"nfl","KXNFLPASSYDS","*",0.01117,0.05256,4,"2026-12-26"]
LR ["information",4,"nfl","KXNFLRSHATT","*",0.01117,0.05256,3,"2026-12-26"]
LR ["information",4,"nfl","KXNFLRSHYDS","*",0.01117,0.05256,3,"2026-12-26"]
LR ["information",5,"nba","*","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","KXNBAGAME","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","KXNBAGAME","T1",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","KXNBATEAMTOTAL","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","KXNBATEAMTOTAL","T1",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","KXNBATOTAL","*",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",5,"nba","KXNBATOTAL","T1",-0.01901,0.17998,5,"2026-12-26"]
LR ["information",6,"nba","*","*",0.00578,0.09052,20,"2026-12-28"]
LR ["information",6,"nba","KXNBAGAME","*",0.00578,0.09052,20,"2026-12-28"]
LR ["information",6,"nba","KXNBAGAME","T1",0.00578,0.09052,19,"2026-12-28"]
LR ["information",6,"nba","KXNBATEAMTOTAL","*",0.00578,0.09052,20,"2026-12-28"]
LR ["information",6,"nba","KXNBATEAMTOTAL","T1",0.00578,0.09052,19,"2026-12-28"]
LR ["information",6,"nba","KXNBATOTAL","*",0.00578,0.09052,20,"2026-12-28"]
LR ["information",6,"nba","KXNBATOTAL","T1",0.00578,0.09052,19,"2026-12-28"]
LR ["information",10,"nba","*","*",-0.00261,0.20493,4,"2026-12-26"]
LR ["information",10,"nba","KXNBAPRA","*",-0.00261,0.20493,4,"2026-12-26"]
LR ["information",10,"nba","KXNBAPRA","T1",-0.00261,0.20493,4,"2026-12-26"]
LR ["information",11,"nba","*","*",0.00153,0.22379,3,"2026-12-27"]
LR ["information",11,"nba","KXNBAAST","*",0.00153,0.22379,3,"2026-12-27"]
LR ["information",11,"nba","KXNBAAST","T1",0.00153,0.22379,2,"2026-12-27"]
LR ["information",7,"nfl","*","*",0.00172,0.11682,11,"2026-12-28"]
LR ["information",7,"nfl","KXNFLGAME","*",0.00172,0.11682,11,"2026-12-28"]
LR ["information",7,"nfl","KXNFLGAME","T1",0.00172,0.11682,5,"2026-12-28"]
LR ["information",7,"nfl","KXNFLTEAMTOTAL","*",0.00172,0.11682,11,"2026-12-28"]
LR ["information",7,"nfl","KXNFLTEAMTOTAL","T1",0.00172,0.11682,5,"2026-12-28"]
LR ["information",7,"nfl","KXNFLTOTAL","*",0.00172,0.11682,11,"2026-12-28"]
LR ["information",7,"nfl","KXNFLTOTAL","T1",0.00172,0.11682,5,"2026-12-28"]
LR ["information",8,"nfl","*","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",8,"nfl","KXNFLGAME","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",8,"nfl","KXNFLGAME","T1",0.00015,0.19231,3,"2026-12-26"]
LR ["information",8,"nfl","KXNFLTEAMTOTAL","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",8,"nfl","KXNFLTEAMTOTAL","T1",0.00015,0.19231,3,"2026-12-26"]
LR ["information",8,"nfl","KXNFLTOTAL","*",0.00015,0.19231,4,"2026-12-26"]
LR ["information",8,"nfl","KXNFLTOTAL","T1",0.00015,0.19231,3,"2026-12-26"]
LR ["information",9,"nhl","*","*",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHL1PTOTAL","*",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHL1PTOTAL","T1",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHLGAME","*",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHLGAME","T1",0.00134,0.09674,7,"2026-12-28"]
LR ["information",9,"nhl","KXNHLTEAMTOTAL","*",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHLTEAMTOTAL","T1",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHLTOTAL","*",0.00134,0.09674,18,"2026-12-28"]
LR ["information",9,"nhl","KXNHLTOTAL","T1",0.00134,0.09674,7,"2026-12-28"]

```
