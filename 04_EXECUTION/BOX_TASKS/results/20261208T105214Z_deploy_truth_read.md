# Box task `deploy_truth_read` — 20261208T105214Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261208T105214Z_deploy_truth_read.toml`
- note: SW-11: pre-flip deploy check (FLIP_W149_2 step 2)
- ran: 2026-12-08T10:52:41Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=543MB floor=250MB max_wait=40s
box HEAD 6cbb36b2 2026-12-08T02:47:23-08:00 SW-11: #755 merged after Look 2; fill-stall read
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: deployed at 2026-12-08T10:48:34Z
  OK box HEAD 6cbb36b2 = origin/main
  OK t4-mlb runs box HEAD code (6cbb36b2; started 2026-12-08T07:00:12Z)
  OK pmbot-web-dashboard runs box HEAD code (6cbb36b2; started 2026-12-08T10:48:34Z)

```
