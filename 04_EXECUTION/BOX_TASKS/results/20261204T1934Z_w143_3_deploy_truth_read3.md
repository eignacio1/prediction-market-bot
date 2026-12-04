# Box task `deploy_truth_read` — 20261204T1934Z_w143_3_deploy_truth_read3

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1934Z_w143_3_deploy_truth_read3.toml`
- note: W143.3: third read - box deploys by 5-minute cron; is 6eb9ebb (NHL T5 tagging) on the box now
- ran: 2026-12-04T19:30:20Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD b6480f7c 2026-12-04T11:26:38-08:00 Session close: W143.4 — CLOSED
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-04T19:28:51Z
  OK box HEAD b6480f7c = origin/main
  OK t4-mlb runs box HEAD code (b6480f7c; started 2026-12-04T19:28:49Z)
  OK pmbot-web-dashboard runs box HEAD code (b6480f7c; started 2026-12-04T19:28:47Z)

```
