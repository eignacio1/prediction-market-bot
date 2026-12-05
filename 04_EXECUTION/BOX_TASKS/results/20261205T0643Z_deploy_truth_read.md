# Box task `deploy_truth_read` — 20261205T0643Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T0643Z_deploy_truth_read.toml`
- note: W144.2: has the box deployed d9b1085 (slate_gap_read)?
- ran: 2026-12-05T06:43:27Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 0ef48c20 2026-12-04T19:13:48-08:00 SW-10: NHL T5 SHADOW follow-through: seat entries + live terminal pin (fix-everywhere)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T06:38:04Z
  OK box HEAD 0ef48c20 behind origin/main fb7744dc: 3 code file(s) a service or cron uses (scripts/box_tasks.py, scripts/slate_gap_read.py, tests/test_w144_2_slate_gap.py) unpulled for 3.8 min (alarm > 45 min; check logs/vps_deploy.log for a red gate or dirty-tree abort)
  OK t4-mlb runs box HEAD code (0ef48c20; started 2026-12-05T03:13:41Z)
  OK pmbot-web-dashboard runs box HEAD code (0ef48c20; started 2026-12-05T03:18:40Z)

```
