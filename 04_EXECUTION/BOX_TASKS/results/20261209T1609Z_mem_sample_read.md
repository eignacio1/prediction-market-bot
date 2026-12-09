# Box task `mem_sample_read` — 20261209T1609Z_mem_sample_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261209T1609Z_mem_sample_read.toml`
- note: W154.1: memory check before demo_fill_counterparty_read (operator asked for a careful run)
- ran: 2026-12-09T16:09:48Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00'`

```
[mem-wait] waited 0s; MemAvailable=534MB floor=250MB max_wait=40s
samples 12445  12-01 00:45Z -> 12-09 16:09Z
MIN MemAvailable 23 MB at 12-02 11:28Z (swapfree 929 MB, load 1.80, top demo_fill_forward_report.py 562 MB)
samples under 250 MB: 296
gaps > 3 min: 0
min per UTC hour: 12-01 00:105 12-01 01:332 12-01 02:283 12-01 03:433 12-01 04:375 12-01 05:423 12-01 06:415 12-01 07:472 12-01 08:515 12-01 09:489 12-01 10:26 12-01 11:34 12-01 12:436 12-01 13:157 12-01 14:373 12-01 15:498 12-01 16:311 12-01 17:256 12-01 18:120 12-01 19:202 12-01 20:194 12-01 21:185 12-01 22:270 12-01 23:71 12-02 00:257 12-02 01:309 12-02 02:299 12-02 03:268 12-02 04:449 12-02 05:497 12-02 06:376 12-02 07:504 12-02 08:487 12-02 09:379 12-02 10:377 12-02 11:23 12-02 12:390 12-02 13:192 12-02 14:341 12-02 15:516 12-02 16:517 12-02 17:51 12-02 18:37 12-02 19:35 12-02 20:94 12-02 21:105 12-02 22:51 12-02 23:63 12-03 00:222 12-03 01:42 12-03 02:85 12-03 03:142 12-03 04:58 12-03 05:330 12-03 06:253 12-03 07:473 12-03 08:429 12-03 09:451 12-03 10:406 12-03 11:303 12-03 12:442 12-03 13:188 12-03 14:366 12-03 15:460 12-03 16:159 12-03 17:158 12-03 18:58 12-03 19:105 12-03 20:86 12-03 21:127 12-03 22:256 12-03 23:50 12-04 00:156 12-04 01:413 12-04 02:288 12-04 03:514 12-04 04:484 12-04 05:432 12-04 06:326 12-04 07:429 12-04 08:534 12-04 09:534 12-04 10:530 12-04 11:317 12-04 12:534 12-04 13:422 12-04 14:369 12-04 15:428 12-04 16:386 12-04 17:274 12-04 18:238 12-04 19:160 12-04 20:294 12-04 21:351 12-04 22:324 12-04 23:149 12-05 00:286 12-05 01:294 12-05 02:265 12-05 03:404 12-05 04:404 12-05 05:486 12-05 06:230 12-05 07:406 12-05 08:398 12-05 09:417 12-05 10:467 12-05 11:281 12-05 12:469 12-05 13:352 12-05 14:344 12-05 15:412 12-05 16:252 12-05 17:172 12-05 18:102 12-05 19:148 12-05 20:186 12-05 21:183 12-05 22:196 12-05 23:182 12-06 00:160 12-06 01:337 12-06 02:177 12-06 03:493 12-06 04:484 12-06 05:476 12-06 06:366 12-06 07:467 12-06 08:473 12-06 09:476 12-06 10:463 12-06 11:311 12-06 12:466 12-06 13:318 12-06 14:343 12-06 15:278 12-06 16:268 12-06 17:111 12-06 18:191 12-06 19:79 12-06 20:139 12-06 21:165 12-06 22:280 12-06 23:233 12-07 00:296 12-07 01:344 12-07 02:463 12-07 03:440 12-07 04:501 12-07 05:480 12-07 06:318 12-07 07:479 12-07 08:493 12-07 09:481 12-07 10:483 12-07 11:313 12-07 12:499 12-07 13:342 12-07 14:376 12-07 15:483 12-07 16:369 12-07 17:249 12-07 18:155 12-07 19:240 12-07 20:237 12-07 21:306 12-07 22:500 12-07 23:305 12-08 00:268 12-08 01:309 12-08 02:510 12-08 03:489 12-08 04:433 12-08 05:344 12-08 06:523 12-08 07:329 12-08 08:570 12-08 09:513 12-08 10:27 12-08 11:316 12-08 12:537 12-08 13:410 12-08 14:424 12-08 15:507 12-08 16:350 12-08 17:294 12-08 18:361 12-08 19:315 12-08 20:400 12-08 21:402 12-08 22:344 12-08 23:302 12-09 00:339 12-09 01:470 12-09 02:341 12-09 03:341 12-09 04:252 12-09 05:406 12-09 06:470 12-09 07:514 12-09 08:577 12-09 09:516 12-09 10:517 12-09 11:299 12-09 12:520 12-09 13:421 12-09 14:527 12-09 15:407 12-09 16:460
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
  12-09 16: 460 MB at 16:09  prediction_market_bot.pregame_shadow.sil 138 MB  + web_dashboard.py 132 MB
MEMORY NOT GREEN (floor 250 MB; also needs 0 OOM kills from box_memory_read)

```
