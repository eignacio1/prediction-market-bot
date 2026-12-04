# Box task `deploy_truth_read` — 20261204T0724Z_c_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0724Z_c_deploy_truth_read.toml`
- note: W141.6: is the state_sizes_read merge (310097b) on the box
- ran: 2026-12-04T07:24:35Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 310097bb 2026-12-03T23:19:58-08:00 Merge pull request #681 from eignacio1/session/20261204T070843Z-w141-6-box-readers
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-04T07:23:31Z
  OK box HEAD 310097bb = origin/main
  OK t4-mlb runs box HEAD code (310097bb; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs box HEAD code (310097bb; started 2026-12-04T07:23:30Z)

```
