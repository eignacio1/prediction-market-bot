# W190.4: 20 real orders checked against the raw logs

Source: ~/PredictionMarketEvidence/data/logs/arm_orders (saved copy), 20 of 1,340 orders, random seed 190. Fill read from the raw cancel log, fee from `quant.money.fee`. All 20 agree with `fills_back` and are found in its output. The other four streams have no order on this Mac, so none of theirs was checked by hand; their join is checked with made-up orders in `tests/test_w190_4_record.py`.

| # | ticker | arm | side | how | own price | contracts | cancel log says | filled | fee if filled $ | string (band, price) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBASPREAD-26NOV12TORPHI-PHI18 | RIDE | no | none logged -> rest | 0.77 | 1 | already executed | yes | 0.0031 | NBA_SPREAD T2 p60-80 |
| 2 | KXNBASPREAD-26NOV12DETWAS-DET22 | RIDE | no | none logged -> rest | 0.79 | 1 | cancelled 1 | no | 0.0030 | NBA_SPREAD T2 p60-80 |
| 3 | KXNBASPREAD-26NOV12DALMIN-MIN31 | FADE | yes | none logged -> rest | 0.01 | 25 | cancelled 25 | no | 0.0044 | NBA_SPREAD T2 p00-20 |
| 4 | KXNBASPREAD-26NOV12DALMIN-DAL18 | MOMENTUM | yes | none logged -> rest | 0.04 | 12 | cancelled 12 | no | 0.0081 | NBA_SPREAD T2 p00-20 |
| 5 | KXNBASPREAD-26NOV13OKCLAC-OKC10 | RIDE | no | none logged -> rest | 0.52 | 1 | cancelled 1 | no | 0.0044 | NBA_SPREAD T1 p40-60 |
| 6 | KXNBATOTAL-26NOV14DETMIA-244 | FADE | yes | none logged -> rest | 0.19 | 5 | cancelled 5 | no | 0.0135 | NBA_GAME_TOTAL T3 p00-20 |
| 7 | KXNFLTOTAL-26NOV15PITCIN-48 | FADE | no | none logged -> rest | 0.45 | 2 | already executed | yes | 0.0087 | NFL_GAME_TOTAL T3 p40-60 |
| 8 | KXNFLTOTAL-26NOV16LACBAL-40 | RIDE | no | none logged -> rest | 0.50 | 2 | cancelled 2 | no | 0.0088 | NFL_GAME_TOTAL T3 p40-60 |
| 9 | KXNHLTOTAL-26NOV17NSHMIN-3 | RIDE | yes | none logged -> rest | 0.96 | 1 | cancelled 1 | no | 0.0000 | NHL_GAME_TOTAL T3 p80-100 |
| 10 | KXNBASPREAD-26NOV18HOUIND-HOU11 | MOMENTUM | yes | rest_touch -> rest | 0.39 | 2 | cancelled 2 | no | 0.0084 | NBA_SPREAD T2 p20-40 |
| 11 | KXNBATOTAL-26NOV18MEMCLE-262 | FADE | yes | rest_touch -> rest | 0.07 | 1 | cancelled 1 | no | 0.0012 | NBA_GAME_TOTAL T2 p00-20 |
| 12 | KXNBATOTAL-26NOV18PHIORL-204 | MODEL_FADE | yes | rest_touch -> rest | 0.86 | 1 | cancelled 1 | no | 0.0022 | NBA_GAME_TOTAL T2 p80-100 |
| 13 | KXNBATEAMTOTAL-26NOV18MEMCLE-CLE132 | FADE | yes | rest_touch -> rest | 0.18 | 5 | cancelled 5 | no | 0.0000 | NBA_TEAM_TOTAL T2 p00-20 |
| 14 | KXNBASPREAD-26NOV18GSWDAL-GSW10 | RIDE | no | rest_touch -> rest | 0.84 | 1 | cancelled 1 | no | 0.0024 | NBA_SPREAD T2 p80-100 |
| 15 | KXNBASPREAD-26NOV18GSWDAL-DAL29 | RIDE | no | rest_touch -> rest | 0.95 | 1 | cancelled 1 | no | 0.0009 | NBA_SPREAD T2 p80-100 |
| 16 | KXNBATOTAL-26NOV18GSWDAL-221 | MODEL_FADE | yes | rest_touch -> rest | 0.60 | 1 | cancelled 1 | no | 0.0042 | NBA_GAME_TOTAL T2 p60-80 |
| 17 | KXNBATOTAL-26NOV18CHIBKN-213 | MOMENTUM | no | rest_touch -> rest | 0.06 | 11 | cancelled 11 | no | 0.0109 | NBA_GAME_TOTAL T2 p00-20 |
| 18 | KXNBATEAMTOTAL-26NOV18DETNOP-DET133 | RIDE | no | rest_touch -> rest | 0.93 | 1 | cancelled 1 | no | 0.0000 | NBA_TEAM_TOTAL T2 p80-100 |
| 19 | KXNBATEAMTOTAL-26NOV18DETNOP-DET111 | MOMENTUM | no | rest_touch -> rest | 0.33 | 3 | cancelled 3 | no | 0.0000 | NBA_TEAM_TOTAL T2 p20-40 |
| 20 | KXNBATEAMTOTAL-26NOV18MILMIA-MIL128 | RIDE | no | rest_touch -> rest | 0.92 | 1 | cancelled 1 | no | 0.0000 | NBA_TEAM_TOTAL T2 p80-100 |
