# Box task `combo_public_engine_read` — 20261223T071443Z_combo_public_engine_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T071443Z_combo_public_engine_read.toml`
- note: SW-12 overnight read
- ran: 2026-12-23T07:16:38Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/combo_box_settle.py public`

```
[mem-wait] waited 0s; MemAvailable=435MB floor=250MB max_wait=40s
sample=13877 every_leg_priced=4789 unpriced_by_sport={'NFL': 5161, 'NBA+NHL': 101, 'NBA': 2773, 'NHL': 310, 'NBA+NFL': 631, 'NBA+NFL+NHL': 89, 'NFL+NHL': 23} legs_wanted=48586 legs_found=21299

== independence-exact (multi_game) vs same_game
  multi_game n=4391 nights=44 price=0.1273 engine=0.1065 hit=0.1303 hit-price=[0.0029, -0.0197, 0.0291] hit-engine=[0.0238, -0.0003, 0.0505] brier price/engine=0.0872/0.0921 ll=0.2794/0.2962 d_brier=[0.0049, 0.0022, 0.0082] other_side_net=[-0.009, -0.0352, 0.0136]
   same_game n=398 nights=43 price=0.2486 engine=0.22 hit=0.3015 hit-price=[0.0529, -0.0568, 0.1735] hit-engine=[0.0815, -0.0333, 0.2062] brier price/engine=0.1633/0.1765 ll=0.477/0.5192 d_brier=[0.0132, 0.0029, 0.0227] other_side_net=[-0.0632, -0.185, 0.0473]

== multi_game by leg count
           2 n=447 nights=44 price=0.352 engine=0.3286 hit=0.3736 hit-price=[0.0216, -0.0154, 0.0614] hit-engine=[0.045, 0.0059, 0.0873] brier price/engine=0.2073/0.2202 ll=0.5966/0.6323 d_brier=[0.0129, 0.0063, 0.0196] other_side_net=[-0.0352, -0.0752, 0.0018]
           3 n=541 nights=44 price=0.253 engine=0.2197 hit=0.2588 hit-price=[0.0058, -0.0381, 0.0538] hit-engine=[0.039, -0.0071, 0.0894] brier price/engine=0.1571/0.168 ll=0.4716/0.4987 d_brier=[0.0109, 0.0036, 0.0185] other_side_net=[-0.0172, -0.0654, 0.0268]
           4 n=496 nights=44 price=0.1852 engine=0.1549 hit=0.1915 hit-price=[0.0063, -0.037, 0.0525] hit-engine=[0.0366, -0.0099, 0.0857] brier price/engine=0.1348/0.1457 ll=0.4144/0.4482 d_brier=[0.0109, 0.0034, 0.0191] other_side_net=[-0.0155, -0.0618, 0.0281]
         5-7 n=1183 nights=43 price=0.0952 engine=0.074 hit=0.1048 hit-price=[0.0096, -0.0217, 0.0422] hit-engine=[0.0308, -0.0014, 0.0629] brier price/engine=0.0832/0.0869 ll=0.2854/0.3037 d_brier=[0.0036, 0.0004, 0.0069] other_side_net=[-0.0149, -0.0475, 0.0164]
          8+ n=1724 nights=43 price=0.035 engine=0.0217 hit=0.0267 hit-price=[-0.0083, -0.0191, 0.0044] hit-engine=[0.005, -0.0055, 0.0176] brier price/engine=0.0231/0.0232 ll=0.094/0.0966 d_brier=[0.0001, -0.001, 0.0012] other_side_net=[0.0063, -0.0064, 0.017]

== multi_game by taker side
    taker_no n=83 nights=31 price=0.1864 engine=0.1707 hit=0.2651 hit-price=[0.0786, 0.0135, 0.1499] hit-engine=[0.0944, 0.0251, 0.1703] brier price/engine=0.1564/0.1667 ll=0.467/0.4956 d_brier=[0.0103, -0.0033, 0.0245] other_side_net=[-0.0875, -0.1579, -0.022]
   taker_yes n=4308 nights=44 price=0.1262 engine=0.1052 hit=0.1277 hit-price=[0.0015, -0.0215, 0.0268] hit-engine=[0.0224, -0.0014, 0.049] brier price/engine=0.0858/0.0906 ll=0.2758/0.2923 d_brier=[0.0048, 0.0021, 0.008] other_side_net=[-0.0075, -0.0329, 0.0155]

== multi_game by sport
         NBA n=2502 nights=41 price=0.1223 engine=0.1027 hit=0.1075 hit-price=[-0.0148, -0.03, 0.0031] hit-engine=[0.0048, -0.0106, 0.023] brier price/engine=0.0741/0.0764 ll=0.2403/0.2466 d_brier=[0.0023, 0.0004, 0.0043] other_side_net=[0.009, -0.0091, 0.0243]
     NBA+NFL n=287 nights=30 price=0.1178 engine=0.0963 hit=0.1254 hit-price=[0.0076, -0.0406, 0.0654] hit-engine=[0.0291, -0.0226, 0.0883] brier price/engine=0.0898/0.0936 ll=0.2861/0.3052 d_brier=[0.0039, -0.0015, 0.0095] other_side_net=[-0.0133, -0.0714, 0.035]
 NBA+NFL+NHL n=58 nights=21 price=0.0665 engine=0.0582 hit=0.0517 hit-price=[-0.0147, -0.0578, 0.0291] hit-engine=[-0.0065, -0.0532, 0.0424] brier price/engine=0.0379/0.039 ll=0.1291/0.132 d_brier=[0.0011, -0.0014, 0.0041] other_side_net=[0.0111, -0.0333, 0.0544]
     NBA+NHL n=180 nights=37 price=0.1089 engine=0.0994 hit=0.1111 hit-price=[0.0022, -0.0382, 0.0405] hit-engine=[0.0117, -0.0305, 0.0516] brier price/engine=0.0766/0.0783 ll=0.2487/0.2499 d_brier=[0.0017, -0.0012, 0.0047] other_side_net=[-0.0077, -0.0462, 0.0329]
         NFL n=1034 nights=10 price=0.144 engine=0.1104 hit=0.1934 hit-price=[0.0494, -0.0165, 0.1214] hit-engine=[0.083, 0.017, 0.1552] brier price/engine=0.1195/0.1325 ll=0.3775/0.4252 d_brier=[0.0131, 0.0027, 0.0243] other_side_net=[-0.0562, -0.1283, 0.0098]
     NFL+NHL n=17 nights=12 price=0.27 engine=0.2763 hit=0.1765 hit-price=[-0.0935, -0.2607, 0.0665] hit-engine=[-0.0998, -0.2787, 0.0689] brier price/engine=0.1343/0.1511 ll=0.4206/0.4612 d_brier=[0.0168, -0.0025, 0.0356] other_side_net=[0.0816, -0.0779, 0.2481]
         NHL n=313 nights=40 price=0.1356 engine=0.1368 hit=0.131 hit-price=[-0.0046, -0.0437, 0.0319] hit-engine=[-0.0058, -0.0445, 0.0288] brier price/engine=0.0953/0.0968 ll=0.3001/0.3059 d_brier=[0.0015, -0.0015, 0.0043] other_side_net=[-0.0019, -0.0388, 0.0374]
peak_rss_mb=108.8

```
