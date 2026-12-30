# Box task `mem_sample_read` — 20261229T074536Z_mem_sample_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261229T074536Z_mem_sample_read.toml`
- note: Memory by hour 00Z-07Z 12-29, before results_back_install
- ran: 2026-12-29T07:46:17Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00'`

```
[mem-wait] waited 0s; MemAvailable=627MB floor=250MB max_wait=40s
samples 40742  12-01 00:45Z -> 12-29 07:46Z
MIN MemAvailable 23 MB at 12-02 11:28Z (swapfree 929 MB, load 1.80, top demo_fill_forward_report.py 562 MB)
samples under 250 MB: 401
gaps > 3 min: 0
min per UTC hour: 12-01 00:105 12-01 01:332 12-01 02:283 12-01 03:433 12-01 04:375 12-01 05:423 12-01 06:415 12-01 07:472 12-01 08:515 12-01 09:489 12-01 10:26 12-01 11:34 12-01 12:436 12-01 13:157 12-01 14:373 12-01 15:498 12-01 16:311 12-01 17:256 12-01 18:120 12-01 19:202 12-01 20:194 12-01 21:185 12-01 22:270 12-01 23:71 12-02 00:257 12-02 01:309 12-02 02:299 12-02 03:268 12-02 04:449 12-02 05:497 12-02 06:376 12-02 07:504 12-02 08:487 12-02 09:379 12-02 10:377 12-02 11:23 12-02 12:390 12-02 13:192 12-02 14:341 12-02 15:516 12-02 16:517 12-02 17:51 12-02 18:37 12-02 19:35 12-02 20:94 12-02 21:105 12-02 22:51 12-02 23:63 12-03 00:222 12-03 01:42 12-03 02:85 12-03 03:142 12-03 04:58 12-03 05:330 12-03 06:253 12-03 07:473 12-03 08:429 12-03 09:451 12-03 10:406 12-03 11:303 12-03 12:442 12-03 13:188 12-03 14:366 12-03 15:460 12-03 16:159 12-03 17:158 12-03 18:58 12-03 19:105 12-03 20:86 12-03 21:127 12-03 22:256 12-03 23:50 12-04 00:156 12-04 01:413 12-04 02:288 12-04 03:514 12-04 04:484 12-04 05:432 12-04 06:326 12-04 07:429 12-04 08:534 12-04 09:534 12-04 10:530 12-04 11:317 12-04 12:534 12-04 13:422 12-04 14:369 12-04 15:428 12-04 16:386 12-04 17:274 12-04 18:238 12-04 19:160 12-04 20:294 12-04 21:351 12-04 22:324 12-04 23:149 12-05 00:286 12-05 01:294 12-05 02:265 12-05 03:404 12-05 04:404 12-05 05:486 12-05 06:230 12-05 07:406 12-05 08:398 12-05 09:417 12-05 10:467 12-05 11:281 12-05 12:469 12-05 13:352 12-05 14:344 12-05 15:412 12-05 16:252 12-05 17:172 12-05 18:102 12-05 19:148 12-05 20:186 12-05 21:183 12-05 22:196 12-05 23:182 12-06 00:160 12-06 01:337 12-06 02:177 12-06 03:493 12-06 04:484 12-06 05:476 12-06 06:366 12-06 07:467 12-06 08:473 12-06 09:476 12-06 10:463 12-06 11:311 12-06 12:466 12-06 13:318 12-06 14:343 12-06 15:278 12-06 16:268 12-06 17:111 12-06 18:191 12-06 19:79 12-06 20:139 12-06 21:165 12-06 22:280 12-06 23:233 12-07 00:296 12-07 01:344 12-07 02:463 12-07 03:440 12-07 04:501 12-07 05:480 12-07 06:318 12-07 07:479 12-07 08:493 12-07 09:481 12-07 10:483 12-07 11:313 12-07 12:499 12-07 13:342 12-07 14:376 12-07 15:483 12-07 16:369 12-07 17:249 12-07 18:155 12-07 19:240 12-07 20:237 12-07 21:306 12-07 22:500 12-07 23:305 12-08 00:268 12-08 01:309 12-08 02:510 12-08 03:489 12-08 04:433 12-08 05:344 12-08 06:523 12-08 07:329 12-08 08:570 12-08 09:513 12-08 10:27 12-08 11:316 12-08 12:537 12-08 13:410 12-08 14:424 12-08 15:507 12-08 16:350 12-08 17:294 12-08 18:361 12-08 19:315 12-08 20:400 12-08 21:402 12-08 22:344 12-08 23:302 12-09 00:339 12-09 01:470 12-09 02:341 12-09 03:341 12-09 04:252 12-09 05:406 12-09 06:470 12-09 07:514 12-09 08:577 12-09 09:516 12-09 10:517 12-09 11:299 12-09 12:520 12-09 13:421 12-09 14:527 12-09 15:407 12-09 16:351 12-09 17:274 12-09 18:258 12-09 19:306 12-09 20:304 12-09 21:372 12-09 22:387 12-09 23:456 12-10 00:362 12-10 01:348 12-10 02:402 12-10 03:343 12-10 04:377 12-10 05:377 12-10 06:323 12-10 07:367 12-10 08:367 12-10 09:364 12-10 10:379 12-10 11:297 12-10 12:400 12-10 13:335 12-10 14:508 12-10 15:504 12-10 16:346 12-10 17:332 12-10 18:242 12-10 19:283 12-10 20:289 12-10 21:210 12-10 22:433 12-10 23:240 12-11 00:323 12-11 01:270 12-11 02:244 12-11 03:477 12-11 04:483 12-11 05:508 12-11 06:478 12-11 07:577 12-11 08:573 12-11 09:567 12-11 10:569 12-11 11:292 12-11 12:576 12-11 13:400 12-11 14:541 12-11 15:512 12-11 16:420 12-11 17:484 12-11 18:314 12-11 19:300 12-11 20:473 12-11 21:471 12-11 22:442 12-11 23:217 12-12 00:81 12-12 01:337 12-12 02:450 12-12 03:465 12-12 04:457 12-12 05:422 12-12 06:411 12-12 07:443 12-12 08:348 12-12 09:424 12-12 10:430 12-12 11:306 12-12 12:495 12-12 13:328 12-12 14:492 12-12 15:427 12-12 16:372 12-12 17:279 12-12 18:328 12-12 19:297 12-12 20:336 12-12 21:274 12-12 22:306 12-12 23:250 12-13 00:282 12-13 01:329 12-13 02:293 12-13 03:468 12-13 04:476 12-13 05:492 12-13 06:389 12-13 07:492 12-13 08:493 12-13 09:492 12-13 10:490 12-13 11:303 12-13 12:493 12-13 13:301 12-13 14:470 12-13 15:395 12-13 16:358 12-13 17:193 12-13 18:250 12-13 19:236 12-13 20:284 12-13 21:312 12-13 22:315 12-13 23:262 12-14 00:350 12-14 01:366 12-14 02:477 12-14 03:486 12-14 04:479 12-14 05:511 12-14 06:347 12-14 07:447 12-14 08:480 12-14 09:412 12-14 10:405 12-14 11:282 12-14 12:407 12-14 13:338 12-14 14:502 12-14 15:496 12-14 16:499 12-14 17:306 12-14 18:278 12-14 19:209 12-14 20:311 12-14 21:435 12-14 22:369 12-14 23:210 12-15 00:299 12-15 01:300 12-15 02:310 12-15 03:470 12-15 04:438 12-15 05:508 12-15 06:366 12-15 07:552 12-15 08:512 12-15 09:513 12-15 10:95 12-15 11:268 12-15 12:514 12-15 13:438 12-15 14:510 12-15 15:509 12-15 16:454 12-15 17:374 12-15 18:339 12-15 19:417 12-15 20:262 12-15 21:405 12-15 22:467 12-15 23:252 12-16 00:163 12-16 01:260 12-16 02:303 12-16 03:183 12-16 04:388 12-16 05:382 12-16 06:173 12-16 07:505 12-16 08:500 12-16 09:495 12-16 10:383 12-16 11:325 12-16 12:428 12-16 13:446 12-16 14:497 12-16 15:499 12-16 16:372 12-16 17:330 12-16 18:221 12-16 19:326 12-16 20:336 12-16 21:471 12-16 22:465 12-16 23:237 12-17 00:231 12-17 01:256 12-17 02:433 12-17 03:474 12-17 04:394 12-17 05:472 12-17 06:347 12-17 07:503 12-17 08:500 12-17 09:499 12-17 10:501 12-17 11:312 12-17 12:502 12-17 13:440 12-17 14:504 12-17 15:502 12-17 16:374 12-17 17:263 12-17 18:239 12-17 19:344 12-17 20:341 12-17 21:450 12-17 22:485 12-17 23:243 12-18 00:350 12-18 01:277 12-18 02:465 12-18 03:470 12-18 04:472 12-18 05:386 12-18 06:371 12-18 07:362 12-18 08:369 12-18 09:395 12-18 10:397 12-18 11:311 12-18 12:428 12-18 13:464 12-18 14:489 12-18 15:487 12-18 16:385 12-18 17:247 12-18 18:176 12-18 19:372 12-18 20:280 12-18 21:232 12-18 22:309 12-18 23:215 12-19 00:345 12-19 01:218 12-19 02:341 12-19 03:461 12-19 04:230 12-19 05:482 12-19 06:304 12-19 07:430 12-19 08:477 12-19 09:312 12-19 10:474 12-19 11:311 12-19 12:478 12-19 13:459 12-19 14:481 12-19 15:479 12-19 16:377 12-19 17:154 12-19 18:128 12-19 19:170 12-19 20:351 12-19 21:293 12-19 22:282 12-19 23:370 12-20 00:312 12-20 01:335 12-20 02:405 12-20 03:477 12-20 04:458 12-20 05:483 12-20 06:367 12-20 07:459 12-20 08:475 12-20 09:474 12-20 10:473 12-20 11:246 12-20 12:472 12-20 13:443 12-20 14:338 12-20 15:322 12-20 16:368 12-20 17:201 12-20 18:248 12-20 19:203 12-20 20:187 12-20 21:312 12-20 22:206 12-20 23:206 12-21 00:333 12-21 01:395 12-21 02:296 12-21 03:448 12-21 04:387 12-21 05:494 12-21 06:384 12-21 07:385 12-21 08:493 12-21 09:476 12-21 10:447 12-21 11:217 12-21 12:490 12-21 13:414 12-21 14:487 12-21 15:488 12-21 16:356 12-21 17:139 12-21 18:184 12-21 19:300 12-21 20:124 12-21 21:141 12-21 22:123 12-21 23:258 12-22 00:216 12-22 01:167 12-22 02:220 12-22 03:346 12-22 04:240 12-22 05:460 12-22 06:305 12-22 07:470 12-22 08:506 12-22 09:490 12-22 10:64 12-22 11:310 12-22 12:494 12-22 13:441 12-22 14:490 12-22 15:489 12-22 16:316 12-22 17:231 12-22 18:217 12-22 19:349 12-22 20:315 12-22 21:230 12-22 22:344 12-22 23:257 12-23 00:185 12-23 01:335 12-23 02:390 12-23 03:453 12-23 04:369 12-23 05:470 12-23 06:152 12-23 07:212 12-23 08:331 12-23 09:403 12-23 10:467 12-23 11:218 12-23 12:267 12-23 13:367 12-23 14:479 12-23 15:436 12-23 16:495 12-23 17:307 12-23 18:236 12-23 19:446 12-23 20:454 12-23 21:476 12-23 22:455 12-23 23:417 12-24 00:473 12-24 01:449 12-24 02:472 12-24 03:469 12-24 04:400 12-24 05:467 12-24 06:411 12-24 07:469 12-24 08:475 12-24 09:476 12-24 10:479 12-24 11:287 12-24 12:478 12-24 13:475 12-24 14:480 12-24 15:418 12-24 16:391 12-24 17:469 12-24 18:458 12-24 19:397 12-24 20:485 12-24 21:490 12-24 22:466 12-24 23:452 12-25 00:460 12-25 01:401 12-25 02:389 12-25 03:435 12-25 04:462 12-25 05:456 12-25 06:455 12-25 07:439 12-25 08:469 12-25 09:470 12-25 10:396 12-25 11:292 12-25 12:472 12-25 13:440 12-25 14:355 12-25 15:444 12-25 16:308 12-25 17:466 12-25 18:290 12-25 19:78 12-25 20:402 12-25 21:253 12-25 22:468 12-25 23:462 12-26 00:375 12-26 01:380 12-26 02:206 12-26 03:470 12-26 04:461 12-26 05:466 12-26 06:345 12-26 07:386 12-26 08:425 12-26 09:472 12-26 10:437 12-26 11:326 12-26 12:395 12-26 13:418 12-26 14:468 12-26 15:470 12-26 16:478 12-26 17:214 12-26 18:459 12-26 19:349 12-26 20:468 12-26 21:196 12-26 22:255 12-26 23:410 12-27 00:198 12-27 01:467 12-27 02:256 12-27 03:470 12-27 04:466 12-27 05:465 12-27 06:466 12-27 07:472 12-27 08:463 12-27 09:438 12-27 10:444 12-27 11:287 12-27 12:472 12-27 13:441 12-27 14:460 12-27 15:270 12-27 16:247 12-27 17:225 12-27 18:295 12-27 19:200 12-27 20:411 12-27 21:481 12-27 22:138 12-27 23:394 12-28 00:208 12-28 01:157 12-28 02:471 12-28 03:478 12-28 04:477 12-28 05:477 12-28 06:478 12-28 07:483 12-28 08:474 12-28 09:477 12-28 10:478 12-28 11:272 12-28 12:452 12-28 13:440 12-28 14:472 12-28 15:478 12-28 16:480 12-28 17:465 12-28 18:469 12-28 19:143 12-28 20:477 12-28 21:158 12-28 22:466 12-28 23:364 12-29 00:402 12-29 01:410 12-29 02:387 12-29 03:452 12-29 04:458 12-29 05:456 12-29 06:380 12-29 07:405
top process at each UTC hourly minimum (hour: min MB at HH:MM, top process RSS MB):
  12-01 00: 105 MB at 00:45  run_nba_player_points_shadow.py 194 MB  <floor
  12-01 01: 332 MB at 01:47  run_nhl_shadow_staked.py 231 MB
  12-01 02: 283 MB at 02:13  python 267 MB
  12-01 03: 433 MB at 03:52  thin_market_depth_capture.py 112 MB
  12-01 04: 375 MB at 04:42  nba_combo_shadow.py 239 MB
  12-01 05: 423 MB at 05:53  demo_cancel_sweeper.py 135 MB
  12-01 06: 415 MB at 06:48  run_nba_engine_props_shadow.py 117 MB
  12-01 07: 472 MB at 07:07  demo_cancel_sweeper.py 112 MB
  12-01 08: 515 MB at 08:54  thin_market_depth_capture.py 113 MB
  12-01 09: 489 MB at 09:41  run_nba_engine_props_shadow.py 185 MB
  12-01 10: 26 MB at 10:57  run_evidence_weekly.py 627 MB  <floor
  12-01 11: 34 MB at 11:29  demo_fill_forward_report.py 670 MB  <floor
  12-01 12: 436 MB at 12:42  run_nba_engine_props_shadow.py 163 MB
  12-01 13: 157 MB at 13:53  calibration_engine.py 409 MB  <floor
  12-01 14: 373 MB at 14:01  run_nhl_shadow_staked.py 291 MB
  12-01 15: 498 MB at 15:53  thin_market_depth_capture.py 114 MB
  12-01 16: 311 MB at 16:43  python 269 MB
  12-01 17: 256 MB at 17:43  python 264 MB
  12-01 18: 120 MB at 18:54  python 321 MB  <floor
  12-01 19: 202 MB at 19:45  demo_fill_markout_collector.py 154 MB  <floor
  12-01 20: 194 MB at 20:55  demo_fill_markout_collector.py 141 MB  <floor
  12-01 21: 185 MB at 21:15  run_nba_player_points_shadow.py 136 MB  <floor
  12-01 22: 270 MB at 22:37  run_nhl_shadow_staked.py 210 MB
  12-01 23: 71 MB at 23:45  python 169 MB  <floor
  12-02 00: 257 MB at 00:43  python 284 MB
  12-02 01: 309 MB at 01:03  python 383 MB
  12-02 02: 299 MB at 02:43  python 320 MB
  12-02 03: 268 MB at 03:43  python 277 MB
  12-02 04: 449 MB at 04:42  nba_combo_shadow.py 136 MB
  12-02 05: 497 MB at 05:42  nba_combo_shadow.py 179 MB
  12-02 06: 376 MB at 06:45  demo_cancel_sweeper.py 136 MB
  12-02 07: 504 MB at 07:54  thin_market_depth_capture.py 115 MB
  12-02 08: 487 MB at 08:54  thin_market_depth_capture.py 117 MB
  12-02 09: 379 MB at 09:42  run_nba_engine_props_shadow.py 214 MB
  12-02 10: 377 MB at 10:42  run_nba_engine_props_shadow.py 220 MB
  12-02 11: 23 MB at 11:28  demo_fill_forward_report.py 562 MB  <floor
  12-02 12: 390 MB at 12:42  run_nba_engine_props_shadow.py 183 MB
  12-02 13: 192 MB at 13:53  calibration_engine.py 311 MB  <floor
  12-02 14: 341 MB at 14:01  run_nhl_shadow_staked.py 299 MB
  12-02 15: 516 MB at 15:53  thin_market_depth_capture.py 121 MB
  12-02 16: 517 MB at 16:52  thin_market_depth_capture.py 121 MB
  12-02 17: 51 MB at 17:45  python 286 MB  <floor
  12-02 18: 37 MB at 18:24  python 464 MB  <floor
  12-02 19: 35 MB at 19:45  python 236 MB  <floor
  12-02 20: 94 MB at 20:04  python 390 MB  <floor
  12-02 21: 105 MB at 21:34  python 413 MB  <floor
  12-02 22: 51 MB at 22:24  python 415 MB  <floor
  12-02 23: 63 MB at 23:24  python 478 MB  <floor
  12-03 00: 222 MB at 00:44  python 388 MB  <floor
  12-03 01: 42 MB at 01:18  capacity_read.py 574 MB  <floor
  12-03 02: 85 MB at 02:44  python 446 MB  <floor
  12-03 03: 142 MB at 03:14  python 434 MB  <floor
  12-03 04: 58 MB at 04:44  python 311 MB  <floor
  12-03 05: 330 MB at 05:10  python 170 MB
  12-03 06: 253 MB at 06:15  demo_fill_markout_collector.py 171 MB
  12-03 07: 473 MB at 07:43  nba_combo_shadow.py 92 MB
  12-03 08: 429 MB at 08:44  run_nba_engine_props_shadow.py 121 MB
  12-03 09: 451 MB at 09:44  run_nba_engine_props_shadow.py 106 MB
  12-03 10: 406 MB at 10:43  demo_cancel_sweeper.py 137 MB
  12-03 11: 303 MB at 11:27  demo_fill_forward_report.py 334 MB
  12-03 12: 442 MB at 12:44  run_nba_engine_props_shadow.py 99 MB
  12-03 13: 188 MB at 13:50  calibration_engine.py 365 MB  <floor
  12-03 14: 366 MB at 14:01  run_nhl_shadow_staked.py 291 MB
  12-03 15: 460 MB at 15:44  run_nba_engine_props_shadow.py 98 MB
  12-03 16: 159 MB at 16:54  python 385 MB  <floor
  12-03 17: 158 MB at 17:14  python 375 MB  <floor
  12-03 18: 58 MB at 18:25  python 276 MB  <floor
  12-03 19: 105 MB at 19:04  python 398 MB  <floor
  12-03 20: 86 MB at 20:54  python 491 MB  <floor
  12-03 21: 127 MB at 21:44  python 289 MB  <floor
  12-03 22: 256 MB at 22:24  python 306 MB
  12-03 23: 50 MB at 23:43  python 459 MB  <floor
  12-04 00: 156 MB at 00:23  python 304 MB  <floor
  12-04 01: 413 MB at 01:35  run_nhl_shadow_staked.py 142 MB
  12-04 02: 288 MB at 02:18  run_nhl_shadow_staked.py 235 MB  + demo_cancel_sweeper.py 142 MB
  12-04 03: 514 MB at 03:52  thin_market_depth_capture.py 116 MB  + multipathd 26 MB
  12-04 04: 484 MB at 04:42  nba_combo_shadow.py 183 MB  + multipathd 26 MB
  12-04 05: 432 MB at 05:44  web_dashboard.py 124 MB  + demo_cancel_sweeper.py 108 MB
  12-04 06: 326 MB at 06:07  python3 120 MB  + web_dashboard.py 106 MB
  12-04 07: 429 MB at 07:34  demo_cancel_sweeper.py 135 MB  + web_dashboard.py 125 MB
  12-04 08: 534 MB at 08:52  thin_market_depth_capture.py 116 MB  + multipathd 26 MB
  12-04 09: 534 MB at 09:52  thin_market_depth_capture.py 116 MB  + systemd-journald 29 MB
  12-04 10: 530 MB at 10:52  thin_market_depth_capture.py 116 MB  + fwupd 29 MB
  12-04 11: 317 MB at 11:27  demo_fill_forward_report.py 337 MB  + multipathd 26 MB
  12-04 12: 534 MB at 12:13  demo_cancel_sweeper.py 37 MB  + systemd-journald 30 MB
  12-04 13: 422 MB at 13:50  calibration_engine.py 212 MB  + multipathd 26 MB
  12-04 14: 369 MB at 14:01  run_nhl_shadow_staked.py 287 MB  + demo_cancel_sweeper.py 98 MB
  12-04 15: 428 MB at 15:10  demo_cancel_sweeper.py 138 MB  + web_dashboard.py 120 MB
  12-04 16: 386 MB at 16:35  run_nhl_shadow_staked.py 236 MB  + demo_cancel_sweeper.py 99 MB
  12-04 17: 274 MB at 17:25  demo_fill_markout_collector.py 122 MB  + web_dashboard.py 100 MB
  12-04 18: 238 MB at 18:55  run_nba_player_points_shadow.py 145 MB  + demo_fill_markout_collector.py 122 MB  <floor
  12-04 19: 160 MB at 19:05  demo_fill_markout_collector.py 161 MB  + prediction_market_bot.pregame_shadow.sil 152 MB  <floor
  12-04 20: 294 MB at 20:33  prediction_market_bot.nba_engine.live_v2 217 MB  + nhl_inplay_shadow.py 149 MB
  12-04 21: 351 MB at 21:35  run_nhl_shadow_staked.py 274 MB  + nhl_inplay_shadow.py 173 MB
  12-04 22: 324 MB at 22:06  run_nhl_shadow_staked.py 235 MB  + nhl_inplay_shadow.py 131 MB
  12-04 23: 149 MB at 23:35  demo_fill_markout_collector.py 165 MB  + demo_cancel_sweeper.py 109 MB  <floor
  12-05 00: 286 MB at 00:07  run_nhl_shadow_staked.py 289 MB  + nhl_inplay_shadow.py 168 MB
  12-05 01: 294 MB at 01:27  run_nhl_shadow_staked.py 266 MB  + nhl_inplay_shadow.py 159 MB
  12-05 02: 265 MB at 02:07  run_nhl_shadow_staked.py 292 MB  + nhl_inplay_shadow.py 119 MB
  12-05 03: 404 MB at 03:14  run_t4_mlb_live.py 142 MB  + prediction_market_bot.pregame_shadow.sil 133 MB
  12-05 04: 404 MB at 04:43  nba_combo_shadow.py 222 MB  + run_nfl_inplay_shadow.py 45 MB
  12-05 05: 486 MB at 05:54  thin_market_depth_capture.py 131 MB  + multipathd 26 MB
  12-05 06: 230 MB at 06:55  demo_fill_markout_collector.py 162 MB  + run_nba_player_points_shadow.py 136 MB  <floor
  12-05 07: 406 MB at 07:06  demo_cancel_sweeper.py 137 MB  + prediction_market_bot.pregame_shadow.sil 131 MB
  12-05 08: 398 MB at 08:51  demo_cancel_sweeper.py 124 MB  + leaf_map_forward_read.py 104 MB
  12-05 09: 417 MB at 09:53  thin_market_depth_capture.py 132 MB  + leaf_map_forward_read.py 103 MB
  12-05 10: 467 MB at 10:10  demo_cancel_sweeper.py 118 MB  + web_dashboard.py 105 MB
  12-05 11: 281 MB at 11:34  demo_fill_forward_report.py 263 MB  + demo_cancel_sweeper.py 34 MB
  12-05 12: 469 MB at 12:53  thin_market_depth_capture.py 132 MB  + multipathd 26 MB
  12-05 13: 352 MB at 13:53  thin_market_depth_capture.py 132 MB  + calibration_engine.py 119 MB
  12-05 14: 344 MB at 14:01  run_nhl_shadow_staked.py 290 MB  + demo_cancel_sweeper.py 133 MB
  12-05 15: 412 MB at 15:35  run_nhl_shadow_staked.py 288 MB  + demo_cancel_sweeper.py 76 MB
  12-05 16: 252 MB at 16:43  prediction_market_bot.nba_engine.live_v2 209 MB  + demo_cancel_sweeper.py 112 MB
  12-05 17: 172 MB at 17:43  prediction_market_bot.nba_engine.live_v2 187 MB  + demo_cancel_sweeper.py 126 MB  <floor
  12-05 18: 102 MB at 18:23  passyds_prekickoff_snapshot.py 160 MB  + prediction_market_bot.nba_engine.live 131 MB  <floor
  12-05 19: 148 MB at 19:49  run_pregame_shadow.py 95 MB  + nhl_inplay_shadow.py 95 MB  <floor
  12-05 20: 186 MB at 20:37  run_nhl_shadow_staked.py 174 MB  + demo_cancel_sweeper.py 142 MB  <floor
  12-05 21: 183 MB at 21:37  run_nhl_shadow_staked.py 280 MB  + run_nhl_shadow_staked.py 127 MB  <floor
  12-05 22: 196 MB at 22:29  proof_calendar.py 225 MB  + run_nhl_shadow_staked.py 118 MB  <floor
  12-05 23: 182 MB at 23:43  prediction_market_bot.nba_engine.live_v2 206 MB  + nhl_inplay_shadow.py 148 MB  <floor
  12-06 00: 160 MB at 00:15  run_nba_player_points_shadow.py 159 MB  + prediction_market_bot.nba_engine.live_v3 145 MB  <floor
  12-06 01: 337 MB at 01:43  nhl_inplay_shadow.py 187 MB  + nba_combo_shadow.py 182 MB
  12-06 02: 177 MB at 02:43  prediction_market_bot.nba_engine.live_v2 204 MB  + nhl_inplay_shadow.py 162 MB  <floor
  12-06 03: 493 MB at 03:42  nba_combo_shadow.py 170 MB  + multipathd 26 MB
  12-06 04: 484 MB at 04:03  nhl_inplay_shadow.py 185 MB  + run_nfl_inplay_shadow.py 49 MB
  12-06 05: 476 MB at 05:54  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-06 06: 366 MB at 06:13  nhl_inplay_shadow.py 172 MB  + demo_cancel_sweeper.py 131 MB
  12-06 07: 467 MB at 07:54  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-06 08: 473 MB at 08:54  thin_market_depth_capture.py 137 MB  + multipathd 26 MB
  12-06 09: 476 MB at 09:54  thin_market_depth_capture.py 138 MB  + multipathd 26 MB
  12-06 10: 463 MB at 10:11  run_pregame_shadow.py 157 MB  + demo_cancel_sweeper.py 124 MB
  12-06 11: 311 MB at 11:26  demo_fill_forward_report.py 337 MB  + multipathd 26 MB
  12-06 12: 466 MB at 12:12  run_pregame_shadow.py 145 MB  + run_nba_pregame_shadow.py 139 MB
  12-06 13: 318 MB at 13:53  thin_market_depth_capture.py 137 MB  + calibration_engine.py 124 MB
  12-06 14: 343 MB at 14:03  run_nhl_shadow_staked.py 202 MB  + demo_cancel_sweeper.py 144 MB
  12-06 15: 278 MB at 15:44  run_nhl_shadow_staked.py 158 MB  + demo_cancel_sweeper.py 113 MB
  12-06 16: 268 MB at 16:52  run_nhl_shadow_staked.py 158 MB  + thin_market_depth_capture.py 133 MB
  12-06 17: 111 MB at 17:43  passyds_prekickoff_snapshot.py 171 MB  + demo_cancel_sweeper.py 117 MB  <floor
  12-06 18: 191 MB at 18:09  run_nhl_shadow_staked.py 157 MB  + demo_cancel_sweeper.py 117 MB  <floor
  12-06 19: 79 MB at 19:43  run_nhl_shadow_staked.py 143 MB  + prediction_market_bot.nba_engine.live 132 MB  <floor
  12-06 20: 139 MB at 20:18  prediction_market_bot.nba_engine.live_v3 134 MB  + nhl_inplay_shadow.py 91 MB  <floor
  12-06 21: 165 MB at 21:35  run_nhl_shadow_staked.py 138 MB  + prediction_market_bot.pregame_shadow.sil 97 MB  <floor
  12-06 22: 280 MB at 22:45  run_nba_player_points_shadow.py 119 MB  + demo_cancel_sweeper.py 109 MB
  12-06 23: 233 MB at 23:43  prediction_market_bot.nba_engine.live_v2 153 MB  + demo_cancel_sweeper.py 117 MB  <floor
  12-07 00: 296 MB at 00:27  run_nhl_shadow_staked.py 225 MB  + demo_cancel_sweeper.py 132 MB
  12-07 01: 344 MB at 01:13  prediction_market_bot.nba_engine.live_v2 153 MB  + demo_cancel_sweeper.py 116 MB
  12-07 02: 463 MB at 02:17  demo_cancel_sweeper.py 120 MB  + run_nfl_inplay_shadow.py 49 MB
  12-07 03: 440 MB at 03:53  thin_market_depth_capture.py 117 MB  + run_nfl_inplay_shadow.py 49 MB
  12-07 04: 501 MB at 04:53  thin_market_depth_capture.py 115 MB  + run_nfl_inplay_shadow.py 49 MB
  12-07 05: 480 MB at 05:54  thin_market_depth_capture.py 117 MB  + multipathd 26 MB
  12-07 06: 318 MB at 06:43  demo_cancel_sweeper.py 116 MB  + nba_combo_shadow.py 95 MB
  12-07 07: 479 MB at 07:41  run_nba_engine_props_shadow.py 180 MB  + multipathd 26 MB
  12-07 08: 493 MB at 08:54  thin_market_depth_capture.py 118 MB  + multipathd 26 MB
  12-07 09: 481 MB at 09:54  thin_market_depth_capture.py 118 MB  + multipathd 26 MB
  12-07 10: 483 MB at 10:54  thin_market_depth_capture.py 118 MB  + multipathd 26 MB
  12-07 11: 313 MB at 11:26  demo_fill_forward_report.py 339 MB  + multipathd 26 MB
  12-07 12: 499 MB at 12:53  thin_market_depth_capture.py 118 MB  + multipathd 26 MB
  12-07 13: 342 MB at 13:53  calibration_engine.py 126 MB  + thin_market_depth_capture.py 118 MB
  12-07 14: 376 MB at 14:01  run_nhl_shadow_staked.py 232 MB  + demo_cancel_sweeper.py 137 MB
  12-07 15: 483 MB at 15:54  thin_market_depth_capture.py 118 MB  + multipathd 26 MB
  12-07 16: 369 MB at 16:35  run_nhl_shadow_staked.py 241 MB  + demo_cancel_sweeper.py 139 MB
  12-07 17: 249 MB at 17:23  prediction_market_bot.nba_engine.live_v2 161 MB  + run_nhl_shadow_staked.py 134 MB  <floor
  12-07 18: 155 MB at 18:43  prediction_market_bot.nba_engine.live_v2 162 MB  + run_nhl_shadow_staked.py 126 MB  <floor
  12-07 19: 240 MB at 19:43  prediction_market_bot.nba_engine.live_v2 147 MB  + demo_cancel_sweeper.py 110 MB  <floor
  12-07 20: 237 MB at 20:37  run_nhl_shadow_staked.py 179 MB  + run_nhl_shadow_staked.py 132 MB  <floor
  12-07 21: 306 MB at 21:07  run_nhl_shadow_staked.py 142 MB  + run_nhl_shadow_staked.py 132 MB
  12-07 22: 500 MB at 22:53  thin_market_depth_capture.py 119 MB  + run_nfl_inplay_shadow.py 49 MB
  12-07 23: 305 MB at 23:53  prediction_market_bot.nba_engine.live_v2 154 MB  + demo_cancel_sweeper.py 129 MB
  12-08 00: 268 MB at 00:54  prediction_market_bot.pregame_shadow.sil 130 MB  + run_ride_board.py 119 MB
  12-08 01: 309 MB at 01:27  run_nhl_shadow_staked.py 236 MB  + demo_cancel_sweeper.py 104 MB
  12-08 02: 510 MB at 02:40  run_nba_engine_props_shadow.py 141 MB  + multipathd 26 MB
  12-08 03: 489 MB at 03:53  thin_market_depth_capture.py 115 MB  + run_nfl_inplay_shadow.py 49 MB
  12-08 04: 433 MB at 04:25  web_dashboard.py 109 MB  + nhl_inplay_shadow.py 59 MB
  12-08 05: 344 MB at 05:41  demo_cancel_sweeper.py 125 MB  + run_nba_engine_props_shadow.py 119 MB
  12-08 06: 523 MB at 06:52  thin_market_depth_capture.py 113 MB  + multipathd 26 MB
  12-08 07: 329 MB at 07:02  python3 170 MB  + prediction_market_bot.pregame_shadow.sil 136 MB
  12-08 08: 570 MB at 08:40  run_nba_engine_props_shadow.py 135 MB  + systemd-journald 32 MB
  12-08 09: 513 MB at 09:53  thin_market_depth_capture.py 113 MB  + multipathd 26 MB
  12-08 10: 27 MB at 10:27  arm_orders_read.py 609 MB  + multipathd 26 MB  <floor
  12-08 11: 316 MB at 11:26  demo_fill_forward_report.py 340 MB  + multipathd 26 MB
  12-08 12: 537 MB at 12:52  thin_market_depth_capture.py 113 MB  + multipathd 26 MB
  12-08 13: 410 MB at 13:50  calibration_engine.py 236 MB  + multipathd 26 MB
  12-08 14: 424 MB at 14:01  run_nhl_shadow_staked.py 207 MB  + demo_cancel_sweeper.py 117 MB
  12-08 15: 507 MB at 15:53  thin_market_depth_capture.py 113 MB  + multipathd 26 MB
  12-08 16: 350 MB at 16:43  demo_cancel_sweeper.py 126 MB  + nba_combo_shadow.py 95 MB
  12-08 17: 294 MB at 17:49  run_props_arm_orders.py 128 MB  + run_ride_board.py 119 MB
  12-08 18: 361 MB at 18:52  run_nhl_shadow_staked.py 121 MB  + thin_market_depth_capture.py 111 MB
  12-08 19: 315 MB at 19:43  demo_cancel_sweeper.py 112 MB  + nba_combo_shadow.py 93 MB
  12-08 20: 400 MB at 20:41  run_nhl_shadow_staked.py 121 MB  + run_nba_engine_props_shadow.py 104 MB
  12-08 21: 402 MB at 21:05  run_nhl_shadow_staked.py 202 MB  + nhl_inplay_shadow.py 59 MB
  12-08 22: 344 MB at 22:05  run_nhl_shadow_staked.py 203 MB  + demo_cancel_sweeper.py 139 MB
  12-08 23: 302 MB at 23:45  nba_combo_shadow.py 157 MB  + run_nhl_shadow_staked.py 122 MB
  12-09 00: 339 MB at 00:27  run_nhl_shadow_staked.py 204 MB  + demo_cancel_sweeper.py 124 MB
  12-09 01: 470 MB at 01:26  run_pregame.py 237 MB  + multipathd 26 MB
  12-09 02: 341 MB at 02:27  run_nhl_shadow_staked.py 206 MB  + demo_cancel_sweeper.py 124 MB
  12-09 03: 341 MB at 03:55  prediction_market_bot.pregame_shadow.sil 141 MB  + demo_cancel_sweeper.py 105 MB
  12-09 04: 252 MB at 04:39  prediction_market_bot.pregame_shadow.sil 160 MB  + run_t4_mlb_live.py 133 MB
  12-09 05: 406 MB at 05:31  fwupd 181 MB  + web_dashboard.py 82 MB
  12-09 06: 470 MB at 06:14  prediction_market_bot.pregame_shadow.sil 142 MB  + web_dashboard.py 112 MB
  12-09 07: 514 MB at 07:55  thin_market_depth_capture.py 121 MB  + systemd-journald 37 MB
  12-09 08: 577 MB at 08:42  nba_combo_shadow.py 105 MB  + systemd-journald 28 MB
  12-09 09: 516 MB at 09:53  thin_market_depth_capture.py 122 MB  + multipathd 26 MB
  12-09 10: 517 MB at 10:52  thin_market_depth_capture.py 122 MB  + multipathd 26 MB
  12-09 11: 299 MB at 11:30  demo_fill_forward_report.py 349 MB  + multipathd 26 MB
  12-09 12: 520 MB at 12:53  thin_market_depth_capture.py 122 MB  + multipathd 26 MB
  12-09 13: 421 MB at 13:53  calibration_engine.py 137 MB  + thin_market_depth_capture.py 122 MB
  12-09 14: 527 MB at 14:03  run_nhl_shadow_staked.py 165 MB  + multipathd 26 MB
  12-09 15: 407 MB at 15:52  web_dashboard.py 144 MB  + thin_market_depth_capture.py 122 MB
  12-09 16: 351 MB at 16:42  web_dashboard.py 147 MB  + run_nba_engine_props_shadow.py 107 MB
  12-09 17: 274 MB at 17:09  prediction_market_bot.pregame_shadow.sil 133 MB  + run_pregame_shadow.py 123 MB
  12-09 18: 258 MB at 18:06  run_pregame_shadow.py 163 MB  + prediction_market_bot.pregame_shadow.sil 132 MB
  12-09 19: 306 MB at 19:07  run_nhl_shadow_staked.py 155 MB  + web_dashboard.py 132 MB
  12-09 20: 304 MB at 20:52  web_dashboard.py 140 MB  + prediction_market_bot.pregame_shadow.sil 130 MB
  12-09 21: 372 MB at 21:36  run_nhl_shadow_staked.py 162 MB  + web_dashboard.py 149 MB
  12-09 22: 387 MB at 22:11  prediction_market_bot.pregame_shadow.sil 139 MB  + web_dashboard.py 130 MB
  12-09 23: 456 MB at 23:01  run_t4_live.py 113 MB  + web_dashboard.py 81 MB
  12-10 00: 362 MB at 00:42  run_nba_engine_props_shadow.py 227 MB  + nba_combo_shadow.py 106 MB
  12-10 01: 348 MB at 01:42  run_nba_engine_props_shadow.py 233 MB  + nba_combo_shadow.py 105 MB
  12-10 02: 402 MB at 02:41  run_nba_engine_props_shadow.py 220 MB  + web_dashboard.py 63 MB
  12-10 03: 343 MB at 03:42  run_nba_engine_props_shadow.py 235 MB  + nba_combo_shadow.py 118 MB
  12-10 04: 377 MB at 04:42  run_nba_engine_props_shadow.py 207 MB  + nba_combo_shadow.py 115 MB
  12-10 05: 377 MB at 05:42  run_nba_engine_props_shadow.py 219 MB  + nba_combo_shadow.py 112 MB
  12-10 06: 323 MB at 06:51  python3 170 MB  + run_t4_mlb_live.py 142 MB
  12-10 07: 367 MB at 07:42  run_nba_engine_props_shadow.py 234 MB  + nba_combo_shadow.py 116 MB
  12-10 08: 367 MB at 08:42  run_nba_engine_props_shadow.py 223 MB  + nba_combo_shadow.py 125 MB
  12-10 09: 364 MB at 09:42  run_nba_engine_props_shadow.py 222 MB  + nba_combo_shadow.py 132 MB
  12-10 10: 379 MB at 10:42  run_nba_engine_props_shadow.py 223 MB  + nba_combo_shadow.py 115 MB
  12-10 11: 297 MB at 11:36  demo_fill_forward_report.py 347 MB  + multipathd 26 MB
  12-10 12: 400 MB at 12:42  run_nba_engine_props_shadow.py 200 MB  + nba_combo_shadow.py 115 MB
  12-10 13: 335 MB at 13:42  run_nba_engine_props_shadow.py 172 MB  + run_nhl_event_store_refresh.py 136 MB
  12-10 14: 508 MB at 14:53  thin_market_depth_capture.py 132 MB  + multipathd 26 MB
  12-10 15: 504 MB at 15:53  thin_market_depth_capture.py 133 MB  + systemd-journald 28 MB
  12-10 16: 346 MB at 16:53  thin_market_depth_capture.py 127 MB  + run_props_arm_orders.py 106 MB
  12-10 17: 332 MB at 17:53  prediction_market_bot.nba_engine.live_v2 138 MB  + thin_market_depth_capture.py 114 MB
  12-10 18: 242 MB at 18:54  prediction_market_bot.nba_engine.live_v3 163 MB  + thin_market_depth_capture.py 121 MB  <floor
  12-10 19: 283 MB at 19:44  prediction_market_bot.nba_engine.live_v3 163 MB  + run_ride_board.py 112 MB
  12-10 20: 289 MB at 20:24  prediction_market_bot.nba_engine.live_v3 163 MB  + run_ride_board.py 112 MB
  12-10 21: 210 MB at 21:53  prediction_market_bot.nba_engine.live_v2 138 MB  + thin_market_depth_capture.py 129 MB  <floor
  12-10 22: 433 MB at 22:19  run_ride_board.py 123 MB  + run_nba_pregame_shadow.py 84 MB
  12-10 23: 240 MB at 23:53  prediction_market_bot.nba_engine.live_v2 137 MB  + thin_market_depth_capture.py 123 MB  <floor
  12-11 00: 323 MB at 00:43  prediction_market_bot.nba_engine.live_v2 138 MB  + run_nba_engine_props_shadow.py 83 MB
  12-11 01: 270 MB at 01:27  run_pregame.py 213 MB  + run_nhl_shadow_staked.py 159 MB
  12-11 02: 244 MB at 02:45  run_nba_player_points_shadow.py 123 MB  + nba_combo_shadow.py 123 MB  <floor
  12-11 03: 477 MB at 03:03  prediction_market_bot.nba_engine.live_v2 138 MB  + run_nfl_inplay_shadow.py 49 MB
  12-11 04: 483 MB at 04:53  thin_market_depth_capture.py 124 MB  + run_nfl_inplay_shadow.py 49 MB
  12-11 05: 508 MB at 05:52  thin_market_depth_capture.py 124 MB  + multipathd 26 MB
  12-11 06: 478 MB at 06:11  python3 127 MB  + nhl_inplay_shadow.py 56 MB
  

[... 11015 bytes cut ...]

_shadow.py 233 MB  + run_ride_board.py 123 MB  <floor
  12-16 04: 388 MB at 04:42  nba_combo_shadow.py 278 MB  + multipathd 26 MB
  12-16 05: 382 MB at 05:42  nba_combo_shadow.py 298 MB  + multipathd 26 MB
  12-16 06: 173 MB at 06:45  nba_combo_shadow.py 327 MB  + run_nba_engine_props_shadow.py 71 MB  <floor
  12-16 07: 505 MB at 07:55  thin_market_depth_capture.py 135 MB  + fwupd 30 MB
  12-16 08: 500 MB at 08:53  thin_market_depth_capture.py 136 MB  + systemd-journald 35 MB
  12-16 09: 495 MB at 09:41  run_nba_engine_props_shadow.py 182 MB  + systemd-journald 38 MB
  12-16 10: 383 MB at 10:42  run_nba_engine_props_shadow.py 199 MB  + nba_combo_shadow.py 130 MB
  12-16 11: 325 MB at 11:39  demo_fill_forward_report.py 321 MB  + multipathd 26 MB
  12-16 12: 428 MB at 12:43  run_nba_engine_props_shadow.py 139 MB  + nba_combo_shadow.py 133 MB
  12-16 13: 446 MB at 13:40  run_nhl_event_store_refresh.py 192 MB  + run_nba_engine_props_shadow.py 125 MB
  12-16 14: 497 MB at 14:52  thin_market_depth_capture.py 140 MB  + systemd-journald 29 MB
  12-16 15: 499 MB at 15:52  thin_market_depth_capture.py 142 MB  + systemd-journald 34 MB
  12-16 16: 372 MB at 16:42  nba_combo_shadow.py 215 MB  + run_nba_engine_props_shadow.py 166 MB
  12-16 17: 330 MB at 17:53  thin_market_depth_capture.py 137 MB  + run_props_arm_orders.py 69 MB
  12-16 18: 221 MB at 18:54  prediction_market_bot.nba_engine.live_v3 164 MB  + thin_market_depth_capture.py 127 MB  <floor
  12-16 19: 326 MB at 19:49  run_props_arm_orders.py 124 MB  + run_ride_board.py 115 MB
  12-16 20: 336 MB at 20:48  run_props_arm_orders.py 119 MB  + nba_combo_shadow.py 89 MB
  12-16 21: 471 MB at 21:53  thin_market_depth_capture.py 143 MB  + run_nfl_inplay_shadow.py 49 MB
  12-16 22: 465 MB at 22:17  run_nba_pregame_shadow.py 98 MB  + nhl_inplay_shadow.py 51 MB
  12-16 23: 237 MB at 23:48  nba_combo_shadow.py 139 MB  + run_nhl_shadow_staked.py 124 MB  <floor
  12-17 00: 231 MB at 00:45  nba_combo_shadow.py 146 MB  + run_nba_player_points_shadow.py 126 MB  <floor
  12-17 01: 256 MB at 01:19  pytest 138 MB  + run_pregame_shadow.py 126 MB
  12-17 02: 433 MB at 02:52  thin_market_depth_capture.py 140 MB  + python3 117 MB
  12-17 03: 474 MB at 03:53  thin_market_depth_capture.py 135 MB  + run_nfl_inplay_shadow.py 49 MB
  12-17 04: 394 MB at 04:42  nba_combo_shadow.py 239 MB  + web_dashboard.py 43 MB
  12-17 05: 472 MB at 05:52  thin_market_depth_capture.py 136 MB  + web_dashboard.py 42 MB
  12-17 06: 347 MB at 06:44  python3 171 MB  + prediction_market_bot.pregame_shadow.sil 132 MB
  12-17 07: 503 MB at 07:53  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-17 08: 500 MB at 08:52  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-17 09: 499 MB at 09:53  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-17 10: 501 MB at 10:54  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-17 11: 312 MB at 11:39  demo_fill_forward_report.py 332 MB  + multipathd 26 MB
  12-17 12: 502 MB at 12:52  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-17 13: 440 MB at 13:40  run_nhl_event_store_refresh.py 195 MB  + run_nba_engine_props_shadow.py 131 MB
  12-17 14: 504 MB at 14:52  thin_market_depth_capture.py 136 MB  + multipathd 26 MB
  12-17 15: 502 MB at 15:52  thin_market_depth_capture.py 137 MB  + multipathd 26 MB
  12-17 16: 374 MB at 16:43  prediction_market_bot.nba_engine.live_v2 142 MB  + nba_combo_shadow.py 113 MB
  12-17 17: 263 MB at 17:44  nba_combo_shadow.py 185 MB  + prediction_market_bot.nba_engine.live_v3 164 MB
  12-17 18: 239 MB at 18:54  prediction_market_bot.nba_engine.live_v3 160 MB  + thin_market_depth_capture.py 117 MB  <floor
  12-17 19: 344 MB at 19:43  prediction_market_bot.nba_engine.live_v2 142 MB  + nba_combo_shadow.py 110 MB
  12-17 20: 341 MB at 20:43  prediction_market_bot.nba_engine.live_v2 142 MB  + nba_combo_shadow.py 97 MB
  12-17 21: 450 MB at 21:23  prediction_market_bot.nba_engine.live_v2 143 MB  + run_nfl_inplay_shadow.py 49 MB
  12-17 22: 485 MB at 22:53  thin_market_depth_capture.py 135 MB  + run_nfl_inplay_shadow.py 49 MB
  12-17 23: 243 MB at 23:45  run_nba_player_points_shadow.py 162 MB  + nba_combo_shadow.py 93 MB  <floor
  12-18 00: 350 MB at 00:41  run_pregame_shadow.py 99 MB  + run_nba_engine_props_shadow.py 92 MB
  12-18 01: 277 MB at 01:47  run_nhl_shadow_staked.py 135 MB  + nba_combo_shadow.py 115 MB
  12-18 02: 465 MB at 02:53  thin_market_depth_capture.py 139 MB  + run_nfl_inplay_shadow.py 49 MB
  12-18 03: 470 MB at 03:42  nba_combo_shadow.py 184 MB  + multipathd 26 MB
  12-18 04: 472 MB at 04:41  run_nba_engine_props_shadow.py 186 MB  + multipathd 26 MB
  12-18 05: 386 MB at 05:42  run_nba_engine_props_shadow.py 190 MB  + nba_combo_shadow.py 130 MB
  12-18 06: 371 MB at 06:53  thin_market_depth_capture.py 123 MB  + run_nba_engine_props_shadow.py 90 MB
  12-18 07: 362 MB at 07:42  run_nba_engine_props_shadow.py 221 MB  + nba_combo_shadow.py 126 MB
  12-18 08: 369 MB at 08:42  run_nba_engine_props_shadow.py 222 MB  + nba_combo_shadow.py 125 MB
  12-18 09: 395 MB at 09:42  run_nba_engine_props_shadow.py 193 MB  + nba_combo_shadow.py 126 MB
  12-18 10: 397 MB at 10:42  run_nba_engine_props_shadow.py 186 MB  + nba_combo_shadow.py 130 MB
  12-18 11: 311 MB at 11:39  demo_fill_forward_report.py 339 MB  + multipathd 26 MB
  12-18 12: 428 MB at 12:42  run_nba_engine_props_shadow.py 162 MB  + nba_combo_shadow.py 127 MB
  12-18 13: 464 MB at 13:52  thin_market_depth_capture.py 147 MB  + calibration_engine.py 40 MB
  12-18 14: 489 MB at 14:54  thin_market_depth_capture.py 147 MB  + multipathd 26 MB
  12-18 15: 487 MB at 15:53  thin_market_depth_capture.py 147 MB  + multipathd 26 MB
  12-18 16: 385 MB at 16:48  run_props_arm_orders.py 149 MB  + run_nba_engine_props_shadow.py 105 MB
  12-18 17: 247 MB at 17:53  prediction_market_bot.nba_engine.live_v2 141 MB  + thin_market_depth_capture.py 131 MB  <floor
  12-18 18: 176 MB at 18:15  run_nba_player_points_shadow.py 167 MB  + prediction_market_bot.pregame_shadow.sil 132 MB  <floor
  12-18 19: 372 MB at 19:42  run_nba_engine_props_shadow.py 204 MB  + nba_combo_shadow.py 124 MB
  12-18 20: 280 MB at 20:49  run_ride_board.py 113 MB  + nba_combo_shadow.py 85 MB
  12-18 21: 232 MB at 21:54  prediction_market_bot.nba_engine.live_v3 165 MB  + thin_market_depth_capture.py 158 MB  <floor
  12-18 22: 309 MB at 22:13  run_nba_pregame_shadow.py 165 MB  + prediction_market_bot.nba_engine.live_v2 141 MB
  12-18 23: 215 MB at 23:49  run_nba_player_points_shadow.py 170 MB  + nba_combo_shadow.py 121 MB  <floor
  12-19 00: 345 MB at 00:46  run_ride_board.py 123 MB  + run_nba_engine_props_shadow.py 100 MB
  12-19 01: 218 MB at 01:31  run_pregame.py 214 MB  + run_nhl_shadow_staked.py 160 MB  <floor
  12-19 02: 341 MB at 02:31  run_nhl_shadow_staked.py 159 MB  + run_ride_board.py 125 MB
  12-19 03: 461 MB at 03:53  thin_market_depth_capture.py 153 MB  + run_nfl_inplay_shadow.py 49 MB
  12-19 04: 230 MB at 04:13  run_accept.py 255 MB  + prediction_market_bot.nba_engine.live_v2 141 MB  <floor
  12-19 05: 482 MB at 05:52  thin_market_depth_capture.py 154 MB  + systemd-journald 28 MB
  12-19 06: 304 MB at 06:48  nba_combo_shadow.py 146 MB  + run_props_arm_orders.py 144 MB
  12-19 07: 430 MB at 07:53  thin_market_depth_capture.py 155 MB  + web_dashboard.py 64 MB
  12-19 08: 477 MB at 08:54  thin_market_depth_capture.py 155 MB  + systemd-journald 40 MB
  12-19 09: 312 MB at 09:17  exec_backfill_net_read.py 295 MB  + nhl_shadow_settle.py 46 MB
  12-19 10: 474 MB at 10:52  thin_market_depth_capture.py 156 MB  + systemd-journald 34 MB
  12-19 11: 311 MB at 11:38  demo_fill_forward_report.py 332 MB  + systemd-journald 26 MB
  12-19 12: 478 MB at 12:53  thin_market_depth_capture.py 156 MB  + systemd-journald 33 MB
  12-19 13: 459 MB at 13:52  thin_market_depth_capture.py 156 MB  + calibration_engine.py 41 MB
  12-19 14: 481 MB at 14:52  thin_market_depth_capture.py 156 MB  + systemd-journald 36 MB
  12-19 15: 479 MB at 15:52  thin_market_depth_capture.py 156 MB  + multipathd 26 MB
  12-19 16: 377 MB at 16:48  run_nba_engine_props_shadow.py 126 MB  + run_props_arm_orders.py 104 MB
  12-19 17: 154 MB at 17:53  prediction_market_bot.nba_engine.live 147 MB  + run_pregame_shadow.py 146 MB  <floor
  12-19 18: 128 MB at 18:16  run_nba_pregame_shadow.py 165 MB  + run_nba_pregame_shadow.py 164 MB  <floor
  12-19 19: 170 MB at 19:53  thin_market_depth_capture.py 128 MB  + run_pregame_shadow.py 124 MB  <floor
  12-19 20: 351 MB at 20:15  prediction_market_bot.nba_engine.live_v3 161 MB  + run_pregame_shadow.py 155 MB
  12-19 21: 293 MB at 21:45  prediction_market_bot.nba_engine.live_v3 166 MB  + run_pregame_shadow.py 92 MB
  12-19 22: 282 MB at 22:48  run_nba_player_points_shadow.py 190 MB  + run_props_arm_orders.py 128 MB
  12-19 23: 370 MB at 23:21  run_nhl_shadow_staked.py 139 MB  + run_ride_board.py 117 MB
  12-20 00: 312 MB at 00:44  prediction_market_bot.nba_engine.live_v3 165 MB  + run_pregame_shadow.py 154 MB
  12-20 01: 335 MB at 01:47  run_nba_engine_props_shadow.py 130 MB  + nba_combo_shadow.py 127 MB
  12-20 02: 405 MB at 02:19  run_nhl_shadow_staked.py 166 MB  + nhl_inplay_shadow.py 54 MB
  12-20 03: 477 MB at 03:52  thin_market_depth_capture.py 158 MB  + multipathd 26 MB
  12-20 04: 458 MB at 04:53  thin_market_depth_capture.py 159 MB  + run_nfl_inplay_shadow.py 49 MB
  12-20 05: 483 MB at 05:54  thin_market_depth_capture.py 159 MB  + multipathd 26 MB
  12-20 06: 367 MB at 06:52  thin_market_depth_capture.py 161 MB  + run_nba_engine_props_shadow.py 120 MB
  12-20 07: 459 MB at 07:05  run_nba_engine_props_shadow.py 102 MB  + run_nba_pregame_shadow.py 83 MB
  12-20 08: 475 MB at 08:53  thin_market_depth_capture.py 163 MB  + multipathd 26 MB
  12-20 09: 474 MB at 09:53  thin_market_depth_capture.py 165 MB  + multipathd 26 MB
  12-20 10: 473 MB at 10:52  thin_market_depth_capture.py 165 MB  + multipathd 26 MB
  12-20 11: 246 MB at 11:41  demo_fill_forward_report.py 265 MB  + run_nba_engine_props_shadow.py 177 MB  <floor
  12-20 12: 472 MB at 12:52  thin_market_depth_capture.py 165 MB  + multipathd 26 MB
  12-20 13: 443 MB at 13:53  thin_market_depth_capture.py 165 MB  + calibration_engine.py 44 MB
  12-20 14: 338 MB at 14:48  run_nba_engine_props_shadow.py 199 MB  + run_props_arm_orders.py 138 MB
  12-20 15: 322 MB at 15:48  run_props_arm_orders.py 140 MB  + run_nba_engine_props_shadow.py 109 MB
  12-20 16: 368 MB at 16:53  run_pregame_shadow.py 149 MB  + prediction_market_bot.nba_engine.live 144 MB
  12-20 17: 201 MB at 17:03  run_pregame_shadow.py 147 MB  + prediction_market_bot.nba_engine.live 106 MB  <floor
  12-20 18: 248 MB at 18:54  prediction_market_bot.nba_engine.live_v3 169 MB  + thin_market_depth_capture.py 164 MB  <floor
  12-20 19: 203 MB at 19:53  run_pregame_shadow.py 159 MB  + prediction_market_bot.nba_engine.live 131 MB  <floor
  12-20 20: 187 MB at 20:33  run_pregame_shadow.py 167 MB  + prediction_market_bot.nba_engine.live 146 MB  <floor
  12-20 21: 312 MB at 21:23  run_pregame_shadow.py 186 MB  + prediction_market_bot.nba_engine.live 147 MB
  12-20 22: 206 MB at 22:23  run_pregame_shadow.py 173 MB  + prediction_market_bot.nba_engine.live 146 MB  <floor
  12-20 23: 206 MB at 23:13  run_pregame_shadow.py 170 MB  + prediction_market_bot.nba_engine.live 141 MB  <floor
  12-21 00: 333 MB at 00:43  run_pregame_shadow.py 150 MB  + run_nhl_shadow_staked.py 108 MB
  12-21 01: 395 MB at 01:03  run_pregame_shadow.py 153 MB  + prediction_market_bot.nba_engine.live_v2 141 MB
  12-21 02: 296 MB at 02:49  nba_combo_shadow.py 209 MB  + run_props_arm_orders.py 86 MB
  12-21 03: 448 MB at 03:44  nba_combo_shadow.py 211 MB  + multipathd 26 MB
  12-21 04: 387 MB at 04:44  nba_combo_shadow.py 263 MB  + multipathd 26 MB
  12-21 05: 494 MB at 05:52  thin_market_depth_capture.py 141 MB  + multipathd 26 MB
  12-21 06: 384 MB at 06:49  run_nba_engine_props_shadow.py 107 MB  + nba_combo_shadow.py 70 MB
  12-21 07: 385 MB at 07:48  run_props_arm_orders.py 143 MB  + run_nba_engine_props_shadow.py 123 MB
  12-21 08: 493 MB at 08:52  thin_market_depth_capture.py 143 MB  + systemd-journald 29 MB
  12-21 09: 476 MB at 09:42  run_nba_engine_props_shadow.py 199 MB  + systemd-journald 30 MB
  12-21 10: 447 MB at 10:42  run_nba_engine_props_shadow.py 229 MB  + multipathd 26 MB
  12-21 11: 217 MB at 11:42  demo_fill_forward_report.py 317 MB  + run_nba_engine_props_shadow.py 142 MB  <floor
  12-21 12: 490 MB at 12:52  thin_market_depth_capture.py 148 MB  + systemd-journald 31 MB
  12-21 13: 414 MB at 13:41  run_nhl_event_store_refresh.py 165 MB  + run_nba_engine_props_shadow.py 147 MB
  12-21 14: 487 MB at 14:54  thin_market_depth_capture.py 147 MB  + systemd-journald 28 MB
  12-21 15: 488 MB at 15:53  thin_market_depth_capture.py 148 MB  + multipathd 26 MB
  12-21 16: 356 MB at 16:48  run_nba_engine_props_shadow.py 135 MB  + run_props_arm_orders.py 128 MB
  12-21 17: 139 MB at 17:53  run_pregame_shadow.py 148 MB  + thin_market_depth_capture.py 133 MB  <floor
  12-21 18: 184 MB at 18:16  run_pregame_shadow.py 141 MB  + run_nba_pregame_shadow.py 134 MB  <floor
  12-21 19: 300 MB at 19:53  prediction_market_bot.nba_engine.live_v2 142 MB  + thin_market_depth_capture.py 124 MB
  12-21 20: 124 MB at 20:53  run_pregame_shadow.py 178 MB  + thin_market_depth_capture.py 137 MB  <floor
  12-21 21: 141 MB at 21:53  run_pregame_shadow.py 170 MB  + nba_combo_shadow.py 127 MB  <floor
  12-21 22: 123 MB at 22:53  run_pregame_shadow.py 167 MB  + prediction_market_bot.nba_engine.live 122 MB  <floor
  12-21 23: 258 MB at 23:45  prediction_market_bot.nba_engine.live_v3 130 MB  + run_nba_engine_props_shadow.py 109 MB
  12-22 00: 216 MB at 00:56  nba_combo_shadow.py 159 MB  + run_nhl_shadow_staked.py 135 MB  <floor
  12-22 01: 167 MB at 01:14  run_nhl_shadow_staked.py 139 MB  + web_dashboard.py 136 MB  <floor
  12-22 02: 220 MB at 02:59  thin_market_depth_capture.py 230 MB  + run_nba_player_points_shadow.py 171 MB  <floor
  12-22 03: 346 MB at 03:03  run_pregame_shadow.py 147 MB  + prediction_market_bot.nba_engine.live_v2 144 MB
  12-22 04: 240 MB at 04:29  exec_backfill_net_read.py 288 MB  + run_ride_board.py 117 MB  <floor
  12-22 05: 460 MB at 05:43  nba_combo_shadow.py 183 MB  + multipathd 26 MB
  12-22 06: 305 MB at 06:55  thin_market_depth_capture.py 138 MB  + run_pregame_shadow.py 128 MB
  12-22 07: 470 MB at 07:53  thin_market_depth_capture.py 191 MB  + systemd-journald 36 MB
  12-22 08: 506 MB at 08:53  thin_market_depth_capture.py 140 MB  + systemd-journald 46 MB
  12-22 09: 490 MB at 09:52  thin_market_depth_capture.py 140 MB  + systemd-journald 53 MB
  12-22 10: 64 MB at 10:01  run_evidence_weekly.py 626 MB  + multipathd 26 MB  <floor
  12-22 11: 310 MB at 11:39  demo_fill_forward_report.py 335 MB  + systemd-journald 28 MB
  12-22 12: 494 MB at 12:52  thin_market_depth_capture.py 140 MB  + systemd-journald 27 MB
  12-22 13: 441 MB at 13:40  run_nhl_event_store_refresh.py 195 MB  + run_nba_engine_props_shadow.py 132 MB
  12-22 14: 490 MB at 14:52  thin_market_depth_capture.py 140 MB  + multipathd 26 MB
  12-22 15: 489 MB at 15:52  thin_market_depth_capture.py 140 MB  + multipathd 26 MB
  12-22 16: 316 MB at 16:48  run_nba_engine_props_shadow.py 224 MB  + run_props_arm_orders.py 143 MB
  12-22 17: 231 MB at 17:51  run_props_arm_orders.py 141 MB  + run_nba_engine_props_shadow.py 120 MB  <floor
  12-22 18: 217 MB at 18:55  thin_market_depth_capture.py 140 MB  + run_pregame_shadow.py 138 MB  <floor
  12-22 19: 349 MB at 19:53  thin_market_depth_capture.py 141 MB  + run_props_arm_orders.py 49 MB
  12-22 20: 315 MB at 20:48  run_nba_engine_props_shadow.py 136 MB  + run_props_arm_orders.py 130 MB
  12-22 21: 230 MB at 21:56  run_pregame_shadow.py 166 MB  + thin_market_depth_capture.py 140 MB  <floor
  12-22 22: 344 MB at 22:03  prediction_market_bot.nba_engine.live 141 MB  + run_ride_board.py 121 MB
  12-22 23: 257 MB at 23:23  run_nhl_shadow_staked.py 159 MB  + run_nba_pregame_shadow.py 139 MB
  12-23 00: 185 MB at 00:52  nba_combo_shadow.py 205 MB  + thin_market_depth_capture.py 141 MB  <floor
  12-23 01: 335 MB at 01:21  prediction_market_bot.pregame_shadow.sil 134 MB  + prediction_market_bot.pregame_shadow.sil 103 MB
  12-23 02: 390 MB at 02:15  prediction_market_bot.pregame_shadow.sil 134 MB  + web_dashboard.py 93 MB
  12-23 03: 453 MB at 03:01  prediction_market_bot.pregame_shadow.sil 138 MB  + web_dashboard.py 115 MB
  12-23 04: 369 MB at 04:22  run_nba_player_points_shadow.py 171 MB  + distance_to_optimum.py 168 MB
  12-23 05: 470 MB at 05:55  thin_market_depth_capture.py 147 MB  + multipathd 26 MB
  12-23 06: 152 MB at 06:59  proof_scoreboard.py 182 MB  + thin_market_depth_capture.py 181 MB  <floor
  12-23 07: 212 MB at 07:34  exec_backfill_net_read.py 284 MB  + run_nba_player_points_shadow.py 158 MB  <floor
  12-23 08: 331 MB at 08:57  thin_market_depth_capture.py 150 MB  + run_nba_engine_props_shadow.py 144 MB
  12-23 09: 403 MB at 09:12  run_nba_engine_props_shadow.py 149 MB  + run_nba_pregame_shadow.py 86 MB
  12-23 10: 467 MB at 10:42  run_nba_engine_props_shadow.py 202 MB  + multipathd 26 MB
  12-23 11: 218 MB at 11:41  demo_fill_forward_report.py 313 MB  + run_nba_engine_props_shadow.py 172 MB  <floor
  12-23 12: 267 MB at 12:59  run_nba_engine_props_shadow.py 155 MB  + thin_market_depth_capture.py 151 MB
  12-23 13: 367 MB at 13:00  thin_market_depth_capture.py 151 MB  + run_nba_engine_props_shadow.py 87 MB
  12-23 14: 479 MB at 14:55  thin_market_depth_capture.py 152 MB  + multipathd 26 MB
  12-23 15: 436 MB at 15:54  thin_market_depth_capture.py 149 MB  + prediction_market_bot.pregame_shadow.sil 137 MB
  12-23 16: 495 MB at 16:55  thin_market_depth_capture.py 149 MB  + multipathd 26 MB
  12-23 17: 307 MB at 17:23  prediction_market_bot.pregame_shadow.sil 136 MB  + prediction_market_bot.nba_engine.live 112 MB
  12-23 18: 236 MB at 18:13  run_pregame_shadow.py 166 MB  + prediction_market_bot.nba_engine.live_v2 141 MB  <floor
  12-23 19: 446 MB at 19:15  prediction_market_bot.pregame_shadow.sil 133 MB  + web_dashboard.py 125 MB
  12-23 20: 454 MB at 20:17  run_nba_pregame_shadow.py 140 MB  + web_dashboard.py 91 MB
  12-23 21: 476 MB at 21:54  thin_market_depth_capture.py 151 MB  + multipathd 26 MB
  12-23 22: 455 MB at 22:40  run_nba_engine_props_shadow.py 132 MB  + web_dashboard.py 95 MB
  12-23 23: 417 MB at 23:02  run_nba_pregame_shadow.py 142 MB  + run_t4_live.py 129 MB
  12-24 00: 473 MB at 00:52  thin_market_depth_capture.py 153 MB  + run_t4_live.py 63 MB
  12-24 01: 449 MB at 01:28  run_pregame.py 241 MB  + run_t4_live.py 63 MB
  12-24 02: 472 MB at 02:56  thin_market_depth_capture.py 144 MB  + run_t4_live.py 53 MB
  12-24 03: 469 MB at 03:52  thin_market_depth_capture.py 150 MB  + run_t4_live.py 53 MB
  12-24 04: 400 MB at 04:52  thin_market_depth_capture.py 150 MB  + web_dashboard.py 79 MB
  12-24 05: 467 MB at 05:56  thin_market_depth_capture.py 154 MB  + systemd-journald 27 MB
  12-24 06: 411 MB at 06:31  run_t4_mlb_live.py 114 MB  + web_dashboard.py 75 MB
  12-24 07: 469 MB at 07:56  thin_market_depth_capture.py 154 MB  + run_t4_mlb_live.py 46 MB
  12-24 08: 475 MB at 08:55  thin_market_depth_capture.py 151 MB  + run_t4_mlb_live.py 46 MB
  12-24 09: 476 MB at 09:55  thin_market_depth_capture.py 150 MB  + run_t4_mlb_live.py 46 MB
  12-24 10: 479 MB at 10:55  thin_market_depth_capture.py 150 MB  + multipathd 26 MB
  12-24 11: 287 MB at 11:41  demo_fill_forward_report.py 350 MB  + multipathd 26 MB
  12-24 12: 478 MB at 12:55  thin_market_depth_capture.py 150 MB  + systemd-journald 34 MB
  12-24 13: 475 MB at 13:53  thin_market_depth_capture.py 150 MB  + calibration_engine.py 45 MB
  12-24 14: 480 MB at 14:54  prediction_market_bot.pregame_shadow.sil 132 MB  + web_dashboard.py 93 MB
  12-24 15: 418 MB at 15:41  run_nba_engine_props_shadow.py 178 MB  + web_dashboard.py 108 MB
  12-24 16: 391 MB at 16:41  run_nba_engine_props_shadow.py 223 MB  + web_dashboard.py 110 MB
  12-24 17: 469 MB at 17:56  run_pregame.py 238 MB  + multipathd 26 MB
  12-24 18: 458 MB at 18:40  run_nba_engine_props_shadow.py 246 MB  + web_dashboard.py 34 MB
  12-24 19: 397 MB at 19:52  thin_market_depth_capture.py 150 MB  + web_dashboard.py 99 MB
  12-24 20: 485 MB at 20:52  thin_market_depth_capture.py 150 MB  + multipathd 26 MB
  12-24 21: 490 MB at 21:52  thin_market_depth_capture.py 150 MB  + multipathd 26 MB
  12-24 22: 466 MB at 22:41  run_nba_engine_props_shadow.py 258 MB  + multipathd 26 MB
  12-24 23: 452 MB at 23:41  run_nba_engine_props_shadow.py 258 MB  + run_t4_live.py 64 MB
  12-25 00: 460 MB at 00:41  run_nba_engine_props_shadow.py 242 MB  + run_t4_live.py 63 MB
  12-25 01: 401 MB at 01:26  run_pregame.py 238 MB  + prediction_market_bot.pregame_shadow.sil 136 MB
  12-25 02: 389 MB at 02:52  thin_market_depth_capture.py 151 MB  + web_dashboard.py 105 MB
  12-25 03: 435 MB at 03:41  run_nba_engine_props_shadow.py 211 MB  + web_dashboard.py 27 MB
  12-25 04: 462 MB at 04:40  run_nba_engine_props_shadow.py 242 MB  + multipathd 26 MB
  12-25 05: 456 MB at 05:41  run_nba_engine_props_shadow.py 222 MB  + multipathd 26 MB
  12-25 06: 455 MB at 06:41  run_nba_engine_props_shadow.py 263 MB  + multipathd 26 MB
  12-25 07: 439 MB at 07:52  thin_market_depth_capture.py 151 MB  + web_dashboard.py 44 MB
  12-25 08: 469 MB at 08:55  thin_market_depth_capture.py 151 MB  + multipathd 26 MB
  12-25 09: 470 MB at 09:55  thin_market_depth_capture.py 151 MB  + multipathd 26 MB
  12-25 10: 396 MB at 10:52  thin_market_depth_capture.py 151 MB  + web_dashboard.py 100 MB
  12-25 11: 292 MB at 11:40  demo_fill_forward_report.py 346 MB  + multipathd 26 MB
  12-25 12: 472 MB at 12:41  run_nba_engine_props_shadow.py 242 MB  + multipathd 26 MB
  12-25 13: 440 MB at 13:52  thin_market_depth_capture.py 151 MB  + calibration_engine.py 42 MB
  12-25 14: 355 MB at 14:42  run_nba_engine_props_shadow.py 186 MB  + web_dashboard.py 92 MB
  12-25 15: 444 MB at 15:40  run_nba_engine_props_shadow.py 238 MB  + web_dashboard.py 46 MB
  12-25 16: 308 MB at 16:43  run_props_arm_orders.py 317 MB  + nba_combo_shadow.py 81 MB
  12-25 17: 466 MB at 17:53  thin_market_depth_capture.py 151 MB  + multipathd 26 MB
  12-25 18: 290 MB at 18:43  run_props_arm_orders.py 315 MB  + nba_combo_shadow.py 68 MB
  12-25 19: 78 MB at 19:44  run_props_arm_orders.py 379 MB  + board_draws_produce.py 271 MB  <floor
  12-25 20: 402 MB at 20:11  run_pregame_shadow.py 155 MB  + web_dashboard.py 97 MB
  12-25 21: 253 MB at 21:43  run_props_arm_orders.py 404 MB  + nba_combo_shadow.py 66 MB
  12-25 22: 468 MB at 22:55  thin_market_depth_capture.py 150 MB  + multipathd 26 MB
  12-25 23: 462 MB at 23:55  thin_market_depth_capture.py 152 MB  + run_t4_live.py 35 MB
  12-26 00: 375 MB at 00:44  run_props_arm_orders.py 202 MB  + nba_combo_shadow.py 73 MB
  12-26 01: 380 MB at 01:26  run_pregame.py 204 MB  + web_dashboard.py 115 MB
  12-26 02: 206 MB at 02:43  run_props_arm_orders.py 408 MB  + nba_combo_shadow.py 70 MB  <floor
  12-26 03: 470 MB at 03:56  thin_market_depth_capture.py 148 MB  + multipathd 26 MB
  12-26 04: 461 MB at 04:55  thin_market_depth_capture.py 153 MB  + multipathd 26 MB
  12-26 05: 466 MB at 05:55  thin_market_depth_capture.py 154 MB  + multipathd 26 MB
  12-26 06: 345 MB at 06:42  run_nba_engine_props_shadow.py 173 MB  + web_dashboard.py 114 MB
  12-26 07: 386 MB at 07:56  thin_market_depth_capture.py 158 MB  + web_dashboard.py 92 MB
  12-26 08: 425 MB at 08:56  thin_market_depth_capture.py 158 MB  + prediction_market_bot.pregame_shadow.sil 133 MB
  12-26 09: 472 MB at 09:55  thin_market_depth_capture.py 154 MB  + multipathd 26 MB
  12-26 10: 437 MB at 10:41  run_nba_engine_props_shadow.py 281 MB  + multipathd 26 MB
  12-26 11: 326 MB at 11:36  demo_fill_forward_report.py 300 MB  + multipathd 26 MB
  12-26 12: 395 MB at 12:55  thin_market_depth_capture.py 155 MB  + web_dashboard.py 90 MB
  12-26 13: 418 MB at 13:33  run_nhl_event_store_refresh.py 190 MB  + web_dashboard.py 93 MB
  12-26 14: 468 MB at 14:55  thin_market_depth_capture.py 155 MB  + systemd-journald 30 MB
  12-26 15: 470 MB at 15:55  thin_market_depth_capture.py 155 MB  + systemd-journald 30 MB
  12-26 16: 478 MB at 16:54  thin_market_depth_capture.py 155 MB  + multipathd 26 MB
  12-26 17: 214 MB at 17:44  run_props_arm_orders.py 426 MB  + nba_combo_shadow.py 54 MB  <floor
  12-26 18: 459 MB at 18:41  run_nba_engine_props_shadow.py 263 MB  + multipathd 26 MB
  12-26 19: 349 MB at 19:44  run_props_arm_orders.py 191 MB  + nba_combo_shadow.py 57 MB
  12-26 20: 468 MB at 20:41  run_nba_engine_props_shadow.py 256 MB  + multipathd 26 MB
  12-26 21: 196 MB at 21:44  run_props_arm_orders.py 457 MB  + nba_combo_shadow.py 68 MB  <floor
  12-26 22: 255 MB at 22:43  run_props_arm_orders.py 372 MB  + nba_combo_shadow.py 64 MB
  12-26 23: 410 MB at 23:44  run_props_arm_orders.py 174 MB  + nba_combo_shadow.py 52 MB
  12-27 00: 198 MB at 00:43  run_props_arm_orders.py 472 MB  + nba_combo_shadow.py 42 MB  <floor
  12-27 01: 467 MB at 01:52  thin_market_depth_capture.py 155 MB  + multipathd 26 MB
  12-27 02: 256 MB at 02:43  run_props_arm_orders.py 415 MB  + nba_combo_shadow.py 39 MB
  12-27 03: 470 MB at 03:56  thin_market_depth_capture.py 147 MB  + multipathd 26 MB
  12-27 04: 466 MB at 04:54  thin_market_depth_capture.py 156 MB  + multipathd 26 MB
  12-27 05: 465 MB at 05:55  thin_market_depth_capture.py 156 MB  + systemd-journald 35 MB
  12-27 06: 466 MB at 06:56  thin_market_depth_capture.py 160 MB  + systemd-journald 28 MB
  12-27 07: 472 MB at 07:55  thin_market_depth_capture.py 156 MB  + systemd-journald 42 MB
  12-27 08: 463 MB at 08:40  run_nba_engine_props_shadow.py 255 MB  + systemd-journald 44 MB
  12-27 09: 438 MB at 09:41  run_nba_engine_props_shadow.py 279 MB  + systemd-journald 45 MB
  12-27 10: 444 MB at 10:41  run_nba_engine_props_shadow.py 277 MB  + systemd-journald 30 MB
  12-27 11: 287 MB at 11:41  demo_fill_forward_report.py 331 MB  + multipathd 26 MB
  12-27 12: 472 MB at 12:41  run_nba_engine_props_shadow.py 247 MB  + multipathd 26 MB
  12-27 13: 441 MB at 13:52  thin_market_depth_capture.py 159 MB  + calibration_engine.py 42 MB
  12-27 14: 460 MB at 14:33  run_board_engines.py 202 MB  + demo_cancel_sweeper.py 43 MB
  12-27 15: 270 MB at 15:51  run_props_arm_orders.py 391 MB  + multipathd 26 MB
  12-27 16: 247 MB at 16:44  run_props_arm_orders.py 378 MB  + nba_combo_shadow.py 68 MB  <floor
  12-27 17: 225 MB at 17:46  run_props_arm_orders.py 232 MB  + run_nba_engine_props_shadow.py 182 MB  <floor
  12-27 18: 295 MB at 18:47  run_props_arm_orders.py 256 MB  + run_nba_pregame_shadow.py 124 MB
  12-27 19: 200 MB at 19:48  run_props_arm_orders.py 456 MB  + multipathd 26 MB  <floor
  12-27 20: 411 MB at 20:43  run_nba_engine_props_shadow.py 186 MB  + run_props_arm_orders.py 164 MB
  12-27 21: 481 MB at 21:52  thin_market_depth_capture.py 156 MB  + multipathd 26 MB
  12-27 22: 138 MB at 22:46  run_props_arm_orders.py 443 MB  + run_ride_board.py 118 MB  <floor
  12-27 23: 394 MB at 23:43  run_props_arm_orders.py 278 MB  + nba_combo_shadow.py 52 MB
  12-28 00: 208 MB at 00:45  run_props_arm_orders.py 361 MB  + run_nba_player_points_shadow.py 157 MB  <floor
  12-28 01: 157 MB at 01:43  run_props_arm_orders.py 486 MB  + nba_combo_shadow.py 46 MB  <floor
  12-28 02: 471 MB at 02:52  thin_market_depth_capture.py 150 MB  + fwupd 29 MB
  12-28 03: 478 MB at 03:56  thin_market_depth_capture.py 149 MB  + multipathd 26 MB
  12-28 04: 477 MB at 04:53  thin_market_depth_capture.py 158 MB  + multipathd 26 MB
  12-28 05: 477 MB at 05:55  thin_market_depth_capture.py 158 MB  + multipathd 26 MB
  12-28 06: 478 MB at 06:40  run_nba_engine_props_shadow.py 245 MB  + multipathd 26 MB
  12-28 07: 483 MB at 07:53  thin_market_depth_capture.py 158 MB  + multipathd 26 MB
  12-28 08: 474 MB at 08:40  run_nba_engine_props_shadow.py 246 MB  + multipathd 26 MB
  12-28 09: 477 MB at 09:40  run_nba_engine_props_shadow.py 249 MB  + systemd-journald 28 MB
  12-28 10: 478 MB at 10:40  run_nba_engine_props_shadow.py 249 MB  + multipathd 26 MB
  12-28 11: 272 MB at 11:41  demo_fill_forward_report.py 363 MB  + multipathd 26 MB
  12-28 12: 452 MB at 12:41  run_nba_engine_props_shadow.py 262 MB  + multipathd 26 MB
  12-28 13: 440 MB at 13:53  thin_market_depth_capture.py 149 MB  + calibration_engine.py 46 MB
  12-28 14: 472 MB at 14:55  thin_market_depth_capture.py 150 MB  + multipathd 26 MB
  12-28 15: 478 MB at 15:54  thin_market_depth_capture.py 149 MB  + multipathd 26 MB
  12-28 16: 480 MB at 16:52  thin_market_depth_capture.py 149 MB  + multipathd 26 MB
  12-28 17: 465 MB at 17:40  run_nba_engine_props_shadow.py 257 MB  + multipathd 26 MB
  12-28 18: 469 MB at 18:43  run_props_arm_orders.py 166 MB  + nba_combo_shadow.py 86 MB
  12-28 19: 143 MB at 19:43  run_props_arm_orders.py 516 MB  + nba_combo_shadow.py 74 MB  <floor
  12-28 20: 477 MB at 20:55  thin_market_depth_capture.py 149 MB  + multipathd 26 MB
  12-28 21: 158 MB at 21:43  run_props_arm_orders.py 508 MB  + nba_combo_shadow.py 45 MB  <floor
  12-28 22: 466 MB at 22:40  run_nba_engine_props_shadow.py 248 MB  + multipathd 26 MB
  12-28 23: 364 MB at 23:41  run_nba_engine_props_shadow.py 219 MB  + web_dashboard.py 109 MB
  12-29 00: 402 MB at 00:52  thin_market_depth_capture.py 151 MB  + web_dashboard.py 74 MB
  12-29 01: 410 MB at 01:02  web_dashboard.py 135 MB  + run_nba_pregame_shadow.py 135 MB
  12-29 02: 387 MB at 02:40  run_nba_engine_props_shadow.py 251 MB  + web_dashboard.py 68 MB
  12-29 03: 452 MB at 03:56  thin_market_depth_capture.py 158 MB  + multipathd 26 MB
  12-29 04: 458 MB at 04:56  thin_market_depth_capture.py 158 MB  + multipathd 26 MB
  12-29 05: 456 MB at 05:40  run_nba_engine_props_shadow.py 255 MB  + multipathd 26 MB
  12-29 06: 380 MB at 06:42  run_nba_engine_props_shadow.py 307 MB  + multipathd 26 MB
  12-29 07: 405 MB at 07:42  run_nba_engine_props_shadow.py 298 MB  + systemd-journald 28 MB
MEMORY NOT GREEN (floor 250 MB; also needs 0 OOM kills from box_memory_read)

```
