# Box task `deploy_truth_read` — 20261204T013326Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T013326Z_deploy_truth_read.toml`
- note: W139.1: box HEAD contains c08632a (inventory script)?
- ran: 2026-12-04T01:33:52Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 0ef365ce 2026-12-03T17:32:52-08:00 W139.1: espn_block_inventory_read request (docs-only)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-04T01:33:46Z
  OK box HEAD 0ef365ce = origin/main
  OK t4-mlb runs box HEAD code (0ef365ce; started 2026-12-03T06:02:31Z)
  OK pmbot-web-dashboard runs box HEAD code (0ef365ce; started 2026-12-04T01:33:46Z)

```
