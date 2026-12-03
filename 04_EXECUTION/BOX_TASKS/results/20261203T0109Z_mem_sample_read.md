# Box task `mem_sample_read` — 20261203T0109Z_mem_sample_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261203T0109Z_mem_sample_read.toml`
- note: W137.4: post-deploy read (box deployed f535e023 at 01:08:59Z)
- ran: 2026-12-03T01:10:04Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/mem_sample_read.py --since '2026-12-01 00:00'`

```
samples 2906  12-01 00:45Z -> 12-03 01:10Z
MIN MemAvailable 23 MB at 12-02 11:28Z (swapfree 929 MB, load 1.80, top demo_fill_forward_report.py 562 MB)
samples under 250 MB: 127
gaps > 3 min: 0
min per UTC hour: 12-01 00:105 12-01 01:332 12-01 02:283 12-01 03:433 12-01 04:375 12-01 05:423 12-01 06:415 12-01 07:472 12-01 08:515 12-01 09:489 12-01 10:26 12-01 11:34 12-01 12:436 12-01 13:157 12-01 14:373 12-01 15:498 12-01 16:311 12-01 17:256 12-01 18:120 12-01 19:202 12-01 20:194 12-01 21:185 12-01 22:270 12-01 23:71 12-02 00:257 12-02 01:309 12-02 02:299 12-02 03:268 12-02 04:449 12-02 05:497 12-02 06:376 12-02 07:504 12-02 08:487 12-02 09:379 12-02 10:377 12-02 11:23 12-02 12:390 12-02 13:192 12-02 14:341 12-02 15:516 12-02 16:517 12-02 17:51 12-02 18:37 12-02 19:35 12-02 20:94 12-02 21:105 12-02 22:51 12-02 23:63 12-03 00:222 12-03 01:174
MEMORY NOT GREEN (floor 250 MB; also needs 0 OOM kills from box_memory_read)

```
