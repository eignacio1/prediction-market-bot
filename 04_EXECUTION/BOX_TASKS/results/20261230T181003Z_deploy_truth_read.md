# Box task `deploy_truth_read` — 20261230T181003Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261230T181003Z_deploy_truth_read.toml`
- note: is #981 on the server
- ran: 2026-12-30T18:10:36Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=444MB floor=250MB max_wait=40s
box HEAD 6eb68b5d 2026-12-30T10:01:27-08:00 Land #981 (one sealed rule); fix the switch-list test and run it in prepush (W202)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-30T18:08:43Z
  OK box HEAD 6eb68b5d = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (6eb68b5d; started 2026-12-30T18:08:42Z)

```
