# Box task `deploy_truth_read` — 20261215T214453Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261215T214453Z_deploy_truth_read.toml`
- note: SW-11 12-15 return check
- ran: 2026-12-15T21:45:14Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=654MB floor=250MB max_wait=40s
box HEAD 3d9e9692 2026-12-09T20:28:54-08:00 Wave 157 close + Wave 158 issued (5 blocks: run the reads, land PRs, GG-2076, Tuesday packet, NHL routing draft)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-15T21:43:03Z
  OK box HEAD 3d9e9692 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (3d9e9692; started 2026-12-10T06:50:48Z)

```
