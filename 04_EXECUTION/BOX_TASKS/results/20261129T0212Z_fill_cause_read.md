# Box task `fill_cause_read` — 20261129T0212Z_fill_cause_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0212Z_fill_cause_read.toml`
- note: W133.2: flow counterfactual by offset
- ran: 2026-11-29T02:16:48Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/fill_cause_read.py`

```
fill cause 2026-11-29T02:09:40Z  epoch 2026-11-06T01:03:42Z  orders joined 3848  cancels logged 72931  fills complete=True  trade calls ok 480 failed 0
cause (sampled unfilled): placement | queue | through | lifetime | market ; offsets in ticks, 0 = at the own-side touch

SPORTS
NBA  placed  3103 filled  264 rate 0.0851 no_book 401 | cause n400: plac0 queu5 thro3 life7 mark385
NHL  placed   682 filled    3 rate 0.0044 no_book 22 | cause n80: plac0 queu0 thro0 life1 mark79
NFL  placed    63 filled   16 rate 0.254 no_book 63 | cause n0: plac0 queu0 thro0 life0 mark0

TOP 10 BOOKS
NBA/total/MODEL_FADE/yes: placed 693 filled 6 rate 0.0087 no_book 0 | offset med 0 at 693 in 0 behind 0 (n693) spread 0.03 queue 280.0 ordered 3 | fill latency med 0.471s n6 hazard/3rds [0.00043, 0.0, 0.0] unfilled rest 61.277s n686 | cause n40/687: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/40 k1:0/36 k2:0/29 k3:0/15 | fill by placement: rest_touch 6/693
NBA/spread/FADE/yes: placed 393 filled 38 rate 0.0967 no_book 68 | offset med 0 at 261 in 64 behind 0 (n325) spread 0.02 queue 813.88 ordered 8 | fill latency med 0.411s n38 hazard/3rds [0.00458, 0.0, 0.0] unfilled rest 61.103s n355 | cause n40/355: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/32 k1:0/13 k2:0/4 k3:0/1 | fill by placement: None 4/68 rest_inside 9/64 rest_touch 25/261
NBA/spread/RIDE/no: placed 339 filled 21 rate 0.0619 no_book 133 | offset med 0.0 at 206 in 0 behind 0 (n206) spread 0.02 queue 401.1 ordered 1 | fill latency med 0.53s n21 hazard/3rds [0.0031, 0.0, 0.0] unfilled rest 60.933s n318 | cause n40/318: plac0 queu0 thro0 life1 mark39
    flow if k ticks inside (prints/eligible): k0:0/22 k1:0/20 k2:0/12 k3:0/9 | fill by placement: None 13/133 rest_touch 8/206
NBA/spread/MOMENTUM/yes: placed 235 filled 73 rate 0.3106 no_book 16 | offset med 0 at 219 in 0 behind 0 (n219) spread 0.02 queue 500.0 ordered 3 | fill latency med 0.434s n73 hazard/3rds [0.01426, 0.0, 0.0] unfilled rest 61.405s n162 | cause n40/162: plac0 queu1 thro0 life0 mark39
    flow if k ticks inside (prints/eligible): k0:1/38 k1:0/19 k2:0/6 k3:0/0 | fill by placement: None 8/16 rest_touch 65/219
NHL/total/RIDE/yes: placed 209 filled 0 rate 0.0 no_book 14 | offset med 0 at 195 in 0 behind 0 (n195) spread 0.02 queue 684.0 ordered 1 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 65.41s n207 | cause n40/209: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/37 k1:0/22 k2:0/14 k3:0/11 | fill by placement: None 0/14 rest_touch 0/195
NBA/team_total/MOMENTUM/no: placed 204 filled 0 rate 0.0 no_book 34 | offset med 0.0 at 170 in 0 behind 0 (n170) spread 0.02 queue 120.0 ordered 1.0 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 61.39s n203 | cause n40/204: plac0 queu0 thro1 life2 mark37
    flow if k ticks inside (prints/eligible): k0:1/33 k1:1/20 k2:1/6 k3:0/1 | fill by placement: None 0/34 rest_touch 0/170
NBA/total/MOMENTUM/no: placed 184 filled 36 rate 0.1957 no_book 15 | offset med 0 at 169 in 0 behind 0 (n169) spread 0.02 queue 829.0 ordered 1.0 | fill latency med 0.405s n36 hazard/3rds [0.00951, 0.0, 0.0] unfilled rest 61.009s n142 | cause n40/148: plac0 queu2 thro1 life1 mark36
    flow if k ticks inside (prints/eligible): k0:1/36 k1:0/22 k2:0/6 k3:0/3 | fill by placement: None 3/15 rest_touch 33/169
NBA/spread/MODEL_FADE/yes: placed 158 filled 22 rate 0.1392 no_book 0 | offset med 0.0 at 158 in 0 behind 0 (n158) spread 0.02 queue 743.705 ordered 2.0 | fill latency med 0.453s n22 hazard/3rds [0.00665, 0.0, 0.00036] unfilled rest 62.096s n136 | cause n40/136: plac0 queu1 thro0 life2 mark37
    flow if k ticks inside (prints/eligible): k0:1/40 k1:0/31 k2:0/14 k3:0/10 | fill by placement: rest_touch 22/158
NHL/total/RIDE/no: placed 128 filled 0 rate 0.0 no_book 5 | offset med 0 at 123 in 0 behind 0 (n123) spread 0.02 queue 1018.0 ordered 1.0 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 62.596s n128 | cause n40/128: plac0 queu0 thro0 life1 mark39
    flow if k ticks inside (prints/eligible): k0:0/38 k1:0/20 k2:0/16 k3:0/14 | fill by placement: None 0/5 rest_touch 0/123
NBA/team_total/RIDE/no: placed 112 filled 0 rate 0.0 no_book 16 | offset med 0.0 at 96 in 0 behind 0 (n96) spread 0.02 queue 5.0 ordered 1.0 | fill latency med Nones n0 hazard/3rds [0.0, 0.0, 0.0] unfilled rest 61.243s n111 | cause n40/112: plac0 queu0 thro0 life0 mark40
    flow if k ticks inside (prints/eligible): k0:0/32 k1:0/30 k2:0/17 k3:0/9 | fill by placement: None 0/16 rest_touch 0/96
books total 51

```
