# Box task `deploy_truth_read` — 20261204T1515Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1515Z_deploy_truth_read.toml`
- note: W141.1 step 4: is the merged PR #684 (2d41c019) on the box
- ran: 2026-12-04T15:15:51Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD f512a03c 2026-12-04T15:07:57+00:00 Box tasks: results 2026-12-04T15:07Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T15:13:02Z
  OK box HEAD f512a03c = origin/main
  OK t4-mlb runs box HEAD code (f512a03c; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs box HEAD code (f512a03c; started 2026-12-04T15:08:36Z)

```
