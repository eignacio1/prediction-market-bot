# Box task `deploy_truth_read` — 20261205T172837Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T172837Z_deploy_truth_read.toml`
- note: W146.2 recheck 2 after #729 (b3ef873)
- ran: 2026-12-05T17:28:58Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=346MB floor=250MB max_wait=40s
box HEAD 86d1dc0b 2026-12-05T17:14:01+00:00 Box tasks: results 2026-12-05T17:14Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T17:23:05Z
  OK box HEAD 86d1dc0b behind origin/main 34bf465f: 8 code file(s) a service or cron uses (src/prediction_market_bot/quant/leaf_map_v2_forward.py, 12_EXPLORATORY/earned_leaf/FIRST_READ_2026-12-05.md, scripts/distance_to_optimum.py) unpulled for 13.9 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb runs box HEAD code (86d1dc0b; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (86d1dc0b; started 2026-12-05T17:14:28Z)

```
