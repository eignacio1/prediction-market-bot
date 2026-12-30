# W186.2 step 6: the 2026-12-19 slate at 14:30Z, producer run dry with PM_BOARD_LOW_MEM=on PM_NHL_TEAM_FORM=on PM_NHL_ENDGAME=on PM_NHL_PLAYER_DRAWS=1 PM_NHL_PLAYER_USAGE=1 PM_MUSE_SNAPSHOT_VENDOR=on

Before = the code on main (pairs refused on end-game draws, no source stamp). After = this block. Fair values from the draws; no order, no quote read.

- before: 9 of 9 games built, skipped {}, peak 163.5 MB, 95.1 s
- after: 9 of 9 games built, skipped {}, peak 156.6 MB, 260.0 s

Lines priced per arm: 144; player legs: 1024; prices that differ between the arms: 0.

| pair kind | tried | priced before | priced after | mean cents from legs-apart |
|---|---|---|---|---|
| teammates | 18 | 0 | 18 | +4.70 |
| skater_team winner | 18 | 0 | 18 | +6.72 |
| skater_team total | 18 | 0 | 18 | +5.97 |
| opponents | 9 | 0 | 9 | -0.46 |
| same player | 18 | 0 | 0 | - |
| goalie saves | 18 | 0 | 0 | - |
| assists | 18 | 0 | 0 | - |

| game | goalie file | age h | home goalie | away goalie | rate from | absences |
|---|---|---|---|---|---|---|
| nhl:26DEC19BOSNJ | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19CGYFLA | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19DALWPG | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19LACBJ | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19MTLMIN | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19SJVAN | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19STLWSH | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19TBTOR | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |
| nhl:26DEC19UTAEDM | None | None | None | None | {'h': 'absent:no_snapshot_row_at_or_before_as_of', 'a': 'absent:no_snapshot_row_at_or_before_as_of'} | unknown |

Every pair tried:

| game | kind | legs | before | after |
|---|---|---|---|---|
| nhl:26DEC19BOSNJ | teammates | home:JHUGHES:points + home:JBRATT:points | refused | 0.453 (legs apart 0.412) |
| nhl:26DEC19BOSNJ | skater_team winner | home:JHUGHES:points + ML-home | refused | 0.491 (legs apart 0.423) |
| nhl:26DEC19BOSNJ | skater_team total | home:JHUGHES:points + TOTAL-6 | refused | 0.475 (legs apart 0.417) |
| nhl:26DEC19BOSNJ | opponents | home:JHUGHES:points + away:DPASTRNAK:points | refused | 0.448 (legs apart 0.452) |
| nhl:26DEC19BOSNJ | same player | home:JHUGHES:points + home:JHUGHES:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19BOSNJ | goalie saves | home:JHUGHES:points + away:JSWAYMAN:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19BOSNJ | assists | home:JHUGHES:points + home:JBRATT:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19BOSNJ | teammates | away:DPASTRNAK:points + away:PZACHA:points | refused | 0.379 (legs apart 0.332) |
| nhl:26DEC19BOSNJ | skater_team winner | away:DPASTRNAK:points + ML-away | refused | 0.324 (legs apart 0.255) |
| nhl:26DEC19BOSNJ | skater_team total | away:DPASTRNAK:points + TOTAL-6 | refused | 0.448 (legs apart 0.386) |
| nhl:26DEC19BOSNJ | same player | away:DPASTRNAK:points + away:DPASTRNAK:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19BOSNJ | goalie saves | away:DPASTRNAK:points + home:CHELLEBUYCK:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19BOSNJ | assists | away:DPASTRNAK:points + away:PZACHA:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19CGYFLA | teammates | home:MTKACHUK:points + home:BTKACHUK:points | refused | 0.493 (legs apart 0.451) |
| nhl:26DEC19CGYFLA | skater_team winner | home:MTKACHUK:points + ML-home | refused | 0.521 (legs apart 0.459) |
| nhl:26DEC19CGYFLA | skater_team total | home:MTKACHUK:points + TOTAL-6 | refused | 0.470 (legs apart 0.410) |
| nhl:26DEC19CGYFLA | opponents | home:MTKACHUK:points + away:MCORONATO:points | refused | 0.357 (legs apart 0.361) |
| nhl:26DEC19CGYFLA | same player | home:MTKACHUK:points + home:MTKACHUK:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19CGYFLA | goalie saves | home:MTKACHUK:points + away:ASERGEEV:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19CGYFLA | assists | home:MTKACHUK:points + home:BTKACHUK:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19CGYFLA | teammates | away:MCORONATO:points + away:MGRIDIN:points | refused | 0.312 (legs apart 0.263) |
| nhl:26DEC19CGYFLA | skater_team winner | away:MCORONATO:points + ML-away | refused | 0.242 (legs apart 0.179) |
| nhl:26DEC19CGYFLA | skater_team total | away:MCORONATO:points + TOTAL-6 | refused | 0.357 (legs apart 0.300) |
| nhl:26DEC19CGYFLA | same player | away:MCORONATO:points + away:MCORONATO:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19CGYFLA | goalie saves | away:MCORONATO:points + home:ASCHMID:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19CGYFLA | assists | away:MCORONATO:points + away:MGRIDIN:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | teammates | home:MSCHEIFELE:points + home:KCONNOR:points | refused | 0.416 (legs apart 0.356) |
| nhl:26DEC19DALWPG | skater_team winner | home:MSCHEIFELE:points + ML-home | refused | 0.311 (legs apart 0.239) |
| nhl:26DEC19DALWPG | skater_team total | home:MSCHEIFELE:points + TOTAL-6 | refused | 0.376 (legs apart 0.310) |
| nhl:26DEC19DALWPG | opponents | home:MSCHEIFELE:points + away:MRANTANEN:points | refused | 0.422 (legs apart 0.428) |
| nhl:26DEC19DALWPG | same player | home:MSCHEIFELE:points + home:MSCHEIFELE:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | goalie saves | home:MSCHEIFELE:points + away:CDESMITH:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | assists | home:MSCHEIFELE:points + home:KCONNOR:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | teammates | away:MRANTANEN:points + away:JROBERTSON:points | refused | 0.530 (legs apart 0.479) |
| nhl:26DEC19DALWPG | skater_team winner | away:MRANTANEN:points + ML-away | refused | 0.494 (legs apart 0.425) |
| nhl:26DEC19DALWPG | skater_team total | away:MRANTANEN:points + TOTAL-6 | refused | 0.409 (legs apart 0.349) |
| nhl:26DEC19DALWPG | same player | away:MRANTANEN:points + away:MRANTANEN:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | goalie saves | away:MRANTANEN:points + home:CSTEVENSON:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19DALWPG | assists | away:MRANTANEN:points + away:JROBERTSON:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | teammates | home:ZWERENSKI:points + home:AFANTILLI:points | refused | 0.396 (legs apart 0.348) |
| nhl:26DEC19LACBJ | skater_team winner | home:ZWERENSKI:points + ML-home | refused | 0.395 (legs apart 0.320) |
| nhl:26DEC19LACBJ | skater_team total | home:ZWERENSKI:points + TOTAL-6 | refused | 0.384 (legs apart 0.325) |
| nhl:26DEC19LACBJ | opponents | home:ZWERENSKI:points + away:APANARIN:points | refused | 0.415 (legs apart 0.418) |
| nhl:26DEC19LACBJ | same player | home:ZWERENSKI:points + home:ZWERENSKI:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | goalie saves | home:ZWERENSKI:points + away:AFORSBERG:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | assists | home:ZWERENSKI:points + home:AFANTILLI:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | teammates | away:APANARIN:points + away:ALAFERRIERE:points | refused | 0.401 (legs apart 0.353) |
| nhl:26DEC19LACBJ | skater_team winner | away:APANARIN:points + ML-away | refused | 0.398 (legs apart 0.327) |
| nhl:26DEC19LACBJ | skater_team total | away:APANARIN:points + TOTAL-6 | refused | 0.411 (legs apart 0.349) |
| nhl:26DEC19LACBJ | same player | away:APANARIN:points + away:APANARIN:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | goalie saves | away:APANARIN:points + home:CTALBOT:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19LACBJ | assists | away:APANARIN:points + away:ALAFERRIERE:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | teammates | home:QHUGHES:points + home:KKAPRIZOV:points | refused | 0.559 (legs apart 0.518) |
| nhl:26DEC19MTLMIN | skater_team winner | home:QHUGHES:points + ML-home | refused | 0.516 (legs apart 0.447) |
| nhl:26DEC19MTLMIN | skater_team total | home:QHUGHES:points + TOTAL-6 | refused | 0.483 (legs apart 0.426) |
| nhl:26DEC19MTLMIN | opponents | home:QHUGHES:points + away:CCAUFIELD:points | refused | 0.432 (legs apart 0.436) |
| nhl:26DEC19MTLMIN | same player | home:QHUGHES:points + home:QHUGHES:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | goalie saves | home:QHUGHES:points + away:JDOBES:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | assists | home:QHUGHES:points + home:KKAPRIZOV:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | teammates | away:CCAUFIELD:points + away:LHUTSON:points | refused | 0.410 (legs apart 0.354) |
| nhl:26DEC19MTLMIN | skater_team winner | away:CCAUFIELD:points + ML-away | refused | 0.295 (legs apart 0.230) |
| nhl:26DEC19MTLMIN | skater_team total | away:CCAUFIELD:points + TOTAL-6 | refused | 0.416 (legs apart 0.356) |
| nhl:26DEC19MTLMIN | same player | away:CCAUFIELD:points + away:CCAUFIELD:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | goalie saves | away:CCAUFIELD:points + home:CPICKARD:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19MTLMIN | assists | away:CCAUFIELD:points + away:LHUTSON:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | teammates | home:BBOESER:points + home:JDEBRUSK:points | refused | 0.311 (legs apart 0.272) |
| nhl:26DEC19SJVAN | skater_team winner | home:BBOESER:points + ML-home | refused | 0.320 (legs apart 0.255) |
| nhl:26DEC19SJVAN | skater_team total | home:BBOESER:points + TOTAL-6 | refused | 0.376 (legs apart 0.316) |
| nhl:26DEC19SJVAN | opponents | home:BBOESER:points + away:MCELEBRINI:points | refused | 0.385 (legs apart 0.388) |
| nhl:26DEC19SJVAN | same player | home:BBOESER:points + home:BBOESER:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | goalie saves | home:BBOESER:points + away:ANEDELJKOVIC:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | assists | home:BBOESER:points + home:JDEBRUSK:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | teammates | away:MCELEBRINI:points + away:WSMITH:points | refused | 0.470 (legs apart 0.427) |
| nhl:26DEC19SJVAN | skater_team winner | away:MCELEBRINI:points + ML-away | refused | 0.446 (legs apart 0.380) |
| nhl:26DEC19SJVAN | skater_team total | away:MCELEBRINI:points + TOTAL-6 | refused | 0.490 (legs apart 0.431) |
| nhl:26DEC19SJVAN | same player | away:MCELEBRINI:points + away:MCELEBRINI:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | goalie saves | away:MCELEBRINI:points + home:KLANKINEN:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19SJVAN | assists | away:MCELEBRINI:points + away:WSMITH:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | teammates | home:DSTROME:points + home:JCHYCHRUN:points | refused | 0.283 (legs apart 0.249) |
| nhl:26DEC19STLWSH | skater_team winner | home:DSTROME:points + ML-home | refused | 0.338 (legs apart 0.275) |
| nhl:26DEC19STLWSH | skater_team total | home:DSTROME:points + TOTAL-6 | refused | 0.329 (legs apart 0.272) |
| nhl:26DEC19STLWSH | opponents | home:DSTROME:points + away:RTHOMAS:points | refused | 0.277 (legs apart 0.282) |
| nhl:26DEC19STLWSH | same player | home:DSTROME:points + home:DSTROME:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | goalie saves | home:DSTROME:points + away:JBINNINGTON:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | assists | home:DSTROME:points + home:JCHYCHRUN:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | teammates | away:RTHOMAS:points + away:DHOLLOWAY:points | refused | 0.331 (legs apart 0.289) |
| nhl:26DEC19STLWSH | skater_team winner | away:RTHOMAS:points + ML-away | refused | 0.324 (legs apart 0.255) |
| nhl:26DEC19STLWSH | skater_team total | away:RTHOMAS:points + TOTAL-6 | refused | 0.354 (legs apart 0.291) |
| nhl:26DEC19STLWSH | same player | away:RTHOMAS:points + away:RTHOMAS:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | goalie saves | away:RTHOMAS:points + home:CLINDGREN:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19STLWSH | assists | away:RTHOMAS:points + away:DHOLLOWAY:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | teammates | home:WNYLANDER:points + home:AMATTHEWS:points | refused | 0.468 (legs apart 0.412) |
| nhl:26DEC19TBTOR | skater_team winner | home:WNYLANDER:points + ML-home | refused | 0.367 (legs apart 0.296) |
| nhl:26DEC19TBTOR | skater_team total | home:WNYLANDER:points + TOTAL-6 | refused | 0.454 (legs apart 0.395) |
| nhl:26DEC19TBTOR | opponents | home:WNYLANDER:points + away:NKUCHEROV:points | refused | 0.484 (legs apart 0.492) |
| nhl:26DEC19TBTOR | same player | home:WNYLANDER:points + home:WNYLANDER:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | goalie saves | home:WNYLANDER:points + away:AVASILEVSKIY:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | assists | home:WNYLANDER:points + home:AMATTHEWS:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | teammates | away:NKUCHEROV:points + away:JGUENTZEL:points | refused | 0.520 (legs apart 0.471) |
| nhl:26DEC19TBTOR | skater_team winner | away:NKUCHEROV:points + ML-away | refused | 0.476 (legs apart 0.409) |
| nhl:26DEC19TBTOR | skater_team total | away:NKUCHEROV:points + TOTAL-6 | refused | 0.485 (legs apart 0.428) |
| nhl:26DEC19TBTOR | same player | away:NKUCHEROV:points + away:NKUCHEROV:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | goalie saves | away:NKUCHEROV:points + home:AAKHTYAMOV:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19TBTOR | assists | away:NKUCHEROV:points + away:JGUENTZEL:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19UTAEDM | teammates | home:CMCDAVID:points + home:LDRAISAITL:points | refused | 0.590 (legs apart 0.540) |
| nhl:26DEC19UTAEDM | skater_team winner | home:CMCDAVID:points + ML-home | refused | 0.440 (legs apart 0.378) |
| nhl:26DEC19UTAEDM | skater_team total | home:CMCDAVID:points + TOTAL-6 | refused | 0.519 (legs apart 0.461) |
| nhl:26DEC19UTAEDM | opponents | home:CMCDAVID:points + away:CKELLER:points | refused | 0.485 (legs apart 0.487) |
| nhl:26DEC19UTAEDM | same player | home:CMCDAVID:points + home:CMCDAVID:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19UTAEDM | goalie saves | home:CMCDAVID:points + away:KVEJMELKA:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19UTAEDM | assists | home:CMCDAVID:points + home:LDRAISAITL:assists | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19UTAEDM | teammates | away:CKELLER:points + away:DGUENTHER:points | refused | 0.430 (legs apart 0.382) |
| nhl:26DEC19UTAEDM | skater_team winner | away:CKELLER:points + ML-away | refused | 0.388 (legs apart 0.322) |
| nhl:26DEC19UTAEDM | skater_team total | away:CKELLER:points + TOTAL-6 | refused | 0.457 (legs apart 0.396) |
| nhl:26DEC19UTAEDM | same player | away:CKELLER:points + away:CKELLER:goals | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19UTAEDM | goalie saves | away:CKELLER:points + home:DLEVI:saves | refused | refused: nhl_player_combo_gg2155 |
| nhl:26DEC19UTAEDM | assists | away:CKELLER:points + away:DGUENTHER:assists | refused | refused: nhl_player_combo_gg2155 |
