# Box task `deploy_truth_read` — 20261224T043536Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T043536Z_deploy_truth_read.toml`
- note: SW-12: is the conviction board on the box
- ran: 2026-12-24T04:36:02Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=632MB floor=250MB max_wait=40s
box HEAD f5c6b940 2026-12-24T03:44:24+00:00 Muse live: daily refresh 2026-12-24T03:44Z (data-only)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-24T04:33:03Z
  OK box HEAD f5c6b940 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (f5c6b940; started 2026-12-24T01:38:38Z)

```
