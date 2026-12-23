# Box task `deploy_truth_read` — 20261223T182401Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T182401Z_deploy_truth_read.toml`
- note: PM_MAP_ORDERS_OFF deploy check
- ran: 2026-12-23T18:24:25Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=387MB floor=250MB max_wait=40s
box HEAD 8d290aae 2026-12-23T10:19:19-08:00 Session close: W174.5 — MERGED: NO
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-23T18:23:11Z
  OK box HEAD 8d290aae = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (8d290aae; started 2026-12-23T18:21:27Z)

```
