# Box task `deploy_truth_read` — 20261129T0141Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0141Z_deploy_truth_read.toml`
- note: W133.1 step1: box HEAD vs origin/main after 36ea3e0
- ran: 2026-11-29T01:42:22Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 13a2a548 2026-11-29T01:34:50+00:00 Box tasks: results 2026-11-29T01:34Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-11-29T01:39:21Z
  OK box HEAD 13a2a548 = origin/main
  OK t4-mlb runs box HEAD code (13a2a548; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (13a2a548; started 2026-11-29T01:39:20Z)

```
