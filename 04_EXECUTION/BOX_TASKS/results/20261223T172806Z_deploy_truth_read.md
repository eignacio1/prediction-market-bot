# Box task `deploy_truth_read` — 20261223T172806Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261223T172806Z_deploy_truth_read.toml`
- note: code version
- ran: 2026-12-23T17:28:31Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=466MB floor=250MB max_wait=40s
box HEAD 64879bc4 2026-12-23T17:23:00+00:00 Box tasks: results 2026-12-23T17:23Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-23T17:23:10Z
  OK box HEAD 64879bc4 behind origin/main c0d065a1: 5 code file(s) a service or cron uses (12_EXPLORATORY/pooled_forward_1/looks/LOOK_1.json, CLAUDE.md, scripts/forward_counts_read.py) unpulled for 4.5 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb PAUSED (registry), not a failure and no restart owed: paused since 2026-12-09: MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training
  OK pmbot-web-dashboard runs box HEAD code (64879bc4; started 2026-12-23T17:20:51Z)

```
