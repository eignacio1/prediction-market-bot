# Box task `deploy_truth_read` — 20261204T1545Z_w141_4_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1545Z_w141_4_deploy_truth_read.toml`
- note: W141.4 post-merge: v3 challenger code on main, switch OFF; confirm box HEAD and no new red
- ran: 2026-12-04T15:37:21Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 1770f9cd 2026-12-04T07:35:48-08:00 W141.7b: API-NBA free-plan date window (skip blocked dates) (#690)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-04T15:33:05Z
  OK box HEAD 1770f9cd = origin/main
  OK t4-mlb runs box HEAD code (1770f9cd; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs 8f62a267, box HEAD 1770f9cd: 1 file(s) it uses changed (src/prediction_market_bot/c1_signal_ingestion/nba_apisports.py), 0.0h old (alarm > 6h)

```
