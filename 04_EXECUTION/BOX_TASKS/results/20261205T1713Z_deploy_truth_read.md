# Box task `deploy_truth_read` — 20261205T1713Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T1713Z_deploy_truth_read.toml`
- note: W146.1: is the box at the merged earned_leaf commit (6d74d8d)?
- ran: 2026-12-05T17:13:29Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=323MB floor=250MB max_wait=40s
box HEAD 6a53c477 2026-12-05T09:04:36-08:00 Merge pull request #723 from eignacio1/session/20261205T163350Z-w146-3-nhl-flow-b1
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-05T17:09:15Z
  OK box HEAD 6a53c477 behind origin/main 6d74d8dd: 15 code file(s) a service or cron uses (src/prediction_market_bot/decision_trees/evidence/profit_bands.py, src/prediction_market_bot/quant/earned_leaf.py, src/prediction_market_bot/quant/leaf_key_fav.py) unpulled for 31.2 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb runs box HEAD code (6a53c477; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (6a53c477; started 2026-12-05T17:09:11Z)

```
