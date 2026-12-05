# Box task `deploy_truth_read` — 20261205T1715Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T1715Z_deploy_truth_read.toml`
- note: W146.6 after #725 merged: confirm box code has leaf_key_fav_read before its request
- ran: 2026-12-05T17:09:40Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=347MB floor=250MB max_wait=40s
box HEAD 6a53c477 2026-12-05T09:04:36-08:00 Merge pull request #723 from eignacio1/session/20261205T163350Z-w146-3-nhl-flow-b1
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-05T17:09:15Z
  OK box HEAD 6a53c477 = origin/main
  OK t4-mlb runs box HEAD code (6a53c477; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (6a53c477; started 2026-12-05T17:09:11Z)

```
