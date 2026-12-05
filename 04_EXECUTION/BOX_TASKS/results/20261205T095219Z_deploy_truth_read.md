# Box task `deploy_truth_read` — 20261205T095219Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T095219Z_deploy_truth_read.toml`
- note: SW-10 Wave 145 close (after #717/#719/#720/#721 merged)
- ran: 2026-12-05T09:52:39Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=422MB floor=250MB max_wait=40s
box HEAD 910f7583 2026-12-05T01:42:02-08:00 Merge pull request #721 from eignacio1/w145-4-looks-and-output
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-05T09:48:02Z
  OK box HEAD 910f7583 = origin/main
  OK t4-mlb runs box HEAD code (910f7583; started 2026-12-05T07:28:41Z)
  OK pmbot-web-dashboard runs box HEAD code (910f7583; started 2026-12-05T09:43:30Z)

```
