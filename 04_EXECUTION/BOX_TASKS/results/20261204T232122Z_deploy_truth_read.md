# Box task `deploy_truth_read` — 20261204T232122Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T232122Z_deploy_truth_read.toml`
- note: SW-10: box HEAD has 829772f before evidence_weekly_install
- ran: 2026-12-04T23:21:42Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD d34971ca 2026-12-04T23:08:05+00:00 Box tasks: results 2026-12-04T23:08Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T23:18:04Z
  OK box HEAD d34971ca = origin/main
  OK t4-mlb runs box HEAD code (d34971ca; started 2026-12-04T21:53:48Z)
  OK pmbot-web-dashboard runs 626eacdf, box HEAD d34971ca: 2 file(s) it uses changed (src/prediction_market_bot/disk_retention.py, src/prediction_market_bot/pregame_shadow/silent_arms.py), 3.9h old (alarm > 6h)

```
