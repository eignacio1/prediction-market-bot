# Box task `deploy_truth_read` — 20261204T1505Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1505Z_deploy_truth_read.toml`
- note: W141.2 deploy check: challenger map candidate live on box HEAD
- ran: 2026-12-04T15:05:40Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 85ba7cb1 2026-12-04T05:43:09-08:00 SW-10: GREEN read #2 - memory GREEN, combo RFQ silent (new GG); nothing filed
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T15:03:02Z
  OK box HEAD 85ba7cb1 = origin/main
  OK t4-mlb runs box HEAD code (85ba7cb1; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs box HEAD code (85ba7cb1; started 2026-12-04T07:33:28Z)

```
