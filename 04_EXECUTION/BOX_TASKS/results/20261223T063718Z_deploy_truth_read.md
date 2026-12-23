# Box task `deploy_truth_read` — 20261223T063718Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T063718Z_deploy_truth_read.toml`
- note: SW-12 overnight read after the W172 deploy
- ran: 2026-12-23T06:37:46Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=608MB floor=250MB max_wait=40s
box HEAD 3eb65c66 2026-12-22T22:11:46-08:00 W136: waves list what we already own; early-handoff trigger removed (operator 12-22 22:11 PT)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-23T06:33:04Z
  OK box HEAD 3eb65c66 = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (3eb65c66; started 2026-12-23T06:21:42Z)

```
