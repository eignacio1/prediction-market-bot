# Box task `deploy_truth_read` — 20261205T172319Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T172319Z_deploy_truth_read.toml`
- note: W146.2 after #729 merge: box HEAD contains the map-arm fix?
- ran: 2026-12-05T17:23:41Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=286MB floor=250MB max_wait=40s
box HEAD 86d1dc0b 2026-12-05T17:14:01+00:00 Box tasks: results 2026-12-05T17:14Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T17:23:05Z
  OK box HEAD 86d1dc0b = origin/main
  OK t4-mlb runs box HEAD code (86d1dc0b; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (86d1dc0b; started 2026-12-05T17:14:28Z)

```
