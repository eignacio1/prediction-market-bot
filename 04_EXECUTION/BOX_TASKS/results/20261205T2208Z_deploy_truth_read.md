# Box task `deploy_truth_read` — 20261205T2208Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T2208Z_deploy_truth_read.toml`
- note: W147.3: second check, box should carry 564549f
- ran: 2026-12-05T22:08:58Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=614MB floor=250MB max_wait=40s
box HEAD 7a0db3bb 2026-12-05T21:59:59+00:00 Box tasks: results 2026-12-05T21:59Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T22:08:03Z
  OK box HEAD 7a0db3bb = origin/main
  OK t4-mlb runs box HEAD code (7a0db3bb; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (7a0db3bb; started 2026-12-05T22:03:40Z)

```
