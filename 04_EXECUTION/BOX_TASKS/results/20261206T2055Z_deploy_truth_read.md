# Box task `deploy_truth_read` — 20261206T2055Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261206T2055Z_deploy_truth_read.toml`
- note: W148.3 post-merge read
- ran: 2026-12-06T20:51:29Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 10s; MemAvailable=284MB floor=250MB max_wait=40s
box HEAD bb6b03ea 2026-12-06T20:47:50+00:00 Box tasks: results 2026-12-06T20:47Z
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-06T20:49:06Z
  OK box HEAD bb6b03ea = origin/main
  OK t4-mlb runs box HEAD code (bb6b03ea; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (bb6b03ea; started 2026-12-06T20:49:04Z)

```
