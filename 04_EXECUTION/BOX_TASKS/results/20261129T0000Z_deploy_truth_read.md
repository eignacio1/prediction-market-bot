# Box task `deploy_truth_read` — 20261129T0000Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261129T0000Z_deploy_truth_read.toml`
- note: W132.1 step 1: confirm box HEAD includes ab772a2
- ran: 2026-11-29T00:03:06Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
box HEAD 513bf282 2026-11-28T15:57:45-08:00 W131.3: state_of_the_bot_read (request)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-11-28T23:58:11Z
  OK box HEAD 513bf282 = origin/main
  OK t4-mlb runs box HEAD code (513bf282; started 2026-11-28T23:53:57Z)
  OK pmbot-web-dashboard runs box HEAD code (513bf282; started 2026-11-28T23:53:55Z)

```
