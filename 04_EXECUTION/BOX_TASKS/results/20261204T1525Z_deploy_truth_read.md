# Box task `deploy_truth_read` — 20261204T1525Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1525Z_deploy_truth_read.toml`
- note: W141.2: box HEAD contains b013252 (challenger arm fix)?
- ran: 2026-12-04T15:26:10Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 1426047b 2026-12-04T07:22:39-08:00 Session claim: W141.6 — MERGED: NO, PR #686 parked awaiting operator go
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-04T15:23:03Z
  OK box HEAD 1426047b = origin/main
  OK t4-mlb runs box HEAD code (1426047b; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs 443da1b0, box HEAD 1426047b: 2 file(s) it uses changed (src/prediction_market_bot/c1_signal_ingestion/nba_apisports.py, src/prediction_market_bot/decision_trees/shadow_route.py), 0.1h old (alarm > 6h)

```
