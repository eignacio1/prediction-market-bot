# Box task `leaf_key_fav_read` — 20261205T1750Z_leaf_key_fav_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T1750Z_leaf_key_fav_read.toml`
- note: W146.6: LEAF-KEY-FAV-FWD first box read: pre-11-12 look-back + forward counts; read-only, peak RSS printed
- ran: 2026-12-05T21:35:16Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=120M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/leaf_key_fav_read.py`

```
[mem-wait] waited 0s; MemAvailable=404MB floor=250MB max_wait=40s
LEAF-KEY-FAV-FWD | freeze 2026-12-05T16:42:15+00:00 | corpus cut 2026-11-12T00:25:00+00:00 | read 2026-12-05T21:34Z | files 45 | peak RSS 51.0 MB | skipped {"between_cut_and_freeze": 222836}
LOOK-BACK (pre-cut, descriptive, in-sample for v1, no verdict): 279345 deduped rows, 547 games, 464 v1 leaves
  moneyline unchanged: False | rows 7018 | NO-favoured rows 42 | relabelled rows 9 | pairs {"down>firmed": 9, "down>weakened": 729, "flat>flat": 4816, "na>na": 603, "up>firmed": 861}
  v1 leaves mixing favoured sides (minority side >= 10% of rows): 271 of 464 | leaves that split into >= 2 favoured-side leaves: 173
FORWARD (counts only below judged n 15 position-games per leaf-arm): rows 112 | leaves with games 25 | leaf-arm pairs 88 | at judged n 0 | recorded looks carried 0 | first looks this run 0
EARNED v1 LEAF NFL|NFL_SPREAD|T3|4|down: rows 207 games 70 | YES-favoured rows 0, NO-favoured rows 207
  -> NFL|NFL_SPREAD|T3|4|firmed rows 207 games 70 (YES-fav 0, NO-fav 207)
NFL SPREAD T3 cell, RIDE and MOMENTUM net per contract after fee, pre-cut, 90%% game-clustered interval (descriptive):
  v1  NFL|NFL_SPREAD|T3|2|down     RIDE +0.029 [-0.040,+0.099] g64  MOME -0.042 [-0.156,+0.075] g64
  v1  NFL|NFL_SPREAD|T3|2|flat     RIDE -0.030 [-0.059,+0.002] g84
  v1  NFL|NFL_SPREAD|T3|2|up       RIDE -0.091 [-0.149,-0.035] g64  MOME -0.036 [-0.162,+0.107] g64
  v1  NFL|NFL_SPREAD|T3|3|down     RIDE +0.062 [-0.005,+0.124] g61  MOME +0.001 [-0.082,+0.078] g61
  v1  NFL|NFL_SPREAD|T3|3|flat     RIDE -0.027 [-0.067,+0.015] g84
  v1  NFL|NFL_SPREAD|T3|3|up       RIDE +0.044 [-0.029,+0.113] g62  MOME -0.063 [-0.137,+0.019] g62
  v1  NFL|NFL_SPREAD|T3|4|down     RIDE +0.054 [-0.002,+0.098] g70  MOME +0.054 [-0.002,+0.098] g70
  v1  NFL|NFL_SPREAD|T3|4|flat     RIDE +0.020 [-0.009,+0.046] g85
  v1  NFL|NFL_SPREAD|T3|4|up       RIDE +0.029 [-0.023,+0.073] g62  MOME -0.054 [-0.098,-0.002] g62
  fav NFL|NFL_SPREAD|T3|2|firmed|NO      RIDE +0.002 [-0.115,+0.122] g56  MOME +0.002 [-0.115,+0.122] g56
  fav NFL|NFL_SPREAD|T3|2|firmed|YES     RIDE -0.123 [-0.274,+0.063] g41  MOME -0.123 [-0.274,+0.063] g41
  fav NFL|NFL_SPREAD|T3|2|flat|NO        RIDE -0.071 [-0.132,-0.011] g84
  fav NFL|NFL_SPREAD|T3|2|flat|YES       RIDE +0.042 [-0.046,+0.129] g78
  fav NFL|NFL_SPREAD|T3|2|weakened|NO    RIDE -0.069 [-0.199,+0.053] g52  MOME +0.024 [-0.098,+0.153] g52
  fav NFL|NFL_SPREAD|T3|2|weakened|YES   RIDE +0.084 [-0.070,+0.232] g33  MOME -0.129 [-0.277,+0.025] g33
  fav NFL|NFL_SPREAD|T3|3|firmed|NO      RIDE +0.042 [-0.045,+0.117] g56  MOME +0.042 [-0.045,+0.117] g56
  fav NFL|NFL_SPREAD|T3|3|firmed|YES     RIDE +0.036 [-0.224,+0.265] g15  MOME +0.036 [-0.224,+0.265] g15
  fav NFL|NFL_SPREAD|T3|3|flat|NO        RIDE -0.024 [-0.069,+0.021] g84
  fav NFL|NFL_SPREAD|T3|3|flat|YES       RIDE -0.051 [-0.217,+0.113] g27
  fav NFL|NFL_SPREAD|T3|3|weakened|NO    RIDE +0.046 [-0.029,+0.113] g56  MOME -0.085 [-0.151,-0.009] g56
  fav NFL|NFL_SPREAD|T3|3|weakened|YES   RIDE +0.162 [+0.017,+0.255] g13  MOME -0.202 [-0.294,-0.056] g13
  fav NFL|NFL_SPREAD|T3|4|firmed|NO      RIDE +0.054 [-0.002,+0.098] g70  MOME +0.054 [-0.002,+0.098] g70
  fav NFL|NFL_SPREAD|T3|4|firmed|YES     RIDE +0.150 [+0.150,+0.150] g1  MOME +0.150 [+0.150,+0.150] g1
  fav NFL|NFL_SPREAD|T3|4|flat|NO        RIDE +0.022 [-0.007,+0.048] g85
  fav NFL|NFL_SPREAD|T3|4|flat|YES       RIDE -0.318 [-0.754,+0.161] g3
  fav NFL|NFL_SPREAD|T3|4|weakened|NO    RIDE +0.029 [-0.023,+0.072] g62  MOME -0.055 [-0.099,-0.003] g62
full result: /opt/prediction-market-bot/exp_output/LEAF_KEY_FAV/result.json

```
