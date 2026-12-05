# Box task `deploy_truth_read` — 20261205T170144Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261205T170144Z_deploy_truth_read.toml`
- note: W146.2 recheck: box HEAD contains 7e241a4?
- ran: 2026-12-05T17:02:09Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=380MB floor=250MB max_wait=40s
box HEAD 763163e7 2026-12-05T16:57:04+00:00 Box tasks: results 2026-12-05T16:57Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-05T16:58:34Z
  OK box HEAD 763163e7 = origin/main
  OK t4-mlb runs box HEAD code (763163e7; started 2026-12-05T07:28:41Z)
  OK pmbot-web-dashboard runs box HEAD code (763163e7; started 2026-12-05T16:58:34Z)

```
