# Box task `archive_access_probe` — 20261221T232638Z_archive_access_probe

- request: `04_EXECUTION/BOX_TASKS/requests/20261221T232638Z_archive_access_probe.toml`
- note: SW-11: can the box credential read the archive?
- ran: 2026-12-21T23:27:04Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git ls-remote https://github.com/eignacio1/sports-intel-archive HEAD; echo probe_exit=$?`

```
[mem-wait] waited 0s; MemAvailable=514MB floor=250MB max_wait=40s
probe_exit=128

[stderr]
fatal: could not read Username for 'https://github.com': No such device or address

```
