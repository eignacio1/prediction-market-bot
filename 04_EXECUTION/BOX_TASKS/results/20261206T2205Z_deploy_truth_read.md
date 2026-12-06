# Box task `deploy_truth_read` — 20261206T2205Z_deploy_truth_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261206T2205Z_deploy_truth_read.toml`
- note: W149.1: is box HEAD at/after 7045568 (#735 8832d97, #733 7045568)?
- ran: 2026-12-06T22:06:00Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `git log -1 --format='box HEAD %h %cI %s'; python3 scripts/ops/deploy_truth.py check`

```
[mem-wait] waited 0s; MemAvailable=654MB floor=250MB max_wait=40s
box HEAD de3666d2 2026-12-06T14:00:56-08:00 W149.3 handoff: readers merged, cause counts pending the 04Z window
DEPLOY TRUTH (W72.3 / GG-661, GG-668: merge != deploy != activation; alarm-only):
  OK deploy status: docs_only at 2026-12-06T22:03:05Z
  OK box HEAD de3666d2 = origin/main
  OK t4-mlb runs box HEAD code (de3666d2; started 2026-12-05T17:09:13Z)
  OK pmbot-web-dashboard runs box HEAD code (de3666d2; started 2026-12-06T21:58:42Z)

```
