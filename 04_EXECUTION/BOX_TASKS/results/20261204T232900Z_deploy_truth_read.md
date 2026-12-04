# Box task `deploy_truth_read` — 20261204T232900Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T232900Z_deploy_truth_read.toml`
- note: SW-10: recheck box HEAD
- ran: 2026-12-04T23:29:29Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 18f5fac6 2026-12-04T15:27:59-08:00 SW-10: NBA box source on API-NBA (restarts NBA box scores + finals); W144 logging keys pre-committed OFF
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-04T23:28:39Z
  OK box HEAD 18f5fac6 = origin/main
  OK t4-mlb runs box HEAD code (18f5fac6; started 2026-12-04T21:53:48Z)
  OK pmbot-web-dashboard runs box HEAD code (18f5fac6; started 2026-12-04T23:28:38Z)

```
