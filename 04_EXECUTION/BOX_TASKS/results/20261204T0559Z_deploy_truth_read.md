# Box task `deploy_truth_read` — 20261204T0559Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261204T0559Z_deploy_truth_read.toml`
- note: W140.1 deploy re-check after the 5-min tick
- ran: 2026-12-04T05:59:31Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 32344c35 2026-12-03T21:56:27-08:00 Session claim: GG-2036 — CLOSED — W140.2: box-score drift measured (13 games, 266/308 players stale 1 game); no permitted source (GG-2036); schedule refresh built; PAM5 probe live; GG-2035/2041 resolved (PR #679)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-04T05:58:04Z
  OK box HEAD 32344c35 = origin/main
  OK t4-mlb runs box HEAD code (32344c35; started 2026-12-04T05:53:33Z)
  OK pmbot-web-dashboard runs box HEAD code (32344c35; started 2026-12-04T05:53:31Z)

```
