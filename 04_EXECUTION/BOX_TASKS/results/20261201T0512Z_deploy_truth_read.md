# Box task `deploy_truth_read` — 20261201T0512Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261201T0512Z_deploy_truth_read.toml`
- note: W135.4: re-read; first read ran at c955bfc before 80b23c8 deployed
- ran: 2026-12-01T05:13:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD c955bfc1 2026-11-30T21:06:46-08:00 DECISION_LOG: operator keeps Muse, aimed at bounds-pushing work (11-30 21:06 PT)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-01T05:08:05Z
  OK box HEAD c955bfc1 behind origin/main 605d8531: 5 code file(s) a service or cron uses (src/prediction_market_bot/archive_intake/__init__.py, src/prediction_market_bot/archive_intake/archive.py, src/prediction_market_bot/c1_signal_ingestion/__init__.py) unpulled for 2.1 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb runs box HEAD code (c955bfc1; started 2026-12-01T01:58:06Z)
  OK pmbot-web-dashboard runs box HEAD code (c955bfc1; started 2026-12-01T01:53:45Z)

```
