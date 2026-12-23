# Box task `deploy_truth_read` — 20261223T201551Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T201551Z_deploy_truth_read.toml`
- note: before env_bak_check
- ran: 2026-12-23T20:16:22Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=430MB floor=250MB max_wait=40s
box HEAD ddb6d67c 2026-12-23T20:11:38+00:00 Box tasks: results 2026-12-23T20:11Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-23T20:13:37Z
  OK box HEAD ddb6d67c = origin/main
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (ddb6d67c; started 2026-12-23T20:13:37Z)

```
