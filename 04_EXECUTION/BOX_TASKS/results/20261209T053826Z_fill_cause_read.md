# Box task `fill_cause_read` — 20261209T053826Z_fill_cause_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261209T053826Z_fill_cause_read.toml`
- note: W153 close (SW-11, 05:45Z)
- ran: 2026-12-09T05:47:28Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/fill_cause_read.py`

```
[mem-wait] waited 0s; MemAvailable=617MB floor=250MB max_wait=40s
fill cause 2026-12-09T05:39:04Z  epoch 2026-11-06T01:03:42Z  orders joined 9100  cancels logged 78010  fills complete=True  trade calls ok 480 failed 0
cause (sampled unfilled): placement | queue | through | lifetime | market ; offsets in ticks, 0 = at the own-side touch

SPORTS
NBA  placed  7293 filled  421 rate 0.0577 no_book 401 | cause n400: plac0 queu3 thro2 life6 mark389
NHL  placed  1744 filled   22 rate 0.0126 no_book 22 | cause n80: plac0 queu1 thro0 life0 mark79
NFL  placed    63 filled   16 rate 0.254 no_book 63 | cause n0: plac0 queu0 thro0 life0 mark0

TOP 10 BOOKS
NBA/total/MODEL_FADE/yes: placed 1335 filled 26 rate 0.0195 no_book 0 | offset med 0 at 1335 in 0 behind 0 (n1335) spread 0.03 queue 336.53 ordered 2 | fill latency med 0.498s n26 hazard/3rds [0.00086, 0.0, 0.0] unfilled rest 60.861s n1309 | cause n40/1309: plac0 queu0 thro0 life1 mark39
    flow if k ticks inside (prints/eligible): k0:0/40 k1:0/34 k2:0/26 k3:0/16 | fill by placement: rest_touch 26/1335
NBA/spread/FADE/yes: placed 796 filled 54 rate 0.0678 no_book 68 | offset med 0.0 at 548 in 180 behind 0 (n728) spread 0.02 queue 749.565 ordered 8.0 | fill latency med 0.582s n54 hazard/3rds [0.00314, 0.0, 7e-05] unfilled rest 60.808s n742 | cause n40/742: plac0 queu0 thro0 life1 mark39
    flow if k ticks inside (prints/eligible): k0:0/36 k1:0/15 k2:0/3 k3:0/0 | fill by placement: None 4/68 rest_inside 16/180 rest_touch 34/548
NBA/spread/MOMENTUM/yes: placed 673 filled 136 rate 0.2021 no_book 16 | offset med 0 at 657 in 0 behind 0 (n657) spread 0.02 queue 501.0 ordered 3 | fill latency med 0.51s n136 hazard/3rds [0.00944, 0.0, 0.0] unfilled rest 60.738s n537 | cause n40/537: plac0 queu0 thro1 life0 mark39
    flow if k ticks inside (prints/eligible): k0:1/39 k1:0/27 k2:0/13 k3:0/2 | fill by placement: None 8/16 rest_touch 128/657
NBA/spread/RIDE/no: placed 623 filled 23 rate 0.0369 no_book 133 | offset med 0.0 at 490 in 0 behind 0 (n490) spread 0.03 queue 275.52 ordered 1 | fill latency med 0.53s n23 hazard/3rds [0.00185, 0.0, 0.0] unfilled rest 60.743s n600 | cause n40/600: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/32 k1:0/27 k2:0/18 k3:0/17 | fill by placement: None 13/133 rest_touch 10/490
NBA/team_total/MOMENTUM/no: placed 588 filled 0 rate 0.0 no_book 34 | offset med 0.0 at 554 in 0 behind 0 (n554) spread 0.02 queue 54.5 ordered 1.0 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 60.781s n587 | cause n40/588: plac0 queu0 thro0 life1 mark39
    flow if k ticks inside (prints/eligible): k0:0/37 k1:0/27 k2:0/14 k3:0/5 | fill by placement: None 0/34 rest_touch 0/554
NHL/total/RIDE/yes: placed 533 filled 2 rate 0.0038 no_book 14 | offset med 0 at 519 in 0 behind 0 (n519) spread 0.02 queue 684.0 ordered 1 | fill latency med 0.246s n2 hazard/3rds [9e-05, 0.0, 0.0] unfilled rest 60.918s n529 | cause n40/531: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/38 k1:0/19 k2:0/17 k3:0/14 | fill by placement: None 0/14 rest_touch 2/519
NBA/total/MOMENTUM/no: placed 386 filled 51 rate 0.1321 no_book 15 | offset med 0 at 371 in 0 behind 0 (n371) spread 0.02 queue 618.19 ordered 1.0 | fill latency med 0.415s n51 hazard/3rds [0.00635, 0.0, 0.0] unfilled rest 60.853s n329 | cause n40/335: plac0 queu0 thro1 life1 mark38
    flow if k ticks inside (prints/eligible): k0:1/38 k1:0/26 k2:0/15 k3:0/8 | fill by placement: None 3/15 rest_touch 48/371
NBA/team_total/RIDE/no: placed 343 filled 0 rate 0.0 no_book 16 | offset med 0 at 327 in 0 behind 0 (n327) spread 0.02 queue 3.82 ordered 1 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 60.758s n342 | cause n40/343: plac0 queu1 thro0 life0 mark39
    flow if k ticks inside (prints/eligible): k0:1/38 k1:0/25 k2:0/16 k3:0/5 | fill by placement: None 0/16 rest_touch 0/327
NHL/total/RIDE/no: placed 335 filled 0 rate 0.0 no_book 5 | offset med 0.0 at 330 in 0 behind 0 (n330) spread 0.02 queue 560.5 ordered 1 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 60.862s n335 | cause n40/335: plac0 queu1 thro0 life0 mark39
    flow if k ticks inside (prints/eligible): k0:1/39 k1:0/19 k2:0/16 k3:0/12 | fill by placement: None 0/5 rest_touch 0/330
NBA/team_total/FADE/no: placed 296 filled 0 rate 0.0 no_book 9 | offset med 0 at 194 in 93 behind 0 (n287) spread 0.02 queue 13.0 ordered 10.0 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 60.794s n296 | cause n40/296: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/38 k1:0/20 k2:0/7 k3:0/4 | fill by placement: None 0/9 rest_inside 0/93 rest_touch 0/194
books total 52

```
