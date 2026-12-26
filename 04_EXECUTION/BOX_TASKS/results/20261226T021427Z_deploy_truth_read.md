# Box task `deploy_truth_read` — 20261226T021427Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261226T021427Z_deploy_truth_read.toml`
- note: W181: is the server on the fixed commit before the 07:05Z board run
- ran: 2026-12-26T02:14:53Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=551MB floor=250MB max_wait=40s
box HEAD 08afc921 2026-12-25T18:07:28-08:00 Fix the import that failed CI on 605464ff6; prepush runs on CI's path (W181)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-26T02:13:03Z
  OK box HEAD 08afc921 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (08afc921; started 2026-12-26T02:08:46Z)

```
