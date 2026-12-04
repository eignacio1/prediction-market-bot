# Box task `deploy_truth_read` — 20261204T1720Z_w142_4_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T1720Z_w142_4_deploy_truth_read.toml`
- note: W142.4 post-merge: silent-arm windows follow cron + DATA_SOURCES registry on main (0fdbd2f); confirm box HEAD and no new red
- ran: 2026-12-04T17:20:25Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 0336d63c 2026-12-04T09:02:38-08:00 SW-10: W142.5 D6 by profit + W142.6 NFL in-play via API-Sports (audited; NHL goalie block reworked out)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T17:18:03Z
  OK box HEAD 0336d63c = origin/main
  OK t4-mlb runs box HEAD code (0336d63c; started 2026-12-04T06:49:01Z)
  OK pmbot-web-dashboard runs box HEAD code (0336d63c; started 2026-12-04T16:53:39Z)

```
