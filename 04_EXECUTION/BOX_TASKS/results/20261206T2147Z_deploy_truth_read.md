# Box task `deploy_truth_read` — 20261206T2147Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261206T2147Z_deploy_truth_read.toml`
- note: W149.2 post-merge read (#745); expect box HEAD behind main until the 12-08 deploy
- ran: 2026-12-06T21:47:51Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=425MB floor=250MB max_wait=40s
box HEAD 0fec3a83 2026-12-06T13:32:43-08:00 Session claim: W149.5 — W149.5 gap burn — PURPOSE: PLUMBING (OPEN gaps 182 -> toward 130)
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: noop at 2026-12-06T21:43:05Z
  OK box HEAD 0fec3a83 = origin/main
  OK t4-mlb runs box HEAD code (0fec3a83; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (0fec3a83; started 2026-12-06T21:34:55Z)

```
