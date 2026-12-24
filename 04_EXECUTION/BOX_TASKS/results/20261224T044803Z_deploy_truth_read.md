# Box task `deploy_truth_read` — 20261224T044803Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T044803Z_deploy_truth_read.toml`
- note: SW-12: board fix deployed?
- ran: 2026-12-24T04:48:38Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=491MB floor=250MB max_wait=40s
box HEAD 8bd6b3eb 2026-12-23T20:41:21-08:00 Merge remote-tracking branch 'origin/main' into w174-land-b
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-24T04:48:03Z
  OK box HEAD 8bd6b3eb = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (8bd6b3eb; started 2026-12-24T04:43:37Z)

```
