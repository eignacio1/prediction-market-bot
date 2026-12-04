# Box task `deploy_truth_read` — 20261204T0709Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0709Z_deploy_truth_read.toml`
- note: W141.6 step 1: is W140.4 merge ea02270 on the box
- ran: 2026-12-04T07:09:47Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 73bed568 2026-12-03T23:06:28-08:00 SW-10: W141.7 NBA box scores from API-NBA (D5; operator created the account)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-04T07:08:03Z
  OK box HEAD 73bed568 = origin/main
  OK t4-mlb runs box HEAD code (73bed568; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs box HEAD code (73bed568; started 2026-12-04T07:03:32Z)

```
