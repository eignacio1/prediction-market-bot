# Box task `mem_sample_read` — 20261203T134054Z_mem_sample_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T134054Z_mem_sample_read.toml`
- note: SW-10 morning GREEN read 12-03
- ran: 2026-12-03T13:41:17Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00'`

```
samples 3657  12-01 00:45Z -> 12-03 13:41Z
MIN MemAvailable 23 MB at 12-02 11:28Z (swapfree 929 MB, load 1.80, top demo_fill_forward_report.py 562 MB)
samples under 250 MB: 161
gaps > 3 min: 0
min per UTC hour: 12-01 00:105 12-01 01:332 12-01 02:283 12-01 03:433 12-01 04:375 12-01 05:423 12-01 06:415 12-01 07:472 12-01 08:515 12-01 09:489 12-01 10:26 12-01 11:34 12-01 12:436 12-01 13:157 12-01 14:373 12-01 15:498 12-01 16:311 12-01 17:256 12-01 18:120 12-01 19:202 12-01 20:194 12-01 21:185 12-01 22:270 12-01 23:71 12-02 00:257 12-02 01:309 12-02 02:299 12-02 03:268 12-02 04:449 12-02 05:497 12-02 06:376 12-02 07:504 12-02 08:487 12-02 09:379 12-02 10:377 12-02 11:23 12-02 12:390 12-02 13:192 12-02 14:341 12-02 15:516 12-02 16:517 12-02 17:51 12-02 18:37 12-02 19:35 12-02 20:94 12-02 21:105 12-02 22:51 12-02 23:63 12-03 00:222 12-03 01:42 12-03 02:85 12-03 03:142 12-03 04:58 12-03 05:330 12-03 06:253 12-03 07:473 12-03 08:429 12-03 09:451 12-03 10:406 12-03 11:303 12-03 12:442 12-03 13:496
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
  12-03 13: 496 MB at 13:30  run_nhl_event_store_refresh.py 141 MB
MEMORY NOT GREEN (floor 250 MB; also needs 0 OOM kills from box_memory_read)

```
