# Box task `deploy_truth_read` — 20261208T101042Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T101042Z_deploy_truth_read.toml`
- note: SW-11 10:10Z: Look 2 pre-check
- ran: 2026-12-08T10:11:08Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=538MB floor=250MB max_wait=40s
box HEAD cca2ecd5 2026-12-07T21:35:33-08:00 SW-11: RUNNING measure R1/R2 (operator 12-07 21:32 PT), B-203, operator's win definition logged
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-08T10:08:03Z
  OK box HEAD cca2ecd5 = origin/main
  OK t4-mlb runs box HEAD code (cca2ecd5; started 2026-12-08T07:00:12Z)
  OK pmbot-web-dashboard runs box HEAD code (cca2ecd5; started 2026-12-08T07:00:10Z)

```
