# Box task `deploy_truth_read` — 20261223T191521Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T191521Z_deploy_truth_read.toml`
- note: before board_engines_install
- ran: 2026-12-23T19:15:48Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=532MB floor=250MB max_wait=40s
box HEAD 6de3ca8b 2026-12-23T11:09:42-08:00 Merge remote-tracking branch 'origin/main' into w174-land-b
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-23T19:13:34Z
  OK box HEAD 6de3ca8b = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (6de3ca8b; started 2026-12-23T19:13:33Z)

```
