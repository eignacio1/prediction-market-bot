# Box task `deploy_truth_read` — 20261218T172145Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261218T172145Z_deploy_truth_read.toml`
- note: W162.1: is main (c07233c) deployed before the 04Z heavy runs
- ran: 2026-12-18T17:21:47Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=508MB floor=250MB max_wait=40s
box HEAD 31e01540 2026-12-18T09:17:30-08:00 W161.3: board-draws producer, challenger ledger v2 + board mode (paused, nothing installed) (#803)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-18T17:19:13Z
  OK box HEAD 31e01540 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (31e01540; started 2026-12-18T17:19:11Z)

```
