# Box task `disk_retention_readback` — 20261208T010207Z_disk_retention_readback

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T010207Z_disk_retention_readback.toml`
- note: SW-11: live since 11-18 per registry, but 12-05 dry-run found 47d-old files uncompressed - is the cron installed and succeeding?
- ran: 2026-12-08T01:02:28Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `PYTHONPATH=src:. venv/bin/python scripts/disk_retention_install.py readback`

```
[mem-wait] waited 0s; MemAvailable=458MB floor=250MB max_wait=40s
CRONTAB BLOCK (1 lines):
# BEGIN W118.4 DISK RETENTION LINE
17 14 * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && PYTHONPATH=/opt/prediction-market-bot/src:/opt/prediction-market-bot nice -n 15 ionice -c3 /opt/predi
# END W118.4 DISK RETENTION LINE
DISK: 68.1% used, 7.9 GB free
COMPRESSED FILES (*.gz under exp_output/KALSHI_HISTORY): 99

LOG TAIL (logs/disk_retention.log), error lines in last 500: 0
OK   exp_output/PRICE_ARCHIVE/prices_2026-11-22.jsonl: compressed (83.6 MB freed)
OK   exp_output/KALSHI_HISTORY/thin_capture/candles_2026-12-04.jsonl: compressed (18.9 MB freed)
OK   exp_output/KALSHI_HISTORY/thin_capture/books_2026-12-03.jsonl: compressed (14.0 MB freed)
OK   exp_output/PRICE_ARCHIVE/depth_2026-11-22.jsonl: compressed (0.1 MB freed)
journald vacuum --vacuum-size=200M: rc=0 ['Vacuuming done, freed 0B of archived journals from /var/log/journal.']
compressed bytes freed: 116.6 MB

```
