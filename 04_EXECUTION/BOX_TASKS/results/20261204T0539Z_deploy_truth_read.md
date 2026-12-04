# Box task `deploy_truth_read` — 20261204T0539Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0539Z_deploy_truth_read.toml`
- note: W140.2 merge check
- ran: 2026-12-04T05:39:54Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 1933a595 2026-12-03T21:31:31-08:00 Merge pull request #677 from eignacio1/session/20261204T024859Z-w140-3-leaf-map-export
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-04T05:38:03Z
  OK box HEAD 1933a595 = origin/main
  OK t4-mlb runs box HEAD code (1933a595; started 2026-12-03T06:02:31Z)
  OK pmbot-web-dashboard runs box HEAD code (1933a595; started 2026-12-04T05:33:30Z)

```
