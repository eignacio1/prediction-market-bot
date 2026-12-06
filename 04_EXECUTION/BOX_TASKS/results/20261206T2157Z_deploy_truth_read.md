# Box task `deploy_truth_read` — 20261206T2157Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261206T2157Z_deploy_truth_read.toml`
- note: W149.3: is #746 (map_leaf_cause_read, own-arm readers) on the box?
- ran: 2026-12-06T21:58:19Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=414MB floor=250MB max_wait=40s
box HEAD 59ffa58c 2026-12-06T21:47:52+00:00 Box tasks: results 2026-12-06T21:47Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-06T21:53:05Z
  OK box HEAD 59ffa58c behind origin/main 51545036: 16 code file(s) a service or cron uses (scripts/web_dashboard.py, src/prediction_market_bot/decision_trees/candidate_arm.py, src/prediction_market_bot/decision_trees/coverage.py) unpulled for 2.7 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb runs box HEAD code (59ffa58c; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (59ffa58c; started 2026-12-06T21:49:01Z)

```
