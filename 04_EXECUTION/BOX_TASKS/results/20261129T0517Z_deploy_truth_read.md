# Box task `deploy_truth_read` — 20261129T0517Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0517Z_deploy_truth_read.toml`
- note: W133.1 confirm #626 deployed
- ran: 2026-11-29T05:18:13Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD da8c18d4 2026-11-28T20:31:49-08:00 Wave 132 window close-out (docs only): queue archive, W71 window error, DOCTRINE reviewed, CLAUDE.md now block (#628)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-11-29T05:13:02Z
  OK box HEAD da8c18d4 behind origin/main f4eba139: 3 code file(s) a service or cron uses (src/prediction_market_bot/c4_risk_engine/exposure_gate.py, scripts/nhl_shadow_settle.py, tests/test_w133_shadow_state_stream.py) unpulled for 0.5 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb runs box HEAD code (da8c18d4; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (da8c18d4; started 2026-11-29T04:33:51Z)

```
