# W186.2 step 6: the 2026-12-19 slate at 22:30Z, producer run dry with PM_BOARD_LOW_MEM=on PM_NHL_TEAM_FORM=on PM_NHL_ENDGAME=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 PM_MUSE_SNAPSHOT_VENDOR=on

Before = the code on main (pairs refused on end-game draws, no source stamp). After = this block. Fair values from the draws; no order, no quote read.

- before: 6 of 6 games built, skipped {'outside_window': 3}, peak 158.8 MB, 172.2 s
- after: 6 of 6 games built, skipped {'outside_window': 3}, peak 156.7 MB, 177.9 s

Lines priced per arm: 96; player legs: 683; prices that differ between the arms: 0.

| pair kind | tried | priced before | priced after | mean cents from legs-apart |
|---|---|---|---|---|
| teammates | 12 | 0 | 12 | +4.65 |
| skater_team winner | 12 | 0 | 12 | +6.79 |
| skater_team total | 12 | 0 | 12 | +6.04 |
| opponents | 6 | 0 | 6 | -0.52 |
| same player | 12 | 0 | 0 | - |
| goalie saves | 12 | 0 | 0 | - |
| assists | 12 | 0 | 0 | - |

| game | goalie file | age h | home goalie | away goalie | rate from | absences |
|---|---|---|---|---|---|---|
| nhl:26DEC19DALWPG | goalies-2026-12-19.jsonl | 0.6 | Stuart Skinner | Jake Oettinger | {'h': 'snapshot_confirmed', 'a': 'snapshot_confirmed'} | unknown |
| nhl:26DEC19LACBJ | goalies-2026-12-19.jsonl | 0.6 | Jet Greaves | Anton Forsberg | {'h': 'snapshot_confirmed', 'a': 'snapshot_confirmed'} | unknown |
| nhl:26DEC19MTLMIN | goalies-2026-12-19.jsonl | 0.6 | Jesper Wallstedt | Jacob Fowler | {'h': 'snapshot_confirmed', 'a': 'snapshot_confirmed'} | unknown |
| nhl:26DEC19SJVAN | goalies-2026-12-19.jsonl | 0.6 | Leevi Merilainen | Yaroslav Askarov | {'h': 'snapshot_expected_unconfirmed', 'a': 'snapshot_confirmed'} | unknown |
| nhl:26DEC19STLWSH | goalies-2026-12-19.jsonl | 0.6 | Logan Thompson | Joel Hofer | {'h': 'snapshot_confirmed', 'a': 'snapshot_expected_unconfirmed'} | unknown |
| nhl:26DEC19TBTOR | goalies-2026-12-19.jsonl | 0.6 | Anthony Stolarz | Dennis Hildeby | {'h': 'snapshot_expected_unconfirmed', 'a': 'snapshot_confirmed'} | unknown |

Every pair tried:

| game | kind | legs | before | after |
|---|---|---|---|---|
| nhl:26DEC19DALWPG | teammates | home:MSCHEIFELE:points + home:KCONNOR:points | refused | 0.405 (legs apart 0.349) |
| nhl:26DEC19DALWPG | skater_team winner | home:MSCHEIFELE:points + ML-home | refused | 0.299 (legs apart 0.230) |
| nhl:26DEC19DALWPG | skater_team total | home:MSCHEIFELE:points + TOTAL-6 | refused | 0.370 (legs apart 0.308) |
| nhl:26DEC19DALWPG | opponents | home:MSCHEIFELE:points + away:MRANTANEN:points | refused | 0.424 (legs apart 0.429) |
| nhl:26DEC19DALWPG | same player | home:MSCHEIFELE:points + home:MSCHEIFELE:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | goalie saves | home:MSCHEIFELE:points + away:CDESMITH:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | assists | home:MSCHEIFELE:points + home:KCONNOR:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | teammates | away:MRANTANEN:points + away:JROBERTSON:points | refused | 0.528 (legs apart 0.479) |
| nhl:26DEC19DALWPG | skater_team winner | away:MRANTANEN:points + ML-away | refused | 0.506 (legs apart 0.439) |
| nhl:26DEC19DALWPG | skater_team total | away:MRANTANEN:points + TOTAL-6 | refused | 0.420 (legs apart 0.358) |
| nhl:26DEC19DALWPG | same player | away:MRANTANEN:points + away:MRANTANEN:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | goalie saves | away:MRANTANEN:points + home:CSTEVENSON:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | assists | away:MRANTANEN:points + away:JROBERTSON:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | teammates | home:ZWERENSKI:points + home:AFANTILLI:points | refused | 0.396 (legs apart 0.349) |
| nhl:26DEC19LACBJ | skater_team winner | home:ZWERENSKI:points + ML-home | refused | 0.391 (legs apart 0.318) |
| nhl:26DEC19LACBJ | skater_team total | home:ZWERENSKI:points + TOTAL-6 | refused | 0.385 (legs apart 0.324) |
| nhl:26DEC19LACBJ | opponents | home:ZWERENSKI:points + away:APANARIN:points | refused | 0.414 (legs apart 0.421) |
| nhl:26DEC19LACBJ | same player | home:ZWERENSKI:points + home:ZWERENSKI:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | goalie saves | home:ZWERENSKI:points + away:AFORSBERG:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | assists | home:ZWERENSKI:points + home:AFANTILLI:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | teammates | away:APANARIN:points + away:ALAFERRIERE:points | refused | 0.404 (legs apart 0.357) |
| nhl:26DEC19LACBJ | skater_team winner | away:APANARIN:points + ML-away | refused | 0.400 (legs apart 0.330) |
| nhl:26DEC19LACBJ | skater_team total | away:APANARIN:points + TOTAL-6 | refused | 0.414 (legs apart 0.349) |
| nhl:26DEC19LACBJ | same player | away:APANARIN:points + away:APANARIN:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | goalie saves | away:APANARIN:points + home:CTALBOT:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | assists | away:APANARIN:points + away:ALAFERRIERE:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | teammates | home:QHUGHES:points + home:KKAPRIZOV:points | refused | 0.575 (legs apart 0.530) |
| nhl:26DEC19MTLMIN | skater_team winner | home:QHUGHES:points + ML-home | refused | 0.524 (legs apart 0.453) |
| nhl:26DEC19MTLMIN | skater_team total | home:QHUGHES:points + TOTAL-6 | refused | 0.493 (legs apart 0.436) |
| nhl:26DEC19MTLMIN | opponents | home:QHUGHES:points + away:CCAUFIELD:points | refused | 0.433 (legs apart 0.439) |
| nhl:26DEC19MTLMIN | same player | home:QHUGHES:points + home:QHUGHES:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | goalie saves | home:QHUGHES:points + away:JDOBES:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | assists | home:QHUGHES:points + home:KKAPRIZOV:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | teammates | away:CCAUFIELD:points + away:LHUTSON:points | refused | 0.411 (legs apart 0.355) |
| nhl:26DEC19MTLMIN | skater_team winner | away:CCAUFIELD:points + ML-away | refused | 0.293 (legs apart 0.227) |
| nhl:26DEC19MTLMIN | skater_team total | away:CCAUFIELD:points + TOTAL-6 | refused | 0.422 (legs apart 0.361) |
| nhl:26DEC19MTLMIN | same player | away:CCAUFIELD:points + away:CCAUFIELD:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | goalie saves | away:CCAUFIELD:points + home:CPICKARD:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | assists | away:CCAUFIELD:points + away:LHUTSON:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | teammates | home:BBOESER:points + home:JDEBRUSK:points | refused | 0.320 (legs apart 0.285) |
| nhl:26DEC19SJVAN | skater_team winner | home:BBOESER:points + ML-home | refused | 0.337 (legs apart 0.272) |
| nhl:26DEC19SJVAN | skater_team total | home:BBOESER:points + TOTAL-6 | refused | 0.390 (legs apart 0.333) |
| nhl:26DEC19SJVAN | opponents | home:BBOESER:points + away:MCELEBRINI:points | refused | 0.394 (legs apart 0.399) |
| nhl:26DEC19SJVAN | same player | home:BBOESER:points + home:BBOESER:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | goalie saves | home:BBOESER:points + away:ANEDELJKOVIC:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | assists | home:BBOESER:points + home:JDEBRUSK:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | teammates | away:MCELEBRINI:points + away:WSMITH:points | refused | 0.461 (legs apart 0.417) |
| nhl:26DEC19SJVAN | skater_team winner | away:MCELEBRINI:points + ML-away | refused | 0.433 (legs apart 0.367) |
| nhl:26DEC19SJVAN | skater_team total | away:MCELEBRINI:points + TOTAL-6 | refused | 0.498 (legs apart 0.441) |
| nhl:26DEC19SJVAN | same player | away:MCELEBRINI:points + away:MCELEBRINI:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | goalie saves | away:MCELEBRINI:points + home:KLANKINEN:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | assists | away:MCELEBRINI:points + away:WSMITH:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | teammates | home:DSTROME:points + home:JCHYCHRUN:points | refused | 0.277 (legs apart 0.243) |
| nhl:26DEC19STLWSH | skater_team winner | home:DSTROME:points + ML-home | refused | 0.334 (legs apart 0.266) |
| nhl:26DEC19STLWSH | skater_team total | home:DSTROME:points + TOTAL-6 | refused | 0.330 (legs apart 0.270) |
| nhl:26DEC19STLWSH | opponents | home:DSTROME:points + away:RTHOMAS:points | refused | 0.281 (legs apart 0.284) |
| nhl:26DEC19STLWSH | same player | home:DSTROME:points + home:DSTROME:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | goalie saves | home:DSTROME:points + away:JBINNINGTON:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | assists | home:DSTROME:points + home:JCHYCHRUN:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | teammates | away:RTHOMAS:points + away:DHOLLOWAY:points | refused | 0.340 (legs apart 0.297) |
| nhl:26DEC19STLWSH | skater_team winner | away:RTHOMAS:points + ML-away | refused | 0.335 (legs apart 0.266) |
| nhl:26DEC19STLWSH | skater_team total | away:RTHOMAS:points + TOTAL-6 | refused | 0.359 (legs apart 0.300) |
| nhl:26DEC19STLWSH | same player | away:RTHOMAS:points + away:RTHOMAS:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | goalie saves | away:RTHOMAS:points + home:CLINDGREN:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | assists | away:RTHOMAS:points + away:DHOLLOWAY:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | teammates | home:WNYLANDER:points + home:AMATTHEWS:points | refused | 0.468 (legs apart 0.415) |
| nhl:26DEC19TBTOR | skater_team winner | home:WNYLANDER:points + ML-home | refused | 0.369 (legs apart 0.302) |
| nhl:26DEC19TBTOR | skater_team total | home:WNYLANDER:points + TOTAL-6 | refused | 0.459 (legs apart 0.396) |
| nhl:26DEC19TBTOR | opponents | home:WNYLANDER:points + away:NKUCHEROV:points | refused | 0.488 (legs apart 0.493) |
| nhl:26DEC19TBTOR | same player | home:WNYLANDER:points + home:WNYLANDER:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | goalie saves | home:WNYLANDER:points + away:AVASILEVSKIY:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | assists | home:WNYLANDER:points + home:AMATTHEWS:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | teammates | away:NKUCHEROV:points + away:JGUENTZEL:points | refused | 0.517 (legs apart 0.468) |
| nhl:26DEC19TBTOR | skater_team winner | away:NKUCHEROV:points + ML-away | refused | 0.468 (legs apart 0.404) |
| nhl:26DEC19TBTOR | skater_team total | away:NKUCHEROV:points + TOTAL-6 | refused | 0.492 (legs apart 0.431) |
| nhl:26DEC19TBTOR | same player | away:NKUCHEROV:points + away:NKUCHEROV:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | goalie saves | away:NKUCHEROV:points + home:AAKHTYAMOV:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | assists | away:NKUCHEROV:points + away:JGUENTZEL:assists | refused | refused: nhl_player_combo_gg2155 |
