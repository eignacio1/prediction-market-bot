# Box task `deploy_truth_read` — 20261231T034545Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261231T034545Z_deploy_truth_read.toml`
- note: before tonight's first server backup: is the sealed-name fix on the server
- ran: 2026-12-31T03:46:16Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=568MB floor=250MB max_wait=40s
box HEAD c8ecdd421 2026-12-30T19:15:53-08:00 Data source plan: what replaces the league feeds; NBA, MoneyPuck and API-Sports terms read
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-31T03:43:03Z
  OK box HEAD c8ecdd42 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (c8ecdd42; started 2026-12-31T03:13:36Z)

```
